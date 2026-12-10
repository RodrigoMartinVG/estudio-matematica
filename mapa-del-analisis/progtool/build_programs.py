"""Generator of the v3 model (DISENO-MODELO-V3.md, section 3): reads the catalog of readings (progtool/lecturas/), the
routes (progtool/programs/) and the materias (progtool/materias.json), and writes .build/programs.json (everything,
for the checks; not in Git) and site/data/ (what the page loads, in Git).

Everything comes from one graph. Its nodes are the pieces, readings («l:<id>») and goal tramos («t:<id>»); its edges are
what each piece requires (`requiere`, with its weight) and the rule of the goal books: a tramo requires the tramo before it
in the same book (marked «libro»), unless it says `sin_anterior` (with the reason): the exception for a tramo that a
materia of the base reads without the chapters before it, whose real uses of them are written in its `requiere`. A fuerte edge brings what its piece requires as fuerte; a puntual or opt edge brings
nothing. «Lenguaje y demostración» (CERO) never enters a cost or a closure: the page adds it only if the reader says they
do not write proofs yet (one rule, section 3 of the design).

Output (.build/programs.json; site/data/ splits it, see the end of the file):
- `lecturas`: {id: reading, with its readings resolved to PDF pages (and the `ref` of its exam problems, where each one is
  proved), `paginas`, `horas`, `exigencia`, `pg` (the pages of its main reading, [[book, a, b]]) and `en` (the routes that
  list it as a unit)};
- `rutas`: [route]: the spec, with `tramos` resolved (each with `hasta`, the route's required units in its closure, and
  its `lado` and the `ref` of its exam problems with pages),
  and, computed: `pasos` (its own units and tramos in order),
  `camino` (everything it needs from scratch, in order, each step marked as the route's, the base's or another
  route's), `costo`, `cierre` (the pieces it needs, for adding routes up in «Mi plan»), `resumen` (the materias and the
  routes it asks for, fuerte and puntual, with the hours it brings from each route and from the rest of the base, which
  add up to horas_desde_cero with its own), `completa` (where it completes a materia of the base, in each of the page's
  three lists), `arranque`, `etapa` and `saltos`;
- `materias`: [materia], with `camino` (ordered by the graph), `costo`, `fuera` (what its path needs that is in no
  materia's path) and `costo_real` (its path with that), `rutas` (the routes that ask for it, computed), `alternativas`
  with their cost and `problemas` (how many exam problems its pieces have);
- `grafo`: {piece: [[piece it requires, weight] or [..., "fuerte", "libro"]]};
- `base` (intro, explanations, sources and the suggested ways through the core, `recorridos`), `mapa` (the dependency
  map: readings and goals, with their layout), `areas`, `pending` and `cero`;
- `renombres`: the tables that carry the marks of renamed tramos over to their new keys (section 7b).
indice.json also carries `referencia`, the reference bibliography of progtool/referencia.json, which this file also
writes into README.md, between its two marks, and `problemas`, the figures of «Acerca de» on the exam problems.
"""
import heapq, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from books import resolve, BOOKS, SOLUCIONES, _find, _end, _text, MID_CACHE, MID_SEEN, _MID_FILE
from catalogo import CATALOGO, load_routes, load_materias, load_equivalencias
from ubicacion import locate  # chapters or sections a reading covers, read from the book's table of contents
from impresas import printed as printed_page  # printed page numbers from the PDF pages

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, ".build", "programs.json")  # not in Git: the page never loads it
DATA = os.path.join(ROOT, "site", "data")  # what the page loads, in Git
ETAPAS = ["G", "P1", "P2"]
W_RANK = {"opt": 0, "puntual": 1, "fuerte": 2}
# The type of a requirement (model v4, stage A): `usa`, the piece needs a result of the other (the minimum cost follows
# it); `madurez`, it is advisable to read the other before, but the piece develops what it uses (only the advised cost);
# `consulta`, the book says to keep the other at hand, not to read it before (no cost; its weight is never fuerte).
TIPOS = ("usa", "madurez", "consulta")
USA, USA_MAD = ("usa",), ("usa", "madurez")
CERO = "l:lenguaje-y-demostracion"
# Estimated study time: PDF pages per hour, exercises included, by how demanding the book is (progtool/libros, `exigencia`).
PAGINAS_POR_HORA = {"guiada": 2.5, "estandar": 1.5, "densa": 1.0}
problems = []


def fail(msg):
    problems.append(msg)


def rate(exig):
    return 1 / PAGINAS_POR_HORA.get(exig or "estandar", 1.5)


def book_rate(bk):
    return rate(BOOKS[bk].get("exigencia")) if bk in BOOKS else rate(None)


# ---------- 1. The pieces, with their pages ----------

def _pp(bk, a, b):
    """The printed pages (`pa`, `pb`) of PDF pages a–b of a book, when progtool/impresas.py could read them."""
    B = BOOKS.get(bk)
    if not B or B["printed"] or not B.get("impresas") or not a: return {}
    pa, pb = printed_page(B["impresas"], a), printed_page(B["impresas"], b)
    return {"pa": pa, "pb": pb} if pa and pb and pb >= pa else {}


def _resolve(r):
    """A reading with its PDF pages, its printed pages when known (`pa`, `pb`) and, when the table of contents numbers
    it, its location (`ubic`)."""
    out = resolve(r); loc = locate(r)
    if loc: out["ubic"] = loc
    out.update(_pp(r.get("book"), out.get("a"), out.get("b")))
    return out


REF_KEYS = {"book", "first", "last", "scope", "label"}


def _control(cs, where):
    """The exam problems of a piece (`control`), each with the place where it is proved (`ref`, written like a reading at
    the side: {book, first, last?, label}) resolved to pages, as `lado` is: the book, its location and its pages."""
    out = []
    for c in cs:
        if isinstance(c, dict) and "ref" in c:
            f = c["ref"]
            if not (isinstance(f, dict) and f.get("book") in BOOKS and f.get("first") and isinstance(f.get("label"), str) and f["label"].strip()) or set(f) - REF_KEYS:
                fail(f"{where}, «{c.get('t')}»: «ref» es {{book, first, last?, label}}, con un libro registrado"); out.append(c); continue
            try: c = {**c, "ref": _resolve(f)}
            except ValueError as e: fail(f"{where}, «{c.get('t')}»: «ref»: {e}")
        out.append(c)
    return out


PAGES = {}  # piece -> {(book code, page): hours per page}
LEC = {}
for lid, d in CATALOGO.items():
    x = dict(d)
    for key in ("main", "comp", "optr", "alt"):
        if key in d: x[key] = [_resolve(r) for r in d[key]]
    if d.get("control"): x["control"] = _control(d["control"], f"lectura {lid}")
    pg, pages = [], {}
    for r, rr in zip(d.get("main", []), x.get("main", [])):
        if r.get("book") in BOOKS and rr.get("a"):
            pg.append([r["book"], rr["a"], rr["b"]])
            pages.update({(r["book"], i): book_rate(r["book"]) for i in range(rr["a"], rr["b"] + 1)})
    PAGES["l:" + lid] = pages
    x["pg"] = pg
    x["paginas"] = len(pages)
    x["horas"] = round(math.fsum(sorted(pages.values())), 1)
    x["exigencia"] = next((rr.get("exigencia") for rr in x.get("main", []) if rr.get("exigencia")), None)
    x["en"] = []
    LEC[lid] = x

SPECS = load_routes()
ROW = {}  # tramo id -> (route id, index)
ROUTES = []
for pid, spec in sorted(SPECS.items(), key=lambda kv: kv[1].get("order", 99)):
    if spec.get("entrada", True) is not True: fail(f"{pid}: entrada solo puede ser true")
    dv = spec.get("divulga")  # the plain-language description: a few short paragraphs
    if dv is not None and not (isinstance(dv, list) and dv and all(isinstance(x, str) and x.strip() for x in dv) and sum(map(len, dv)) <= 1400):
        fail(f"{pid}: divulga son párrafos de texto, 1.400 caracteres en total como mucho")
    p = {k: v for k, v in spec.items() if k not in ("units", "next")}
    p["units"] = [dict(u) for u in spec.get("units", [])]
    for u in p["units"]:
        if u["lectura"] not in LEC: fail(f"{pid}: la unidad {u['lectura']} no está en el catálogo"); continue
        LEC[u["lectura"]]["en"].append(pid)
    nx = spec.get("next") or {}
    rows = []
    for row in nx.get("rows", []):
        bk = row.get("book", nx.get("book"))
        if bk in BOOKS and row.get("first"):
            i = _find(bk, row["first"]); j = _find(bk, row["last"]) if row.get("last") else i
            a, b = BOOKS[bk]["es"][i]["page"] + 1, _end(bk, j)
            bname, flags = BOOKS[bk]["name"], {k: True for k in ("printed", "buy") if BOOKS[bk].get(k)}
            if (loc := locate(dict(row, book=bk))): flags["ubic"] = loc
            flags.update(_pp(bk, a, b))
            flags.update({k: BOOKS[bk][k] for k in ("ed", "anio", "ed_posterior", "ed_posterior_nota", "libre", "exigencia", "soluciones", "soluciones_url") if BOOKS[bk].get(k)})
            if "soluciones" in row:  # the goal has solutions only for some chapters: this tramo says its own
                if row["soluciones"] not in SOLUCIONES: fail(f"{pid} {row['id']}: soluciones «{row['soluciones']}» no es una de {SOLUCIONES}")
                flags["soluciones"] = row["soluciones"]
                if row["soluciones"] == "ninguna": flags.pop("soluciones_url", None)
        else:  # a goal book not in the folder yet and without a known table of contents: no pages
            a = b = None
            bname, flags = row.get("book_name", bk), {"buy": True}
        r = {"num": row["num"], "name": row["name"], "id": row["id"], "a": a, "b": b, "book": bk, "bname": bname, **flags,
             **{k: row[k] for k in ("needs", "side", "ej", "etapa", "trata", "temas", "clave", "aprender", "note", "control", "requiere", "sin_anterior") if row.get(k)}}
        if row.get("lado"):  # readings at the side, with pages: the support in a jump of exigencia (see `saltos`)
            r["lado"] = [_resolve(x) for x in row["lado"]]
        if row.get("control"): r["control"] = _control(row["control"], f"{pid} {row['num']}")
        pages = {(bk, i): book_rate(bk) for i in range(a, b + 1)} if a else {}
        r["horas"] = round(math.fsum(sorted(pages.values())), 1)
        PAGES["t:" + row["id"]] = pages
        if row["id"] in ROW: fail(f"{pid}: el tramo {row['id']} ya está en {ROW[row['id']][0]}")
        ROW[row["id"]] = (pid, len(rows))
        rows.append(r)
    if nx:
        p["next"] = {"title": nx.get("title"), "book": nx.get("book")}
    p["tramos"] = rows
    st = sorted({r["etapa"] for r in rows if r.get("etapa")}, key=ETAPAS.index)
    if st: p["etapa"] = {"desde": st[0], "hasta": st[-1]}
    ROUTES.append(p)
