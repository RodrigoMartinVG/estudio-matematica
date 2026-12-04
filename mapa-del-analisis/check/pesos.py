"""Every cross-route reference carries an explicit weight: w = fuerte | puntual | opt, on each `ext` of a goal tramo
and each `pre_ext` of a unit. Nothing is strong by default (see progtool/pesos.py for what each weight means)."""
import collections, glob, json, os

W = {"fuerte", "puntual", "opt"}
bad, count = [], collections.Counter()
for f in sorted(glob.glob("progtool/programs/*.json")):
    if os.path.basename(f).startswith("_"): continue
    s = json.load(open(f))
    if s.get("id") == "tema-nuevo": continue
    for r in (s.get("next") or {}).get("rows", []):
        for e in r.get("ext", []):
            count[e.get("w")] += 1
            if e.get("w") not in W: bad.append(f"{s['id']} {r['num']}: referencia sin peso válido {e}")
    for u in s.get("units", []):
        for e in u.get("pre_ext", []):
            count[e.get("w")] += 1
            if e.get("w") not in W: bad.append(f"{s['id']} U{u['n']}: requisito sin peso válido {e}")
print("\n".join(bad[:40]) + ("\n…" if len(bad) > 40 else "") if bad else "sin problemas")
print(f"referencias: {sum(count.values())} ({', '.join(f'{k}: {v}' for k, v in sorted(count.items(), key=lambda x: str(x[0])))}); problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
