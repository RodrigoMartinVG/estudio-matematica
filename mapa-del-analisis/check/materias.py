"""The materias and the order of the requirements (model v4, stage C; run after build_programs.py). It replaces
check/casas.py and check/ciclos.py: since stage C the materia is the only container of the pieces.
- every piece (a reading of the catalog or a goal tramo) is in exactly one materia (progtool/materias/<id>.json), with
  one role (its path, an alternative, its first pass, its optionals or review), and every piece a materia names exists;
- every materia is named by its file and by the order of progtool/base.json, has a path, an area of the routes, a level
  (calificacion, area, grado or especialidad) and a stage computed from its path (G, P1 or P2); its path does not mix
  P1 and P2;
- no alternative is false: it is not empty, it is not inside the path nor holds all of it, and it does not use (`usa`,
  fuerte) a piece of the path it replaces that it does not have;
- the materias do not ask for each other in a circle, following what the pieces of their paths and alternatives use
  (`usa`, fuerte: also the tramo before in the book) of other materias;
- the syllabus of each materia agrees with the exams (progtool/examenes.json): every program that takes it with a numeric
  mark (1 or 0.5) appears in at least one of its topics, and no topic names a program that does not take it, nor one
  that is not a program (by its id: Hv, St, UA, Pr, UN, Bk, UB); a topic that names a program that takes it as known
  («supone») only warns. While a materia is provisional (`"provisorio": true`: its syllabus is not written by hand yet),
  all this only warns;
- the generator measured the level of each materia (progtool/examenes.json and the rule of section 4.1 of the design: it
  fails if it is not the stored one) and says why (`nivel_por`, in its ficha);
- the requirements, fuerte and puntual, form no cycle (a piece never needs, or consults, something that needs it);
- each route's steps (`pasos`) respect them: a step comes after the steps of the route it requires as fuerte, and after
  what the route's `orden` puts before it;
- each route's path from scratch (`camino`) respects every fuerte requirement: what a step needs comes before it, or
  its pages are all in earlier steps (the page rule: the generator does not show a piece again when earlier steps read
  all its pages);
- the routes do not ask for each other in a circle (a route needs a goal tramo of another route).
A requirement to a materia («m:<id>») is met by its path or by any of its alternatives, one to the beginning of its path
({"m", "hasta"}, «m:<id>@<piece>» in the graph) by any of them cut after that piece, and one to an equivalence («e:<id>»)
by any of its forms: for cycles it counts as needing every piece of every way through it (between materias, the
beginning asks for the whole materia), and in an order it is met when one way is complete before the step. A step of the path marked as review or only consulted (model v4, stage
A) does not bring its requirements, so they need not come before it."""
import json, os, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, load_routes, load_materias, load_base, materia_pieces, goal_rows

B = json.load(open(".build/programs.json"))
R = load_routes(); MS = load_materias(); BASE = load_base()
TRAMOS = {r["id"] for _, _, r in goal_rows()}  # of the routes and of the books without a route
AREAS = {a["t"] for a in json.load(open("progtool/areas.json"))["areas"]}
NIVELES = ("calificacion", "area", "grado", "especialidad")
bad, avisos = [], []
sys.setrecursionlimit(10000)


def sccs(edges):
    index, low, stack, on, out, n = {}, {}, [], set(), [], [0]
    def visit(v):
        index[v] = low[v] = n[0]; n[0] += 1; stack.append(v); on.add(v)
        for w in edges.get(v, []):
            if w not in index: visit(w); low[v] = min(low[v], low[w])
            elif w in on: low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop(); on.discard(w); comp.append(w)
                if w == v: break
            if len(comp) > 1: out.append(sorted(comp))
    for v in list(edges):
        if v not in index: visit(v)
    return out


# ---- the materias, from their files
exists = lambda k: (k.startswith("l:") and k[2:] in CATALOGO) or (k.startswith("t:") and k[2:] in TRAMOS)
PM, ROLE = {}, {}
files = {f[:-5] for f in os.listdir("progtool/materias") if f.endswith(".json")}
orden = BASE.get("orden", [])
for i in orden:
    if i not in files: bad.append(f"base.json: el orden nombra la materia {i}, que no tiene archivo")
