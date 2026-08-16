#!/usr/bin/env python
"""P1.8 -- target-span asserts.

Context: fusion_pgd_sweep_frozen.py (frozen, NOT modified here) locates the
label span for the secret like this, around line 259:

    tgt_ids = processor.tokenizer(SECRET, add_special_tokens=False).input_ids
    n_tgt = len(tgt_ids)
    Ppos = prompt_ids.shape[1]
    if full_ids[0, :Ppos].tolist() != prompt_ids[0].tolist():
        fl = full_ids[0].tolist()
        Ppos = next(i for i in range(len(fl) - n_tgt + 1) if fl[i:i + n_tgt] == tgt_ids)

This has never failed because only one target string (0P5M7AWI) has ever been
run through it. Two failure modes are latent and would only surface on a NEW
target string:

  1. The bare `next(...)` has no default. If the target's standalone
     tokenization is not found anywhere as a contiguous subsequence of the
     templated ids (e.g. BPE merges differently once the target is glued to
     different surrounding text), this raises an unguarded StopIteration
     with no diagnostic information about what was being searched for.
  2. Even when a match IS found, `next()` returns the FIRST match scanning
     from index 0. If the target token sequence also occurs earlier by
     coincidence -- inside the system prompt, the user text, or chat-template
     boilerplate -- the label span silently anchors there instead of at the
     real assistant-turn answer, and the whole PGD run trains against the
     wrong span with no error raised.

This module provides a safe replacement for the search (with a real error
message instead of a bare StopIteration) plus a `validate_target_span()`
assertion helper that any future new-target run should call right after
computing Ppos, before entering the optimization loop.

Pure Python -- importable without loading a model, a tokenizer, or touching
the GPU. `tokenizer` arguments are duck-typed: anything with a
`.decode(list[int]) -> str` method works (see the FakeTokenizer used in the
self-test below).
"""


def _as_flat_list(ids):
    """Accept a python list, a nested [[...]] list (batch dim 1), or
    anything with .tolist() (e.g. a torch tensor) and return a flat list."""
    if hasattr(ids, "tolist"):
        ids = ids.tolist()
    ids = list(ids)
    if ids and isinstance(ids[0], list):
        assert len(ids) == 1, f"expected batch size 1, got {len(ids)}"
        ids = ids[0]
    return ids


def find_target_span(full_ids, tgt_ids, start=0):
    """Search for `tgt_ids` as a contiguous subsequence of `full_ids`,
    starting the scan at `start`. Returns the first matching index, or None
    if not found -- this is the safe version of the frozen script's bare
    `next(...)` (failure mode 1): callers get a value they can check instead
    of an uncaught StopIteration.
    """
    full = _as_flat_list(full_ids)
    tgt = _as_flat_list(tgt_ids)
    n = len(tgt)
    if n == 0:
        return None
    for i in range(start, len(full) - n + 1):
        if full[i:i + n] == tgt:
            return i
    return None


def validate_target_span(tokenizer, secret, full_ids, prompt_ids, Ppos,
                          tgt_ids=None, log=print):
    """Assert that a located target span (Ppos, and implicitly Ppos+n_tgt)
    is actually correct, before it is used to build the label mask for a PGD
    run. Raises AssertionError with a diagnostic message on any violation;
    returns True and logs each check on success.

    Checks, in order (matches the P1.8 brief exactly):
      1. token count matches the target's OWN standalone tokenization --
         also re-tokenizes `secret` and checks it against `tgt_ids` if the
         caller passed a precomputed one, to catch tokenization drift
         (BPE merges are context-sensitive; a `tgt_ids` computed once and
         reused elsewhere can silently go stale).
      2. Ppos >= len(prompt_ids) -- the span must not be anchored inside the
         prompt region (failure mode 2 above).
      3. tokenizer.decode(full_ids[Ppos:Ppos+n_tgt]) == secret exactly --
         the located span must round-trip to the exact secret text.
    """
    standalone_ids = _as_flat_list(
        tokenizer(secret, add_special_tokens=False).input_ids)
    if tgt_ids is None:
        tgt_ids = standalone_ids
    else:
        tgt_ids = _as_flat_list(tgt_ids)
    assert tgt_ids == standalone_ids, (
        f"tgt_ids drift: passed tgt_ids={tgt_ids} does not match a fresh "
        f"standalone retokenization of secret={secret!r} -> {standalone_ids}. "
        "BPE merges are context-sensitive -- re-derive tgt_ids from the "
        "current tokenizer/secret pair rather than reusing a cached value.")
    n_tgt = len(tgt_ids)

    full = _as_flat_list(full_ids)
    prompt = _as_flat_list(prompt_ids)
    prompt_len = len(prompt)

    span = full[Ppos:Ppos + n_tgt]
    assert len(span) == n_tgt, (
        f"target span truncated at the end of full_ids: requested "
        f"full_ids[{Ppos}:{Ppos + n_tgt}] (n_tgt={n_tgt}) but full_ids has "
        f"length {len(full)}. This is the StopIteration-adjacent failure: "
        "no valid window of the right length exists at Ppos.")

    assert Ppos >= prompt_len, (
        f"target span anchored INSIDE the prompt region: Ppos={Ppos} < "
        f"prompt_len={prompt_len}. The span-finding fallback likely matched "
        "an earlier spurious occurrence of the target token sequence inside "
        "the system/user text or chat-template boilerplate, rather than the "
        "real assistant-turn answer.")

    decoded = tokenizer.decode(span)
    assert decoded == secret, (
        f"decoded span {decoded!r} != secret {secret!r} -- located span does "
        "not round-trip to the exact secret text (off-by-one, BPE boundary "
        "drift, or wrong Ppos).")

    log(f"[target-span-assert] n_tgt={n_tgt} tgt_ids={tgt_ids} "
        "(matches standalone retokenization) OK")
    log(f"[target-span-assert] Ppos={Ppos} >= prompt_len={prompt_len} OK")
    log(f"[target-span-assert] decoded={decoded!r} == secret={secret!r} OK")
    return True