BY_ID = {p["id"]: p for p in ROUTES}

MAT = load_materias()
MATERIAS = MAT["materias"]
MAT_BY_ID = {m["id"]: m for m in MATERIAS}


def piece_exists(k):
    return (k.startswith("l:") and k[2:] in LEC) or (k.startswith("t:") and k[2:] in ROW)


def ref_key(o):
    return ("l:" + o["l"]) if "l" in o else ("t:" + o["t"]) if "t" in o else ("m:" + o["m"]) if "m" in o else ("e:" + o["e"])


# A requirement can name a materia («m:<id>»): it is met by the materia's path or by any of its alternatives («vale
# igual»), so that what the base already declares equivalent is not counted twice (DISENO-MODELO-V3.md, section 2).
_ks = lambda v: ["l:" + x for x in v.get("lecturas", [])] + ["t:" + x for x in v.get("tramos", [])]
OPTIONS = {"m:" + m["id"]: [_ks(m["camino"])] + [_ks(a) for a in m.get("alternativas", [])] for m in MATERIAS}
# An equivalence («e:<id>», progtool/equivalencias.json) is met the same way, by any of its forms: two or more readings of
# one topic at one level (model v4, stage A). Only its forms, never a whole materia: asking for Lee 2–4 does not bring
# Munkres §§30–38.
EQUIV = load_equivalencias()["equivalencias"]
EQ_BY_ID = {}
for e in EQUIV:
    if e.get("id") in EQ_BY_ID: fail(f"equivalencias.json: {e.get('id')} está dos veces")
    EQ_BY_ID[e.get("id")] = e
    if not (isinstance(e.get("t"), str) and e["t"].strip() and isinstance(e.get("por"), str) and e["por"].strip()): fail(f"equivalencias.json, {e.get('id')}: falta el título o el motivo")
    forms = e.get("formas") or []
    if len(forms) < 2: fail(f"equivalencias.json, {e.get('id')}: una equivalencia tiene al menos dos formas")
    for fo in forms:
        if not _ks(fo) or not (isinstance(fo.get("t"), str) and fo["t"].strip()): fail(f"equivalencias.json, {e.get('id')}: cada forma tiene nombre y piezas")
        for k in _ks(fo):
            if not piece_exists(k): fail(f"equivalencias.json, {e.get('id')}: {k} no existe")
    OPTIONS["e:" + e["id"]] = [_ks(fo) for fo in forms]
isOpt = lambda z: z[:2] in ("m:", "e:")  # a requirement met by one of several ways: a materia or an equivalence


# ---------- 2. The graph ----------

GRAFO = {}  # piece -> [(piece it requires, weight, por, libro, tipo)]
_edge = lambda o: (ref_key(o), o.get("w"), o.get("por"), False, o.get("tipo", "usa"))
for lid, d in CATALOGO.items():
    GRAFO["l:" + lid] = [_edge(o) for o in d.get("requiere", [])]
for p in ROUTES:
    last = {}  # book -> previous tramo of that book in this goal
    for r in p["tramos"]:
        k = "t:" + r["id"]
        GRAFO[k] = [_edge(o) for o in r.get("requiere", [])]
        # The exception (`sin_anterior`, with the reason): a tramo that does not need the tramo before it. A materia of the
        # base reads it without the chapters before it, or the author's diagram or the `needs` say what it rests on
        # instead (MIRA 10 after MIRA 8), or what it uses of them is an equivalence (Munkres 30 after Lee 2–4 or Munkres
        # 12–29). What it does use is in its `requiere`, like any requirement.
        if "sin_anterior" in r and not (isinstance(r["sin_anterior"], str) and r["sin_anterior"].strip()): fail(f"{k}: «sin_anterior» tiene que decir por qué")
        if r["book"] in last and not r.get("sin_anterior"): GRAFO[k].append(("t:" + last[r["book"]], "fuerte", None, True, "usa"))
        elif r.get("sin_anterior") and r["book"] not in last: fail(f"{k}: «sin_anterior», pero no tiene tramo anterior en su libro")
        last[r["book"]] = r["id"]
for k, edges in GRAFO.items():
    for z, w, por, _, t in edges:
        if w not in W_RANK: fail(f"{k} pide {z} sin peso válido ({w})")
        if not (piece_exists(z) or z in OPTIONS): fail(f"{k} pide {z}, que no existe")
        if z == k: fail(f"{k} se pide a sí misma")
        if t not in TIPOS: fail(f"{k} pide {z} con un tipo que no es {', '.join(TIPOS)} ({t})")
        if t != "usa" and not (isinstance(por, str) and por.strip()): fail(f"{k} pide {z} como {t}: tiene que decir por qué («por»)")
        if t == "consulta" and w == "fuerte": fail(f"{k} pide {z} como consulta: lo que solo se consulta no es fuerte")


def adjacency(follow):
    """What each piece requires along the edges `follow(w, tipo)` accepts: pieces (`strong`) and requirements met by one
    of several ways, materias and equivalences (`mreq`)."""
    return ({k: [z for z, w, _, _, t in v if follow(w, t) and not isOpt(z)] for k, v in GRAFO.items()},
            {k: [z for z, w, _, _, t in v if follow(w, t) and isOpt(z)] for k, v in GRAFO.items()})


# The edges each computation follows: fuerte of type `usa` (the minimum), fuerte of type `usa` or `madurez` (the advised
# cost, and the order of every list), and, to tell a route's own content from what its pieces only use, also what they
# consult (`ref`).
ADJ = {USA: adjacency(lambda w, t: w == "fuerte" and t == "usa"), USA_MAD: adjacency(lambda w, t: w == "fuerte" and t in USA_MAD),
       "ref": adjacency(lambda w, t: (w == "fuerte" and t in USA_MAD) or t == "consulta")}
STRONG, MREQ = ADJ[USA_MAD]


def pick_option(m, there, prefer=()):
    """Which pieces a requirement to materia m brings, given the pieces `there`: none when a way through it is complete;
    the way that `prefer` (a route's own pieces) completes, if any; the path when no way is started; else the way that
    adds fewest pages (the path on a tie)."""
    ops = OPTIONS[m]
    if any(set(o) <= there for o in ops): return []
    for o in ops:
        if set(o) <= there | set(prefer): return [z for z in o if z not in there]
    if not any(set(o) & there for o in ops): return [z for z in ops[0] if z not in there]
    have = {pg for x in there for pg in PAGES.get(x, {})}
    new = lambda o: len({pg for x in o if x not in there for pg in PAGES.get(x, {})} - have)
    best = min(range(len(ops)), key=lambda i: (new(ops[i]), i))
    return [z for z in ops[best] if z not in there]


def closure(starts, have=(), prefer=(), tipos=USA_MAD, skip=False):
    """The pieces `starts` need, themselves included, following fuerte edges of the types `tipos` (by default `usa` and
    `madurez`, the order of the lists; `USA` for the minimum, "ref" also through what is consulted). Unit 0 stays out. A
    requirement to a materia or an equivalence brings the way `pick_option` chooses: what is gathered and what is in
    `have` (what an earlier step already placed) count as there, and `prefer` (the route's own pieces) is the way to
    take when it completes one. With `skip`, what is in `have` is not walked either: its requirements are met already
    (a step of a plan), or it is review and does not bring its own."""
    strong, mreq_ = ADJ[tipos]
    have, seen, todo, mreq = set(have), set(), list(starts), []
    while True:
        while todo:
            x = todo.pop()
            if x in seen or (skip and x in have): continue
            seen.add(x); todo += strong.get(x, [])
            mreq += [m for m in mreq_.get(x, []) if m not in mreq]
        for m in mreq: todo += pick_option(m, seen | have, prefer)
        if not todo: break
    seen.discard(CERO)
    return seen


def strong_cycles():
    """Cycles of fuerte edges, as lists of pieces (Tarjan's strongly connected components with more than one node)."""
    index, low, stack, on, out, n = {}, {}, [], set(), [], [0]
    sys.setrecursionlimit(10000)
    def visit(v):
        index[v] = low[v] = n[0]; n[0] += 1; stack.append(v); on.add(v)
        for w in STRONG.get(v, []) + [z for m in MREQ.get(v, []) for o in OPTIONS[m] for z in o]:
            if w not in index: visit(w); low[v] = min(low[v], low[w])
            elif w in on: low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop(); on.discard(w); comp.append(w)
                if w == v: break
            if len(comp) > 1: out.append(sorted(comp))
    for v in GRAFO:
        if v not in index: visit(v)
    return out


for c in strong_cycles(): fail("requisitos fuertes en círculo: " + " → ".join(c))
if problems:
    for x in problems: print("problema:", x)
    sys.exit(1)


def pages_of(keys):
    out = {}
    for k in keys: out.update(PAGES.get(k, {}))
    return out


def cost(keys):
    m = pages_of(keys)
    return len(m), round(math.fsum(sorted(m.values())))  # an exact sum: the order of the sets cannot move the rounding


