import os, re, sys, unicodedata, difflib, json

SP = os.path.dirname(os.path.abspath(__file__))
DL = os.path.expanduser("~/Downloads")

NOISE = [r"\((?:[\w-]+\.[a-z]{2,}(?:, [\w-]+\.[a-z]{2,})*)\)", r"\([A-Z][a-z]+-Library\)",
         r"\(\d\)", r"anna.s archive", r"\.pdf$", r"\.epub$", r"\.mobi$", r"\.djvu$", r"\.azw3$"]
STOP = set("the a an of and de la el los las y en to for with by del al edition ed second third fourth fifth 2nd 3rd 4th 5th etc author vol volume".split())

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    for n in NOISE:
        s = re.sub(n, " ", s, flags=re.I)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())

def title_part(name):
    base = re.sub(r"\.(pdf|epub|mobi|djvu|azw3)$", "", name, flags=re.I)
    t = base.split("(")[0]
    t = re.split(r"\bby\b", t)[0]
    return norm(t)

def toks(s):
    return set(w for w in norm(s).split() if w not in STOP and len(w) > 1)

drive = []
for fn in ("drive_books.tsv", "drive_mydrive.tsv"):
    with open(os.path.join(SP, fn), encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line: continue
            if "\t" not in line or not line.split("\t",1)[0].isdigit(): continue
            size, path = line.split("\t", 1)
            drive.append((int(size), path, os.path.basename(path)))

by_size = {}
for s, p, b in drive:
    by_size.setdefault(s, []).append(p)

results = []
with open(os.path.join(SP, "candidates.tsv"), encoding="utf-8") as f:
    for line in f:
        line = line.rstrip("\n")
        if not line: continue
        cat, name = line.split("\t", 1)
        path = os.path.join(DL, name)
        if not os.path.exists(path):
            results.append({"name": name, "cat": cat, "error": "missing"}); continue
        size = os.path.getsize(path)
        exact = by_size.get(size, [])
        tt = title_part(name); tk = toks(name)
        fuzzy = []
        for s, p, b in drive:
            bt = title_part(b)
            r = difflib.SequenceMatcher(None, tt, bt).ratio() if tt and bt else 0
            bk = toks(b)
            ov = len(tk & bk) / max(1, min(len(tk), len(bk))) if tk and bk else 0
            if r >= 0.75 or (ov >= 0.8 and len(tk & bk) >= 3):
                fuzzy.append((round(r, 2), round(ov, 2), s, p))
        fuzzy.sort(reverse=True)
        results.append({"name": name, "cat": cat, "size": size, "exact": exact, "fuzzy": fuzzy[:5]})

json.dump(results, open(os.path.join(SP, "match.json"), "w"), ensure_ascii=False, indent=1)
for r in results:
    flag = "EXACT" if r.get("exact") else ("FUZZY" if r.get("fuzzy") else "new")
    print(f"[{flag}] {r['name'][:90]}  ({r.get('size',0)/1e6:.1f}MB)")
    for p in r.get("exact", []):
        print(f"     = {p}")
    if not r.get("exact"):
        for fr in r.get("fuzzy", []):
            print(f"     ~ r={fr[0]} ov={fr[1]} {fr[2]/1e6:.1f}MB {fr[3]}")
