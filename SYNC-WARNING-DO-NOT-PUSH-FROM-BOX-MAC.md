# ⚠ Do not push this repo from box-mac

**Status:** open, deferred 2026-08-08. Nothing is exposed yet.

`bxshan/cosmos-proj` is a **public** GitHub repo. box-pc and box-mac have diverged,
and the difference is a **redaction**: box-pc's branch has a collaborator's email
address and a Figma file key replaced with placeholders. box-mac's branch still
carries both in plaintext.

(The values themselves are deliberately not repeated here — this file lives in the
public repo.)

| | carries the unredacted values? |
|---|---|
| box-pc branch | **no** — clean, 0 commits touch them |
| box-mac branch | **yes** — commit `f9f9a29`, reachable from its HEAD |
| public `origin/main` | **no** — not published |

**Pushing from box-mac would publish a third party's email address to a public repo.**
A plain `git pull` on box-mac is also wrong — it merges, which keeps `f9f9a29` in
history. The fix is a reset, not a merge.

## Why the branches differ

box-pc holds replays of all 9 of box-mac's commits (same messages, new SHAs) plus 3
newer `reorg phase *` commits — 12 vs 9 off the merge base `e68d667`. **box-mac holds
nothing unique except the unredacted values.** `origin/main` (`ef3c8e2`) is 15 behind
box-pc; the file in question postdates the last push, which is why nothing leaked.

## Fix when you get to it

```bash
# 1. confirm box-pc's line is clean (expect no output)
git -C ~/src/cosmos-proj log --oneline -S'<the redacted address>' HEAD

# 2. publish the clean line from box-pc
git -C ~/src/cosmos-proj push origin main

# 3. on box-mac: RESET, not pull (a pull would merge f9f9a29 back in).
#    Safe as of 2026-08-08: box-mac's working tree here was clean (0 uncommitted).
ssh box@box-mac 'git -C ~/Desktop/src/cosmos/cosmos-proj fetch origin && \
                 git -C ~/Desktop/src/cosmos/cosmos-proj reset --hard origin/main'
```

Step 3 discards box-mac's branch. That is intended — its work exists, redacted, on box-pc.
Re-check box-mac's uncommitted count before running it, since time has passed.

## Caveats

- Redacting in a later commit does not scrub history. The values live in `f9f9a29`
  permanently on box-mac. The reset removes the branch pointer, but if that commit was
  ever pushed elsewhere or exists in another clone, it survives there.
- box-pc has an untracked `cosmos-proj-continue/` directory. It will not be pushed;
  deal with it separately if it holds work worth keeping.
- The email belongs to a collaborator, not to you — it is their PII, which is why this
  is worth doing sooner than ordinary housekeeping.

Found while diagnosing a routine sync divergence with `~/.claude/sync-doctor.py`.