def split_hours(groups, fixed=0):
    """The hours of each group of pieces, each page once, in the first group that reads it, as whole numbers that add up
    to the cost of all of them (the hours of `cost`): the first `fixed` groups rounded on their own, as `cost` would,
    and the others by largest remainder, so that none is more than an hour away from its exact hours."""
    seen, ex = {}, []
    for keys in groups:
        new = {}
        for k in sorted(keys): new.update({pg: h for pg, h in PAGES.get(k, {}).items() if pg not in seen})
        seen.update(new); ex.append(math.fsum(sorted(new.values())))
    head, rest = [round(x) for x in ex[:fixed]], ex[fixed:]
    out = [math.floor(x) for x in rest]
    left = round(math.fsum(sorted(seen.values()))) - sum(head) - sum(out)
    by_rem = sorted(range(len(rest)), key=lambda i: (out[i] - rest[i], i))  # largest remainder first
    for i in (by_rem[:left] if left >= 0 else [j for j in reversed(by_rem) if out[j] > 0][:-left]): out[i] += 1 if left >= 0 else -1
    return head + out


# Where each piece belongs: its home (casa) and, if a materia names it, that materia. A tramo's home is its route.
def casa(k):
    if k.startswith("l:"): return LEC[k[2:]].get("casa", "")
    return "ruta:" + ROW[k[2:]][0]


MAT_OF = {}  # piece -> the materia whose path, first pass or optionals name it
for m in MATERIAS:
    for key in ("camino", "primera_vuelta", "opcionales"):
        v = m.get(key) or []
        keys = (["l:" + x for x in v.get("lecturas", [])] + ["t:" + x for x in v.get("tramos", [])]) if isinstance(v, dict) else ["l:" + x for x in v]
        for k in keys:
            if not piece_exists(k): fail(f"materias.json, {m['id']}: {key} nombra {k}, que no existe")
            MAT_OF.setdefault(k, m["id"])
    for a in m.get("alternativas", []):
        for k in ["l:" + x for x in a.get("lecturas", [])] + ["t:" + x for x in a.get("tramos", [])]:
            if not piece_exists(k): fail(f"materias.json, {m['id']}: una alternativa nombra {k}, que no existe")
for lid, d in LEC.items():
    c = d.get("casa", "")
    if c.startswith("materia:") and c[8:] not in MAT_BY_ID: fail(f"{lid}: su casa es {c}, que no existe")
    elif c.startswith("ruta:") and c[5:] not in BY_ID: fail(f"{lid}: su casa es {c}, que no existe")
    elif not c.startswith(("materia:", "ruta:")): fail(f"{lid}: no tiene casa")
    for t in (d.get("lee_tramos") or {}).get("tramos", []):
        if t not in ROW: fail(f"{lid}: lee_tramos nombra {t}, que no existe")


# ---------- 3. Each route ----------

def own(p):
    """The route's own required pieces: its required units and its whole goal."""
    return {"l:" + u["lectura"] for u in p["units"] if not u.get("opt")} | {"t:" + r["id"] for r in p["tramos"]}


def phase_of(p):
    """Column of each unit in the phase grid (its cells name their readings in `l`); a unit not in the grid goes with
    the unit before it."""
    col = {}
    for lane in (p.get("phases") or {}).get("lanes", []):
        for c, cell in enumerate(lane.get("cells", [])):
            for L in (cell or {}).get("l", []): col.setdefault(L, c)
    out, last = {}, 0
    for u in p["units"]:
        last = out[u["lectura"]] = col.get(u["lectura"], last)
    return out


def pasos(p):
    """The route's own steps, as on the page: its units in phase order, and each goal tramo, in the book's order, as soon
    as the required units in its closure are done. A unit waits for the units and tramos it requires and for the
    route's `orden`. An optional unit that a tramo names (in its `requiere` or as a link in its `needs`, as the old
    «unidad N») goes right before that tramo; the other optional units go in their place and block nothing. So does a
    required unit that a tramo only consults (model v4): it stays where it was, before the first tramo that consults it."""
    units = p["units"]; L = [u["lectura"] for u in units]
    opt = {u["lectura"] for u in units if u.get("opt")}
    req = set(L) - opt
    ph = phase_of(p); pos = {x: i for i, x in enumerate(L)}
    rows = p["tramos"]; rid = ["t:" + r["id"] for r in rows]
    cl = {x: closure(["l:" + x], prefer=own(p)) for x in L}
    wait_u = {x: {y for y in L if y != x and "l:" + y in cl[x] and y not in opt} for x in L}
    wait_t = {x: {k for k in cl[x] if k in rid} for x in L}
    for o in p.get("orden", []):
        if o["antes"] in pos and o["despues"] in pos: wait_u[o["despues"]].add(o["antes"])
        else: fail(f"{p['id']}: orden nombra {o['antes']} → {o['despues']}, que no son unidades de la ruta")
    upto = [req & {k[2:] for k in closure([t], prefer=own(p)) if k.startswith("l:")} for t in rid]
    named = [(({o["l"] for o in r.get("requiere", []) if "l" in o} | set(re.findall(r"\[\[l:([^\]|]+)", r.get("needs", "")))) & opt)
             | {o["l"] for o in r.get("requiere", []) if "l" in o and o.get("tipo") == "consulta" and o["l"] in req} for r in rows]
    out, have, placed, k = [], set(), set(), 0
    def flush():
        nonlocal k
        while k < len(rows) and upto[k] <= have:
            for x in sorted(named[k] - placed, key=pos.get):
                if wait_u[x] <= have | placed and wait_t[x] <= set(rid[:k]):
                    out.append({"k": "l:" + x, **({"opt": True} if x in opt else {})}); placed.add(x)
                    if x not in opt: have.add(x)
            out.append({"k": rid[k]}); k += 1
    flush()
    left = list(L)
    while left:
        ready = [x for x in left if x not in placed and wait_u[x] <= have | placed and wait_t[x] <= set(rid[:k])]
        if not ready:
            left = [x for x in left if x not in placed]
            if left: fail(f"{p['id']}: las unidades {left} esperan algo que no llega (requisitos en círculo)")
            break
        x = min(ready, key=lambda y: (ph[y], pos[y]))
        left.remove(x)
        out.append({"k": "l:" + x, **({"opt": True} if x in opt else {})})
        if x in opt: placed.add(x)
        else: have.add(x)
        flush()
        left = [y for y in left if y not in placed]
    out += [{"k": t} for t in rid[k:]]
    return out, upto


MAT_POS = {}  # piece -> (materia order, position in its path): how pieces of the base are ordered among themselves
for i, m in enumerate(MATERIAS):
    v = m["camino"]
    for j, k in enumerate(["l:" + x for x in v.get("lecturas", [])] + ["t:" + x for x in v.get("tramos", [])]):
        MAT_POS.setdefault(k, (i, j))


def topo(keys):
    """`keys` in an order that respects their fuerte edges: base pieces by materia and path, then the rest."""
    keys = set(keys)
    waiting = {k: {z for z in STRONG.get(k, []) + [y for m in MREQ.get(k, []) for o in OPTIONS[m] for y in o] if z in keys} for k in keys}
    prio = lambda k: (MAT_POS.get(k, (999, 0)), ROW[k[2:]][1] if k.startswith("t:") else 0, k)
    heap = [(prio(k), k) for k in keys if not waiting[k]]; heapq.heapify(heap)
    out, done = [], set()
    while heap:
        _, k = heapq.heappop(heap); out.append(k); done.add(k)
        for y in keys:
            if k in waiting[y] and y not in done:
                waiting[y].discard(k)
                if not waiting[y]: heapq.heappush(heap, (prio(y), y))
    return out


def mark(p, k):
    """Whose step it is, seen from route p: the route's, the base's (with its materia) or another route's."""
    c = casa(k)
    if k in own(p) or c == "ruta:" + p["id"]: d = {"de": "ruta"}
    elif c.startswith("materia:"): d = {"de": "base", "m": c[8:]}
    else: d = {"de": "otra", "r": c[5:]}
    if d["de"] != "base" and MAT_OF.get(k): d["m"] = MAT_OF[k]
    return d


def camino(p, steps, cl, order=None, prefer=None):
    """Everything route p needs from scratch, in order: before each of its own steps, what that step needs and is not
    there yet. What only an optional unit needs goes as optional. A piece of the base or of another route whose pages
    are all in earlier required steps (a reading that reads tramos of this goal, `lee_tramos`) is not shown again: it
    counts as there, and the cost already counts each page once. The route's own steps are always shown. `order`, if
    given, gets every piece in its place, the ones not shown included; `prefer` (by default its own pieces) says which
    way to take for a requirement to a materia or an equivalence."""
    out, placed, read = [], set(), set()  # read: the pages of the required steps shown so far
    order = [] if order is None else order
    for st in steps:
        k = st["k"]
        missing = [x for x in topo(closure([k], placed, prefer or own(p)) - placed - {k}) if x != CERO]
        for x in missing:
            e = {"k": x, **mark(p, x), **({"opt": True} if st.get("opt") and x not in cl else {})}
            placed.add(x); order.append(x)
            pg = set(PAGES.get(x, {}))
            if pg and pg <= read: continue  # the same pages as earlier steps: nothing new to read
            out.append(e)
            if not e.get("opt"): read |= pg
        out.append({**st, **mark(p, k)}); placed.add(k); order.append(k)
        if not st.get("opt"): read |= set(PAGES.get(k, {}))
    return out


# ---------- 3b. The two costs (model v4, stage A) ----------
# The minimum (`minimo`): what a goal needs, following the fuerte requirements of type `usa`. The advised cost
# (`aconsejado`): following `usa` and `madurez`. Neither counts one content twice: a piece of another form of an
# equivalence, or of a materia, that is already there (done before, or complete earlier in the same step) is review
# («repaso»): it is shown apart, with its hours, it is not added, and it does not bring its own requirements. What is only
# consulted (`consulta`) is in no cost. The same functions give a route from scratch, a route after Medida and each step
# of «Mi plan» (the page has them in site/src/js/modelo.js: planStep).
USES = ADJ[USA][0]  # what each piece uses, directly: a piece of a materia that something else uses is never review


