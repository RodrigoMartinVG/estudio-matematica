"""Every requirement carries an explicit weight: each entry of a `requiere`, in a reading or in a goal tramo, names
exactly one piece («l» or «t»), a materia of the base («m», met by its path or any of its alternatives) or an
equivalence («e», met by any of its forms; progtool/equivalencias.json), and has
w = fuerte | puntual | opt. Nothing is strong by default: fuerte means a sustained
use, which brings along what that piece requires; puntual, a passage consulted; opt, an optional help."""
import collections, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, load_routes

W = {"fuerte", "puntual", "opt"}
bad, count = [], collections.Counter()
items = [(f"lectura {lid}", d.get("requiere", [])) for lid, d in CATALOGO.items()]
items += [(f"{pid} {r.get('num')}", r.get("requiere", [])) for pid, s in load_routes().items() for r in (s.get("next") or {}).get("rows", [])]
for where, req in items:
    for o in req:
        count[o.get("w")] += 1
        if o.get("w") not in W: bad.append(f"{where}: requisito sin peso válido {o}")
        if sum(x in o for x in ("l", "t", "m", "e")) != 1: bad.append(f"{where}: un requisito nombra una pieza, «l» o «t», una materia, «m», o una equivalencia, «e»: {o}")
print("\n".join(bad[:40]) + ("\n…" if len(bad) > 40 else "") if bad else "sin problemas")
print(f"requisitos: {sum(count.values())} ({', '.join(f'{k}: {v}' for k, v in sorted(count.items(), key=lambda x: str(x[0])))}); problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