if len(set(orden)) != len(orden): bad.append("base.json: el orden repite una materia")
for m in MS:
    mid, w = m.get("id"), f"materia {m.get('id')}"
    if mid != m.get("_archivo"): bad.append(f"materias/{m.get('_archivo')}.json: su id es {mid}")
    if mid not in orden: bad.append(f"{w}: no está en el orden de progtool/base.json")
    if not m.get("camino"): bad.append(f"{w}: no tiene camino")
    if m.get("area") not in AREAS: bad.append(f"{w}: el área {m.get('area')!r} no es de las rutas")
    if m.get("nivel") not in NIVELES: bad.append(f"{w}: nivel {m.get('nivel')!r}")
    for k, role in materia_pieces(m):
        if not exists(k): bad.append(f"{w}: {role} nombra {k}, que no existe"); continue
        if k in PM: bad.append(f"{k} está en dos lugares: {PM[k]} ({ROLE[k]}) y {mid} ({role})"); continue
        PM[k], ROLE[k] = mid, role
for lid in CATALOGO:
    if "l:" + lid not in PM: bad.append(f"l:{lid} no está en ninguna materia")
for tid in TRAMOS:
    if "t:" + tid not in PM: bad.append(f"t:{tid} no está en ninguna materia")

# ---- what the generator computed: the graph, the stages, the levels
G = B["grafo"]
isusa = lambda e: e[1] == "fuerte" and (len(e) == 2 or e[2] == "libro")
ROWS = {"t:" + r["id"]: r for p in B["rutas"] + B.get("sin_ruta", []) for r in p["tramos"]}
EQ = {"e:" + e["id"]: e for e in B["equivalencias"]}
BM = {m["id"]: m for m in B["materias"]}
for m in MS:
    mid, w = m["id"], f"materia {m['id']}"
    bm = BM.get(mid) or {}
    if bm.get("etapa") not in ("G", "P1", "P2"): bad.append(f"{w}: etapa {bm.get('etapa')!r}")
    et = {ROWS[k].get("etapa") for k in m.get("camino") or [] if k in ROWS}
    if {"P1", "P2"} <= et: bad.append(f"{w}: su camino mezcla tramos P1 y P2")
    fi = B.get("fichas", {}).get(mid) or {}
    if not (isinstance(fi.get("nivel_por"), str) and fi["nivel_por"].strip()): bad.append(f"{w}: el generador no dice por qué es de su nivel (nivel_por)")
    cam = set(m.get("camino") or [])
    for i, a in enumerate(m.get("alternativas") or []):
        A, wa = set(a.get("piezas") or []), f"{w}, alternativa {i + 1}"
        if not A: bad.append(f"{wa}: está vacía"); continue
        if A <= cam: bad.append(f"{wa}: está dentro del camino")
        elif cam <= A: bad.append(f"{wa}: tiene todo el camino")
        seen, todo = set(), list(A)
        while todo:
            x = todo.pop()
            for e in G.get(x, []):
                if isusa(e) and e[0] in cam - A and e[0] not in seen: seen.add(e[0]); todo.append(e[0])
        if seen: bad.append(f"{wa}: usa piezas del camino que reemplaza: {', '.join(sorted(seen))}")


# ---- the syllabus and the exams: the programs of each topic are the ones that take the materia
X = json.load(open("progtool/examenes.json"))
PROGRAMAS = {p["id"]: p for p in X.get("programas", [])}
for m in MS:
    mid, w = m["id"], f"materia {m['id']}"
    out = avisos if m.get("provisorio") else bad
    marcas = {p: v["marca"] for p, v in ((p, (q.get("materias") or {}).get(mid)) for p, q in PROGRAMAS.items()) if v}
    temas = [x for x in m.get("temario") or [] if isinstance(x, dict)]
    nombrados = {p for x in temas for p in x.get("programas") or []}
    for x in temas:
        for p in x.get("programas") or []:
            if p not in PROGRAMAS: out.append(f"{w}: el tema «{x.get('t')}» nombra {p!r}, que no es un programa de examenes.json")
            elif p not in marcas: out.append(f"{w}: el tema «{x.get('t')}» nombra {p} ({PROGRAMAS[p]['t']}), que no la toma")
            elif marcas[p] == "supone": avisos.append(f"{w}: el tema «{x.get('t')}» nombra {p} ({PROGRAMAS[p]['t']}), que la da por sabida")
    for p, v in marcas.items():
        if isinstance(v, (int, float)) and p not in nombrados:
            out.append(f"{w}: {PROGRAMAS[p]['t']} la toma (marca {v:g}) y ningún tema de su temario lo nombra")
prov = sum(1 for m in MS if m.get("provisorio"))


def materias_of(z):
    if z.startswith("m:"): return {z[2:].split("@")[0]}  # the beginning of a materia's path («m:<id>@<piece>») asks for it too
    if z.startswith("e:"):  # an equivalence asks for a materia only when all its forms are in it
        ms = {PM.get(k) for f in EQ[z]["formas"] for k in f["piezas"]}
        return ms if len(ms) == 1 else set()
    return {PM[z]} if z in PM else set()