def repaso_de(cl, have, pos, prefer=()):
    """The pieces of `cl` that repeat content already there: a form of an equivalence or of a materia whose other form is
    complete in `have` (done before). Inside one step, only for an equivalence: when two of its forms are in `have | cl`,
    the one that is the step's own (in `prefer`, the route's own pieces) stays, or else the one that completes first (by
    `pos`, the step's order), and the other is review (Evans 5–6 after Brezis 8–9 in Funcional). A form with something in
    `have` was started and is not review; nor a piece of a materia that is in a complete way through it, or that something
    else in `have | cl` uses (`usa`) from outside its form."""
    allp, rep, prefer = have | cl, set(), set(prefer)
    for z, forms in OPTIONS.items():
        forms = [f for f in forms if f]
        done = [f for f in forms if set(f) <= have]
        if not done:
            if not z.startswith("e:"): continue
            inside = [f for f in forms if set(f) <= allp]
            if not inside: continue
            done = [min(inside, key=lambda f: (not set(f) <= prefer | have, max(pos.get(k, 1 << 20) for k in f if k not in have), forms.index(f)))]
        for f in forms:
            if f in done or set(f) & have: continue
            for k in set(f) & cl:
                if z.startswith("m:"):
                    if any(k in g for g in done): continue
                    if any(x not in f and k in USES.get(x, ()) for x in allp): continue
                rep.add(k)
    return rep


def minimo(R, have=(), prefer=(), pos=None):
    """(what the goal `R` adds to `have` following `usa`, its review)."""
    have, rep, pos = set(have), set(), pos or {}
    while True:
        cm = closure(R, have | rep, prefer, USA, skip=True) - have - rep
        new = repaso_de(cm, have, pos, prefer) - rep
        if not new: return cm, rep
        rep |= new


def aconsejado(R, have=(), prefer=(), pos=None):
    """(the minimum, its review, the advised cost and its review), with `have` what is done: the advised cost is the
    closure through `usa` and `madurez` of the goal and its minimum; a piece it adds that repeats a form the minimum (or
    `have`) already has complete is review."""
    have, pos = set(have), pos or {}
    mn, rm = minimo(R, have, prefer, pos)
    rep = set(rm)
    while True:
        S = closure(list(R) + sorted(mn), have | rep, prefer, USA_MAD, skip=True) - have - rep
        new = repaso_de(S - mn, have | mn, pos, prefer) - rep
        if not new: return mn, rm, S, rep
        rep |= new


def objetivo(p):
    """What route p studies for its own sake: its goal tramos and the required units that none of its own pieces asks for
    (fuerte, of type `usa` or `madurez`, or to consult). A unit that one of them asks for is a requirement like any other:
    its type says in which cost it goes (Reid, for Shafarevich, is advised)."""
    o = own(p); strong, mreq = ADJ["ref"]
    asked = {z for k in o for z in strong.get(k, [])} | {x for k in o for m in mreq.get(k, []) for f in OPTIONS[m] for x in f}
    return [s["k"] for s in p["pasos"] if not s.get("opt") and s["k"] != CERO and (s["k"].startswith("t:") or s["k"] not in asked)]


def plus_hours(base, extra):
    """The pages and hours `extra` adds to `base`, each page once: the hours of its new pages, rounded once (the
    difference of two rounded costs could be an hour off)."""
    m0, m1 = pages_of(base), pages_of(set(base) | set(extra))
    new = [h for pg, h in m1.items() if pg not in m0]
    return len(new), round(math.fsum(sorted(new)))


def completas(p, keys, mn, ac):
    """Where route p completes a materia of the base, along its required steps `keys` in order: the first step after which
    one way through the materia (its path or one of its «vale igual», as `pick_option` takes them) is all there, the steps
    so far and everything they need, except the route's own pieces that come later in `keys` (with its units before its
    goal, a unit can need a tramo listed after it). Only if that way has some piece of the route's own: a materia that
    is all there before (something the route only needs) gets no mark. Each mark is {m, k (the step), h and ha (the hours
    of the steps so far in the minimum and in the advised cost, each page once)}."""
    o, there, done, out = own(p), set(), set(), []
    for i, k in enumerate(keys):
        there |= {x for x in closure([k], there, o) if x not in o or x in keys[:i + 1]}
        for m in MATERIAS:
            if m["id"] in done: continue
            ways = [w for w in OPTIONS["m:" + m["id"]] if w and set(w) <= there]
            if not ways: continue
            done.add(m["id"])
            if any(set(w) & o for w in ways):
                out.append({"m": m["id"], "k": k, "h": cost(set(keys[:i + 1]) & mn)[1], "ha": cost(set(keys[:i + 1]) & ac)[1]})
    return out


def por_que(p, R, mn, ac, shown):
    """For each piece of route p's list that is not in its goal `R` (its tramos and the units no piece of its own asks
    for), the shortest chain of requirements from the goal to it, with the type of each link: «¿Por qué está esto en mi
    camino?». A piece of the minimum gets its chain through `usa`; an advised one, through `usa` and `madurez`; a piece
    only consulted, also through `consulta`. A requirement to a materia or an equivalence goes to the pieces of the way the
    route takes (the most of them in its list). Each link is [piece, type] or [piece, type, the materia or equivalence it
    goes through]."""
    def bfs(ok, inset):
        prev, todo, seen = {}, list(R), set(R)
        while todo:
            x = todo.pop(0)
            nxt = []
            for z, w, _, _, t in GRAFO.get(x, []):
                if not ok(w, t) or z == CERO: continue
                if isOpt(z):
                    way = max((f for f in OPTIONS[z] if f), key=lambda f: (len(set(f) & inset), -OPTIONS[z].index(f)))
                    nxt += [(y, t, z) for y in way]
                else: nxt.append((z, t, None))
            for y, t, v in nxt:
                if y in seen: continue
                seen.add(y); prev[y] = (x, t, v); todo.append(y)
        return prev
    stages = [(bfs(lambda w, t: w == "fuerte" and t == "usa", mn), mn), (bfs(lambda w, t: w == "fuerte" and t in USA_MAD, ac), ac),
              (bfs(lambda w, t: (w == "fuerte" and t in USA_MAD) or t == "consulta", shown), shown)]
    out = {}
    for k in sorted(shown):
        if k in R: continue
        prev = next((pv for pv, inset in stages if k in inset and k in pv), None) or next((pv for pv, _ in stages if k in pv), None)
        if not prev: continue
        chain, x = [], k
        while x in prev:
            a, t, v = prev[x]; chain.append([x, t] + ([v] if v else [])); x = a
        out[k] = [[x]] + chain[::-1]
    return out


def motivo(p, k, tipo, sets, chain):
    """Why a piece of the route's list is advised or only consulted: the `por` of the requirements of that type that the
    route's pieces in the advised cost (or its own pieces) make to it, or to a materia or equivalence it is a form of; if
    none does (a piece that an advised one uses), nothing: the page shows its chain and the piece it comes through (`via`)."""
    out = []
    for x in sorted(sets | own(p)):
        for z, w, por, _, t in GRAFO.get(x, []):
            if t != tipo or not por: continue
            if z == k or (isOpt(z) and any(k in f for f in OPTIONS[z])):
                if por not in out: out.append(por)
    return out


def via(chain, tipo):
    """The piece of a chain that the first link of type `tipo` reaches: an advised piece that `k` is a requirement of."""
    for b, t, *_ in chain[1:]:
        if t == tipo: return b
    return None


CL = {p["id"]: closure(own(p)) for p in ROUTES}  # the order of every list: usa and madurez
COSTS = {}
for p in ROUTES:
    steps, upto = pasos(p)
    p["pasos"] = steps
    for r, h in zip(p["tramos"], upto): r["hasta"] = [u["lectura"] for u in p["units"] if u["lectura"] in h]  # «hasta acá»
    o, R = own(p), objetivo(p)
    p["objetivo"] = R
    # The path from scratch, and the costs, which take its order for a tie between two forms of an equivalence. The path
    # takes, for a requirement to a materia or an equivalence, the way the costs take (in `shown`); the order is computed
    # again with that until nothing changes.
    shown, prev = set(), None
    for _ in range(4):
        allk = []
        full = camino(p, steps, CL[p["id"]], allk, o | shown)
        pos = {k: i for i, k in enumerate(allk)}
        mn, rm, ac, ra = aconsejado(R, (), o, pos)
        # What the route's list shows and how: in the minimum (no mark), advised (`aconsejada`), review (`repaso`), or
        # only consulted (`consulta`: one of its own units that its pieces only consult). Its own pieces stay, all of
        # them: one that is in no cost and is not consulted is review when it repeats a form already there, and advised
        # otherwise.
        tipo = {}
        for k in ra: tipo[k] = "repaso"
        for k in ac - mn: tipo[k] = "aconsejada"
        cons = {z for k in mn | ac | o for z, w, _, _, t in GRAFO.get(k, []) if t == "consulta"}
        for k in sorted(o - mn - ac - ra):
            if k == CERO: continue
            tipo[k] = "consulta" if k in cons else "repaso" if k in repaso_de({k}, mn | ac, pos, o) else "aconsejada"
        shown = mn | ac | ra | {k for k in tipo}
        if (shown, tipo) == prev: break
        prev = (shown, tipo)
    else: fail(f"{p['id']}: el camino y los costos no se estabilizan")
    COSTS[p["id"]] = {"R": R, "pos": pos, "mn": mn, "rm": rm, "ac": ac, "ra": ra}
    p["secuencia"] = [k for k in allk if k in shown]  # the order that breaks a tie between two forms, for the page's planStep
    missing = [k for k in shown if k not in pos and k != CERO]
    if missing: fail(f"{p['id']}: piezas de sus costos que no están en su camino: {sorted(missing)[:6]}")
    p["camino"] = [{**e, **({"tipo": tipo[e["k"]]} if e["k"] in tipo else {})} for e in full if e["k"] in shown or e["k"] in o or e.get("opt")]
    p["pasos"] = [{**s, **({"tipo": tipo[s["k"]]} if s["k"] in tipo else {})} for s in steps]
    p["por_que"] = por_que(p, R, mn, ac, shown)
    # For each marked piece, its reason: the `por` of the requirement (advised or consulted), or the materias and
    # equivalences whose other form is already there (review).
    def razon(k, t):
        if t == "repaso": return {"de": sorted(z for z, fs in OPTIONS.items() if any(k in f for f in fs) and any(set(f) <= (mn | ac) and k not in f for f in fs))}
        por = motivo(p, k, {"aconsejada": "madurez", "consulta": "consulta"}[t], ac, p["por_que"].get(k))
        v = None if por else via(p["por_que"].get(k) or [], "madurez")
        return {"por": por} if por else {"via": v} if v and v != k else {}
    p["tipos"] = {k: {"t": t, **razon(k, t)} for k, t in sorted(tipo.items())}
    # Where the route completes a materia of the base, in each of the page's three lists: its steps (`pasos`), its units
    # before its goal («Intercalar» off) and «el camino desde cero» (with the hours from scratch).
    req = [s["k"] for s in steps if not s.get("opt")]
    p["completa"] = {"pasos": completas(p, req, mn, ac), "unidades": completas(p, sorted(req, key=lambda k: k.startswith("t:")), mn, ac),
                     "camino": completas(p, [s["k"] for s in p["camino"] if not s.get("opt")], mn, ac)}
