#!/usr/bin/env bash
# Recreate the two pre-reorg compat symlinks that the md5-pinned frozen scripts need.
#
# tier1_gpu.py and both fusion_pgd_*_frozen.py hardcode
#   /home/bxshan/cosmos-proj/17_pgd/03_fusion
#   /home/bxshan/cosmos-proj/13_foundations/01_testing_method
# Their md5s are asserted at runtime AND recorded in results JSON, so those paths
# can never be rewritten -- editing them would falsify the recorded provenance.
# These two symlinks are what make them resolve under the v2 layout.
#
# They are gitignored (see .gitignore), so a fresh clone does not carry them.
# Run this once on any machine that will run GPU work. Safe to re-run.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
[ -d "$ROOT/foundational" ] || { echo "not a cosmos-proj checkout: $ROOT" >&2; exit 1; }

mkdir -p "$ROOT/13_foundations" "$ROOT/17_pgd"
ln -sfnT ../foundational/lib/testing_method          "$ROOT/13_foundations/01_testing_method"
ln -sfnT ../subsymbolic/experiments/fusion-pgd-sweep "$ROOT/17_pgd/03_fusion"

rc=0
for p in 13_foundations/01_testing_method 17_pgd/03_fusion; do
    if [ -e "$ROOT/$p" ]; then
        echo "OK   $p -> $(readlink "$ROOT/$p")"
    else
        echo "FAIL $p does not resolve" >&2
        rc=1
    fi
done
exit $rc
