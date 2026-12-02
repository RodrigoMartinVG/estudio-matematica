"""Check that every PDF-paged reading starts where its TOC entry says (title words on page a) and that the next entry starts at b+1."""
import glob, json, os, re, subprocess, sys, unicodedata
sys.path.insert(0, "progtool")
from books import BOOKS, _find, _end
M = os.environ.get("BOOKS_DIR") or next(iter(glob.glob(os.path.expanduser("~/Library/CloudStorage/GoogleDrive-*/Other computers/My PC/books/matematica"))), "")
N = lambda x: unicodedata.normalize("NFC", x)
files = sorted(os.listdir(M))
paths = {}
for f in ("alg/files.json", "top/files.json"):
    for k, v in json.load(open(f)).items():
        if v: paths[k] = v
paths["ladr"] = os.path.join(M, "axler_LADR4e.pdf")
paths["sancho"] = os.path.join(M, "596447973-Geometria-Algebraica-Fernando-Sancho-y-Pedro-Sancho.pdf")
kw = {"abbott": "Understanding Analysis (", "lind": "Spaces An Introduction", "terrell": "assage to", "tao2": "Analysis II", "pugh": "Real Mathematical Analysis",
      "vell": "How to Prove It", "sasane": "Friendly Approach", "needham": "Visual Complex", "stewart_tall": "Tall", "howie": "Howie",
      "tb": "Elementary Real Analysis, Second", "halmos": "Naive Set Theory", "stein2": "Stein"}
def npages(p):
    try: return int(subprocess.run(["mdls", "-raw", "-name", "kMDItemNumberOfPages", p], capture_output=True, text=True).stdout.strip())
    except Exception: return -1
for k, s in kw.items():
    want = BOOKS[k]["n"]
    for f in files:
        if N(s).lower() in N(f).lower() and f.lower().endswith(".pdf") and npages(os.path.join(M, f)) == want:
            paths[k] = os.path.join(M, f); break
key_of = {b["name"]: k for k, b in BOOKS.items()}
def text(k):
    for d in ("alg/text", "top/text", "check/text"):
        f = f"{d}/{k}.json"
        if os.path.exists(f): return json.load(open(f))
    p = paths.get(k)
    if not p: return None
    out = f"check/text/{k}.json"
    subprocess.run(["tools/pagetext", p, out], capture_output=True)
    return json.load(open(out)) if os.path.exists(out) else None
words = lambda s: [w for w in re.findall(r"[A-Za-zÀ-ÿ]{4,}", N(s).lower()) if w not in {"chapter", "part", "capítulo", "with", "from", "theory", "parte"}]
def score(title, page):
    w = words(title)
    if not w: return 1.0
    t = N(page[:900]).lower()
    return sum(x in t for x in w) / len(w)
P = json.load(open("site/programs.json"))["programs"]
specs = {f[:-5]: json.load(open("progtool/programs/" + f)) for f in os.listdir("progtool/programs") if f.endswith(".json") and not f.startswith("_")}
bad = 0; seen = set()
for p in P:
    s = specs[p["id"]]
    for u, us in zip(p["units"], s["units"]):
        for kind in ("main", "comp", "optr", "alt"):
            for r, rs in zip(u.get(kind, []), us.get(kind, [])):
                if "a" not in r or r.get("printed"): continue
                k = rs["book"]; sig = (k, r["a"], r["b"])
                if sig in seen: continue
                seen.add(sig)
                t = text(k)
                if t is None: print(f"?? sin texto {k}"); continue
                i = _find(k, rs["first"], rs.get("scope")); title = BOOKS[k]["es"][i]["title"]
                s1 = score(title, t[r["a"] - 1]) if r["a"] - 1 < len(t) else 0
                j = _find(k, rs["last"], rs.get("scope")) if rs.get("last") else i
                nxt = next((e for e in BOOKS[k]["es"][j + 1:] if e["page"] is not None and e["page"] + 1 > r["b"] and e["level"] <= BOOKS[k]["es"][j]["level"]), None)
                s2 = score(nxt["title"], t[r["b"]]) if nxt and r["b"] < len(t) else 1.0
                flag = "OK " if s1 >= 0.5 and s2 >= 0.5 else "MAL"
                if flag == "MAL": bad += 1
                if flag == "MAL" or "-v" in sys.argv:
                    print(f"{flag} {p['id'][:4]} U{u['n']} {kind:4s} {k:12s} {r['a']}-{r['b']} «{title[:40]}» {s1:.2f} | sig «{(nxt or {}).get('title','')[:30]}» {s2:.2f}")
print("revisadas", len(seen), "con problemas", bad)