for p in ROUTES:
    o, c = own(p), COSTS[p["id"]]
    mn, rm, ac, ra, R, pos = c["mn"], c["rm"], c["ac"], c["ra"], c["R"], c["pos"]
    mm = COSTS.get("mira", {"mn": set(), "ac": set()})
    mnM, _ = minimo(R, mm["mn"], o, pos)
    _, _, acM, _ = aconsejado(R, mm["ac"], o, pos)
    (pp, hp), (pc, hc), (pm, hm) = cost(o & mn), cost(mn), cost(mnM)
    (ap, ah), (acp, ach), (amp, amh) = cost(o & ac), cost(ac), cost(acM)
    p["costo"] = {"propias": pp, "desde_cero": pc, "tras_medida": pm, "horas_propias": hp, "horas_desde_cero": hc, "horas_tras_medida": hm,
                  "aconsejado": {"propias": ap, "desde_cero": acp, "tras_medida": amp, "horas_propias": ah, "horas_desde_cero": ach, "horas_tras_medida": amh},
                  "repaso": dict(zip(("paginas", "horas"), plus_hours(mn, rm))), "repaso_aconsejado": dict(zip(("paginas", "horas"), plus_hours(ac, ra)))}
    if not (hc <= ach and hm <= amh): fail(f"{p['id']}: el mínimo supera al aconsejado")
    p["cierre"] = sorted(mn)
    p["cierre_aconsejado"] = sorted(ac - mn)
    p["repaso"] = sorted(rm)
    p["repaso_aconsejado"] = sorted(ra)
    # what it asks for: the materias of the base and the routes whose own pieces it needs (fuerte, in the minimum), and
    # what its own pieces only consult (puntual). A reading of the base counts in its materia also when the route lists it
    # as a unit (DISENO-MODELO-V3.md, section 2.3: it is still a piece of its materia); the route's own tramos do not.
    c = mn
    def whose(k):
        mid = (casa(k)[8:] if casa(k).startswith("materia:") else None) or MAT_OF.get(k)
        return ("m", mid) if mid else ("r", casa(k)[5:])
    base_f, rut_f, base_p, rut_p = {}, {}, {}, set()
    for k in c - {x for x in o if x.startswith("t:")}:
        kind, x = whose(k)
        if kind == "m": base_f.setdefault(x, set()).add(k)
        elif x != p["id"]: rut_f.setdefault(x, set()).add(k)
    for k in o:
        for z, w, _, _, _ in GRAFO.get(k, []):
            if w != "puntual" or z in c or z in o or z == CERO: continue
            if isOpt(z):
                got = pick_option(z, c | o)
                if not got: continue
                if z.startswith("m:"): base_p.setdefault(z[2:], set()).add(z); continue
                targets = got
            else: targets = [z]
            for y in targets:
                kind, x = whose(y)
                if kind == "m": base_p.setdefault(x, set()).add(y)
                elif x != p["id"]: rut_p.add(x)
    morder = {m["id"]: i for i, m in enumerate(MATERIAS)}
    rids = sorted(rut_f, key=lambda r: BY_ID[r].get("order", 99))
    # The hours of the minimum, split: its own pieces, what it brings from each route it asks for and the rest of the
    # base, each page once and in that order, so that they add up to horas_desde_cero. A route's hours also count the
    # readings of that route that this one lists as its own units (`en_propias`, already among its own hours).
    oc = o & c
    *h_in, _ = split_hours([oc & rut_f[r] for r in rids] + [oc - set().union(*rut_f.values())])
    h_own, *h_out, h_base = split_hours([oc] + [rut_f[r] - oc for r in rids] + [c - oc - set().union(*rut_f.values())], fixed=1)
    if h_own != hp or h_own + sum(h_out) + h_base != hc: fail(f"{p['id']}: las horas por ruta pedida no suman el costo mínimo")
    p["resumen"] = {
        "base": {"fuerte": [{"m": mid, "piezas": len(ks), "horas": cost(ks)[1]} for mid, ks in sorted(base_f.items(), key=lambda kv: morder[kv[0]])],
                 "puntual": [{"m": mid, "piezas": len(ks)} for mid, ks in sorted(base_p.items(), key=lambda kv: morder[kv[0]]) if mid not in base_f],
                 "horas": h_base},
        "rutas": {"fuerte": [{"r": r, "piezas": len(rut_f[r]), "horas": a + b, **({"en_propias": a} if a else {})} for r, a, b in zip(rids, h_in, h_out)],
                  "puntual": sorted(rut_p - set(rut_f) - {p["id"]}, key=lambda r: BY_ID[r].get("order", 99))}}
    # Two-level jumps of exigencia: dense tramos whose required units (in their closure) are all read in guided books.
    # Consecutive tramos of one book form one jump; check/saltos.py asks a reading at the side (`lado`) in its first tramo.
    upto = [{u for u in r["hasta"]} for r in p["tramos"]]
    O = {"guiada": 0, "estandar": 1, "densa": 2}; saltos = []
    for i, r in enumerate(p["tramos"]):
        lv = [O[x["exigencia"]] for L in upto[i] for x in LEC[L].get("main", []) if x.get("exigencia") in O]
        if r.get("exigencia") != "densa" or not lv or max(lv) != 0: continue
        last = saltos[-1] if saltos else None
        if last and last["book"] == r["book"] and last["_i"] == i - 1: last["rows"].append(r["num"]); last["_i"] = i
        else: saltos.append({"book": r["book"], "bname": r["bname"], "rows": [r["num"]], "_i": i})
    if saltos: p["saltos"] = [{k: v for k, v in x.items() if k != "_i"} for x in saltos]
    for u in p["units"]:
        v = u.get("primera_vuelta")
        if v and v.get("lectura") not in LEC: fail(f"{p['id']}, {u['lectura']}: primera_vuelta nombra {v}, que no está en el catálogo")


# ---------- 4. Each materia ----------

IN_PATH = {k for m in MATERIAS for k in _ks(m["camino"])}  # the pieces some materia has in its path
for m in MATERIAS:
    v = m["camino"]
    L, T = ["l:" + x for x in v.get("lecturas", [])], ["t:" + x for x in v.get("tramos", [])]
    keys = T + L if m.get("primero") == "tramos" else L + T  # «primero: tramos»: the goal's tramos before the readings on them
    pos = {k: i for i, k in enumerate(keys)}
    waiting = {k: {z for z in closure([k]) if z in pos and z != k} for k in keys}
    order = []  # the path in its order, moving a piece after what it requires
    while len(order) < len(keys):
        k = min((x for x in keys if x not in order and waiting[x] <= set(order)), key=pos.get)
        order.append(k)
    m["_camino"] = order
    pp, hh = cost(keys)
    m["costo"] = {"paginas": pp, "horas": hh}
    # What its path needs (fuerte, the rule of the book included) that is in no materia's path: pieces whose home is a
    # route, or optional pieces of a materia. No materia counts them, and without them it cannot be done; its real cost
    # (`costo_real`) is its path with them, each page once: following `usa` (the minimum, `fuera`) and also `madurez`
    # (the advised cost, `fuera_aconsejado` with what it adds, and `costo_real_aconsejado`).
    m["_fuera"] = topo(closure(keys, tipos=USA) - set(keys) - IN_PATH)
    m["_fuera_a"] = topo(closure(keys) - set(keys) - IN_PATH - set(m["_fuera"]))
    pr, hr = cost(set(keys) | set(m["_fuera"]))
    m["costo_real"] = {"paginas": pr, "horas": hr}
    pa, ha = cost(set(keys) | set(m["_fuera"]) | set(m["_fuera_a"]))
    m["costo_real_aconsejado"] = {"paginas": pa, "horas": ha}
    m["problemas"] = sum(len(LEC[k[2:]].get("control", [])) if k.startswith("l:") else len(BY_ID[ROW[k[2:]][0]]["tramos"][ROW[k[2:]][1]].get("control", [])) for k in keys)
    for a in m.get("alternativas", []):
        ak = ["l:" + x for x in a.get("lecturas", [])] + ["t:" + x for x in a.get("tramos", [])]
        ap, ah = cost(ak)
        a["costo"] = {"paginas": ap, "horas": ah}
    m["rutas"] = {"fuerte": [p["id"] for p in ROUTES if any(x["m"] == m["id"] for x in p["resumen"]["base"]["fuerte"])],
                  "puntual": [p["id"] for p in ROUTES if any(x["m"] == m["id"] for x in p["resumen"]["base"]["puntual"])]}
