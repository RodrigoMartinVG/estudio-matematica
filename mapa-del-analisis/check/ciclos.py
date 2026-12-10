"""Cycles and order (model v3, DISENO-MODELO-V3.md, section 6; run after build_programs.py):
- the requirements, fuerte and puntual, form no cycle (a piece never needs, or consults, something that needs it);
- each route's steps (`pasos`) respect them: a step comes after the steps of the route it requires as fuerte, and after
  what the route's `orden` puts before it;
- each route's path from scratch (`camino`) respects every fuerte requirement: what a step needs comes before it, or
  its pages are all in earlier steps (the page rule: the generator does not show a piece of the base or of another
  route again when earlier steps read all its pages);
- the graph of routes that comes out of the pieces (a route needs a piece whose home is another route) has no cycle.
A requirement to a materia («m:<id>») is met by its path or by any of its alternatives, and one to an equivalence
(«e:<id>») by any of its forms: for cycles it counts as needing every piece of every way through it, and in an order it
is met when one way is complete before the step. A step of the path marked as review or only consulted (model v4, stage
A) does not bring its requirements, so they need not come before it."""
import json, sys

B = json.load(open(".build/programs.json"))
G = {k: [(z, w) for z, w, *r in v] for k, v in B["grafo"].items()}
CERO = B["cero"]["k"]
OPTIONS = {"m:" + m["id"]: [list(m["camino"])] + [list(a["piezas"]) for a in m.get("alternativas", [])] for m in B["materias"]}
OPTIONS.update({"e:" + e["id"]: [list(f["piezas"]) for f in e["formas"]] for e in B["equivalencias"]})
expand = lambda z: [y for o in OPTIONS[z] for y in o] if z in OPTIONS else [z]
PG = {"l:" + lid: {(b, i) for b, x, y in d.get("pg", []) for i in range(x, y + 1)} for lid, d in B["lecturas"].items()}
PG.update({"t:" + r["id"]: {(r["book"], i) for i in range(r["a"], r["b"] + 1)} if r.get("a") else set() for p in B["rutas"] for r in p["tramos"]})
pages = lambda k: PG.get(k, set())
bad = []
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


for c in sccs({k: [y for z, w in v if w in ("fuerte", "puntual") for y in expand(z)] for k, v in G.items()}):
    bad.append("requisitos en círculo: " + " → ".join(c))
strong = {k: [z for z, w in v if w == "fuerte"] for k, v in G.items()}
casa = {"l:" + lid: d.get("casa", "") for lid, d in B["lecturas"].items()}
for p in B["rutas"]:
    for r in p["tramos"]: casa["t:" + r["id"]] = "ruta:" + p["id"]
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
    route_edges[pid] = sorted({casa[k][5:] for k in p["cierre"] if casa.get(k, "").startswith("ruta:") and casa[k][5:] != pid})
for c in sccs(route_edges): bad.append("rutas que se piden en círculo: " + " → ".join(c))
print("\n".join(bad) if bad else "sin problemas")
print(f"piezas con requisitos: {len(G)}; rutas: {len(B['rutas'])}, {sum(len(v) for v in route_edges.values())} dependencias entre rutas; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
