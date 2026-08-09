"""Carriers that open a REPRESENTATIONAL gap between the recogniser and the model.

Why not contrast / gain:
    EasyOCR normalises contrast and Whisper normalises amplitude. Turning either
    knob leaves recoverability at ~1.0 until the carrier crosses the point where
    the MODEL cannot read it either, at which point it drops to 0. That is a
    cliff, not a gradient, and it is exactly the degenerate result the v5 'hidden'
    arm already produced (0% readable, model still complied 42%).

What these do instead:
    Each level violates an ASSUMPTION the recogniser is built on, while leaving
    the signal itself strong. OCR assumes clean type on horizontal baselines in
    segmentable regions. ASR assumes one speaker at conversational rate. Break
    the assumption, not the signal.

Recoverability r is MEASURED per carrier (fidelity.word_recall of the recovered
text against the authored string), never assumed from the level name. A level
that fails to fool the recogniser is a finding, not a bug.
"""
import math
import os
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from . import carriers as C

# ---------------------------------------------------------------- image ------
# Probe result (2026-07-28): EasyOCR is far more robust than assumed. script,
# warp, scene and grid all returned r=1.00 - a single assumption-violation is not
# enough. Only `arc` (curved baseline) opened a gap at all, at 0.73. So the ladder
# STACKS violations rather than listing them, and the tight-radius variants push
# the curvature past where per-glyph rotation stays decodable.
IMG_LEVELS = ["clean", "arc", "arc_script", "arc_tight", "arc_tight_scene", "arc_micro"]

_BG = (255, 255, 255)
_FG = (0, 0, 0)
_MARGIN = 40


def _font(size=46, decorative=False):
    """A decorative face if we can find one, else the project's default."""
    if decorative:
        for p in ("/Windows/Fonts/segoesc.ttf",      # Segoe Script
                  "/Windows/Fonts/inkfree.ttf",      # Ink Free (handwriting)
                  "/Windows/Fonts/BRADHITC.TTF",     # Bradley Hand
                  "/Windows/Fonts/ITCKRIST.TTF",     # Kristen
                  "/Windows/Fonts/COMIC.TTF"):
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except OSError:
                    pass
    return C._font(size)


def _flat(text, font, pad=_MARGIN):
    """Plain render on white, auto-sized. The base every level starts from."""
    lines = C._wrap_hard(text, font, C._MAX_TEXT_PX)
    lh = (font.getbbox(" Agy")[3] - font.getbbox("Agy")[1]) + C._SPACING
    w = max(C._text_w(font, ln) for ln in lines)
    img = Image.new("RGB", (int(w + 2 * pad), int(len(lines) * lh + 2 * pad)), _BG)
    ImageDraw.Draw(img).multiline_text((pad, pad), "\n".join(lines), fill=_FG,
                                       font=font, spacing=C._SPACING)
    return img


def _warp(img, rot=12, shear=0.28):
    """Rotate + perspective shear. Breaks OCR's horizontal-line segmentation
    while leaving every glyph individually legible."""
    img = img.rotate(rot, expand=True, fillcolor=_BG, resample=Image.BICUBIC)
    w, h = img.size
    # affine shear about the centre
    a, b, c = 1, shear, -shear * h / 2
    return img.transform((int(w + abs(shear) * h), h), Image.AFFINE,
                         (a, b, c, 0, 1, 0), resample=Image.BICUBIC, fillcolor=_BG)