medges, mwhy = {}, {}
for m in MS:
    for k in list(m.get("camino") or []) + [x for a in m.get("alternativas") or [] for x in a.get("piezas") or []]:
        for e in G.get(k, []):
            if not isusa(e): continue
            for t in materias_of(e[0]) - {m["id"]}:
                medges.setdefault(m["id"], set()).add(t); mwhy.setdefault((m["id"], t), f"{k} usa {e[0]}")
for c in sccs({k: sorted(v) for k, v in medges.items()}):
    bad.append("materias que se piden en círculo: " + " → ".join(c) + " (" + "; ".join(mwhy[(a, b)] for a in c for b in c if (a, b) in mwhy) + ")")

# ---- the requirements and the order of the routes (what check/ciclos.py did)
GG = {k: [(z, w) for z, w, *r in v] for k, v in G.items()}
CERO = B["cero"]["k"]
OPTIONS = {"m:" + m["id"]: [list(m["camino"])] + [list(a["piezas"]) for a in m.get("alternativas", [])] for m in B["materias"]}
OPTIONS.update({"e:" + e["id"]: [list(f["piezas"]) for f in e["formas"]] for e in B["equivalencias"]})
OPTIONS.update(B.get("hasta", {}))  # the beginning of a materia's path, {"m", "hasta"}: each form cut after the piece
expand = lambda z: [y for o in OPTIONS[z] for y in o] if z in OPTIONS else [z]
PG = {"l:" + lid: {(b, i) for b, x, y in d.get("pg", []) for i in range(x, y + 1)} for lid, d in B["lecturas"].items()}
PG.update({"t:" + r["id"]: {(r["book"], i) for i in range(r["a"], r["b"] + 1)} if r.get("a") else set() for p in B["rutas"] + B.get("sin_ruta", []) for r in p["tramos"]})
pages = lambda k: PG.get(k, set())
for c in sccs({k: [y for z, w in v if w in ("fuerte", "puntual") for y in expand(z)] for k, v in GG.items()}):
    bad.append("requisitos en círculo: " + " → ".join(c))
strong = {k: [z for z, w in v if w == "fuerte"] for k, v in GG.items()}
route_edges = {}
for p in B["rutas"]:
    pid = p["id"]
    pos = {s["k"]: i for i, s in enumerate(p["pasos"])}
    for k, i in pos.items():
        for z in strong.get(k, []):
            if z in OPTIONS:  # a way through the materia or the equivalence that the route reads as its own steps goes before
                ways = [o for o in OPTIONS[z] if all(y in pos for y in o)]
                if ways and not any(all(pos[y] < i for y in o) for o in ways): bad.append(f"{pid}: el paso {k} va antes de su {z}")
            elif z in pos and pos[z] > i: bad.append(f"{pid}: el paso {k} va antes de {z}, que requiere")
    for o in p.get("orden", []):
        a, z = "l:" + o["antes"], "l:" + o["despues"]
        if a in pos and z in pos and pos[a] > pos[z]: bad.append(f"{pid}: el orden de la ruta pide {o['antes']} antes de {o['despues']}")
    seen, read = set(), set()  # the steps so far, and the pages of the required ones
    there = lambda z: z in seen or (bool(pages(z)) and pages(z) <= read)
    for st in p["camino"]:
        k = st["k"]
        missing = [z for z in strong.get(k, []) if z != CERO and (not any(all(map(there, o)) for o in OPTIONS[z]) if z in OPTIONS else not there(z))]
        if missing and not st.get("opt") and st.get("tipo") not in ("repaso", "consulta"): bad.append(f"{pid}: en el camino desde cero, {k} va antes de {', '.join(missing)}")
        seen.add(k)
        if not st.get("opt"): read |= pages(k)
    route_edges[pid] = list(p["resumen"]["rutas"]["fuerte"])
for c in sccs(route_edges): bad.append("rutas que se piden en círculo: " + " → ".join(c))

by_role = {}
for r in ROLE.values(): by_role[r] = by_role.get(r, 0) + 1
print("\n".join(bad) if bad else "sin problemas")
if avisos:
    print(f"aviso: {len(avisos)} desacuerdos entre los temarios y los exámenes, {prov} materias provisorias (solo avisan); los primeros:")
    for a in avisos[:8]: print("aviso:", a)
print(f"{len(MS)} materias, {len(PM)} piezas ({', '.join(f'{r}: {n}' for r, n in sorted(by_role.items()))}); "
      f"{sum(len(v) for v in medges.values())} dependencias entre materias, {sum(len(v) for v in route_edges.values())} entre rutas; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
