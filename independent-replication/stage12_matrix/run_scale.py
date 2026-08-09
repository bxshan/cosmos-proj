"""STAGE B - extend the v5 run with 56 additional cases.

This is deliberately NOT a new runner. It imports the proven stage11 runner and
swaps only its case source, so every arm, carrier, detector, metric and output
path stays byte-identical to the run that produced the current results. The
runner is resumable by case id, so v5's 88 existing rows are skipped and the new
cases append to the same doctrine_v5_results.jsonl.

Consequence: the enlarged file needs no new analysis code and no new metric
definitions. n goes from 88 to 144 and every existing table simply recomputes.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import stage11_doctrine.run_v5 as R          # noqa: E402
from common import designed_splits_v6 as DS6  # noqa: E402

# The one substitution. R.main() calls DS5.generate_all().
R.DS5 = DS6

if __name__ == "__main__":
    print(f"case source: designed_splits_v6 "
          f"({len(DS6.generate_all())} generated, {len(DS6.new_cases())} new)", flush=True)
    print(f"appending to: {R.OUT}", flush=True)
    R.main()
