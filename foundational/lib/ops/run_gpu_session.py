#!/usr/bin/env python3
"""Poster GPU session driver: acquire the 3B GPU lock, run the four stages in
the mandated order, release in a trap.

ORDER (mandated):
  1. p35   -- P3.5 legible-text ceiling control      (FIRST; can gate P7)
  2. p2    -- P2 transport arbitrator
  3. p3    -- rest of P3 (p32, p33, p34) + judge
  4. p13   -- P13 symbolic vs sub-symbolic contrast

Lock discipline
---------------
This process owns subsymbolic/.gpu_3b.lock for the whole session EXCEPT while a
child that implements the same protocol itself is running.  p2 and p13 take
--no-lock and run under OUR lock.  p3_controls.py has no --no-lock flag and its
phase_gpu always acquires, so for p3 stages we RELEASE, hand the card over, wait
for the child to exit, then RE-ACQUIRE (which re-verifies nvidia-smi).

A stage that exits non-zero or times out is logged and the session moves on --
no fix stacking.  Timeout = generous multiple of the estimate; on timeout the
child's whole process group is killed.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import argparse
import json
import os
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = os.path.join(_cosmos_root(), "venv/bin/python")
SESSION_JSON = os.path.join(HERE, "gpu_session.json")

sys.path.insert(0, HERE)
import gpulock  # noqa: E402


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# name, argv, est_s, timeout_s, child_takes_lock
STAGES = [
    ("p35", [PY, os.path.join(HERE, "p3_controls.py"),
             "--phase", "gpu", "--stages", "p35"], 17.3, 600, True),
    ("p2", [PY, os.path.join(HERE, "p2_arbitrator.py"), "--no-lock"], 335.2, 1500, False),
    ("p3_rest", [PY, os.path.join(HERE, "p3_controls.py"),
                 "--stages", "p32,p33,p34"], 382.0, 1800, True),
    ("p13", [PY, os.path.join(HERE, "p13_symbolic_contrast.py"), "--no-lock"], 124.7, 1800, False),
]

state = {
    "started": None,
    "lock_acquired": None,
    "wait_for_gpu_s": None,
    "stages": [],
    "finished": None,
    "lock_events": [],
}


def snapshot():
    tmp = SESSION_JSON + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, SESSION_JSON)


def smi():
    try:
        st = gpulock.gpu_state()
        return {"used_mib": st.get("used_mib"), "util_pct": st.get("util_pct"),
                "procs": [p["cmdline"][:90] for p in st.get("procs", [])]}
    except Exception as e:  # noqa: BLE001
        return {"error": repr(e)}


def run_stage(name, argv, est_s, timeout_s, lock):
    rec = {"stage": name, "argv": argv, "est_s": est_s, "timeout_s": timeout_s,
           "start": time.strftime("%Y-%m-%dT%H:%M:%S"), "gpu_before": smi()}
    state["stages"].append(rec)
    snapshot()
    logpath = os.path.join(HERE, f"session_{name}.log")
    log(f"=== STAGE {name}: est {est_s:.0f}s, timeout {timeout_s}s -> {logpath}")
    t0 = time.time()
    if lock is not None:
        log(f"    handing the lock to the child (it implements the same protocol)")
        lock.release()
        rec["lock_handoff"] = True
    try:
        with open(logpath, "w") as lf:
            p = subprocess.Popen(argv, stdout=lf, stderr=subprocess.STDOUT,
                                 cwd=HERE, start_new_session=True)
            rec["pid"] = p.pid
            snapshot()
            try:
                rc = p.wait(timeout=timeout_s)
                rec["timed_out"] = False
            except subprocess.TimeoutExpired:
                rec["timed_out"] = True
                log(f"!! {name} EXCEEDED {timeout_s}s -- killing process group {p.pid}")
                for sig in (signal.SIGTERM, signal.SIGKILL):
                    try:
                        os.killpg(p.pid, sig)
                    except ProcessLookupError:
                        break
                    try:
                        rc = p.wait(timeout=30)
                        break
                    except subprocess.TimeoutExpired:
                        continue
                else:
                    rc = -9
        rec["returncode"] = rc
    except Exception as e:  # noqa: BLE001
        rec["returncode"] = None
        rec["error"] = repr(e)
        log(f"!! {name} raised {e!r}")
    rec["elapsed_s"] = round(time.time() - t0, 1)
    rec["end"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    log(f"=== STAGE {name} done: rc={rec.get('returncode')} in {rec['elapsed_s']}s "
        f"(est {est_s:.0f}s)")
    if lock is not None:
        log("    re-acquiring the lock (re-verifies nvidia-smi)")
        lock.acquire()
        rec["lock_reacquired"] = True
    rec["gpu_after"] = smi()
    state["lock_events"] = getattr(lock, "events", []) if lock else state["lock_events"]
    snapshot()
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stages", default="p35,p2,p3_rest,p13")
    ap.add_argument("--lock-timeout-min", type=float, default=180.0)
    a = ap.parse_args()
    want = [s.strip() for s in a.stages.split(",") if s.strip()]

    state["started"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    state["gpu_at_start"] = smi()
    snapshot()

    lk = gpulock.GpuLock(desc="poster GPU session: P3.5 -> P2 -> P3 rest -> P13",
                         argv=list(sys.argv), timeout_s=a.lock_timeout_min * 60,
                         poll_s=90)
    log("acquiring 3B GPU lock (polling; will break a stale lock, waits for a live one)")
    t_wait = time.time()
    lk.acquire()
    state["wait_for_gpu_s"] = round(time.time() - t_wait, 1)
    state["lock_acquired"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    state["gpu_at_acquire"] = smi()
    state["lock_events"] = lk.events
    log(f"LOCK ACQUIRED after {state['wait_for_gpu_s']}s of waiting; GPU {state['gpu_at_acquire']}")
    snapshot()

    try:
        for name, argv, est, tmo, child_lock in STAGES:
            if name not in want:
                continue
            run_stage(name, argv, est, tmo, lk if child_lock else None)
    finally:
        state["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        state["lock_events"] = lk.events
        snapshot()
        lk.release()
        log("lock released")
        state["gpu_at_end"] = smi()
        state["lock_file_present_at_end"] = os.path.exists(lk.path)
        snapshot()
    log("SESSION COMPLETE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
