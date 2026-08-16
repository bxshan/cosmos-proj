
def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import os, re, json
root = _cosmos_root()
pys = []
for dp, dn, fn in os.walk(root):
    if "venv" in dp.split(os.sep) or ".git" in dp.split(os.sep):
        continue
    for f in fn:
        if f.endswith(".py"):
            pys.append(os.path.join(dp, f))

# direct call sites (module basename -> file)
direct = set()
for f in pys:
    src = open(f, errors="replace").read()
    for m in re.finditer(r"\.generate\(", src):
        ln = src[:m.start()].count("\n") + 1
        line = src.split("\n")[ln - 1]
        if line.strip().startswith("#") or '"' in line[:line.find(".generate(")]:
            pass
        direct.add(f)
# drop pure-string mentions
strings_only = {
    os.path.join(root, "deliverables/figures/fig5_pgd_schematic.py"),
    os.path.join(root, "governance/audits/d1-max-new-tokens/emit_json.py"),
}
direct = {d for d in direct if d not in strings_only}

bym = {}
for f in pys:
    bym.setdefault(os.path.basename(f)[:-3], []).append(f)

# edges: file -> set of modules it pulls in (import, sys.path.insert+import, importlib load_module)
edges = {}
for f in pys:
    src = open(f, errors="replace").read()
    tgts = set()
    for m in re.finditer(r"^\s*(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", src, re.M):
        tgts.add(m.group(1))
    # importlib dynamic: load_module("name", <path expr>) -> capture the path string tail
    for m in re.finditer(r"spec_from_file_location|load_module\s*\(", src):
        pass
    for m in re.finditer(r'load_module\s*\(\s*["\'][^"\']+["\']\s*,\s*([^)]+)\)', src):
        arg = m.group(1)
        for pm in re.finditer(r'["\']([^"\']*\.py)["\']', arg):
            tgts.add(("PATH", pm.group(1)))
    edges[f] = tgts

# resolve
def resolve(f):
    out = set()
    for t in edges[f]:
        if isinstance(t, tuple):
            p = t[1]
            for cand in pys:
                if cand.endswith("/" + p.lstrip("./")) or os.path.basename(cand) == os.path.basename(p):
                    out.add(cand)
        else:
            for cand in bym.get(t, []):
                out.add(cand)
    return out

# transitive closure to a direct call site
memo = {}
def reaches(f, seen=None):
    if seen is None:
        seen = set()
    if f in memo:
        return memo[f]
    if f in seen:
        return None
    seen = seen | {f}
    if f in direct:
        return [f]
    for t in sorted(resolve(f)):
        if t == f:
            continue
        r = reaches(t, seen)
        if r:
            memo[f] = [f] + r
            return memo[f]
    return None

trans = []
for f in sorted(pys):
    if f in direct:
        continue
    r = reaches(f)
    if r:
        trans.append((f, r))

print("DIRECT call-site files: %d" % len(direct))
print("TRANSITIVE-only files that reach a call site: %d" % len(trans))
print()
for f, r in trans:
    print("  %-62s  ->  %s" % (f.replace(root + "/", ""),
                               " -> ".join(x.replace(root + "/", "") for x in r[1:])))
print()
print("=== DIRECT files by stage ===")
st = {}
for d in sorted(direct):
    stg = d.replace(root + "/", "").split("/")[0]
    st[stg] = st.get(stg, 0) + 1
for k in sorted(st):
    print("  %-28s %d" % (k, st[k]))
