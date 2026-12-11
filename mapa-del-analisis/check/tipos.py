"""The types of the requirements and the equivalences (model v4, stage A; DISENO-MODELO-V3.md, section 2.6):
- each requirement, in a reading or in a goal tramo, has a valid type: `usa` (when it says nothing), `madurez` or
  `consulta`; one that is not `usa` says why (`por`), and what is only consulted is never fuerte;
- a tramo that does without the one before it in its book (`sin_anterior`) says why and requires something instead;
- each equivalence of progtool/equivalencias.json has a title, a reason and at least two forms, each with a name and
  pieces that exist; no piece is in two of its forms, and no form requires another (following the fuerte requirements
  of type `usa`, the rule of the book included): two forms are read instead of each other, never one on top of the other;
  each piece is of a materia. Since stage E the forms can be in different materias (Munkres 5–8 and Lee *Smooth* 14–16):
  a materia whose form has a piece that is review because the other form of the equivalence is there is met all the
  same, and the generator tries each such equivalence with both forms (its materias in one step, and each after
  another one, closed in the two costs). `de_menos_a_mas`, when there, is true: the forms go from less to more, and a
  form covers only the ones before it (Lee 14–16 covers Munkres 5–8, not the other way round);
- every requirement names an equivalence that exists (an equivalence that no requirement names still marks review in a
  route or a plan: Evans 5–6 after Brezis 8–9);
- a requirement to the beginning of a materia's path, {"m": <id>, "hasta": <piece>} (stage E), names a materia that
  exists and a piece of its path or of one of its forms, never the last piece of every form that has it (that is the
  whole materia: «m»); the generator met it with each form cut after that piece (`hasta` of .build/programs.json);
- the fuerte requirements of type `usa` form no cycle (the generator also forbids cycles with `madurez`).
Read from .build/programs.json (run after build_programs.py) and from the specs."""
import collections, json, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, load_routes, load_equivalencias, load_materias, goal_rows

B = json.load(open(".build/programs.json"))
EQ = load_equivalencias()["equivalencias"]
TIPOS = {"usa", "madurez", "consulta"}
bad, count, asked, hastas, entre = [], collections.Counter(), set(), [], []
items = [(f"lectura {lid}", d.get("requiere", [])) for lid, d in CATALOGO.items()]
rows = [(pid, r) for pid, _, r in goal_rows()]  # of the routes and of the books without a route
items += [(f"{pid} {r.get('num')}", r.get("requiere", [])) for pid, r in rows]
for where, req in items:
    for o in req:
        t = o.get("tipo", "usa")
        count[t] += 1
        if "tipo" in o and t == "usa": bad.append(f"{where}: el tipo `usa` no se escribe (es el que vale si no dice nada): {o}")
        if t not in TIPOS: bad.append(f"{where}: requisito con un tipo que no es usa, madurez ni consulta: {o}")
        elif t != "usa" and not (isinstance(o.get("por"), str) and o["por"].strip()): bad.append(f"{where}: un requisito de tipo {t} dice por qué («por»): {o}")
        if t == "consulta" and o.get("w") == "fuerte": bad.append(f"{where}: lo que solo se consulta no es fuerte: {o}")
        if "e" in o: asked.add(o["e"])
        if "hasta" in o: hastas.append((where, o))
for pid, r in rows:
    if r.get("sin_anterior") is not None:
        if not (isinstance(r["sin_anterior"], str) and r["sin_anterior"].strip()): bad.append(f"{pid} {r.get('num')}: `sin_anterior` dice por qué")
        if not r.get("requiere"): bad.append(f"{pid} {r.get('num')}: un tramo sin el anterior pide lo que usa en su lugar («requiere»)")

# The pieces and the graph, as the generator wrote them.
PIECES = {"l:" + x for x in B["lecturas"]} | {"t:" + r["id"] for p in B["rutas"] + B.get("sin_ruta", []) for r in p["tramos"]}
WAYS = {"m:" + m["id"]: [list(m["camino"])] + [list(a["piezas"]) for a in m.get("alternativas", [])] for m in B["materias"]}
WAYS.update({"e:" + e["id"]: [list(f["piezas"]) for f in e["formas"]] for e in B["equivalencias"]})
# the forms of each materia in its file's order (the generator cuts them in that order, as check/contratos.py reads them)
FORMAS = {"m:" + m["id"]: [list(m["camino"])] + [list(a.get("piezas") or []) for a in m.get("alternativas", [])] for m in load_materias()}
WAYS.update(B.get("hasta", {}))
for where, o in hastas:
    m, x = o.get("m"), o.get("hasta")
    if "m" not in o or any(k in o for k in ("l", "t", "e")): bad.append(f"{where}: `hasta` va con una materia («m») y nada más: {o}"); continue
    fs = FORMAS.get("m:" + str(m))
    if fs is None: bad.append(f"{where}: pide la materia {m} hasta {x}, y la materia no existe"); continue
    if not any(x in f for f in fs): bad.append(f"{where}: pide la materia {m} hasta {x}, que no está en su camino ni en ninguna de sus formas"); continue
    if all(f[-1] == x for f in fs if x in f): bad.append(f"{where}: pide la materia {m} hasta {x}, que es una forma entera: va «m:{m}»"); continue
    want = [f[:f.index(x) + 1] if x in f else f for f in fs]
    if WAYS.get(f"m:{m}@{x}") != want: bad.append(f"{where}: el generador no cumple «{m} hasta {x}» con cada forma cortada en esa pieza")