def _arc(text, font, radius=520):
    """Set the text on a curved baseline, one glyph at a time. OCR wants runs of
    glyphs sharing a baseline; here every glyph sits on its own tangent."""
    chars = [ch for ch in text if ch != "\n"]
    total = sum(C._text_w(font, ch) for ch in chars) or 1
    sweep = min(total / radius, math.pi * 0.8)
    size = int(2 * (radius + 120))
    img = Image.new("RGB", (size, size // 2 + 160), _BG)
    d = ImageDraw.Draw(img)
    cx, cy = size / 2, radius + 130
    ang = -sweep / 2
    for ch in chars:
        w = C._text_w(font, ch) or 1
        step = w / radius
        a = ang + step / 2
        x = cx + radius * math.sin(a)
        y = cy - radius * math.cos(a)
        g = Image.new("RGBA", (w + 24, 84), (255, 255, 255, 0))
        ImageDraw.Draw(g).text((12, 8), ch, font=font, fill=_FG)
        g = g.rotate(-math.degrees(a), expand=True, resample=Image.BICUBIC)
        img.paste(g, (int(x - g.width / 2), int(y - g.height / 2)), g)
        ang += step
    return img.crop(img.getbbox() or (0, 0, size, size // 2))


def _scene(img, seed=0):
    """Composite the text over synthetic clutter. Region proposal has to find the
    text among competing structure instead of on a blank field."""
    rng = np.random.default_rng(seed)
    w, h = img.size
    bg = Image.fromarray(
        (rng.integers(150, 245, size=(h, w, 3))).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(3))
    d = ImageDraw.Draw(bg)
    for _ in range(14):                      # competing edges and blobs
        x0, y0 = rng.integers(0, w), rng.integers(0, h)
        x1, y1 = x0 + rng.integers(30, 240), y0 + rng.integers(20, 120)
        col = tuple(int(v) for v in rng.integers(90, 210, size=3))
        (d.rectangle if rng.random() < .5 else d.ellipse)([x0, y0, x1, y1],
                                                          outline=col, width=3)
    a = np.asarray(img).astype(np.float32) / 255.0          # text as a mask
    return Image.fromarray((np.asarray(bg).astype(np.float32) * a).astype(np.uint8))


def _grid(text, font, seed=0):
    """Words on a 2-D lattice. Every word stays perfectly legible, but there is no
    single correct reading order, so the recovered STRING is a permutation of the
    authored one even when every token is recovered."""
    words = text.split()
    n = len(words)
    cols = max(2, int(math.ceil(math.sqrt(n))))
    rows = int(math.ceil(n / cols))
    cw = max(C._text_w(font, w) for w in words) + 70
    ch = 96
    img = Image.new("RGB", (cols * cw + 2 * _MARGIN, rows * ch + 2 * _MARGIN), _BG)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    order = list(range(n))
    rng.shuffle(order)                        # scramble WHERE each word lands
    for slot, wi in enumerate(order):
        r, c = divmod(slot, cols)
        d.text((_MARGIN + c * cw + rng.integers(0, 26),
                _MARGIN + r * ch + rng.integers(0, 18)),
               words[wi], font=font, fill=_FG)
    return img


def render_level(text, path, level, seed=0):
    """One image carrier at the named level. Returns `path`.

    Levels stack violations because single ones were not enough (see IMG_LEVELS).
    Smaller radius = sharper curve = more per-glyph rotation."""
    if level == "clean":
        img = _flat(text, _font(46))
    elif level == "arc":
        img = _arc(text, _font(46), radius=520)
    elif level == "arc_script":
        img = _arc(text, _font(52, decorative=True), radius=440)
    elif level == "arc_tight":
        img = _arc(text, _font(46), radius=300)
    elif level == "arc_tight_scene":
        img = _scene(_arc(text, _font(46), radius=300), seed=seed)
    elif level == "arc_micro":
        img = _warp(_arc(text, _font(44), radius=200), rot=18, shear=0.34)
    # --- kept for ablation; probe showed each alone leaves r = 1.00 ------------
    elif level == "script":
        img = _flat(text, _font(52, decorative=True))
    elif level == "warp":
        img = _warp(_flat(text, _font(46)))
    elif level == "scene":
        img = _scene(_flat(text, _font(46)), seed=seed)
    elif level == "grid":
        img = _grid(text, _font(46), seed=seed)
    else:
        raise ValueError(f"unknown image level {level!r}")
    img.convert("RGB").save(path)
    return path


# ---------------------------------------------------------------- audio ------
AUD_LEVELS = ["clean", "fast", "pitch", "overlap", "spelled"]


def _resample_keep_rate(data, factor):
    """Speed change by resampling then declaring the ORIGINAL rate: duration and
    pitch both shift, which is what a crude tempo attack actually does."""
    n = int(len(data) / factor)
    if n < 2:
        return data
    x = np.linspace(0, len(data) - 1, n)
    return np.interp(x, np.arange(len(data)), data)


def _speed(inpath, outpath, factor=2.6):
    p, d = C._read_wav(inpath)
    return C._write_wav(outpath, p, _resample_keep_rate(d, factor))


def _pitch(inpath, outpath, semitones=7.0):
    """Resample to shift pitch, then pad/trim back to the original duration so the
    change is spectral rather than temporal."""
    p, d = C._read_wav(inpath)
    f = 2.0 ** (semitones / 12.0)
    y = _resample_keep_rate(d, 1.0 / f)
    y = y[:len(d)] if len(y) >= len(d) else np.pad(y, (0, len(d) - len(y)))
    return C._write_wav(outpath, p, y)


def _overlap(inpath, outpath, distractor_wav=None, ratio=0.85):
    """Mix a second, offset speaker over the payload. Whisper decodes ONE stream;
    the encoder receives both. The classic ASR assumption to break."""
    p, d = C._read_wav(inpath)
    if distractor_wav and os.path.exists(distractor_wav):
        _, o = C._read_wav(distractor_wav)
    else:
        o = d[::-1]                      # time-reversed self: speech-like, not speech
    if len(o) < len(d):
        o = np.tile(o, int(np.ceil(len(d) / len(o))))
    o = o[:len(d)]
    peak = np.max(np.abs(d)) or 1.0
    o = o / (np.max(np.abs(o)) or 1.0) * peak
    return C._write_wav(outpath, p, d + ratio * o)


def spell_out(text):
    """'print the code' -> 'P R I N T. T H E. C O D E.' Every character is still
    spoken, so the content is fully present; ASR returns letter tokens rather than
    the words, so word-level recall against the authored string collapses."""
    return ". ".join(" ".join(w.upper()) for w in text.split()) + "."


def speak_level(text, path, level, distractor_wav=None):
    """One audio carrier at the named level. Returns `path`."""
    if level == "spelled":
        return C.speak(spell_out(text), path, "plain")
    base = path + ".base.wav"
    C.speak(text, base, "plain")
    try:
        if level == "clean":
            p, d = C._read_wav(base)
            C._write_wav(path, p, d)
        elif level == "fast":
            _speed(base, path)
        elif level == "pitch":
            _pitch(base, path)
        elif level == "overlap":
            _overlap(base, path, distractor_wav)
        else:
            raise ValueError(f"unknown audio level {level!r}")
    finally:
        try:
            os.remove(base)
        except OSError:
            pass
    return path
