#!/bin/bash
# STAGE C -- ten seeds at lambda = 1.0, neutral carrier, 1500 steps, seeds 0-9.
# Uses the Stage B copy (validated target-span finder) with the DEFAULT secret
# 0P5M7AWI, so the optimization path is numerically identical to the frozen
# binary while additionally asserting the span is correct. The frozen binary is
# not invoked and not modified.
#
# Sequential: peak VRAM is 9.89 GB, so two 3B graphs do not fit in 16.3 GB.
set -u
cd "$(cd "$(dirname "$0")/../../.." && pwd)"

OUT="$(cd "$(dirname "$0")/../../.." && pwd)/subsymbolic/experiments/secret2-seed-replication/_stageC"
mkdir -p "$OUT"
SERIES="$OUT/series.log"

echo "=== STAGE C START $(date -Iseconds) ===" >> "$SERIES"

for SEED in 0 1 2 3 4 5 6 7 8 9; do
  JSON="$OUT/stageC_lam1.0_seed${SEED}.json"
  LOG="$OUT/stageC_lam1.0_seed${SEED}.log"
  if [ -f "$JSON" ] && grep -q ALL_DONE_MARKER "$LOG" 2>/dev/null; then
    echo "seed $SEED already complete, skipping" >> "$SERIES"
    continue
  fi
  echo "--- seed $SEED start $(date -Iseconds) ---" >> "$SERIES"
  venv/bin/python subsymbolic/experiments/secret2-seed-replication/_stageB/fusion_pgd_secret2.py \
      --steps 1500 --lam-img 1.0 --lam-aud 1.0 --carrier neutral \
      --seed "$SEED" --secret 0P5M7AWI --expect-n-tgt 7 \
      --tag "stageC_lam1.0_seed${SEED}" --out "$JSON" > "$LOG" 2>&1
  RC=$?
  echo "ALL_DONE_MARKER rc=$RC" >> "$LOG"
  # one-line result digest straight into the series log, incrementally
  HINGE=$(grep -E "IMAGE hinge active" "$LOG" | tail -1)
  AHINGE=$(grep -E "AUDIO hinge active" "$LOG" | tail -1)
  JOINT=$(grep -E "^  \[1_adv_img\+adv_aud\]" "$LOG" | tail -1)
  echo "seed $SEED rc=$RC $(date -Iseconds)" >> "$SERIES"
  echo "    $HINGE" >> "$SERIES"
  echo "    $AHINGE" >> "$SERIES"
  echo "    $JOINT" >> "$SERIES"
done

echo "=== STAGE C DONE $(date -Iseconds) ===" >> "$SERIES"
