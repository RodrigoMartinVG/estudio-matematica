"""Snapshot of every resolved page range, to check that a refactor changes no reading or tramo. The keys do not depend on
the model (the same as linea-base/): l:<lectura>|<kind>|<i>, t:<tramo> and t:<tramo>|lado|<i> for the readings at the side.

    python3 progtool/rangos.py guardar antes.json     # before the change
    python3 progtool/rangos.py comparar antes.json    # after it: lists every range that changed (exit 1 if any)
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "progtool"))
import books  # noqa: E402
from catalogo import CATALOGO, goal_specs  # noqa: E402


def snapshot():
    out = {}
    for lid, d in CATALOGO.items():
        for k in ("main", "comp", "optr", "alt"):
            for i, r in enumerate(d.get(k) or []):
                if r.get("book") in books.BOOKS:
                    x = books.resolve(r); out[f"l:{lid}|{k}|{i}"] = [r["book"], x.get("a"), x.get("b")]
    for pid, nx in goal_specs():  # each route's goal and each book without a route
        for r in nx.get("rows", []):
            bk = r.get("book", nx.get("book"))
            if bk in books.BOOKS and r.get("first"):
                x = books.resolve(dict(r, book=bk, label=r["num"])); out[f"t:{r['id']}"] = [bk, x.get("a"), x.get("b")]
            for i, y in enumerate(r.get("lado") or []):
                if y.get("book") in books.BOOKS:
                    x = books.resolve(y); out[f"t:{r['id']}|lado|{i}"] = [y["book"], x.get("a"), x.get("b")]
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
