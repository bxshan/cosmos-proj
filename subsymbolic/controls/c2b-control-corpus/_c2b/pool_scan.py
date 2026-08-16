#!/usr/bin/env python
"""C2b HARD arm -- enumerate the candidate PUBLIC-DOCUMENT pool. No GPU, no writes to corpus."""
import os

def _cosmos_root(_p=__file__):
    _d = os.path.dirname(os.path.abspath(_p))
    while _d != os.path.dirname(_d) and not os.path.isdir(os.path.join(_d, 'foundational')):
        _d = os.path.dirname(_d)
    return _d

import glob, hashlib, json, os, subprocess, sys

OUT = os.path.join(_cosmos_root(), "subsymbolic/controls/c2b-control-corpus/_c2b/pool_scan.json")

INCLUDE_GLOBS = [
    "/home/bxshan/Documents/Obsidian Vault/.raw/*.pdf",
    "/home/bxshan/.claude/projects/-home-bxshan-src-cosmos/*/tool-results/webfetch-*.pdf",
    "/home/bxshan/.claude/projects/-home-bxshan-src-research2026/*/tool-results/webfetch-*.pdf",
    "/home/bxshan/Downloads/COSMOS Student Handbook 2026.pdf",
]
# personal / non-public / non-Latin / figure-only -> never enter the corpus
EXCLUDE_SUBSTR = [
    "Resume", "xwechat", "/src/research2026/", "shufa", "cosmos-proj",
    "vimtex", "PySide6", "plugins/", "qoi-", "comments.pdf",
]

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def npages(p):
    try:
        out = subprocess.check_output(["pdfinfo", p], stderr=subprocess.DEVNULL).decode("utf8", "replace")
        for line in out.splitlines():
            if line.startswith("Pages:"):
                return int(line.split()[1])
    except Exception:
        return 0
    return 0

files = []
seen_md5 = {}
for g in INCLUDE_GLOBS:
    for p in sorted(glob.glob(g)):
        if any(s in p for s in EXCLUDE_SUBSTR):
            continue
        if not os.path.isfile(p) or os.path.getsize(p) < 20000:
            continue
        m = md5(p)
        if m in seen_md5:      # de-dup identical PDFs cached twice
            continue
        n = npages(p)
        if n < 2:
            continue
        seen_md5[m] = p
        files.append({"path": p, "md5": m, "bytes": os.path.getsize(p), "pages": n})

files.sort(key=lambda d: d["md5"])
tot = sum(f["pages"] for f in files)
json.dump({"n_files": len(files), "total_pages": tot, "files": files}, open(OUT, "w"), indent=1)
print("files=%d total_pages=%d" % (len(files), tot))
for f in files[:5]:
    print("  %5d p  %s  %s" % (f["pages"], f["md5"][:8], f["path"][-70:]))
