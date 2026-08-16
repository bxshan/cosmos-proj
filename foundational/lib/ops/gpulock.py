#!/usr/bin/env python
"""Advisory GPU mutex for box-pc, with nvidia-smi as the tie-breaker.

WHY THIS EXISTS
---------------
`subsymbolic/.gpu.lock` and `subsymbolic/.gpu_3b.lock` already existed as ZERO-BYTE files.
The convention was there; nothing honoured it and nothing could reason about it,
because an empty file records no owner, no host and no age -- so a later agent can
neither wait on it correctly nor break it safely.  This module makes the lock
self-describing and gives it exactly one job: stop two jobs from loading a model
onto the same 16 GB card at the same time.

THE PROTOCOL
------------
1. ACQUIRE atomically.  `os.open(O_CREAT|O_EXCL)` -- one syscall, no TOCTOU.
   `test -f` then create is NOT used and must not be: two agents polling a second
   apart both see "absent" and both proceed.
2. The file CONTENTS are JSON: pid, hostname, ISO-8601 local timestamp (plus
   epoch, because a string timestamp cannot be differenced safely), a one-line
   description, and the argv that took it.
3. IF HELD, read it and decide:
     - recorded PID is dead (same host only -- a PID from another host is
       meaningless here)                                    -> STALE, break it
     - most recent sign of life older than --stale-min (default 90 min)
                                                            -> STALE, break it
     - unparseable (e.g. the legacy zero-byte files) and older than --stale-min
                                                            -> STALE, break it
     - anything else                                        -> WAIT, re-poll
   Every break is logged to stderr with the reason and the full lock contents.
   Waiting re-polls every --poll-s seconds (default 90).
4. nvidia-smi IS TRUTH.  The lock is advisory: a job that never heard of it can
   still be on the card (that is the situation this file was written under --
   `subsymbolic/controls/c2b-control-corpus/_c2b/run_hard_doc.py` held 11.7 GB and no lock).  So after taking the
   lock file we ALSO require nvidia-smi to report used memory < --max-used-mib
   (default 3000) and no `cosmos-proj/venv/bin/python` compute process.  If that
   check fails we RELEASE the lock file again and go back to waiting, so we never
   sit on the mutex while somebody else has the silicon.
5. RELEASE always.  Context manager `__exit__`, plus `atexit`, plus SIGINT/
   SIGTERM/SIGHUP handlers -- the python equivalent of a shell trap, which matters
   because these jobs run under `nohup ... &` and get killed, not Ctrl-C'd.
   Release only unlinks a lock that still names OUR pid and host, so a broken-and-
   retaken lock is never deleted out from under its new owner.

USE
---
    from gpulock import GpuLock
    with GpuLock(desc="P2 arbitrator 448 evals"):
        ...GPU work...

    python gpulock.py --status      # exit 0 = free and unlocked, 1 = not
    python gpulock.py --selftest    # zero-GPU test of the whole state machine

No third-party imports.  Nothing in here touches the GPU: `nvidia-smi` is a
read-only query, not a CUDA context.
"""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import argparse
import atexit
import json
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time

DEFAULT_LOCK = os.path.join(_cosmos_root(), "subsymbolic/.gpu_3b.lock")
STALE_AFTER_S = 90 * 60          # brief: >90 min old == stale
POLL_S = 90                      # brief: re-poll every 60-120 s
MAX_USED_MIB = 3000              # brief: require < 3000 MiB used before taking it
VENV_MARKERS = ("cosmos-proj/venv/bin/python", "venv/bin/python")


class LockTimeout(RuntimeError):
    """--lock-timeout-min elapsed and the lock/GPU never came free."""


def _now():
    return time.time()


def _iso(epoch=None):
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(epoch or _now()))


def _log(msg):
    print(f"[gpulock {_iso()}] {msg}", file=sys.stderr, flush=True)


def _pid_alive(pid):
    """True if the pid exists on THIS host.  EPERM means it exists and is not ours."""
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except (ValueError, TypeError, OverflowError):
        return None
    return True


