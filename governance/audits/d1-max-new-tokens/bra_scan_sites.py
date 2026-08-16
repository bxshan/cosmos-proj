import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import re, subprocess
root = _cosmos_root()
out = subprocess.run(["grep", "-rn", "--include=*.py", "--exclude-dir=venv",
                      r"\.generate(", root], capture_output=True, text=True).stdout
sites = []
for ln in out.strip().split("\n"):
    p = ln.split(":", 2)
    if len(p) < 3:
        continue
    sites.append((p[0], int(p[1])))

rows = []
for f, n in sites:
    lines = open(f).read().split("\n")
    buf = ""
    depth = 0
    started = False
    for i in range(n - 1, min(n + 30, len(lines))):
        buf += lines[i] + "\n"
        for ch in lines[i]:
            if ch == "(":
                depth += 1
                started = True
            elif ch == ")":
                depth -= 1
        if started and depth <= 0:
            break
    rel = f.replace(root + "/", "")
    idx = buf.find(".generate(")
    body = buf[idx + 10:]
    has_bare = re.search(r"(?<!thinker_)\bmax_new_tokens\s*=", body) is not None
    has_fix = re.search(r"\bthinker_max_new_tokens\s*=", body) is not None
    spread = sorted(set(re.findall(r"\*\*(\w+)", body)))
    flag = []
    if has_fix:
        flag.append("HAS_THINKER_FIX")
    if has_bare:
        flag.append("BARE_MNT")
    if not has_bare and not has_fix:
        flag.append("NO_MNT_LITERAL")
    if spread:
        flag.append("SPREAD:" + ",".join(spread))
    one = " ".join(buf.split())
    rows.append((rel, n, flag, one))

for rel, n, flag, one in rows:
    print("### %s:%d  [%s]" % (rel, n, " | ".join(flag)))
    print("    " + one[:380])
print()
print("TOTAL grep hits:", len(rows))
