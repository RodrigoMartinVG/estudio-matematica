"""Resolve each volume's substring to exactly one file in books/matematica."""
import glob, os, json, sys, unicodedata
N = lambda x: unicodedata.normalize("NFC", x)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from works import WORKS

MAT = os.environ.get("BOOKS_DIR") or next(iter(glob.glob(os.path.expanduser("~/Library/CloudStorage/GoogleDrive-*/Other computers/My PC/books/matematica"))), "")
files = sorted(f for f in os.listdir(MAT) if not f.startswith("."))
out, bad = [], 0
seen = set()
for wid, title, author, kind, lang, vols in WORKS:
    assert wid not in seen, wid; seen.add(wid)
    vlist = []
    for label, sub in vols:
        m = [f for f in files if N(sub) in N(f)]
        if len(m) != 1:
            bad += 1
            print(f"!! {wid} [{label}] '{sub}' -> {len(m)} matches: {m[:4]}")
            continue
        p = os.path.join(MAT, m[0])
        vlist.append({"label": label, "file": m[0], "path": p, "size": os.path.getsize(p)})
    out.append({"id": wid, "title": title, "author": author, "kind": kind, "lang": lang, "vols": vlist})
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "works_resolved.json"), "w"), ensure_ascii=False, indent=1)
nv = sum(len(w["vols"]) for w in out)
print(f"works={len(out)} volumes={nv} problems={bad} total_size={sum(v['size'] for w in out for v in w['vols'])/1e9:.2f} GB")