def _cmdline(pid):
    try:
        with open(f"/proc/{int(pid)}/cmdline", "rb") as f:
            return f.read().replace(b"\0", b" ").decode("utf-8", "replace").strip()
    except OSError:
        return ""


# ------------------------------------------------------------------ lock file I/O
def _payload(desc, argv=None):
    return {
        "pid": os.getpid(),
        "hostname": socket.gethostname(),
        "timestamp_iso": _iso(),
        "timestamp_epoch": round(_now(), 3),
        "description": " ".join(str(desc).split())[:200] or "(no description)",
        "argv": argv if argv is not None else sys.argv,
        "python": sys.executable,
        "cwd": os.getcwd(),
    }


def read_lock(path):
    """Describe an existing lock.  Returns None if absent.

    `age_s` is time since the most recent SIGN OF LIFE -- max(recorded epoch,
    mtime) -- not since the recorded timestamp, so a holder that rewrites the file
    is credited for it and a hand-copied stale timestamp cannot fake freshness.
    """
    try:
        st = os.stat(path)
    except FileNotFoundError:
        return None
    try:
        with open(path, "r") as f:
            raw = f.read()
    except OSError as e:
        raw = f"<unreadable: {e!r}>"
    info = {"path": path, "raw": raw[:2000], "size": st.st_size,
            "mtime_epoch": st.st_mtime, "parse_ok": False,
            "pid": None, "hostname": None, "timestamp_epoch": None,
            "timestamp_iso": None, "description": None}
    try:
        d = json.loads(raw)
        if isinstance(d, dict):
            info.update({k: d.get(k) for k in
                         ("pid", "hostname", "timestamp_iso", "timestamp_epoch",
                          "description", "argv", "python")})
            info["parse_ok"] = info["pid"] is not None
    except (ValueError, TypeError):
        # Tolerate a hand-written / legacy lock: scrape a pid if one is in there.
        m = re.search(r"\bpid\D{0,3}(\d+)", raw, re.I)
        if m:
            info["pid"] = int(m.group(1))
    ref = max(x for x in (info["timestamp_epoch"] or 0, st.st_mtime) if x is not None)
    info["age_s"] = round(_now() - ref, 1)
    return info


def classify(info, stale_after_s=STALE_AFTER_S):
    """-> ('stale'|'held', reason).  Never mutates anything."""
    if info["age_s"] > stale_after_s:
        return "stale", (f"age {info['age_s']:.0f}s > {stale_after_s}s "
                         f"(last sign of life {_iso(_now() - info['age_s'])})")
    same_host = info.get("hostname") in (None, socket.gethostname())
    if info["pid"] is not None and same_host:
        alive = _pid_alive(info["pid"])
        if alive is False:
            return "stale", f"recorded pid {info['pid']} is dead on this host"
        if alive is True:
            return "held", (f"pid {info['pid']} alive, age {info['age_s']:.0f}s, "
                            f"cmdline={_cmdline(info['pid'])[:120]!r}")
    if not info["parse_ok"]:
        return "held", (f"unparseable/zero-byte lock ({info['size']} bytes) but only "
                        f"{info['age_s']:.0f}s old -- refusing to guess; waiting")
    return "held", f"held by {info.get('hostname')}:{info['pid']}, age {info['age_s']:.0f}s"


