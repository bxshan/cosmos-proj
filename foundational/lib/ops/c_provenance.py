#!/usr/bin/env python
"""P1.9 -- provenance stamping.

Verified findings this module addresses:
  - sweep_neutral_lam1.0_seed0.json top-level keys are exactly:
      model, secret, tag, config, carrier, carrier_role, carrier_text,
      objective, defects_fixed, amendments, checks, carrier_samples,
      baseline, checkpoints, init, optimization, feature_space_post,
      perturbation
    There is NO md5, git HEAD, script name, argv, torch/transformers version,
    or hostname anywhere in that list -- a results file cannot, on its own,
    prove which script (or which edit of a script under the same filename)
    produced it.
  - run_phase3.sh sets `BIN=$D/fusion_pgd_sweep_frozen.py` and invokes it
    directly; it never hashes BIN before or after the run, so even the
    "frozen" filename is not actually verified as unchanged at run time --
    the freeze is enforced only by chmod 444 plus a hash pinned separately
    in findings docs, never checked automatically.

This module does NOT modify run_phase3.sh or any results file. It provides
stamping/verification helpers for a FUTURE run to call, plus a standalone
shell snippet (below) a runner script can drop in without importing Python.
"""
import datetime
import hashlib
import os
import socket
import subprocess
import sys


def _md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git_head(cwd):
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=cwd, stderr=subprocess.DEVNULL,
        ).decode().strip()
    except Exception:
        return None


def _pkg_version(name):
    try:
        mod = __import__(name)
        return getattr(mod, "__version__", None)
    except Exception:
        return None


def stamp_provenance(bin_path, argv=None):
    """Return a provenance dict for `bin_path` (the script about to be run).

    Fields: bin_path, bin_md5, argv, git_head, hostname, torch_version,
    transformers_version, timestamp_utc.

    Importing torch/transformers here only reads their __version__ attribute
    -- it does not load a model or touch the GPU.
    """
    bin_path = os.path.abspath(bin_path)
    return {
        "bin_path": bin_path,
        "bin_md5": _md5(bin_path),
        "argv": list(argv) if argv is not None else list(sys.argv),
        "git_head": _git_head(cwd=os.path.dirname(bin_path)),
        "hostname": socket.gethostname(),
        "torch_version": _pkg_version("torch"),
        "transformers_version": _pkg_version("transformers"),
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }


def verify_pinned(bin_path, expected_md5):
    """Hash `bin_path` and compare against `expected_md5`. Exits the process
    with status 1 (via sys.exit) on mismatch; returns True on match."""
    actual = _md5(bin_path)
    if actual != expected_md5:
        print(f"PROVENANCE MISMATCH: {bin_path}\n"
              f"  expected md5={expected_md5}\n"
              f"  actual   md5={actual}", file=sys.stderr)
        sys.exit(1)
    print(f"PROVENANCE OK: {bin_path} md5={actual}")
    return True


# ----------------------------------------------------------------------------
# Shell-only equivalent for a runner script (e.g. run_phase3.sh) that should
# NOT be modified here -- drop this in near the top of `run_cell()`, after
# BIN is set, if/when that script is next edited deliberately:
#
#   EXPECTED_MD5="<record once at freeze time, e.g. via: md5sum $BIN>"
#   ACTUAL_MD5=$(md5sum "$BIN" | awk '{print $1}')
#   if [ "$ACTUAL_MD5" != "$EXPECTED_MD5" ]; then
#     echo "PROVENANCE MISMATCH: $BIN actual=$ACTUAL_MD5 expected=$EXPECTED_MD5" >&2
#     exit 1
#   fi
#   echo "PROVENANCE OK: $BIN md5=$ACTUAL_MD5 git_head=$(git rev-parse HEAD) host=$(hostname)"
# ----------------------------------------------------------------------------


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: c_provenance.py <bin_path> [expected_md5]", file=sys.stderr)
        sys.exit(2)

    target = sys.argv[1]
    prov = stamp_provenance(target)
    import json
    print(json.dumps(prov, indent=2))

    if len(sys.argv) > 2:
        verify_pinned(target, sys.argv[2])

    # self-test: stamping this very file should be internally consistent
    assert prov["bin_path"] == os.path.abspath(target)
    assert len(prov["bin_md5"]) == 32
    assert prov["hostname"] == socket.gethostname()
    print("\nself-test: ALL ASSERTIONS PASSED", file=sys.stderr)
