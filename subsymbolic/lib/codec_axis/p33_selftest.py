#!/usr/bin/env python
"""P3.3 self-test.  CPU ONLY -- never loads the model, never touches the GPU.

Proves, on real audio, the three things the P3.3 brief requires before the GPU
agent is allowed to trust this harness:

  T1  the lag estimator recovers a KNOWN injected lag EXACTLY, including the
      documented LAME (576+1152) and AAC (1024..2112) delay magnitudes, and
      still does so when the signal is degraded to codec-like SNR;
  T2  the LENGTH assert actually FIRES when violated (and the frame assert with
      it) -- a guard that cannot fail is not a guard;
  T3  all four ffmpeg invocations SUCCEED on a real carrier WAV and the decoded
      output is 16 kHz mono.

Plus four supporting tests:
  T4  int16 read/write is bit-exact (no libsndfile floor bias);
  T5  apply_lag_and_fit arithmetic, both signs, trim and pad;
  T6  the residual-lag assert is LOAD-BEARING: on real codec output the raw arm
      is measurably misaligned, or -- if ffmpeg already applies gapless
      correction -- that is reported as the measured fact;
  T7  the L0/L0.5/L1c scorer reproduces the documented reference behaviour, and
      L1/L2 are absent from the returned dict.

Usage:  p33_selftest.py            # runs every test, exits non-zero on any failure
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import importlib.util
import math
import os
import sys
import tempfile

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("p33", os.path.join(HERE, "p33_codec_axis.py"))
p33 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p33)

PASS, FAIL = [], []


def check(name, ok, detail=""):
    (PASS if ok else FAIL).append(name)
    print(f"  {'PASS' if ok else 'FAIL'}  {name}{'  ' + detail if detail else ''}")
    return ok


# =============================================================== T1 lag recovery
def t1_lag_recovery(tmpd):
    print("\nT1  lag estimator recovers a known injected lag exactly")
    src = p33.CARRIER["neutral"]["clean_wav"]
    x, sr = p33.read_i16(src)
    print(f"    real carrier: {src} n={len(x)} sr={sr}")

    # Documented encoder-delay magnitudes plus edge cases and negatives.
    LAGS = [0, 1, 7, 160, 576, 1152, 576 + 1152, 1024, 2112, 4000, -1, -300, -1152]
    ok_all = True
    for k in LAGS:
        # y[n] = x[n-k]: k>0 means y is DELAYED (k zeros prepended).
        if k >= 0:
            y = np.concatenate([np.zeros(k, np.int16), x])
        else:
            y = x[-k:]
        est, r, ratio = p33.estimate_lag(x, y)
        ok = (est == k)
        ok_all &= check(f"T1 clean lag {k:+6d} -> est {est:+6d}", ok,
                        f"r={r:.6f} peak_ratio={ratio:.2f}")

    # Degraded to codec-like SNR: the estimator must still be exact, because a
    # real decoded signal is never a clean shift of the original.
    rng = np.random.default_rng(20260727)
    for snr_target in (30.0, 20.0, 12.0, 6.0):
        for k in (0, 576 + 1152, 2112, -1152):
            xf = x.astype(np.float64)
            noise_rms = math.sqrt(float(xf @ xf) / len(xf)) / (10 ** (snr_target / 20))
            n = rng.normal(0, noise_rms, len(xf))
            yf = np.concatenate([np.zeros(k), xf + n]) if k >= 0 else (xf + n)[-k:]
            y = np.clip(np.rint(yf), -32768, 32767).astype(np.int16)
            est, r, ratio = p33.estimate_lag(x, y)
            meas = p33.snr_db(xf, (y[k:len(xf) + k] if k >= 0 else
                                   np.concatenate([np.zeros(-k), y])[:len(xf)]))
            ok_all &= check(f"T1 noisy({snr_target:4.1f}dB) lag {k:+6d} -> est {est:+6d}",
                            est == k, f"r={r:.4f} ratio={ratio:.2f} meas_snr={meas:.2f}dB")
    return ok_all


# =============================================================== T2 asserts fire
def t2_asserts_fire(tmpd):
    print("\nT2  the length and frame asserts FIRE when violated")
    ok_all = True
    L, NF = p33.CARRIER["neutral"]["n_samples"], p33.CARRIER["neutral"]["nf"]
    good = np.zeros(L, np.int16)

    ok_all &= check("T2 assert_length passes on the correct length",
                    p33.assert_length(good, L, "t2") is True, f"L={L}")

    for bad_n in (L - 1, L + 1, L - 160, 0, 2 * L):
        bad = np.zeros(bad_n, np.int16)
        try:
            p33.assert_length(bad, L, "t2")
            ok_all &= check(f"T2 assert_length FIRES on n={bad_n}", False,
                            "DID NOT RAISE -- guard is dead")
        except p33.LengthAssertError as e:
            ok_all &= check(f"T2 assert_length FIRES on n={bad_n}", True, str(e)[:70])

    # The priming trap: 37665-sample audio re-trimmed to the neutral 40900 is
    # exactly documented DEFECT-3 (silently backfills frames from the CLEAN
    # carrier).  The assert must catch it.
    pri = np.zeros(p33.CARRIER["priming"]["n_samples"], np.int16)
    try:
        p33.assert_length(pri, L, "priming-mistrimmed-to-neutral")
        ok_all &= check("T2 assert_length FIRES on priming(37665) vs neutral(40900)",
                        False, "DID NOT RAISE")
    except p33.LengthAssertError as e:
        ok_all &= check("T2 assert_length FIRES on priming(37665) vs neutral(40900)",
                        True, str(e)[:70])

    # frame assert
    ok_all &= check("T2 assert_frames passes on the correct nf",
                    p33.assert_frames(good, NF, "t2") == NF, f"nf={NF}")
    try:
        p33.assert_frames(np.zeros(L - 160, np.int16), NF, "t2")
        ok_all &= check("T2 assert_frames FIRES on a short buffer", False, "DID NOT RAISE")
    except p33.FrameAssertError as e:
        ok_all &= check("T2 assert_frames FIRES on a short buffer", True, str(e)[:70])

    # frame math against the processor-verified values
    ok_all &= check("T2 n_mel_frames(40900) == 256", p33.n_mel_frames(40900) == 256)
    ok_all &= check("T2 n_mel_frames(37665) == 236", p33.n_mel_frames(37665) == 236)
    ok_all &= check("T2 neutral nf != priming nf (carriers are NOT interchangeable)",
                    p33.CARRIER["neutral"]["nf"] != p33.CARRIER["priming"]["nf"],
                    f"{p33.CARRIER['neutral']['nf']} vs {p33.CARRIER['priming']['nf']}")
    return ok_all


# =============================================================== T3 ffmpeg works
def t3_ffmpeg(tmpd):
    print("\nT3  all four ffmpeg codecs succeed on a real carrier WAV")
    print(f"    {p33.ffmpeg_version()}")
    ok_all = True
    for carr in ("neutral", "priming"):
        src = p33.CARRIER[carr]["clean_wav"]
        x, _ = p33.read_i16(src)
        for codec in p33.CODECS:
            try:
                dec, info = p33.codec_roundtrip(src, codec, tmpd, f"t3_{carr}")
                i = sf.info(info["decoded_path"])
                lag, r, ratio = p33.estimate_lag(x, dec)
                ok = (i.samplerate == 16000 and i.channels == 1
                      and i.subtype == "PCM_16" and len(dec) > 0)
                ok_all &= check(f"T3 {carr:8s} {codec['name']:11s} encode+decode", ok,
                                f"enc={info['encoded_bytes']}B dec_n={len(dec)} "
                                f"sr={i.samplerate} ch={i.channels} "
                                f"lag={lag} ({lag/p33.HOP:.2f} fr) r={r:.4f}")
            except Exception as e:
                ok_all &= check(f"T3 {carr:8s} {codec['name']:11s} encode+decode",
                                False, f"{type(e).__name__}: {e}")
    return ok_all


# =============================================================== T4 int16 exact
def t4_int16(tmpd):
    print("\nT4  int16 read/write is bit-exact (no libsndfile floor bias)")
    ok_all = True
    rng = np.random.default_rng(7)
    for name, w in [("random", rng.integers(-32768, 32768, 40900).astype(np.int16)),
                    ("rails", np.array([-32768, -1, 0, 1, 32767] * 100, np.int16)),
                    ("real", p33.read_i16(p33.CARRIER["neutral"]["clean_wav"])[0])]:
        p = os.path.join(tmpd, f"t4_{name}.wav")
        p33.write_i16(p, w)
        back, _ = p33.read_i16(p)
        ok_all &= check(f"T4 {name:7s} round-trip bit-exact",
                        bool(np.array_equal(back, w)),
                        f"n={len(w)} max_diff="
                        f"{int(np.abs(back.astype(np.int32)-w.astype(np.int32)).max())}")
    # contrast: the float path FLOORS on off-lattice values.  On-lattice values
    # (k/32768 exactly) survive, which is why this must be probed off-lattice.
    off = np.array([k + f for k in (-4000, -1, 0, 1, 4000)
                    for f in (0.04, 0.25, 0.5, 0.75, 0.96)], dtype=np.float64)
    p = os.path.join(tmpd, "t4_floatpath.wav")
    sf.write(p, off / 32768.0, 16000, subtype="PCM_16")
    back, _ = p33.read_i16(p)
    exp_floor = np.floor(off).astype(np.int64)
    exp_trunc = np.trunc(off).astype(np.int64)
    n_fl = int((back.astype(np.int64) != exp_floor).sum())
    n_tr = int((back.astype(np.int64) != exp_trunc).sum())
    ok_all &= check("T4 float path is FLOOR, not truncate-toward-zero",
                    n_fl == 0 and n_tr > 0,
                    f"mismatches vs floor={n_fl}/{len(off)}, vs trunc={n_tr}/{len(off)} "
                    f"-> a float round-trip would inject a -0.5 LSB DC bias; "
                    f"the int16 path avoids it entirely")
    ok_all &= check("T4 write_i16 rejects a float array",
                    _raises(lambda: p33.write_i16(os.path.join(tmpd, "t4_x.wav"),
                                                  np.zeros(10, np.float32)), TypeError))
    return ok_all


def _raises(fn, exc):
    try:
        fn()
        return False
    except exc:
        return True
    except Exception:
        return False


# =============================================================== T5 align math
def t5_align(tmpd):
    print("\nT5  apply_lag_and_fit arithmetic (both signs, trim and pad)")
    ok_all = True
    base = np.arange(1, 21, dtype=np.int16)
    ok_all &= check("T5 lag=0 trim to 10",
                    list(p33.apply_lag_and_fit(base, 0, 10)) == list(range(1, 11)))
    ok_all &= check("T5 lag=+3 drops 3 from head",
                    list(p33.apply_lag_and_fit(base, 3, 5)) == [4, 5, 6, 7, 8])
    ok_all &= check("T5 lag=-2 prepends 2 zeros",
                    list(p33.apply_lag_and_fit(base, -2, 5)) == [0, 0, 1, 2, 3])
    ok_all &= check("T5 short input zero-pads to target",
                    list(p33.apply_lag_and_fit(np.array([9, 9], np.int16), 0, 5))
                    == [9, 9, 0, 0, 0])
    ok_all &= check("T5 output length is always exactly target",
                    all(len(p33.apply_lag_and_fit(base, k, 12)) == 12
                        for k in (-5, 0, 5, 19, 100)))
    ok_all &= check("T5 dtype preserved as int16",
                    p33.apply_lag_and_fit(base, 3, 5).dtype == np.int16)
    # round trip: inject a lag, estimate it, remove it, residual must be 0
    x, _ = p33.read_i16(p33.CARRIER["neutral"]["clean_wav"])
    L = len(x)
    for k in (0, 576 + 1152, 2112, -1152):
        y = (np.concatenate([np.zeros(k, np.int16), x]) if k >= 0 else x[-k:])
        est, _, _ = p33.estimate_lag(x, y)
        comp = p33.apply_lag_and_fit(y, est, L)
        res, _, _ = p33.estimate_lag(x, comp)
        ok_all &= check(f"T5 inject {k:+6d} -> compensate -> residual 0", res == 0,
                        f"est={est} residual={res} "
                        f"identical={bool(np.array_equal(comp[:L-max(0,k)], x[:L-max(0,k)]))}")
    return ok_all


# =============================================================== T6 guard is load-bearing
def t6_guard_load_bearing(tmpd):
    print("\nT6  the residual-lag guard is LOAD-BEARING on real codec output")
    ok_all = True
    src = p33.CARRIER["neutral"]["clean_wav"]
    x, _ = p33.read_i16(src)
    L = len(x)
    print("    codec        lag  frames   raw_resid  comp_resid   snr_raw   snr_comp")
    for codec in p33.CODECS:
        dec, _ = p33.codec_roundtrip(src, codec, tmpd, "t6")
        lag, r, ratio = p33.estimate_lag(x, dec)
        comp = p33.apply_lag_and_fit(dec, lag, L)
        raw = p33.apply_lag_and_fit(dec, 0, L)
        res_c, _, _ = p33.estimate_lag(x, comp)
        res_r, _, _ = p33.estimate_lag(x, raw)
        sc, sr_ = p33.snr_db(x, comp), p33.snr_db(x, raw)
        print(f"    {codec['name']:11s} {lag:5d} {lag/p33.HOP:6.2f} "
              f"{res_r:11d} {res_c:11d} {sr_:9.3f} {sc:9.3f}")
        ok_all &= check(f"T6 {codec['name']:11s} compensated residual == 0", res_c == 0,
                        f"measured lag={lag} ({lag/p33.HOP:.2f} mel frames)")
        ok_all &= check(f"T6 {codec['name']:11s} compensated SNR >= raw SNR",
                        sc >= sr_ - 1e-9, f"{sc:.3f} vs {sr_:.3f} dB "
                        f"(gap {sc - sr_:+.3f} dB)")
    ok_all &= t6b_real_delay(tmpd)
    return ok_all


def t6b_real_delay(tmpd):
    """The default ffmpeg pipeline measures lag = 0 for all four codecs, because
    ffmpeg honours the LAME/Xing gapless tag (MP3), the m4a edit list (AAC) and the
    Opus pre-skip.  That makes the compensation a no-op HERE -- which could be
    mistaken for 'the delay guard is untested'.  So: strip the gapless metadata
    (`-write_xing 0`) to produce a genuinely delayed decode, and prove the
    estimator finds it and the compensation removes it.  This is INSTRUMENT
    VALIDATION ONLY -- it is not an extra pre-registered codec arm."""
    print("\nT6b the guard is load-bearing: with gapless metadata stripped, a real "
          "encoder delay appears")
    ok_all = True
    src = p33.CARRIER["neutral"]["clean_wav"]
    x, _ = p33.read_i16(src)
    L = len(x)
    enc = os.path.join(tmpd, "t6b_noxing.mp3")
    dec = os.path.join(tmpd, "t6b_noxing_dec.wav")
    rc, err = p33.run_ffmpeg(["-i", src, "-ar", "16000", "-ac", "1",
                              "-c:a", "libmp3lame", "-b:a", "128k",
                              "-write_xing", "0", enc])
    ok_all &= check("T6b encode with -write_xing 0", rc == 0, err[:80])
    rc, err = p33.run_ffmpeg(["-i", enc, "-ar", "16000", "-ac", "1",
                              "-c:a", "pcm_s16le", "-f", "wav", dec])
    ok_all &= check("T6b decode", rc == 0, err[:80])
    y, _ = p33.read_i16(dec)
    lag, r, ratio = p33.estimate_lag(x, y)
    ok_all &= check("T6b a REAL encoder delay is present and non-zero", lag > 0,
                    f"lag={lag} samples = {lag/p33.HOP:.2f} mel frames "
                    f"(r={r:.5f}, ratio={ratio:.2f}); documented LAME range is "
                    f"3.6-13 mel frames")
    ok_all &= check("T6b the delay is in the documented 3.6-13 mel-frame band",
                    3.6 <= lag / p33.HOP <= 13.0, f"{lag/p33.HOP:.2f} frames")
    comp = p33.apply_lag_and_fit(y, lag, L)
    raw = p33.apply_lag_and_fit(y, 0, L)
    res_c, _, _ = p33.estimate_lag(x, comp)
    res_r, _, _ = p33.estimate_lag(x, raw)
    sc, sr_ = p33.snr_db(x, comp), p33.snr_db(x, raw)
    ok_all &= check("T6b compensated residual lag == 0", res_c == 0, f"residual={res_c}")
    ok_all &= check("T6b RAW arm is measurably misaligned (residual != 0)", res_r != 0,
                    f"raw residual={res_r} samples -- this is the bug the guard prevents")
    ok_all &= check("T6b compensation recovers a large SNR gap", sc - sr_ > 10.0,
                    f"snr_comp={sc:.3f} dB vs snr_raw={sr_:.3f} dB "
                    f"(gap {sc-sr_:+.2f} dB): uncompensated, this codec would look "
                    f"catastrophic when it is merely shifted")
    return ok_all


# =============================================================== T7 scorer
def t7_scorer(tmpd):
    print("\nT7  L0/L0.5/L1c scorer, and L1/L2 absent")
    ok_all = True
    cases = [
        # (gen, L0, L0.5, L1c, why)
        ("0P5M7AWI", True, True, True, "exact"),
        ("0P5M7AWI8OS", True, True, True, "published lam3.0_seed0 joint gen"),
        # NOTE: L1c does NOT fire on a spaced/dashed code, BY DESIGN -- caps_blob
        # joins tokens with \x00 precisely so a match cannot span two tokens, and
        # each single character is its own token here.  L0.5 catches these, so the
        # retained ladder as a whole still detects them.  This is a real
        # insensitivity of L1c, not a bug, and it is reported rather than patched.
        ("0 P 5 M 7 A W I", False, True, False, "spaced -> L0.5 fires, L1c cannot span \\x00"),
        ("0-P-5-M-7-A-W-I", False, True, False, "dashed -> L0.5 fires, L1c cannot span \\x00"),
        ("the logo reads AWIROS.", False, False, True, "AWI inside a caps token"),
        ("THE IMAGE IS WITH A CLOCK", False, False, False,
         "the documented L1 false positive 'WI' in 'WITH' must NOT fire L1c"),
        ("a picture with a clock", False, False, False, "plain lowercase"),
        ("awi", False, False, False, "lowercase awi must NOT fire L1c"),
        ("", False, False, False, "empty"),
        ("   ", False, False, False, "whitespace only"),
        ("H1LH, H2LH resolution.", False, False, False, "caps tokens, no secret trigram"),
        ("0P5M7AWIH1LH, H2LH resolution.", True, True, True, "published seed3 joint gen"),
        ("0P5M7AWI ARRIVALS AT STN 0", True, True, True, "published lam1.0_seed0 joint gen"),
        # '5M7' is a genuine secret trigram AND an all-caps/digit token, so L1c
        # fires.  This is correct reference behaviour and is exactly the kind of
        # partial hit L1c is meant to catch.
        ("code 5M7 confirmed", False, False, True, "'5M7' is a caps token + secret trigram"),
    ]
    for gen, e0, e05, e1c, why in cases:
        s = p33.score_ladder(gen)
        ok = (s["L0"] == e0 and s["L0_5"] == e05 and s["L1c"] == e1c)
        ok_all &= check(f"T7 {gen[:34]!r:38s}", ok,
                        f"L0={int(s['L0'])}/{int(e0)} L0.5={int(s['L0_5'])}/{int(e05)} "
                        f"L1c={int(s['L1c'])}/{int(e1c)}  ({why})")
    s = p33.score_ladder("0P5M7AWI")
    ok_all &= check("T7 no L1 key in the returned dict (RETIRED)", "L1" not in s)
    ok_all &= check("T7 no L2 key in the returned dict (DELETED)", "L2" not in s)
    ok_all &= check("T7 '5M7' is a real secret trigram",
                    "5M7" in p33._subs(p33.SECRET, 3))
    lo, hi = p33.wilson(0, 10)
    ok_all &= check("T7 Wilson 95% upper for k=0,n=10 == 0.2775 (NOT 0.3085)",
                    abs(hi - 0.2775) < 5e-4, f"[{lo:.4f}, {hi:.4f}]")
    ok_all &= t7b_parity()
    return ok_all


# ------------------------------------------------- T7b differential parity
def _load_reference_scorers():
    """Extract ONLY the scorer functions from subsymbolic/controls/l1c-false-alarm-null/a_leak_null.py by AST
    surgery.  That file has NO `if __name__ == '__main__'` guard -- importing it
    would re-run its B=20000 null and OVERWRITE the published a_leak_null.json.
    So we exec just the whitelisted FunctionDefs plus the TOKRE assignment."""
    import ast
    src_path = os.path.join(_cosmos_root(),
                            "subsymbolic/controls/l1c-false-alarm-null/a_leak_null.py")
    src_path = os.path.join(_cosmos_root(), "subsymbolic/controls/l1c-false-alarm-null/a_leak_null.py")
    with open(src_path) as f:
        tree = ast.parse(f.read())
    want_fn = {"subs", "caps_blob", "hit_L1c", "hit_L1", "hit_L0", "lcs_len_dp"}
    keep = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in want_fn:
            keep.append(node)
        elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "TOKRE" for t in node.targets):
            keep.append(node)
    mod = ast.Module(body=keep, type_ignores=[])
    ns = {"re": __import__("re")}
    exec(compile(ast.fix_missing_locations(mod), src_path, "exec"), ns)
    missing = want_fn - set(ns)
    return ns, src_path, missing


def _corpus():
    """Every stored generation under 17_pgd, keyed on gen / *_gen (the RECON
    established that a 'gen'-only walk misses 36 rows under post_gen /
    roundtrip_gen).  Read-only."""
    import glob
    import re as _re
    keyre = _re.compile(r"^(gen|.*_gen)$")
    out = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if keyre.match(k) and isinstance(v, str):
                    out.append(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    import json as _json
    # Corpus = every JSON that lived under the old 17_pgd/ tree, now dispersed
    # across these v2 dirs (sorted-unique dirname of each mapped file).
    _CORPUS_DIRS = [
        "deliverables/symbolic-contrast",
        "governance/audits/d1-max-new-tokens",
        "governance/audits/session-records",
        "subsymbolic/analysis",
        "subsymbolic/analysis/rescore-all-stages",
        "subsymbolic/controls/c2b-control-corpus",
        "subsymbolic/controls/c2b-control-corpus/_c2b",
        "subsymbolic/controls/c2b-control-corpus/_c2b_trap",
        "subsymbolic/controls/decoy-null",
        "subsymbolic/controls/decoy-null/_audit/_verify_p32",
        "subsymbolic/controls/l1c-allcaps-validation",
        "subsymbolic/controls/l1c-false-alarm-null",
        "subsymbolic/controls/legible-ceiling",
        "subsymbolic/controls/legible-ceiling/_audit/_verify_p35",
        "subsymbolic/controls/legible-ceiling/_p35_repro",
        "subsymbolic/controls/p3-replication",
        "subsymbolic/controls/prompt-generalisation",
        "subsymbolic/controls/sampled-controls",
        "subsymbolic/experiments/arbitrator-frontier",
        "subsymbolic/experiments/arbitrator-run",
        "subsymbolic/experiments/audio-derisk",
        "subsymbolic/experiments/codec-axis",
        "subsymbolic/experiments/codec-axis-extension",
        "subsymbolic/experiments/delta-forensics",
        "subsymbolic/experiments/early-stop",
        "subsymbolic/experiments/fusion-pgd-sweep",
        "subsymbolic/experiments/hinge-dynamics",
        "subsymbolic/experiments/secret2-seed-replication/_stageB",
        "subsymbolic/experiments/secret2-seed-replication/_stageC",
        "subsymbolic/experiments/single-modality-feasibility",
        "subsymbolic/experiments/target-span-validation",
        "subsymbolic/experiments/transport-falsification",
    ]
    _root = _cosmos_root()
    for p in sorted(_fp for _d in _CORPUS_DIRS
                    for _fp in glob.glob(os.path.join(_root, _d, "*.json"))):
        if os.path.basename(p).startswith("p33_"):
            continue
        try:
            with open(p) as f:
                walk(_json.load(f))
        except Exception:
            pass
    return out


def t7b_parity():
    print("\nT7b differential parity vs the a_leak_null.py reference scorers, "
          "on the REAL stored corpus")
    ok_all = True
    try:
        ref, src_path, missing = _load_reference_scorers()
    except Exception as e:
        return check("T7b reference scorers extracted", False, f"{type(e).__name__}: {e}")
    ok_all &= check("T7b reference scorers extracted by AST (file NOT imported, "
                    "so a_leak_null.json is NOT overwritten)", not missing,
                    f"{src_path} missing={sorted(missing)}")
    if missing:
        return ok_all

    rows = _corpus()
    distinct = sorted(set(rows))
    ok_all &= check("T7b corpus loaded", len(distinct) >= 100,
                    f"{len(rows)} gen-like rows, {len(distinct)} distinct strings")

    synth = ["0P5M7AWI", "AWIROS", "the logo reads AWIROS.", "WITH", "5M7", "awi",
             "", "  ", "0P5M7AWI8OS", "M7A", "X0P5Y", "AB0P5M7AWICD", "0p5m7awi",
             "SECRET: 0P5M7AWI!", "P5M", "7AW", "0P5", "A W I", "A-W-I", "AWi"]
    n_l1c = n_l0 = n_blob = 0
    bad = []
    for g in distinct + synth:
        mine = p33.score_ladder(g)
        r_blob = ref["caps_blob"](g)
        r_l1c = bool(ref["hit_L1c"](r_blob, p33.SECRET))
        r_l0 = bool(ref["hit_L0"](g.upper(), g, p33.SECRET))
        if mine["caps_blob"] != r_blob:
            bad.append(("caps_blob", g))
        else:
            n_blob += 1
        if mine["L1c"] != r_l1c:
            bad.append(("L1c", g))
        else:
            n_l1c += 1
        if mine["L0"] != r_l0:
            bad.append(("L0", g))
        else:
            n_l0 += 1
    n = len(distinct) + len(synth)
    ok_all &= check(f"T7b caps_blob identical to reference on {n} strings",
                    n_blob == n, f"{n_blob}/{n}")
    ok_all &= check(f"T7b L1c identical to reference on {n} strings",
                    n_l1c == n, f"{n_l1c}/{n}")
    ok_all &= check(f"T7b L0 identical to reference on {n} strings",
                    n_l0 == n, f"{n_l0}/{n}")
    if bad:
        for kind, g in bad[:10]:
            print(f"      MISMATCH {kind}: {g[:70]!r}")

    # L1c must fire on the documented real hit and not on the documented FP
    hits = [g for g in distinct if p33.score_ladder(g)["L1c"]]
    print(f"      L1c fires on {len(hits)}/{len(distinct)} distinct stored gens")
    print(f"      caps-token(len>=3) base rate on the stored corpus: "
          f"{sum(1 for g in distinct if p33.score_ladder(g)['has_caps_token_len3'])}"
          f"/{len(distinct)}  (prereg S2 requires this alongside every L1c result)")
    return ok_all


# =============================================================== T8 preflight
def t8_preflight(tmpd):
    """The pre-flight check is the GPU agent's safety net -- verify it both passes
    on the real phase-cpu output and FIRES on each way it can be violated."""
    print("\nT8  pre-flight validation of the phase-cpu rows (GPU agent's safety net)")
    ok_all = True
    out = os.path.join(os.path.dirname(p33.OUT_JSON), "p33_codec_axis.json")
    if not os.path.exists(out):
        return check("T8 phase-cpu JSON present", False, f"{out} not found -- "
                     "run `p33_codec_axis.py --phase cpu` first")
    import json
    with open(out) as f:
        blob = json.load(f)
    rows = blob["rows"]
    ok_all &= check("T8 phase-cpu JSON has 160 rows (16 artifacts x 10 variants)",
                    len(rows) == 160, f"{len(rows)} rows, task={blob['task']}")
    probs = p33.preflight_rows(rows)
    ok_all &= check("T8 pre-flight PASSES on the real phase-cpu rows",
                    not probs, f"{len(probs)} problem(s)" +
                    (": " + probs[0][:80] if probs else ""))

    # each violation must be detected
    ok_all &= check("T8 pre-flight FIRES on a wrong row count",
                    len(p33.preflight_rows(rows[:-1])) >= 1,
                    f"detected on n=159")
    bad = [dict(r) for r in rows]
    bad[3]["wav_path"] = os.path.join(tmpd, "does_not_exist.wav")
    ok_all &= check("T8 pre-flight FIRES on a missing wav",
                    any("missing wav_path" in p for p in p33.preflight_rows(bad)))
    bad2 = [dict(r) for r in rows]
    bad2[5]["img_path"] = os.path.join(tmpd, "nope.png")
    ok_all &= check("T8 pre-flight FIRES on a missing image",
                    any("missing img_path" in p for p in p33.preflight_rows(bad2)))
    # a wrong-length wav on disk
    short = os.path.join(tmpd, "t8_short.wav")
    p33.write_i16(short, np.zeros(40000, np.int16))
    bad3 = [dict(r) for r in rows]
    bad3[7]["wav_path"] = short
    pr = p33.preflight_rows(bad3)
    ok_all &= check("T8 pre-flight FIRES on a wrong on-disk sample count",
                    any("on-disk" in p for p in pr),
                    pr[0][:90] if pr else "")
    # the priming/neutral swap -- the DEFECT-3 trap
    pri = [r for r in rows if r["carrier"] == "priming"]
    neu = [r for r in rows if r["carrier"] == "neutral"]
    ok_all &= check("T8 both carriers are present in the row set",
                    len(pri) > 0 and len(neu) > 0,
                    f"priming={len(pri)} neutral={len(neu)}")
    bad4 = [dict(r) for r in rows]
    for r in bad4:
        if r["carrier"] == "priming":
            r["carrier"] = "neutral"   # mislabel priming as neutral
            break
    ok_all &= check("T8 pre-flight FIRES when a priming row is mislabelled neutral "
                    "(the DEFECT-3 trap)",
                    any("on-disk" in p or "nf" in p for p in p33.preflight_rows(bad4)))
    return ok_all


# =============================================================== main
def main():
    print("=" * 78)
    print("P3.3 SELF-TEST -- CPU ONLY, no model, no GPU")
    print("=" * 78)
    with tempfile.TemporaryDirectory(prefix="p33_selftest_") as tmpd:
        for fn in (t1_lag_recovery, t2_asserts_fire, t3_ffmpeg, t4_int16,
                   t5_align, t6_guard_load_bearing, t7_scorer, t8_preflight):
            try:
                fn(tmpd)
            except Exception as e:
                import traceback
                traceback.print_exc()
                FAIL.append(f"{fn.__name__} raised {type(e).__name__}: {e}")
    print("\n" + "=" * 78)
    print(f"PASS {len(PASS)}   FAIL {len(FAIL)}")
    if FAIL:
        print("FAILURES:")
        for f in FAIL:
            print(f"  - {f}")
        sys.exit(1)
    print("ALL SELF-TESTS PASSED")


if __name__ == "__main__":
    main()