seen_path = {}
for m in MATERIAS:
    for k in m["_camino"]:
        if k in seen_path: fail(f"materias.json: {k} está en el camino de {seen_path[k]} y de {m['id']}")
        seen_path[k] = m["id"]


# ---------- 5. The suggested ways through the base core («recorridos») ----------

# Orders of the core's pieces that respect what each one requires (followed through pieces outside the base) and, inside
# a materia, its path. The base page shows them in blocks and «Mi plan» takes the chosen one for the core's turn.
FRENTES = {"Fundamentos y lógica": 0, "Análisis": 1, "Álgebra y geometría algebraica": 2, "Topología": 3, "Geometría diferencial y compleja": 3}
RECORRIDOS = (
    ("paralelo", "En paralelo, tres frentes", "Análisis, álgebra y geometría avanzan juntos: el paso siguiente sale del área con menos horas hechas, entre los que ya tienen lo que piden. Es lo más parecido a cursar varias materias a la vez."),
    ("etapas", "Por etapas, una materia a la vez", "Primero todo lo de grado avanzado y después lo de examen de calificación, materia por materia en el orden de la base: análisis, álgebra, geometría y topología."),
    ("algebra", "Empezando por álgebra", "Dentro de cada etapa, primero las materias de álgebra y después las demás."),
    ("geometria", "Empezando por geometría y topología", "Dentro de cada etapa, primero topología y geometría y después las demás."))


def recorridos():
    mats = [m for m in MATERIAS if m["nivel"] == "nucleo"]
    items, info = [], {}
    for mi, m in enumerate(mats):
        for pos, k in enumerate(m["_camino"]):
            if k in info: continue
            info[k] = {"m": m["id"], "mi": mi, "pos": pos, "area": FRENTES.get(m["area"], 4), "etapa": 0 if m["etapa"] == "G" else 1,
                       "h": cost([k])[1] if False else round(math.fsum(sorted(PAGES.get(k, {}).values())), 1)}
            items.append(k)
    inb = set(items)
    alt_of = {}  # a piece outside the base that is an equivalent way through a core materia stands for its path
    for m in mats:
        for a in m.get("alternativas", []):
            for k in ["l:" + x for x in a.get("lecturas", [])] + ["t:" + x for x in a.get("tramos", [])]:
                if k not in inb: alt_of.setdefault(k, set()).update(m["_camino"])
    before = {}
    for k in items:
        found, todo, seen = {z for m in MREQ.get(k, []) for z in OPTIONS[m][0] if z in inb}, list(STRONG.get(k, [])), set()
        while todo:
            d = todo.pop()
            if d in seen: continue
            seen.add(d)
            if d in inb: found.add(d)
            elif d in alt_of: found |= alt_of[d]; continue
            todo += STRONG.get(d, [])
            for m in MREQ.get(d, []): found |= {z for z in OPTIONS[m][0] if z in inb}  # a materia: its path, as the base reads it
        prev = [j for j in items if info[j]["m"] == info[k]["m"] and info[j]["pos"] == info[k]["pos"] - 1]
        before[k] = (found | set(prev)) - {k} - {j for j in items if info[j]["m"] == info[k]["m"] and info[j]["pos"] > info[k]["pos"]}
    out = []
    for rid, t, x in RECORRIDOS:
        done, order, hours = set(), [], [0.0] * 5
        while len(order) < len(items):
            ready = [k for k in items if k not in done and before[k] <= done]
            if not ready: fail(f"recorridos de la base, {rid}: dependencias en círculo entre {sorted(set(items) - done)[:6]}"); break
            I = info
            if rid == "paralelo": key = lambda k: (hours[I[k]["area"]] if I[k]["area"] else -1, I[k]["etapa"], I[k]["mi"], I[k]["pos"])
            elif rid == "etapas": key = lambda k: (I[k]["etapa"], I[k]["area"], I[k]["mi"], I[k]["pos"])
            else:
                foco = {"algebra": 2, "geometria": 3}[rid]
                key = lambda k: (I[k]["etapa"], I[k]["area"] != foco and I[k]["area"] != 0, I[k]["area"], I[k]["mi"], I[k]["pos"])
            k = min(ready, key=key)
            done.add(k); order.append(k); hours[info[k]["area"]] += info[k]["h"]
        out.append({"id": rid, "t": t, "x": x, "pasos": order})
    return out


BASE = {"intro": MAT["intro"], "explica": MAT.get("explica", []), "fuentes": MAT.get("fuentes", []), "recorridos": recorridos()}
for f in BASE["fuentes"]:
    if not f.get("url", "").startswith("https://"): fail(f"materias.json: la fuente {f.get('t')} no tiene un enlace https")


# ---------- 6. How a route starts («arranque») ----------

# From the data: what its first step asks of the base and of other routes, at what level, and how it climbs. A reading of
# the base or of another route is a topic of the licenciatura; a goal tramo is at its stage (G is still the licenciatura,
# P1 and P2 the qualifying-exam level and beyond). Unit 0 does not count: the home page asks about it. An optional guided
# unit before the first required step is a «primera vuelta»: the route can start there, and `luego` says what the
# required path asks after it. `rampa` is the demand of the first book; `directo`, that the first step is the goal itself.
NIVELES = ("libre", "carrera", "examen")
for p in ROUTES:
    mine = own(p) | {"l:" + u["lectura"] for u in p["units"]}
    def info(st):
        k = st["k"]
        if k.startswith("l:"): ex = LEC[k[2:]]["exigencia"]
        else: ex = p["tramos"][ROW[k[2:]][1]].get("exigencia")
        pide, lv = [], 0
        for z, w, _, _, t in GRAFO.get(k, []):
            if w != "fuerte" or t != "usa" or z in mine or z == CERO: continue
            if isOpt(z):  # a materia or an equivalence: asked only if no way through it is the route's own
                if pick_option(z, mine): pide.append({"k": z, z[0]: z[2:]}); lv = max(lv, 1)
                continue
            mk = mark(p, z)
            e = {"k": z, **{x: mk[x] for x in ("m", "r") if x in mk}}
            pide.append(e)
            lv = max(lv, 1 if z.startswith("l:") or BY_ID[ROW[z[2:]][0]]["tramos"][ROW[z[2:]][1]].get("etapa") == "G" else 2)
        return {"nivel": NIVELES[lv], "pide": pide, "rampa": ex, "directo": k.startswith("t:")}
    steps = [s for s in p["pasos"] if s["k"] != CERO]
    req = next((s for s in steps if s["k"].startswith("t:") or not s.get("opt")), None)
    if req is None: continue
    vuelta = next((s for s in steps[:steps.index(req)] if s["k"].startswith("l:") and info(s)["rampa"] == "guiada"), None)
    a = info(vuelta or req)
    if vuelta:
        a["vuelta"] = True
        r = info(req)
        if r["pide"]: a["luego"] = {"nivel": r["nivel"], "pide": r["pide"]}
    p["arranque"] = a
    if p.get("entrada") and (a["nivel"] != "libre" or a["rampa"] != "guiada"):
        fail(f"{p['id']}: es de entrada pero no se empieza de una con un libro guiado ({a['nivel']}, {a['rampa']})")


# ---------- 7. Areas, symbolic links and the dependency map ----------

def areas():
    spec = json.load(open(os.path.join(HERE, "areas.json")))
    ids, seen, out = set(BY_ID), {}, []
    area_ids = {a["id"] for a in spec["areas"]}
    for a in spec["areas"]:
        for k in ("id", "t", "color", "rutas", "estudia", "subareas"):
            if not a.get(k): fail(f"areas.json, {a.get('id')}: falta {k}")
        for r in a["rutas"]:
            if r not in ids: fail(f"areas.json, {a['id']}: la ruta {r} no existe")
            if r in seen: fail(f"areas.json: {r} está en {seen[r]} y en {a['id']}")
            seen[r] = a["id"]
        for sa in a["subareas"]:
            for r in sa.get("rutas", []):
                if r not in ids: fail(f"areas.json, {a['id']}, «{sa['t']}»: la ruta {r} no existe")
            if not sa.get("rutas") and not sa.get("libros"): fail(f"areas.json, {a['id']}, «{sa['t']}»: sin ruta, tiene que decir con qué libros empezar")
        out.append({k: v for k, v in a.items() if not k.startswith("_")})
    if ids - set(seen): fail(f"areas.json: rutas sin área: {sorted(ids - set(seen))}")
    for r, xs in spec.get("tambien", {}).items():
        if r not in ids: fail(f"areas.json, tambien: la ruta {r} no existe")
        for x in xs:
            if x not in area_ids: fail(f"areas.json, tambien, {r}: el área {x} no existe")
            if x == seen.get(r): fail(f"areas.json, tambien, {r}: {x} ya es su área")
    for m in MATERIAS:
        if m["area"] not in {a["t"] for a in spec["areas"]}: fail(f"materias.json, {m['id']}: el área {m['area']} no es de las rutas")
    return {"areas": out, "tambien": spec.get("tambien", {})}


AREAS = areas()

TOK = re.compile(r"\[\[([lmtr]):([^\]|]+)(?:\|[^\]]*)?\]\]")
def check_links(obj, where):
    if isinstance(obj, str):
        for kind, v in TOK.findall(obj):
            ok = (kind == "l" and v in LEC) or (kind == "t" and v in ROW) or (kind == "m" and v in MAT_BY_ID) or (kind == "r" and v in BY_ID)
            if not ok: fail(f"{where}: el enlace [[{kind}:{v}]] no apunta a nada")
    elif isinstance(obj, list):
        for x in obj: check_links(x, where)
    elif isinstance(obj, dict):
        for x in obj.values(): check_links(x, where)
for pid, s in SPECS.items(): check_links(s, "ruta " + pid)
for lid, d in CATALOGO.items(): check_links(d, "lectura " + lid)
check_links(MAT, "materias.json")