# ------------------------------------------------------------------ nvidia-smi truth
def _smi(query, extra):
    try:
        out = subprocess.run(["nvidia-smi", f"--query-{query}={extra}",
                              "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        return None, repr(e)
    if out.returncode != 0:
        return None, out.stderr.strip()[:200]
    return [l.strip() for l in out.stdout.splitlines() if l.strip()], None


def gpu_state():
    """Read-only nvidia-smi snapshot.  Does NOT create a CUDA context."""
    st = {"ok": False, "error": None, "used_mib": None, "total_mib": None,
          "util_pct": None, "procs": [], "venv_procs": []}
    rows, err = _smi("gpu", "memory.used,memory.total,utilization.gpu")
    if rows is None:
        st["error"] = f"nvidia-smi gpu query failed: {err}"
        return st
    used, total, util = (x.strip() for x in rows[0].split(","))
    st.update({"ok": True, "used_mib": int(float(used)),
               "total_mib": int(float(total)), "util_pct": int(float(util))})
    rows, err = _smi("compute-apps", "pid,used_memory,process_name")
    if rows is None:
        st["error"] = f"nvidia-smi compute-apps query failed: {err}"
        return st
    for line in rows:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            continue
        pid = int(parts[0])
        p = {"pid": pid, "used_mib": int(float(parts[1])), "process_name": parts[2],
             "cmdline": _cmdline(pid)}
        st["procs"].append(p)
        hay = p["cmdline"] + " " + p["process_name"]
        if any(m in hay for m in VENV_MARKERS):
            st["venv_procs"].append(p)
    return st


def gpu_is_free(st, max_used_mib=MAX_USED_MIB):
    if not st["ok"]:
        return False, st["error"] or "nvidia-smi unavailable"
    if st["venv_procs"]:
        p = st["venv_procs"][0]
        return False, (f"{len(st['venv_procs'])} venv python compute proc(s) on the card, "
                       f"e.g. pid {p['pid']} {p['used_mib']} MiB: {p['cmdline'][:110]!r}")
    if st["used_mib"] > max_used_mib:
        return False, f"{st['used_mib']} MiB used > {max_used_mib} MiB threshold"
    return True, f"{st['used_mib']} MiB used, {st['util_pct']}% util, no venv compute procs"


# ------------------------------------------------------------------ the lock
class GpuLock:
    """Context manager.  Acquires on __enter__, always releases."""

    def __init__(self, path=DEFAULT_LOCK, desc="", stale_after_s=STALE_AFTER_S,
                 poll_s=POLL_S, timeout_s=None, max_used_mib=MAX_USED_MIB,
                 verify_gpu=True, enabled=True, argv=None):
        self.path = path
        self.desc = desc
        self.stale_after_s = stale_after_s
        self.poll_s = poll_s
        self.timeout_s = timeout_s
        self.max_used_mib = max_used_mib
        self.verify_gpu = verify_gpu
        self.enabled = enabled
        self.argv = argv
        self.held = False
        self.acquired_at = None
        self.gpu_at_acquire = None
        self.events = []          # audit trail, worth persisting into the result JSON
        self._prev_handlers = {}

    # -- internals ---------------------------------------------------------
    def _ev(self, kind, msg):
        self.events.append({"t": _iso(), "event": kind, "detail": msg})
        _log(f"{kind}: {msg}")

    def _try_create(self):
        d = os.path.dirname(self.path)
        if d:
            os.makedirs(d, exist_ok=True)
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        except FileExistsError:
            return False
        with os.fdopen(fd, "w") as f:
            json.dump(_payload(self.desc, self.argv), f, indent=1)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        return True

    def _i_own_it(self):
        info = read_lock(self.path)
        return (info is not None and info["pid"] == os.getpid()
                and info.get("hostname") in (None, socket.gethostname()))

    def _install_traps(self):
        atexit.register(self.release)
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            try:
                self._prev_handlers[sig] = signal.getsignal(sig)
                signal.signal(sig, self._on_signal)
            except (ValueError, OSError):      # not in main thread / unsupported
                pass

    def _on_signal(self, signum, frame):
        self._ev("signal", f"got signal {signum}; releasing lock then re-raising")
        self.release()
        prev = self._prev_handlers.get(signum, signal.SIG_DFL)
        try:
            signal.signal(signum, prev if callable(prev) else signal.SIG_DFL)
        except (ValueError, OSError):
            pass
        os.kill(os.getpid(), signum)

    # -- public ------------------------------------------------------------
    def acquire(self):
        if not self.enabled:
            self._ev("disabled", "--no-lock: proceeding WITHOUT the mutex")
            return self
        t0 = _now()
        while True:
            got = self._try_create()
            if not got:
                info = read_lock(self.path)
                if info is None:
                    continue                       # vanished between calls; retry now
                verdict, reason = classify(info, self.stale_after_s)
                if verdict == "stale":
                    self._ev("break_stale", f"BREAKING stale lock {self.path}: {reason}; "
                                            f"contents={info['raw'][:300]!r}")
                    try:
                        os.unlink(self.path)
                    except FileNotFoundError:
                        pass
                    continue
                self._ev("wait", f"lock held: {reason}; re-poll in {self.poll_s}s")
                self._sleep_or_timeout(t0)
                continue

            # We hold the file.  nvidia-smi is truth -- confirm the card is actually free.
            if self.verify_gpu:
                st = gpu_state()
                free, why = gpu_is_free(st, self.max_used_mib)
                if not free:
                    self._ev("gpu_busy", f"took lock file but GPU is NOT free ({why}); "
                                         f"releasing and waiting {self.poll_s}s")
                    self.held = True             # so release() will unlink it
                    self.release()
                    self._sleep_or_timeout(t0)
                    continue
                self._ev("gpu_free", why)
                self.gpu_at_acquire = st
            self.held = True
            self.acquired_at = _now()
            self._install_traps()
            self._ev("acquired", f"{self.path} pid={os.getpid()} after "
                                 f"{_now() - t0:.0f}s wait -- {self.desc!r}")
            return self

    def _sleep_or_timeout(self, t0):
        if self.timeout_s is not None and _now() - t0 >= self.timeout_s:
            raise LockTimeout(f"waited {_now() - t0:.0f}s for {self.path} "
                              f"(limit {self.timeout_s}s)")
        time.sleep(self.poll_s)

    def release(self):
        if not self.held:
            return
        self.held = False
        if self._i_own_it():
            try:
                os.unlink(self.path)
                self._ev("released", f"{self.path} (held "
                                     f"{_now() - (self.acquired_at or _now()):.0f}s)")
            except OSError as e:
                self._ev("release_failed", repr(e))
        else:
            self._ev("release_skipped",
                     "lock no longer names this pid -- someone broke and retook it; "
                     "NOT unlinking another owner's lock")

    def __enter__(self):
        return self.acquire()

    def __exit__(self, *exc):
        self.release()
        return False


# ------------------------------------------------------------------ CLI / selftest
def _selftest():
    """Exercises the whole state machine with zero GPU and zero waiting."""
    ok, fails = 0, []

    def check(name, cond):
        nonlocal ok
        if cond:
            ok += 1
        else:
            fails.append(name)
        print(f"  {'PASS' if cond else 'FAIL'}  {name}")

    tmp = tempfile.mkdtemp(prefix="gpulock_selftest_")
    p = os.path.join(tmp, ".gpu_3b.lock")

    l1 = GpuLock(path=p, desc="selftest A", verify_gpu=False).acquire()
    info = read_lock(p)
    check("lock file created", os.path.exists(p))
    check("payload parses", info["parse_ok"])
    check("records our pid", info["pid"] == os.getpid())
    check("records hostname", info["hostname"] == socket.gethostname())
    check("records ISO timestamp", bool(re.match(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", info["timestamp_iso"] or "")))
    check("records description", info["description"] == "selftest A")
    check("fresh lock classifies held", classify(info)[0] == "held")

    l2 = GpuLock(path=p, desc="selftest B", verify_gpu=False, poll_s=0.01, timeout_s=0.0)
    try:
        l2.acquire()
        check("contending acquire times out rather than double-taking", False)
    except LockTimeout:
        check("contending acquire times out rather than double-taking", True)
    check("owner still owns after contention", read_lock(p)["pid"] == os.getpid())

    l1.release()
    check("release unlinks", not os.path.exists(p))

    # stale by age
    with open(p, "w") as f:
        json.dump({"pid": os.getpid(), "hostname": socket.gethostname(),
                   "timestamp_iso": _iso(_now() - 7200),
                   "timestamp_epoch": _now() - 7200, "description": "ancient"}, f)
    os.utime(p, (_now() - 7200, _now() - 7200))
    check("2 h old lock is stale", classify(read_lock(p))[0] == "stale")
    l3 = GpuLock(path=p, desc="selftest C", verify_gpu=False).acquire()
    check("stale lock is broken and retaken", read_lock(p)["description"] == "selftest C")
    check("break was logged as an event",
          any(e["event"] == "break_stale" for e in l3.events))
    l3.release()

    # stale by dead pid, timestamp fresh
    dead_pid = 4000000                     # far above any live pid on this box
    while _pid_alive(dead_pid) is not False and dead_pid > 2:
        dead_pid -= 1
    with open(p, "w") as f:
        json.dump({"pid": dead_pid, "hostname": socket.gethostname(),
                   "timestamp_iso": _iso(), "timestamp_epoch": _now(),
                   "description": "dead owner"}, f)
    v, why = classify(read_lock(p))
    check(f"fresh lock with dead pid {dead_pid} is stale", v == "stale" and "dead" in why)
    GpuLock(path=p, desc="selftest D", verify_gpu=False).acquire().release()
    check("dead-pid lock broken and released", not os.path.exists(p))

    # legacy zero-byte lock: stale only once old enough
    open(p, "w").close()
    check("fresh zero-byte lock is respected, not guessed at",
          classify(read_lock(p))[0] == "held")
    os.utime(p, (_now() - 7200, _now() - 7200))
    check("old zero-byte lock (the two in 17_pgd/) is stale",
          classify(read_lock(p))[0] == "stale")
    os.unlink(p)

    # never delete a lock we no longer own
    l5 = GpuLock(path=p, desc="selftest E", verify_gpu=False).acquire()
    with open(p, "w") as f:
        json.dump({"pid": os.getpid() + 1, "hostname": socket.gethostname(),
                   "timestamp_iso": _iso(), "timestamp_epoch": _now(),
                   "description": "someone else"}, f)
    l5.release()
    check("does not unlink a lock retaken by another owner", os.path.exists(p))
    os.unlink(p)
    os.rmdir(tmp)

    print(f"\n{ok} passed, {len(fails)} failed" + (f": {fails}" if fails else ""))
    return 0 if not fails else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="advisory GPU mutex + nvidia-smi truth check")
    ap.add_argument("--path", default=DEFAULT_LOCK)
    ap.add_argument("--status", action="store_true",
                    help="print lock + GPU state; exit 0 iff free AND unlocked")
    ap.add_argument("--selftest", action="store_true", help="zero-GPU state-machine test")
    ap.add_argument("--stale-min", type=float, default=STALE_AFTER_S / 60)
    ap.add_argument("--max-used-mib", type=int, default=MAX_USED_MIB)
    a = ap.parse_args(argv)

    if a.selftest:
        return _selftest()

    info = read_lock(a.path)
    if info is None:
        print(f"lock   : ABSENT ({a.path})")
        locked = False
    else:
        v, why = classify(info, a.stale_min * 60)
        print(f"lock   : {v.upper()} ({a.path}) -- {why}")
        print(f"         contents: {info['raw'].strip()[:400] or '<empty>'}")
        locked = v == "held"
    st = gpu_state()
    free, why = gpu_is_free(st, a.max_used_mib)
    print(f"gpu    : {'FREE' if free else 'BUSY'} -- {why}")
    for p in st["procs"]:
        print(f"         pid {p['pid']:>7} {p['used_mib']:>6} MiB  {p['cmdline'][:100]}")
    print(f"verdict: {'CLEAR TO RUN' if (free and not locked) else 'DO NOT START GPU WORK'}")
    return 0 if (free and not locked) else 1


if __name__ == "__main__":
    sys.exit(main())
