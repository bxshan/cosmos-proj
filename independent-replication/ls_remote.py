import os, time
ROOT = r"C:\Users\Shane\Code\cosmos-proj"
skip = ("assets", "__pycache__", ".git", "_archive")
rows = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if not any(s in d.lower() for s in skip)]
    if any(s in dp.lower() for s in skip):
        continue
    for f in fn:
        if f.endswith((".py", ".md", ".jsonl", ".json", ".out", ".bat", ".txt")):
            p = os.path.join(dp, f)
            rel = p.replace(ROOT + os.sep, "")
            st = os.stat(p)
            rows.append((rel, st.st_size, time.strftime("%m-%d %H:%M", time.localtime(st.st_mtime))))
for r in sorted(rows):
    print(f"{r[2]}  {r[1]:>9}  {r[0]}")
print("\nTOTAL FILES", len(rows))
