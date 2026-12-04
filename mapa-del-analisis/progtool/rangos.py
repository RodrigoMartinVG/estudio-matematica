"""Snapshot of every resolved page range, to check that a refactor changes no reading or tramo.

    python3 progtool/rangos.py guardar antes.json     # before the change
    python3 progtool/rangos.py comparar antes.json    # after it: lists every range that changed (exit 1 if any)
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "progtool"))
import books  # noqa: E402
from catalogo import load_spec  # noqa: E402


def snapshot():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "progtool", "programs", "*.json"))):
        if os.path.basename(f).startswith("_"): continue
        s = load_spec(f)
        for u in s.get("units", []):
            for k in ("main", "comp", "optr", "alt"):
                for i, r in enumerate(u.get(k) or []):
                    if r.get("book") in books.BOOKS:
                        x = books.resolve(r); out[f"{s['id']}|u{u['n']}|{k}|{i}"] = [r["book"], x.get("a"), x.get("b")]
        nx = s.get("next")
        for r in (nx or {}).get("rows", []):
            if not isinstance(r, dict): continue
            bk = r.get("book", nx.get("book"))
            if bk in books.BOOKS and r.get("first"):
                x = books.resolve(dict(r, book=bk, label=r["num"])); out[f"{s['id']}|tramo|{r['num']}"] = [bk, x.get("a"), x.get("b")]
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("guardar", "comparar"):
        sys.exit(__doc__)
    now = snapshot()
    if sys.argv[1] == "guardar":
        json.dump(now, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
        print(f"{len(now)} rangos guardados en {sys.argv[2]}")
    else:
        old = json.load(open(sys.argv[2]))
        diff = [k for k in sorted(set(old) | set(now)) if old.get(k) != now.get(k)]
        for k in diff: print(f"{k}: {old.get(k)} → {now.get(k)}")
        print(f"{len(now)} rangos; {len(diff)} cambiaron")
        sys.exit(1 if diff else 0)