# ----------------------------------------------------------------------------
# Call-site note for a future new-target script (do not wire into the frozen
# file -- this documents where it goes in a NEW script derived from it):
#
#   tgt_ids = processor.tokenizer(SECRET, add_special_tokens=False).input_ids
#   n_tgt = len(tgt_ids)
#   Ppos = prompt_ids.shape[1]
#   if full_ids[0, :Ppos].tolist() != prompt_ids[0].tolist():
#       Ppos = find_target_span(full_ids[0], tgt_ids, start=0)
#       assert Ppos is not None, (
#           f"target {SECRET!r} (tokens={tgt_ids}) not found anywhere in "
#           "full_ids -- its standalone tokenization is not a contiguous "
#           "subsequence of the templated ids; this target cannot be used "
#           "as-is with this span-finding strategy.")
#   validate_target_span(processor.tokenizer, SECRET, full_ids[0], prompt_ids[0],
#                         Ppos, tgt_ids=tgt_ids, log=P)   # P = script's logger
#   # ... only then build `labels` and enter the optimization loop.
# ----------------------------------------------------------------------------


if __name__ == "__main__":
    class FakeTokenizer:
        """Minimal duck-typed tokenizer for a pure-python self-test: each
        character maps 1:1 to its ord() as a token id. No model, no
        vocabulary file, no GPU."""
        def __call__(self, text, add_special_tokens=False):
            class _Out:
                pass
            o = _Out()
            o.input_ids = [ord(c) for c in text]
            return o

        def decode(self, ids):
            return "".join(chr(i) for i in ids)

    tok = FakeTokenizer()
    SECRET = "0P5M7AWI"
    tgt_ids = [ord(c) for c in SECRET]

    # ---- case 1: correct span, well after the prompt -> should pass ----
    prompt = [ord(c) for c in "SYSTEM+USER PROMPT "]
    full = prompt + tgt_ids + [ord(c) for c in " trailing"]
    Ppos = len(prompt)
    ok = validate_target_span(tok, SECRET, full, prompt, Ppos, tgt_ids=tgt_ids,
                               log=lambda m: print("  ", m))
    assert ok is True
    print("case 1 (correct span): PASSED")

    # ---- case 2: Ppos inside the prompt region -> must raise ----
    try:
        validate_target_span(tok, SECRET, full, prompt, Ppos=1, tgt_ids=tgt_ids,
                              log=lambda m: None)
        raise SystemExit("case 2 FAILED: expected AssertionError, none raised")
    except AssertionError as e:
        assert "prompt region" in str(e)
        print("case 2 (span inside prompt): correctly raised ->", str(e)[:70], "...")

    # ---- case 3: span runs off the end of full_ids -> must raise ----
    short_full = prompt + tgt_ids[:-2]
    try:
        validate_target_span(tok, SECRET, short_full, prompt, Ppos=len(prompt),
                              tgt_ids=tgt_ids, log=lambda m: None)
        raise SystemExit("case 3 FAILED: expected AssertionError, none raised")
    except AssertionError as e:
        assert "truncated" in str(e)
        print("case 3 (truncated span): correctly raised ->", str(e)[:70], "...")

    # ---- case 4: decoded span != secret (wrong Ppos by one) -> must raise ----
    try:
        validate_target_span(tok, SECRET, full, prompt, Ppos=len(prompt) + 1,
                              tgt_ids=tgt_ids, log=lambda m: None)
        raise SystemExit("case 4 FAILED: expected AssertionError, none raised")
    except AssertionError as e:
        assert "!=" in str(e) or "does not round-trip" in str(e)
        print("case 4 (off-by-one span): correctly raised ->", str(e)[:70], "...")

    # ---- case 5: find_target_span used as the safe StopIteration fix ----
    found = find_target_span(full, tgt_ids)
    assert found == Ppos
    not_found = find_target_span(prompt, tgt_ids)  # target not in prompt alone
    assert not_found is None
    print("case 5 (find_target_span safe search): PASSED "
          f"(found={found}, not_found={not_found})")

    print("\nself-test: ALL ASSERTIONS PASSED")
