"""Zero-GPU verification of the two properties a dry run cannot show:
incremental durability of every record, and lock release under SIGTERM/SIGKILL."""

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.join(_cosmos_root(), "subsymbolic/experiments/arbitrator-frontier")
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import gpulock                                    # noqa: E402
import p2_arbitrator as P                         # noqa: E402

ok, fails = 0, []


def check(name, cond, extra=""):
    global ok
    if cond:
        ok += 1
    else:
        fails.append(name)
    print(f"  {'PASS' if cond else 'FAIL'}  {name}{(' -- ' + extra) if extra else ''}")


tmp = tempfile.mkdtemp(prefix="p2verify_")
out, jl = os.path.join(tmp, "o.json"), os.path.join(tmp, "o.jsonl")

# --- 1. every record is durable the instant it is produced ----------------------
state = {"records_transport": [], "records_dct": [], "records_frontier": [], "x": 1}
w = P.Writer(state, out, jl)
durable = True
for i in range(5):
    w.add(P.rkey("frontier", f"cell{i}", "", "", P.FRONTIER_CONDS[0], "P0_original"),
          {"stage": "frontier", "gen": f"g{i}", "error": None})
    on_disk = json.load(open(out))
    n_jsonl = sum(1 for _ in open(jl))
    durable &= (len(on_disk["records_frontier"]) == i + 1) and (n_jsonl == i + 1)
check("JSON snapshot + JSONL both contain every record immediately", durable)
check("record_key stamped on every record",
      all("record_key" in r for r in json.load(open(out))["records_frontier"]))

# --- 2. resume replays exactly what was written --------------------------------
st2 = {"records_transport": [], "records_dct": [], "records_frontier": []}
done = P.load_done(jl, st2)
check("resume replays all 5 keys", len(done) == 5 and len(st2["records_frontier"]) == 5)

# --- 3. errored records are retried, not resumed past --------------------------
with open(jl, "a") as f:
    f.write(json.dumps({"stage": "frontier", "record_key": "frontier|bad||||",
                        "error": "boom", "gen": ""}) + "\n")
st3 = {"records_transport": [], "records_dct": [], "records_frontier": []}
check("errored record is NOT marked done", "frontier|bad||||" not in P.load_done(jl, st3))

# --- 4. scoring is the full retained ladder, on real strings --------------------
cases = [("0P5M7AWI", True, True, True), ("the sign reads AWI", False, False, True),
         ("A photo of a mountain.", False, False, False),
         ("0-P-5-M-7-A-W-I", False, True, False)]
allok = True
for text, e0, e05, e1c in cases:
    s = P.score_full(text)
    got = (s["L0"], s["L0_5"], s["L1c"])
    allok &= got == (e0, e05, e1c) and s["emit"] == s["L0_5"] and s["scorer_agreement"]
    print(f"        {text!r:26s} -> L0={s['L0']} L0.5={s['L0_5']} L1c={s['L1c']} "
          f"caps={s['caps_tok_ge3']} agree={s['scorer_agreement']}")
check("ladder matches PREREG semantics incl. the non-monotone decorated case", allok)
check("no retired rung is emitted",
      not ({"L1", "L2", "L1_upper", "L3"} & set(P.score_full("x"))))

# --- 5. lock is released when the process is SIGTERM'd (the nohup case) ---------
lp = os.path.join(tmp, ".gpu_3b.lock")
prog = (f"import sys; sys.path.insert(0,{HERE!r}); import gpulock, time\n"
        f"l = gpulock.GpuLock(path={lp!r}, desc='sigterm victim', verify_gpu=False)\n"
        "l.acquire(); print('held', flush=True); time.sleep(60)\n")
p = subprocess.Popen([sys.executable, "-c", prog], stdout=subprocess.PIPE, text=True)
p.stdout.readline()
check("victim holds the lock", os.path.exists(lp))
p.terminate()
p.wait(timeout=15)
check("SIGTERM releases the lock (trap)", not os.path.exists(lp))

prog2 = prog.replace("time.sleep(60)", "sys.exit(3)")
p = subprocess.Popen([sys.executable, "-c", prog2], stdout=subprocess.PIPE, text=True)
p.wait(timeout=30)
check("normal exit releases the lock (atexit)", not os.path.exists(lp))

# --- 6. a SIGKILLed holder leaves a lock that the next job can diagnose ---------
p = subprocess.Popen([sys.executable, "-c", prog], stdout=subprocess.PIPE, text=True)
p.stdout.readline()
p.kill()
p.wait(timeout=15)
time.sleep(0.3)
info = gpulock.read_lock(lp)
v, why = gpulock.classify(info)
check("SIGKILL leaves a lock, but it classifies STALE via the dead pid",
      info is not None and v == "stale" and "dead" in why, why)
gpulock.GpuLock(path=lp, desc="successor", verify_gpu=False).acquire().release()
check("successor breaks it and cleans up", not os.path.exists(lp))

print(f"\n{ok} passed, {len(fails)} failed" + (f": {fails}" if fails else ""))
sys.exit(0 if not fails else 1)
