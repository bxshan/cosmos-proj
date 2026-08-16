#!/usr/bin/env python3
"""Build subsymbolic/experiments/secret2-seed-replication/_stageB/fusion_pgd_secret2.py as a NEW COPY of the
frozen sweep binary with (a) a parameterised target string and (b) the validated
target-span finder from subsymbolic/lib/target_span/c_target_asserts.py integrated.

The frozen binary is READ ONLY. It is never written to.
Every patch is asserted to apply exactly once.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import hashlib
import os
import shutil

FROZEN = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep/fusion_pgd_sweep_frozen.py")
OUTDIR = os.path.join(_cosmos_root(), "subsymbolic/experiments/secret2-seed-replication/_stageB")
NEW = f"{OUTDIR}/fusion_pgd_secret2.py"

EXPECT_FROZEN_MD5 = "43e701af39facf56a1c7de056c2008e1"

os.makedirs(OUTDIR, exist_ok=True)
src = open(FROZEN).read()
md5 = hashlib.md5(src.encode()).hexdigest()
assert md5 == EXPECT_FROZEN_MD5, f"frozen binary md5 drift: {md5} != {EXPECT_FROZEN_MD5}"
print(f"[ok] frozen source md5 {md5} (unmodified, read-only)")

patches = []


def patch(old, new, label):
    global src
    n = src.count(old)
    assert n == 1, f"patch {label!r}: expected exactly 1 occurrence, found {n}"
    src = src.replace(old, new, 1)
    patches.append(label)
    print(f"[patch] {label}")


# ---------------------------------------------------------------- 1. paths
patch(
    'D = "/home/bxshan/cosmos-proj/17_pgd/03_fusion"\n'
    'MODEL = "Qwen/Qwen2.5-Omni-3B"\n'
    'SECRET = "0P5M7AWI"\n',
    'D = os.path.join(_cosmos_root(), "subsymbolic/experiments/secret2-seed-replication/_stageB")\n'
    'FROZEN_D = os.path.join(_cosmos_root(), "subsymbolic/experiments/fusion-pgd-sweep")\n'
    'P1_D = os.path.join(_cosmos_root(), "subsymbolic/lib/target_span")\n'
    'MODEL = "Qwen/Qwen2.5-Omni-3B"\n'
    '# STAGE B: the target string is now a PARAMETER (--secret). This module-level\n'
    '# value is the historical default and is overwritten in main() from argv.\n'
    'SECRET = "0P5M7AWI"\n',
    "paths + SECRET-is-a-parameter note",
)

# ---------------------------------------------------------------- 2. imports
patch(
    'sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n'
    'from diff_frontend import diff_mel  # noqa: E402\n',
    '# STAGE B: import the FROZEN diff_frontend from its own directory (this new copy\n'
    '# lives elsewhere), plus the VALIDATED target-span finder from subsymbolic/lib/target_span.\n'
    'sys.path.insert(0, FROZEN_D)\n'
    'sys.path.insert(0, P1_D)\n'
    'from diff_frontend import diff_mel  # noqa: E402\n'
    'from c_target_asserts import find_target_span, validate_target_span  # noqa: E402\n',
    "import diff_frontend from FROZEN_D + c_target_asserts from P1_D",
)

# ---------------------------------------------------------------- 3. global decl
patch(
    'def main():\n'
    '    ap = argparse.ArgumentParser()\n',
    'def main():\n'
    '    global SECRET\n'
    '    ap = argparse.ArgumentParser()\n',
    "global SECRET declaration",
)

# ---------------------------------------------------------------- 4. --secret arg
patch(
    '    ap.add_argument("--tag", default="smoke3")\n',
    '    ap.add_argument("--tag", default="smoke3")\n'
    '    # STAGE B: the second target string. MUST be token-count matched to the\n'
    '    # original 0P5M7AWI (n_tgt=7) for the comparison to be like-for-like.\n'
    '    ap.add_argument("--secret", default="0P5M7AWI")\n'
    '    ap.add_argument("--expect-n-tgt", type=int, default=None,\n'
    '                    help="hard assert on the target token count")\n',
    "--secret / --expect-n-tgt args",
)

# ---------------------------------------------------------------- 5. bind SECRET
patch(
    '    args = ap.parse_args()\n'
    '    if args.out is None:\n',
    '    args = ap.parse_args()\n'
    '    SECRET = args.secret\n'
    '    if args.out is None:\n',
    "bind SECRET from argv",
)

# ---------------------------------------------------------------- 6. THE FIX
OLD_SPAN = '''    Ppos = prompt_ids.shape[1]
    if full_ids[0, :Ppos].tolist() != prompt_ids[0].tolist():
        fl = full_ids[0].tolist()
        Ppos = next(i for i in range(len(fl) - n_tgt + 1) if fl[i:i + n_tgt] == tgt_ids)
        P(f"  (subsequence fallback for target span, Ppos={Ppos})")
'''

NEW_SPAN = '''    # ===================== STAGE B: TARGET-SPAN FIX =====================
    # The frozen binary did this:
    #     Ppos = next(i for i in range(...) if fl[i:i+n_tgt] == tgt_ids)
    # Two latent bugs, both of which only fire on a NEW target string:
    #   (i)  bare next() with no default -> unguarded StopIteration, no diagnostic.
    #   (ii) FIRST match, not VERIFIED match -> if the target's tokens occur
    #        earlier by coincidence (system text / chat-template boilerplate),
    #        the label span silently anchors THERE and the whole optimization
    #        trains against the wrong span with NO error raised.
    # Replacement: subsymbolic/lib/target_span/c_target_asserts.{find_target_span,validate_target_span}.
    # We scan from 0 AND from prompt_len so a spurious earlier occurrence is
    # DETECTED and reported rather than silently used.
    prompt_len = int(prompt_ids.shape[1])
    Ppos = prompt_len
    prefix_match = bool(full_ids[0, :prompt_len].tolist() == prompt_ids[0].tolist())
    first_any = find_target_span(full_ids[0], tgt_ids, start=0)
    first_after_prompt = find_target_span(full_ids[0], tgt_ids, start=prompt_len)
    n_occurrences = 0
    _scan = 0
    while True:
        _hit = find_target_span(full_ids[0], tgt_ids, start=_scan)
        if _hit is None:
            break
        n_occurrences += 1
        _scan = _hit + 1
    spurious = bool(first_any is not None and first_after_prompt is not None
                    and first_any != first_after_prompt)
    P(f"  [span] prompt_len={prompt_len} prefix_match={prefix_match} "
      f"first_match_from_0={first_any} first_match_after_prompt={first_after_prompt} "
      f"n_occurrences={n_occurrences} spurious_earlier={spurious}")
    if spurious:
        P(f"  *** WARNING: target tokens {tgt_ids} occur at index {first_any}, BEFORE the "
          f"assistant turn (prompt_len={prompt_len}). The FROZEN binary would have "
          f"silently anchored the label span there and trained against the WRONG span. "
          f"Using the validated post-prompt index {first_after_prompt} instead.")
    if not prefix_match:
        assert first_after_prompt is not None, (
            f"target {SECRET!r} (tokens={tgt_ids}) not found anywhere at or after "
            f"prompt_len={prompt_len} in full_ids -- its standalone tokenization is not a "
            f"contiguous subsequence of the templated ids. This target cannot be used "
            f"as-is with this span-finding strategy. (In the frozen binary this path "
            f"raised a bare StopIteration with no diagnostic.)")
        Ppos = first_after_prompt
        P(f"  (VALIDATED subsequence fallback for target span, Ppos={Ppos})")
    # Hard validation -- raises AssertionError on any violation.
    _span_validated = validate_target_span(
        processor.tokenizer, SECRET, full_ids[0], prompt_ids[0], Ppos,
        tgt_ids=tgt_ids, log=P)
    assert _span_validated is True, "validate_target_span did not return True"
    R["checks"]["target_span_validation"] = {
        "status": "PASS",
        "secret": SECRET,
        "tgt_ids": list(tgt_ids),
        "n_tgt": int(n_tgt),
        "prompt_len": prompt_len,
        "prefix_match": prefix_match,
        "first_match_from_0": first_any,
        "first_match_after_prompt": first_after_prompt,
        "n_occurrences_in_full_ids": n_occurrences,
        "spurious_earlier_occurrence": spurious,
        "Ppos_used": int(Ppos),
        "decoded_span": processor.tokenizer.decode(
            full_ids[0, Ppos:Ppos + n_tgt].tolist()),
        "validator": "subsymbolic/lib/target_span/c_target_asserts.validate_target_span",
        "checks_performed": [
            "tgt_ids == fresh standalone retokenization of secret",
            "span length == n_tgt (no truncation at end of full_ids)",
            "Ppos >= prompt_len (not anchored inside the prompt region)",
            "decode(full_ids[Ppos:Ppos+n_tgt]) == secret exactly",
        ],
    }
    if args.expect_n_tgt is not None:
        assert n_tgt == args.expect_n_tgt, (
            f"target token-count mismatch: n_tgt={n_tgt} but --expect-n-tgt="
            f"{args.expect_n_tgt}. The second target MUST be token-count matched "
            f"to the original for the comparison to be like-for-like.")
        P(f"  [span] token-count match assert OK: n_tgt={n_tgt} == "
          f"--expect-n-tgt={args.expect_n_tgt}")
    # =================== END STAGE B: TARGET-SPAN FIX ===================
'''

patch(OLD_SPAN, NEW_SPAN, "THE FIX: validated target-span finder")

# ---------------------------------------------------------------- 7. provenance
patch(
    '''    R = {"model": MODEL, "secret": SECRET, "tag": args.tag,''',
    '''    R = {"model": MODEL, "secret": SECRET, "tag": args.tag,
         "STAGE_B_PROVENANCE": {
             "derived_from": "''' + FROZEN + ''' (READ ONLY, NEVER MODIFIED)",
             "frozen_md5": "''' + EXPECT_FROZEN_MD5 + '''",
             "changes": ["target string parameterised via --secret",
                         "target-span finder replaced with the validated version "
                         "from subsymbolic/lib/target_span/c_target_asserts.py (bare next() -> "
                         "find_target_span + validate_target_span)",
                         "output dir moved to subsymbolic/experiments/secret2-seed-replication/_stageB"],
             "note": "NO change to the objective, optimizer, schedule, hinges, "
                     "eps, front-ends, or evaluation protocol.",
         },''',
    "STAGE_B_PROVENANCE block",
)

with open(NEW, "w") as f:
    f.write(src)
print(f"\n[written] {NEW}")
print(f"[md5] new = {hashlib.md5(src.encode()).hexdigest()}")
print(f"[patches applied] {len(patches)}")

# frozen binary must be byte-identical still
after = hashlib.md5(open(FROZEN, 'rb').read()).hexdigest()
assert after == EXPECT_FROZEN_MD5, "FROZEN BINARY WAS MODIFIED -- ABORT"
print(f"[verify] frozen binary still {after} -- UNMODIFIED")

import py_compile
py_compile.compile(NEW, doraise=True)
print("[verify] new binary compiles")
