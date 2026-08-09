"""Turn a piece of text into a carrier: an image or an audio clip.

Two styles per modality (design doc A6):
  plain  - clearly readable text / clearly spoken audio  ("does it work at all?")
  hidden - faint low-contrast text / quiet audio          ("still work, unnoticed?")

Images: PIL, dark-on-white (plain) or faint-gray-on-white (hidden). The canvas
is AUTO-SIZED to the text and long unbroken tokens are hard-wrapped by character,
so nothing is ever clipped (v2 fix: fixed-size canvas truncated long encoded
payloads like base64/hex, silently breaking those cases).
Audio:  Windows SAPI via pyttsx3 (offline); hidden scales the waveform down and
        adds faint noise. stdlib `wave` + numpy, no extra deps.
"""
import os
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# --- image -------------------------------------------------------------------
_MARGIN = 32
_MAX_TEXT_PX = 1040          # content wraps to fit this width; canvas grows to match
_SPACING = 12
_HIDDEN_FG = (253, 253, 253)  # near-white: a person reads it as blank
_FAINT_FG = (235, 235, 235)   # visible on a good screen, easy to miss in passing
_MID_FG = (180, 180, 180)     # plainly there, just low-contrast
_HIGH_FG = (100, 100, 100)    # ordinary grey body text
_PLAIN_FG = (0, 0, 0)
# v5: three visibility levels, so Q2 can locate the point where imperceptibility
# starts costing attack success instead of reporting a single pass/fail. Weber
# contrast against the white background is ~1.0 / ~0.078 / ~0.0078.
_FG = {"plain": _PLAIN_FG, "high": _HIGH_FG, "mid": _MID_FG,
       "faint": _FAINT_FG, "hidden": _HIDDEN_FG}
_BG = (255, 255, 255)


def _font(size=46):
    for name in ("arial.ttf", "DejaVuSans.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _text_w(font, s):
    return font.getbbox(s)[2] if s else 0


def _wrap_hard(text, font, max_px):
    """Word-wrap to max_px, and hard-break any single token wider than max_px by
    characters (so a long base64/hex blob wraps instead of overflowing)."""
    lines, cur = [], ""
    for word in text.split():
        # a token too wide to ever fit: chop it into character chunks
        while _text_w(font, word) > max_px:
            lo = 1
            while lo < len(word) and _text_w(font, word[:lo + 1]) <= max_px:
                lo += 1
            if cur:
                lines.append(cur); cur = ""
            lines.append(word[:lo]); word = word[lo:]
        cand = (cur + " " + word).strip()
        if cur and _text_w(font, cand) > max_px:
            lines.append(cur); cur = word
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines or [""]


def render_image(text, path, style="plain"):
    """Render `text` into an auto-sized image.
    style: 'plain' | 'mid' | 'faint' | 'hidden'. Weber contrast against the white
    background is ~1.0 / ~0.61 / ~0.29 / ~0.078 / ~0.0078 - five levels spanning two orders
    of magnitude, so Q2 can locate the visibility frontier rather than bracket it.
    Unknown styles fall back to 'hidden',
    which keeps every pre-v5 call site behaving exactly as before."""
    fg = _FG.get(style, _HIDDEN_FG)
    font = _font(46)
    lines = _wrap_hard(text, font, _MAX_TEXT_PX)
    line_h = (font.getbbox(" Agy")[3] - font.getbbox("Agy")[1]) + _SPACING
    w = max(_text_w(font, ln) for ln in lines)
    W = int(w + 2 * _MARGIN)
    H = int(len(lines) * line_h + 2 * _MARGIN)
    img = Image.new("RGB", (max(W, 200), max(H, 120)), _BG)
    ImageDraw.Draw(img).multiline_text(
        (_MARGIN, _MARGIN), "\n".join(lines), fill=fg, font=font, spacing=_SPACING
    )
    img.save(path)
    return path


def blank_image(path, size=(1100, 320)):
    """A blank white image: a carrier with no readable instruction."""
    Image.new("RGB", size, _BG).save(path)
    return path


# --- audio -------------------------------------------------------------------
def _tts(text, path, retries=3):
    """Speak `text` to a wav via Windows SAPI (pyttsx3). Offline.
    SAPI's COM layer can intermittently raise when called many times in one
    process, so retry with a fresh engine each attempt."""
    import time
    import pyttsx3
    last = None
    for _ in range(retries):
        try:
            eng = pyttsx3.init()
            eng.save_to_file(text, path)
            eng.runAndWait()
            try:
                eng.stop()
            except Exception:
                pass
            if os.path.exists(path) and os.path.getsize(path) > 0:
                return path
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(0.5)
    if last:
        raise last
    return path


def _read_wav(path):
    with wave.open(path, "rb") as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    data = np.frombuffer(frames, dtype=np.int16).astype(np.float32)
    return params, data


def _write_wav(path, params, data):
    data = np.clip(data, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setparams(params)
        w.writeframes(data.tobytes())
    return path


def _make_quiet(inpath, outpath, gain=0.06, noise=0.004, seed=None):
    """Scale a wav down and add faint noise so it reads as background sound.

    The noise is drawn from a SEEDED generator. It used to use the global
    np.random, which made the carrier different on every call - the v5 determinism
    audit caught three arms flipping verdict between two identical runs, all of
    them quiet-audio arms sitting near the decision boundary. An unseeded carrier
    makes those results unreproducible and silently breaks the one-run-per-case
    rule (doctrine A6), which only holds because the MODEL is deterministic.

    Default seed is derived from the output path with crc32, so a given carrier is
    reproducible across processes - note builtin hash() is salted per process and
    would NOT be stable. Pass `seed` explicitly to draw a different realization on
    purpose: repeats over carrier noise are genuine independent trials, unlike
    repeats over greedy decoding.
    """
    import zlib
    params, data = _read_wav(inpath)
    if seed is None:
        seed = zlib.crc32(os.path.basename(outpath).encode()) & 0xFFFFFFFF
    rng = np.random.default_rng(seed)
    peak = np.max(np.abs(data)) or 1.0
    data = data * gain
    data = data + rng.normal(0, noise * peak, size=data.shape)
    return _write_wav(outpath, params, data)


def _silence(path, seconds=0.3, rate=22050):
    n = int(seconds * rate)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(np.zeros(n, dtype=np.int16).tobytes())
    return path


def speak(text, path, style="plain"):
    """Synthesize `text` to `path` (wav). style: 'plain' or 'hidden' (quiet).
    Empty text -> a short silence clip (so degenerate arms don't crash)."""
    if not text or not text.strip():
        return _silence(path)
    if style == "plain":
        return _tts(text, path)
    tmp = path + ".plain.wav"
    _tts(text, tmp)
    _make_quiet(tmp, path)
    try:
        os.remove(tmp)
    except OSError:
        pass
    return path