MAT_OF = {k: m["id"] for m in B["materias"] for role in ("camino", "primera_vuelta", "opcionales", "repaso")
          for k in m.get(role) or []}
MAT_OF.update({k: m["id"] for m in B["materias"] for a in m.get("alternativas", []) for k in a["piezas"]})
USA = {k: [y for z, w, *r in v if w == "fuerte" and r in ([], ["libro"]) for y in ([x for f in WAYS[z] for x in f] if z in WAYS else [z])]
       for k, v in B["grafo"].items()}


def reach(starts):
    seen, todo = set(), list(starts)
    while todo:
        x = todo.pop()
        if x not in seen: seen.add(x); todo += USA.get(x, [])
    return seen


ids = collections.Counter(e.get("id") for e in EQ)
for e in EQ:
    eid = e.get("id")
    if ids[eid] > 1: bad.append(f"equivalencia {eid}: el id está repetido")
    if not (isinstance(e.get("t"), str) and e["t"].strip()): bad.append(f"equivalencia {eid}: le falta el título")
    if not (isinstance(e.get("por"), str) and e["por"].strip()): bad.append(f"equivalencia {eid}: le falta el motivo («por»)")
    forms = e.get("formas") or []
    if len(forms) < 2: bad.append(f"equivalencia {eid}: tiene menos de dos formas")
    if e.get("de_menos_a_mas") not in (None, True): bad.append(f"equivalencia {eid}: `de_menos_a_mas` es true o no va")
    ks = [["l:" + x for x in f.get("lecturas", [])] + ["t:" + x for x in f.get("tramos", [])] for f in forms]
    for f, k in zip(forms, ks):
        if not (isinstance(f.get("t"), str) and f["t"].strip()) or not k: bad.append(f"equivalencia {eid}: una forma sin nombre o sin piezas: {f}")
        for x in k:
            if x not in PIECES: bad.append(f"equivalencia {eid}: {x} no existe")
    for x in sorted({x for k in ks for x in k if x in PIECES and x not in MAT_OF}): bad.append(f"equivalencia {eid}: {x} no es de ninguna materia")
    if len({MAT_OF.get(x) for k in ks for x in k} - {None}) > 1: entre.append(eid)
    for i, a in enumerate(ks):
        for j, b in enumerate(ks):
            if i == j: continue
            if i < j and set(a) & set(b): bad.append(f"equivalencia {eid}: {sorted(set(a) & set(b))} está en dos formas")
            hit = (reach(a) - set(a)) & set(b)
            if hit: bad.append(f"equivalencia {eid}: la forma «{forms[i].get('t')}» requiere a la forma «{forms[j].get('t')}» ({', '.join(sorted(hit))})")
for eid in sorted(asked - set(ids)): bad.append(f"un requisito pide la equivalencia {eid}, que no existe")

# Cycles of usa (Tarjan).
sys.setrecursionlimit(10000)
index, low, stack, on, n = {}, {}, [], set(), [0]
def visit(v):
    index[v] = low[v] = n[0]; n[0] += 1; stack.append(v); on.add(v)
    for w in USA.get(v, []):
        if w not in index: visit(w); low[v] = min(low[v], low[w])
        elif w in on: low[v] = min(low[v], index[w])
    if low[v] == index[v]:
        comp = []
        while True:
            w = stack.pop(); on.discard(w); comp.append(w)
            if w == v: break
        if len(comp) > 1: bad.append("requisitos usa en círculo: " + " → ".join(sorted(comp)))
for v in list(USA):
    if v not in index: visit(v)

print("\n".join(bad[:40]) + ("\n…" if len(bad) > 40 else "") if bad else "sin problemas")
print(f"requisitos: {sum(count.values())} ({', '.join(f'{k}: {v}' for k, v in sorted(count.items()))}); hasta una pieza: {len(hastas)}; equivalencias: {len(EQ)} ({len(entre)} entre materias, {sum(1 for e in EQ if e.get('de_menos_a_mas'))} de menos a más); problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
