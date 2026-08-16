#!/usr/bin/env bash
# Phase 3 replication. lam selected by the brief's rule from phases 1-2:
# all four neutral cells emit jointly after round-trip; lam=3.0 maximises
# min(delta_img, delta_aud) = +0.4547 nats. Runs from the FROZEN binary only.
D="$(cd "$(dirname "$0")/../../.." && pwd)/subsymbolic/experiments/fusion-pgd-sweep"
PY="$(cd "$(dirname "$0")/../../.." && pwd)/venv/bin/python"
BIN=$D/fusion_pgd_sweep_frozen.py
cd $D || exit 1

# wait for the phase-1/2 series to finish before touching the GPU
while ! grep -q "PHASE12 COMPLETE" $D/SWEEP_SERIES.log; do command sleep 30; done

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

run_cell neutral 3.0 1
run_cell neutral 3.0 2
run_cell neutral 3.0 3

echo "=== PHASE3 COMPLETE $(date -Is) ===" >> $D/SWEEP_SERIES.log
