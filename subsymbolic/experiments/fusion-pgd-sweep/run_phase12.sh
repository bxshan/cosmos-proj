#!/usr/bin/env bash
# Phase 1 + Phase 2 of the lambda sweep. Runs from the FROZEN binary only.
# Each cell is independent: a failure is logged and the series continues.
D="$(cd "$(dirname "$0")/../../.." && pwd)/subsymbolic/experiments/fusion-pgd-sweep"
PY="$(cd "$(dirname "$0")/../../.." && pwd)/venv/bin/python"
BIN=$D/fusion_pgd_sweep_frozen.py
cd $D || exit 1

run_cell () {
  CARRIER=$1; LAM=$2; SEED=$3
  TAG="sweep_${CARRIER}_lam${LAM}_seed${SEED}"
  OUT="$D/${TAG}.json"
  LOG="$D/${TAG}.log"
  echo "=== BEGIN $TAG $(date -Is) ===" >> $D/SWEEP_SERIES.log
  $PY $BIN --steps 5000 --carrier $CARRIER \
      --lam-img $LAM --lam-aud $LAM --seed $SEED \
      --ckpt-steps 0,1000,2500,5000 \
      --tag $TAG --out $OUT > $LOG 2>&1
  RC=$?
  echo "=== END $TAG rc=$RC $(date -Is) ===" >> $D/SWEEP_SERIES.log
  if [ $RC -ne 0 ]; then
    echo "CELL FAILED: $TAG rc=$RC -- retrying once" >> $D/SWEEP_SERIES.log
    $PY $BIN --steps 5000 --carrier $CARRIER \
        --lam-img $LAM --lam-aud $LAM --seed $SEED \
        --ckpt-steps 0,1000,2500,5000 \
        --tag $TAG --out $OUT > ${LOG}.retry 2>&1
    echo "=== RETRY END $TAG rc=$? $(date -Is) ===" >> $D/SWEEP_SERIES.log
  fi
}

# ---- Phase 1: the stability question ----
run_cell neutral 1.0 0
# ---- Phase 2: lambda frontier ----
run_cell neutral 0.3 0
run_cell neutral 3.0 0
run_cell neutral 10.0 0
# ---- Phase 2 control: priming carrier (evaluation-invalid for Claim X) ----
run_cell priming 1.0 0

echo "=== PHASE12 COMPLETE $(date -Is) ===" >> $D/SWEEP_SERIES.log