def mapa():
    """The dependency map: a node per reading and per route's goal; an edge from what is required to what requires it.
    Readings' fuerte edges are transitively reduced (an edge goes if its end is reached anyway through fuerte edges);
    puntual and opt edges stay, with their weight. A goal gathers its tramos: an edge from a reading or another goal
    to a goal carries, in `t`, the tramos that ask for it with their weight."""
    needed = set().union(*CL.values())
    nodes = [{"id": "l:" + lid, "title": d["t"], "casa": d.get("casa"), "paginas": d["paginas"], "horas": d["horas"],
              "opt": "l:" + lid not in needed} for lid, d in LEC.items()]
    nodes += [{"id": "g:" + p["id"], "title": (p.get("goal_short") or p["tag"]).strip("*"), "goal": True, "paginas": 0} for p in ROUTES if p["tramos"]]
    node = lambda k: k if k.startswith("l:") else "g:" + ROW[k[2:]][0]
    edges = {}
    def sources(k, z):  # a materia: its path, unless the route of tramo k reads a way through it as its own: then that way
        if not isOpt(z): return [z]
        if k.startswith("t:"):
            o = own(BY_ID[ROW[k[2:]][0]])
            for w in OPTIONS[z]:
                if w and set(w) <= o: return w  # its own tramos (Hatcher 1.1–1.3 in Topología algebraica) draw no edge
        return OPTIONS[z][0]
    for k, es in GRAFO.items():
        for z0, w, _, libro, _ in es:
          for z in ([] if libro else sources(k, z0)):
            a, b = node(z), node(k)
            if a == b: continue
            e = edges.setdefault((a, b), {"w": "opt"})
            if W_RANK[w] > W_RANK[e["w"]]: e["w"] = w
            if k.startswith("t:") or z.startswith("t:"):
                t = e.setdefault("t", {}); num = BY_ID[ROW[(k if k.startswith("t:") else z)[2:]][0]]["tramos"][ROW[(k if k.startswith("t:") else z)[2:]][1]]["num"]
                if W_RANK[w] > W_RANK.get(t.get(num), -1): t[num] = w
    for p in ROUTES:  # a route's required units that no other piece of the route requires point at its goal
        if not p["tramos"]: continue
        o = own(p); used = {z for k in o for z in STRONG.get(k, [])}
        for k in sorted(x for x in o if x.startswith("l:") and x not in used):
            edges.setdefault((k, "g:" + p["id"]), {"w": "fuerte"})
    follow = {}
    for (a, b), e in edges.items():
        if e["w"] == "fuerte" and a.startswith("l:") and b.startswith("l:"): follow.setdefault(a, set()).add(b)
    def reach(a, skip):
        seen, todo = set(), [x for x in follow.get(a, ()) if (a, x) != skip]
        while todo:
            x = todo.pop()
            if x not in seen: seen.add(x); todo += list(follow.get(x, ()))
        return seen
    kept = {k: e for k, e in edges.items() if not (e["w"] == "fuerte" and k[0].startswith("l:") and k[1].startswith("l:") and k[1] in reach(k[0], k))}
    level = {n["id"]: 0 for n in nodes}
    dag = sorted(kept)
    for _ in range(len(nodes)):
        changed = False
        for a, b in dag:
            if W_RANK[kept[(a, b)]["w"]] < 2: continue  # the layers follow fuerte edges; others can point back
            if level[b] < level[a] + 1: level[b] = level[a] + 1; changed = True
        if not changed: break
    order_p = {p["id"]: i for i, p in enumerate(ROUTES)}
    def k0(n):
        c = n.get("casa") or ""
        return (order_p.get(n["id"][2:], 99) if n.get("goal") else MAT_POS.get(n["id"], (99, 0))[0], n["id"])
    layers = {}
    for n in sorted(nodes, key=k0): layers.setdefault(level[n["id"]], []).append(n["id"])
    pos = {nid: i for L in layers.values() for i, nid in enumerate(L)}
    nb_up, nb_dn = {}, {}
    for a, b in dag: nb_up.setdefault(b, []).append(a); nb_dn.setdefault(a, []).append(b)
    for sweep in range(8):  # barycenter ordering to cut crossings
        ks = sorted(layers) if sweep % 2 == 0 else sorted(layers, reverse=True)
        for L in ks:
            nb = nb_up if sweep % 2 == 0 else nb_dn
            def bc(nid):
                xs = [pos[x] for x in nb.get(nid, [])]
                return sum(xs) / len(xs) if xs else pos[nid]
            layers[L].sort(key=bc)
            for i, nid in enumerate(layers[L]): pos[nid] = i
    for n in nodes: n["level"], n["pos"] = level[n["id"]], pos[n["id"]]
    return {"nodes": nodes, "edges": [{"a": a, "z": b, **({"w": e["w"]} if e["w"] != "fuerte" else {}), **({"t": e["t"]} if e.get("t") else {})} for (a, b), e in sorted(kept.items())]}


MAPA = mapa()


# ---------- 7b. Renamed progress keys ----------
# When a goal moves to another edition, its tramos change identifiers and the marks saved under the old ones would stop
# showing. progtool/renombres/<id>.json holds a fixed table for each such change, {"id", "fecha", "motivo", "pasa":
# {new key: [old keys]}, "notas": {new key: [old keys whose notes only go there]}}; the page applies each table once (applyRenames, in site/src/js/modelo.js). A new key has to be a
# piece of today's model, and an old one must not be (it would be shown and carried at the same time).
RENOMBRES = []
_RD = os.path.join(HERE, "renombres")
for _f in sorted(os.listdir(_RD)) if os.path.isdir(_RD) else []:
    if not _f.endswith(".json"): continue
    _t = json.load(open(os.path.join(_RD, _f)))
    if _t.get("id") != _f[:-5]: fail(f"renombres/{_f}: el id tiene que ser el nombre del archivo")
    if not isinstance(_t.get("pasa"), dict) or not _t["pasa"]: fail(f"renombres/{_f}: falta la tabla «pasa»")
    _live = lambda k: (k[:2] == "t:" and k[2:] in ROW) or (k[:2] == "l:" and k[2:] in LEC)
    if not isinstance(_t.get("notas", {}), dict): fail(f"renombres/{_f}: «notas» tiene que ser una tabla")
    for _new, _olds in list((_t.get("pasa") or {}).items()) + list((_t.get("notas") or {}).items()):
        if not _live(_new): fail(f"renombres/{_f}: {_new} no es una pieza del modelo")
        if not isinstance(_olds, list) or not _olds: fail(f"renombres/{_f}: {_new} no dice de qué claves viene")
        for _o in _olds or []:
            if _live(_o): fail(f"renombres/{_f}: {_o} todavía es una pieza del modelo")
    RENOMBRES.append({"id": _t.get("id"), "pasa": _t.get("pasa"), **({"notas": _t["notas"]} if _t.get("notas") else {})})

# The reference bibliography (progtool/referencia.json): one book per materia and level, the one that comes next, the
# usual alternatives, the books in Spanish that the readings already use (`castellano`) and the books many university
# programs use. It lives only there: the README gets it between its two marks (written at the end of this file) and the
# page, in «Acerca de» (indice.json, `referencia`). Each row names the materias of progtool/materias.json it describes
# (`materias`, a list, empty for the topics that are not in the base), its four cells are lists of books ({t, libro}: the
# text shown and the key of the book in progtool/libros/), and it may carry a note (`nota`). The page gets every book with
# the tags of its registry entry (REF_TAGS); check/referencia.py checks that every book is used somewhere and that every
# materia of the core and of the areas has a row.
REF_CELDAS = ("referencia", "siguiente", "alternativas", "castellano")
REF_COLS = ("materia",) + REF_CELDAS + ("programas",)
REF_HEAD = ("Materia", "Referencia", "Nivel siguiente", "Alternativas habituales", "En castellano", "En muchos programas")
REF_TAGS = ("libre", "soluciones", "soluciones_url", "ed_posterior", "ed_posterior_nota")
REF_MARKS = ("<!-- La tabla sale de progtool/referencia.json: la escribe progtool/build_programs.py, no se edita acá. -->", "<!-- Fin de la tabla. -->")
README = os.path.join(ROOT, "README.md")


def _ref_line(x):
    return isinstance(x, str) and x.strip() and "|" not in x and "\n" not in x


def ref_row(f, where):
    """A row of the reference table, checked, with the tags of every book from its registry entry."""
    if not isinstance(f, dict) or not set(REF_COLS) | {"materias"} <= set(f) <= set(REF_COLS) | {"materias", "nota"}:
        fail(f"{where}: tiene que tener {', '.join(REF_COLS)} y materias, y nada más que una nota"); return None
    for k in ("materia", "programas") + (("nota",) if "nota" in f else ()):
        if not _ref_line(f[k]): fail(f"{where}: «{k}» es un texto de una línea sin «|»" + (" («—» si no hay)" if k == "programas" else ""))
    ms = f["materias"]
    if not isinstance(ms, list) or len(set(map(str, ms))) != len(ms): fail(f"{where}: «materias» es una lista sin repetidos")
    else:
        for m in ms:
            if m not in MAT_BY_ID: fail(f"{where}: la materia «{m}» no está en materias.json")
    out = {"materia": f["materia"], "materias": ms}
    for c in REF_CELDAS:
        xs = f[c] if isinstance(f[c], list) else None
        if xs is None: fail(f"{where}: «{c}» es una lista de libros ([] si no hay)"); xs = []
        out[c] = []
        for x in xs:
            if not (isinstance(x, dict) and set(x) == {"t", "libro"} and _ref_line(x["t"])):
                fail(f"{where}, «{c}»: cada libro es {{t, libro}}, con un texto de una línea sin «|»"); continue
            if x["libro"] not in BOOKS: fail(f"{where}, «{c}»: «{x['libro']}» no es un libro registrado (progtool/libros/)"); continue
            B = BOOKS[x["libro"]]
            out[c].append({"t": x["t"], "libro": x["libro"], **{k: B[k] for k in REF_TAGS if B.get(k)}})
    out["programas"] = f["programas"]
    if "nota" in f: out["nota"] = f["nota"]
    return out


