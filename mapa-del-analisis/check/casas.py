"""Homes and materias (model v3, DISENO-MODELO-V3.md, sections 2.2 and 6):
- every reading has exactly one home (`casa`): a materia («materia:<id>») or a route («ruta:<id>») that exist;
- a reading whose home is a route is one of that route's units; one whose home is a materia is named by that materia
  (its path, first pass, optionals or alternatives), and a reading in a materia's path has that materia as its home;
- every reading is used: some route lists it as a unit or some materia names it;
- every materia has a path; the pieces it names exist; no piece is in the path of two materias; its area is one of
  the routes' areas, its level nucleo, area or compartida, and its stage G, P1 or P2."""
import json, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, load_routes, load_materias

R = load_routes(); M = load_materias()["materias"]
TRAMOS = {r["id"] for s in R.values() for r in (s.get("next") or {}).get("rows", [])}
AREAS = {a["t"] for a in json.load(open("progtool/areas.json"))["areas"]}
units = {pid: {u["lectura"] for u in s.get("units", [])} for pid, s in R.items()}
bad, named, path_of = [], {}, {}


def keys(v):
    if isinstance(v, dict): return [("l", x) for x in v.get("lecturas", [])] + [("t", x) for x in v.get("tramos", [])]
    return [("l", x) for x in v or []]


for m in M:
    mid = m["id"]
    if not keys(m.get("camino")): bad.append(f"materia {mid}: no tiene camino")
    if m.get("area") not in AREAS: bad.append(f"materia {mid}: el área {m.get('area')!r} no es de las rutas")
    if m.get("nivel") not in ("nucleo", "area", "compartida"): bad.append(f"materia {mid}: nivel {m.get('nivel')!r}")
    if m.get("etapa") not in ("G", "P1", "P2"): bad.append(f"materia {mid}: etapa {m.get('etapa')!r}")
    lists = [("camino", keys(m.get("camino"))), ("primera_vuelta", keys(m.get("primera_vuelta"))), ("opcionales", keys(m.get("opcionales")))]
    lists += [("alternativa", keys(a)) for a in m.get("alternativas", [])]
    for what, ks in lists:
        for kind, x in ks:
            if (kind == "l" and x not in CATALOGO) or (kind == "t" and x not in TRAMOS): bad.append(f"materia {mid}: {what} nombra {kind}:{x}, que no existe")
            if kind == "l": named.setdefault(x, set()).add(mid)
            if what == "camino":
                if (kind, x) in path_of: bad.append(f"{kind}:{x} está en el camino de {path_of[(kind, x)]} y de {mid}")
                path_of[(kind, x)] = mid
for lid, d in CATALOGO.items():
    c = d.get("casa", "")
    if c.startswith("materia:"):
        if c[8:] not in {m["id"] for m in M}: bad.append(f"{lid}: su casa {c} no existe")
        elif c[8:] not in named.get(lid, set()): bad.append(f"{lid}: su casa es {c}, pero esa materia no la nombra")
    elif c.startswith("ruta:"):
        if c[5:] not in R: bad.append(f"{lid}: su casa {c} no existe")
        elif lid not in units[c[5:]]: bad.append(f"{lid}: su casa es {c}, pero no está entre sus unidades")
    else:
        bad.append(f"{lid}: no tiene casa")
    if ("l", lid) in path_of and c != "materia:" + path_of[("l", lid)]: bad.append(f"{lid}: está en el camino de {path_of[('l', lid)]}, pero su casa es {c}")
    if not named.get(lid) and not any(lid in u for u in units.values()): bad.append(f"{lid}: ninguna ruta ni materia la usa")
by = {"materia": sum(1 for d in CATALOGO.values() if d.get("casa", "").startswith("materia:")), "ruta": sum(1 for d in CATALOGO.values() if d.get("casa", "").startswith("ruta:"))}
print("\n".join(bad) if bad else "sin problemas")
print(f"{len(CATALOGO)} lecturas ({by['materia']} con casa en una materia, {by['ruta']} en una ruta), {len(M)} materias; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