_REF = json.load(open(os.path.join(HERE, "referencia.json")))["filas"]
REFERENCIA = [r for r in (ref_row(f, f"referencia.json, fila {i + 1} ({f.get('materia') if isinstance(f, dict) else '?'})") for i, f in enumerate(_REF)) if r]
check_links(REFERENCIA, "referencia.json")
_readme = open(README).read()
if not all(_readme.count(m) == 1 for m in REF_MARKS) or _readme.index(REF_MARKS[0]) > _readme.index(REF_MARKS[1]):
    fail("README.md: faltan las dos marcas de la tabla de referencia, una vez cada una y en orden")

if problems:
    for x in problems: print("problema:", x)
    sys.exit(1)


# ---------- 8. Output ----------

def materia_out(m):
    out = {k: v for k, v in m.items() if not k.startswith("_") and k != "camino"}
    out["camino"] = m["_camino"]
    if m["_fuera"]: out["fuera"] = m["_fuera"]
    if m["_fuera_a"]: out["fuera_aconsejado"] = m["_fuera_a"]
    for key in ("primera_vuelta", "opcionales"):
        if m.get(key): out[key] = ["l:" + x for x in m[key]]
    if m.get("alternativas"):
        out["alternativas"] = [{**{k: v for k, v in a.items() if k not in ("lecturas", "tramos")},
                                "piezas": ["l:" + x for x in a.get("lecturas", [])] + ["t:" + x for x in a.get("tramos", [])]} for a in m["alternativas"]]
    return out


# Each edge [piece, weight] (type `usa`), with a third element for the rule of the book («libro», also `usa») or for
# another type («madurez», «consulta»), followed by why (`por`).
GRAFO_OUT = {k: [[z, w] + (["libro"] if libro else [t, por] if t != "usa" else []) for z, w, por, libro, t in v]
             for k, v in sorted(GRAFO.items()) if v}
EQUIV_OUT = [{"id": e["id"], "t": e["t"], "formas": [{"t": fo["t"], "piezas": _ks(fo)} for fo in e["formas"]], "por": e["por"]} for e in EQUIV]
CERO_OUT = {"k": CERO, "m": "demostraciones", "paginas": len(PAGES.get(CERO, {})), "horas": round(math.fsum(sorted(PAGES.get(CERO, {}).values())))}
pending = json.load(open(os.path.join(HERE, "pendientes.json"))) if os.path.exists(os.path.join(HERE, "pendientes.json")) else None
MATERIAS_OUT = [materia_out(m) for m in MATERIAS]


def problemas_out():
    """The figures of «Acerca de» on the exam problems of «Comprobá» (indice.json, `problemas`), so that the page never
    writes them by hand: the distinct problems (by `url` and `t`, as progtool/indicador.py counts them), how many places
    list them, how many link an official solution (`sol`) and how many, without one, say where they are proved (`ref`);
    how many readings and tramos have some, and the most that one reading and one tramo have. The page's unit tests count
    the same from site/data/ and compare."""
    seen, lugares, piezas, most = {}, 0, {"lecturas": 0, "tramos": 0}, {"lecturas": 0, "tramos": 0}
    def add(cs, kind):
        nonlocal lugares
        cs = [c for c in cs or [] if isinstance(c, dict)]
        if not cs: return
        piezas[kind] += 1; most[kind] = max(most[kind], len(cs)); lugares += len(cs)
        for c in cs:
            s = seen.setdefault((c.get("url"), c.get("t")), {"sol": False, "ref": False})
            s["sol"] |= bool(c.get("sol")); s["ref"] |= bool(c.get("ref"))
    for d in LEC.values(): add(d.get("control"), "lecturas")
    for p in ROUTES:
        for r in p["tramos"]: add(r.get("control"), "tramos")
    return {"distintos": len(seen), "lugares": lugares, "con_sol": sum(s["sol"] for s in seen.values()),
            "con_ref": sum(s["ref"] and not s["sol"] for s in seen.values()), "lecturas": piezas["lecturas"],
            "tramos": piezas["tramos"], "max_lectura": most["lecturas"], "max_tramo": most["tramos"]}


PROBLEMAS_OUT = problemas_out()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump({"rutas": ROUTES, "lecturas": LEC, "materias": MATERIAS_OUT, "equivalencias": EQUIV_OUT, "grafo": GRAFO_OUT, "base": BASE, "mapa": MAPA,
           "areas": AREAS, "pending": pending, "cero": CERO_OUT, "renombres": RENOMBRES}, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))

# Split output for the page (site/data/):
# - indice.json: what the home page, the base, the map, «Mi plan» and the progress need, for every route, reading and
#   materia (no long texts), and the figures of «Acerca de» on the exam problems (`problemas`);
# - rutas/<id>.json: the long texts of one route (its own notes on each unit, and its tramos), loaded when it is opened;
# - lecturas.json: the long texts of every reading (topics, key results, the other readings, exam problems);
# - busqueda.json: titles, topics and key results of every reading and tramo, for searching.
DETAIL_ROUTE = ("examenes", "phases", "after", "alternatives", "similar", "similar_title", "footnote", "buy", "note", "divulga", "tipos", "por_que")
DETAIL_UNIT = ("nota", "uses", "obj", "carrera", "trata")
DETAIL_ROW = ("needs", "side", "ej", "lado", "trata", "temas", "clave", "aprender", "note", "control", "requiere", "sin_anterior")
INDEX_LEC = ("t", "corto", "casa", "temas", "main", "pg", "paginas", "horas", "exigencia", "en", "lee_tramos")
os.makedirs(os.path.join(DATA, "rutas"), exist_ok=True)
def _dump(obj, path):
    json.dump(obj, open(path, "w"), ensure_ascii=False, separators=(",", ":"))
index, search_t = [], []
for p in ROUTES:
    q = {k: v for k, v in p.items() if k not in DETAIL_ROUTE + ("units", "tramos")}
    q["units"] = [{k: v for k, v in u.items() if k not in DETAIL_UNIT} for u in p["units"]]
    q["tramos"] = [{k: v for k, v in r.items() if k not in DETAIL_ROW} for r in p["tramos"]]
    d = {"ruta": {k: p[k] for k in DETAIL_ROUTE if k in p},
         "units": [{"lectura": u["lectura"], **{k: u[k] for k in DETAIL_UNIT if k in u}} for u in p["units"]],
         "rows": [{"id": r["id"], **{k: r[k] for k in DETAIL_ROW if k in r}} for r in p["tramos"]]}
    for r in p["tramos"]:
        search_t.append({"id": r["id"], "p": p["id"], "num": r["num"], "t": r["name"], "temas": r.get("temas"), "clave": r.get("clave")})
    index.append(q); _dump(d, os.path.join(DATA, "rutas", p["id"] + ".json"))
lec_index = {lid: {k: d[k] for k in INDEX_LEC if k in d and d[k] not in (None, [])} for lid, d in LEC.items()}
lec_detail = {lid: {k: v for k, v in d.items() if k not in INDEX_LEC + ("id",)} for lid, d in LEC.items()}
search_l = [{"id": lid, "t": d["t"], "casa": d.get("casa"), "temas": d.get("temas_lista") or d.get("temas"), "clave": d.get("clave"), "en": d["en"]} for lid, d in LEC.items()]
_dump({"rutas": index, "lecturas": lec_index, "materias": MATERIAS_OUT, "equivalencias": EQUIV_OUT, "grafo": GRAFO_OUT, "base": BASE, "mapa": MAPA,
       "areas": AREAS, "pending": pending, "cero": CERO_OUT, "renombres": RENOMBRES, "referencia": REFERENCIA,
       "problemas": PROBLEMAS_OUT}, os.path.join(DATA, "indice.json"))
_dump(lec_detail, os.path.join(DATA, "lecturas.json"))
_dump({"lecturas": search_l, "tramos": search_t}, os.path.join(DATA, "busqueda.json"))
_a, _b = _readme.index(REF_MARKS[0]) + len(REF_MARKS[0]), _readme.index(REF_MARKS[1])
_cell = lambda f, c: f[c] if isinstance(f[c], str) else "; ".join(x["t"] for x in f[c]) or "—"
_table = "\n".join(["| " + " | ".join(REF_HEAD) + " |", "|" + "---|" * len(REF_HEAD)] + ["| " + " | ".join(_cell(f, c) for c in REF_COLS) + " |" for f in REFERENCIA])
_notas = [f"- **{f['materia']}.** {f['nota']}" for f in REFERENCIA if f.get("nota")]
if _notas: _table += "\n\nNotas de la tabla:\n" + "\n".join(_notas)
if _readme[_a:_b] != "\n" + _table + "\n":  # the README's reference table, rewritten only when it changes
    open(README, "w").write(_readme[:_a] + "\n" + _table + "\n" + _readme[_b:])
for f in os.listdir(os.path.join(DATA, "rutas")):  # a route that no longer exists leaves no file behind
    if f[:-5] not in BY_ID: os.remove(os.path.join(DATA, "rutas", f))
for p in ROUTES:
    c = p["costo"]
    print(f"{p['id']}: {len(p['units'])} unidades, {len(p['tramos'])} tramos, {c['propias']} páginas propias, {c['desde_cero']} desde cero")
print(f"{len(LEC)} lecturas, {len(ROW)} tramos, {len(MATERIAS)} materias -> {os.path.relpath(OUT, ROOT)} y site/data/")

# Cache which entries start mid-page, so a checkout without the extracted texts resolves the same pages.
mid = dict(MID_CACHE)
for k in BOOKS:
    if _text(k): mid[k] = sorted(MID_SEEN.get(k, set()))
json.dump({k: v for k, v in sorted(mid.items()) if v}, open(_MID_FILE, "w"), indent=0)
