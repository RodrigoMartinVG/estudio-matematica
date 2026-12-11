"""Generator of the v3 model (DISENO-MODELO-V3.md, section 3): reads the catalog of readings (progtool/lecturas/), the
routes (progtool/programs/) and the materias (progtool/materias/<id>.json, in the order of progtool/base.json), and writes
.build/programs.json (everything, for the checks; not in Git) and site/data/ (what the page loads, in Git).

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
  materia's), `costo`, `cierre` (the pieces it needs, for adding routes up in «Mi plan»), `resumen` (the materias it
  asks for, fuerte and puntual, with the hours it brings from the base, which add up to horas_desde_cero with its own, and
  the routes whose goal tramos it needs or consults), `completa` (where it completes a materia of the base, in each of
  the page's three lists), `arranque`, `etapa` and `saltos`;
- `materias`: [materia], with `camino` (ordered by the graph), `costo` (its path's; indice.json adds the hours from
  scratch, with what it asks before, of its ficha: `horas_desde_cero` and, when it is more, `horas_aconsejado`), `rutas`
  (the routes that ask for it, computed), `alternativas` with their cost and `problemas` (how many exam problems its
  pieces have);
- `grafo`: {piece: [[piece it requires, weight] or [..., "fuerte", "libro"]]}; what a piece requires can be a materia
  («m:<id>»), the beginning of a materia's path up to a piece («m:<id>@<piece>») or an equivalence («e:<id>»);
- `hasta`: {«m:<id>@<piece>»: the ways that meet it, each form of the materia cut after the piece, or whole if it does
  not have it};
- `base` (intro, explanations, sources and the suggested ways through the core, `recorridos`), `areas` and `cero`.
indice.json also carries `referencia`, the reference bibliography of progtool/referencia.json, which this file also
writes into README.md, between its two marks, and `problemas`, the figures of «Acerca de» on the exam problems.
"""
import collections, heapq, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from books import resolve, BOOKS, SOLUCIONES, _find, _end, _text, MID_CACHE, MID_SEEN, _MID_FILE
from catalogo import CATALOGO, load_routes, load_tramos, load_materias, load_base, load_equivalencias, materia_pieces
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
ROW = {}  # tramo id -> (its owner: a route id, or «tramos/<libro>» for a book without a route; index)


def goal_tramos(pid, nx):
    """The goal tramos of `nx` (a route's `next`, or the file of a book without a route), resolved to pages, with their
    hours, registered in ROW and PAGES under the owner pid."""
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
    return rows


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
    rows = goal_tramos(pid, nx)
    if nx:
        p["next"] = {"title": nx.get("title"), "book": nx.get("book")}
    p["tramos"] = rows
    st = sorted({r["etapa"] for r in rows if r.get("etapa")}, key=ETAPAS.index)
    if st: p["etapa"] = {"desde": st[0], "hasta": st[-1]}
    ROUTES.append(p)
# The tramos of a book without a route (progtool/tramos/<libro>.json, model v4, stage E): the same rows, read with the
# same rules, under the owner «tramos/<libro>». They are no route (no units, steps or costs of a route), but they are in
# the graph, in their materias and in their destination like any goal tramo, and BY_ID finds them through ROW.
SIN_RUTA = []
for b, spec in sorted(load_tramos().items()):
    if spec.get("book") != b: fail(f"tramos/{b}.json: su `book` es {spec.get('book')!r}, no el nombre del archivo")
    SIN_RUTA.append({"id": "tramos/" + b, "libro": b, "tramos": goal_tramos("tramos/" + b, dict(spec, book=b))})
BY_ID = {p["id"]: p for p in ROUTES + SIN_RUTA}
RUTA_IDS = {p["id"] for p in ROUTES}

MAT = load_base()  # what belongs to no materia: their order and the texts of the base page
MATERIAS = load_materias()
MAT_BY_ID = {m["id"]: m for m in MATERIAS}
NIVELES_M = ("calificacion", "area", "grado", "especialidad")


def piece_exists(k):
    return (k.startswith("l:") and k[2:] in LEC) or (k.startswith("t:") and k[2:] in ROW)


def ref_key(o):
    """The key of a requirement: a piece («l:…», «t:…»), a materia («m:<id>»), the beginning of a materia's path up to a
    piece («m:<id>@<piece>», from {"m": <id>, "hasta": <piece>}) or an equivalence («e:<id>»)."""
    if "m" in o and "hasta" in o: return f"m:{o['m']}@{o['hasta']}"
    return ("l:" + o["l"]) if "l" in o else ("t:" + o["t"]) if "t" in o else ("m:" + o["m"]) if "m" in o else ("e:" + o["e"])


mat_id = lambda z: z[2:].split("@")[0]  # the materia of «m:<id>» or «m:<id>@<piece>»
hasta_de = lambda z: z.split("@", 1)[1] if z.startswith("m:") and "@" in z else None  # the piece of «m:<id>@<piece>»


# A requirement can name a materia («m:<id>»): it is met by the materia's path or by any of its alternatives («vale
# igual»), so that what the base already declares equivalent is not counted twice (DISENO-MODELO-V3.md, section 2).
_ks = lambda v: ["l:" + x for x in v.get("lecturas", [])] + ["t:" + x for x in v.get("tramos", [])]
OPTIONS = {"m:" + m["id"]: [list(m.get("camino") or [])] + [list(a.get("piezas") or []) for a in m.get("alternativas", [])] for m in MATERIAS}

# The materia is the only container (model v4, stage C): every piece is in exactly one materia, with a role (its path, an
# alternative, its first pass, its optionals or review). `PIECE_MAT` says which and `ROLE` with what role.
PIECE_MAT, ROLE = {}, {}
_MAT_KEYS = ("id", "t", "area", "nivel", "canon", "provisorio", "temario", "al_terminar", "camino", "alternativas", "primera_vuelta",
             "opcionales", "repaso", "nota", "varia", "licenciatura", "_archivo")
for m in MATERIAS:
    w = f"materias/{m.get('_archivo')}.json"
    if m.get("id") != m.get("_archivo"): fail(f"{w}: su id es {m.get('id')}, no el nombre del archivo")
    if m.get("_archivo") not in MAT.get("orden", []): fail(f"{w}: no está en el orden de progtool/base.json")
    if set(m) - set(_MAT_KEYS): fail(f"{w}: campos que no son de una materia: {sorted(set(m) - set(_MAT_KEYS))}")
    if not (isinstance(m.get("t"), str) and m["t"].strip()): fail(f"{w}: falta el título")
    if m.get("nivel") not in NIVELES_M: fail(f"{w}: nivel {m.get('nivel')!r}, no uno de {', '.join(NIVELES_M)}")
    if not m.get("camino"): fail(f"{w}: no tiene camino")
    if not (isinstance(m.get("temario"), list) and all(isinstance(x, dict) and isinstance(x.get("t"), str) and isinstance(x.get("programas"), list) for x in m["temario"])):
        fail(f"{w}: el temario es [{{t, programas}}]")
    if not (isinstance(m.get("al_terminar"), list) and all(isinstance(x, str) and x.strip() for x in m["al_terminar"])): fail(f"{w}: «al_terminar» es una lista de oraciones")
    for k, role in materia_pieces(m):
        if not piece_exists(k): fail(f"{w}: {role} nombra {k}, que no existe"); continue
        if k in PIECE_MAT and PIECE_MAT[k] != m["id"]: fail(f"{k} está en dos materias: {PIECE_MAT[k]} y {m['id']}")
        elif k in PIECE_MAT: fail(f"{w}: {k} está dos veces ({ROLE[k]} y {role})")
        PIECE_MAT[k], ROLE[k] = m["id"], role
for i in MAT.get("orden", []):
    if i not in MAT_BY_ID: fail(f"base.json: el orden nombra la materia {i}, que no tiene archivo")
for lid in LEC:
    if "l:" + lid not in PIECE_MAT: fail(f"l:{lid} no está en ninguna materia")
for tid in ROW:
    if "t:" + tid not in PIECE_MAT: fail(f"t:{tid} no está en ninguna materia")
REPASO = {k for k, r in ROLE.items() if r == "repaso"}  # pieces that repeat what their materia's path assumes
# An equivalence («e:<id>», progtool/equivalencias.json) is met the same way, by any of its forms: two or more readings of
# one topic at one level (model v4, stage A). Only its forms, never a whole materia: asking for Lee 2–4 does not bring
# Munkres §§30–38.
EQUIV = load_equivalencias()["equivalencias"]
EQ_BY_ID, SUBE = {}, set()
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
    if e.get("de_menos_a_mas") not in (None, True): fail(f"equivalencias.json, {e.get('id')}: `de_menos_a_mas` es true o no va")
    if e.get("de_menos_a_mas"): SUBE.add("e:" + e["id"])
isOpt = lambda z: z[:2] in ("m:", "e:")  # a requirement met by one of several ways: a materia or an equivalence


def cubre(z, g, f):
    """Whether form g of a materia or an equivalence z stands for its form f, which is then review: always, except in an
    equivalence whose forms go from less to more (`de_menos_a_mas`, stage E), where only a later form covers an earlier
    one: Lee *Smooth* 14–16 covers Munkres 5–8, not the other way round (Munkres does not give Lee 1–13)."""
    return z not in SUBE or OPTIONS[z].index(g) > OPTIONS[z].index(f)
EQ_OF = {}  # piece -> the equivalences it is a form of
for z, fs in OPTIONS.items():
    if z.startswith("e:"):
        for k in {k for f in fs for k in f}: EQ_OF.setdefault(k, []).append(z)
# A requirement can ask for the beginning of a materia's path, up to a piece ({"m": <id>, "hasta": <piece>}, stage E):
# it is met by any form of the materia, cut after that piece if the form has it, whole if not (the same rule as the
# contracts, check/contratos.py). Its ways (`HASTA`, filled with the graph) meet requirements like a materia's (`WAYS`
# has both), but they are not a materia: review is judged only against whole forms of materias and equivalences
# (`OPTIONS`), so a form is never review because the beginning of another one is done.
HASTA = {}


# ---------- 2. The graph ----------

GRAFO = {}  # piece -> [(piece it requires, weight, por, libro, tipo)]
_edge = lambda o: (ref_key(o), o.get("w"), o.get("por"), False, o.get("tipo", "usa"))
for lid, d in CATALOGO.items():
    GRAFO["l:" + lid] = [_edge(o) for o in d.get("requiere", [])]
for p in ROUTES + SIN_RUTA:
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
        if not hasta_de(z) or z in HASTA: continue
        m, x = mat_id(z), hasta_de(z)
        if "m:" + m not in OPTIONS: fail(f"{k} pide la materia {m} hasta {x}, y la materia no existe"); continue
        fs = OPTIONS["m:" + m]
        if not any(x in f for f in fs): fail(f"{k} pide la materia {m} hasta {x}, que no está en ninguna de sus formas"); continue
        if all(f[-1] == x for f in fs if x in f): fail(f"{k} pide la materia {m} hasta {x}, que es una forma entera: va «m:{m}»"); continue
        HASTA[z] = [f[:f.index(x) + 1] if x in f else list(f) for f in fs]
WAYS = {**OPTIONS, **HASTA}
for k, edges in GRAFO.items():
    for z, w, por, _, t in edges:
        if w not in W_RANK: fail(f"{k} pide {z} sin peso válido ({w})")
        if not (piece_exists(z) or z in WAYS or hasta_de(z)): fail(f"{k} pide {z}, que no existe")  # a «hasta» said why above
        if z == k: fail(f"{k} se pide a sí misma")
        if t not in TIPOS: fail(f"{k} pide {z} con un tipo que no es {', '.join(TIPOS)} ({t})")
        if t != "usa" and not (isinstance(por, str) and por.strip()): fail(f"{k} pide {z} como {t}: tiene que decir por qué («por»)")
        if t == "consulta" and w == "fuerte": fail(f"{k} pide {z} como consulta: lo que solo se consulta no es fuerte")


def adjacency(follow):
    """What each piece requires along the edges `follow(w, tipo, z)` accepts: pieces (`strong`) and requirements met by
    one of several ways, materias and equivalences (`mreq`)."""
    return ({k: [z for z, w, _, _, t in v if follow(w, t, z) and not isOpt(z)] for k, v in GRAFO.items()},
            {k: [z for z, w, _, _, t in v if follow(w, t, z) and isOpt(z)] for k, v in GRAFO.items()})


# The edges each computation follows: fuerte of type `usa` (the minimum); fuerte of type `usa` or `madurez` (the advised
# cost), except `madurez` to a piece that its materia lists as review (stage C: Munkres 1, Durrett 1, tom Dieck 11…: it is
# not advised for maturity; if something uses it, it is in the minimum like any piece); every fuerte `usa` or `madurez`
# edge («orden»: the order of every list, where a review piece still goes before what would read it); and, to tell a
# route's own content from what its pieces only use, also what they consult (`ref`).
ADJ = {USA: adjacency(lambda w, t, z: w == "fuerte" and t == "usa"),
       USA_MAD: adjacency(lambda w, t, z: w == "fuerte" and (t == "usa" or (t == "madurez" and z not in REPASO))),
       "orden": adjacency(lambda w, t, z: w == "fuerte" and t in USA_MAD),
       "ref": adjacency(lambda w, t, z: (w == "fuerte" and t in USA_MAD) or t == "consulta")}
STRONG, MREQ = ADJ["orden"]


def pick_option(m, there, prefer=(), excl=()):
    """Which pieces a requirement to materia m brings, given the pieces `there`: none when a way through it is complete;
    the way that `prefer` (a route's own pieces) completes, if any; the path when no way is started; else the way that
    adds fewest pages (the path on a tie). The pieces of review (`excl`) are never there: a way with one of them is taken
    only if every way has one, and they are not brought."""
    ops, excl = WAYS[m], set(excl)
    if any(set(o) <= there for o in ops): return []
    idx = [i for i, o in enumerate(ops) if not set(o) & excl] or list(range(len(ops)))
    out = lambda i: [z for z in ops[i] if z not in there and z not in excl]
    for i in idx:
        if set(ops[i]) <= there | set(prefer): return out(i)
    if not any(set(ops[i]) & there for i in idx): return out(idx[0])
    have = {pg for x in there for pg in PAGES.get(x, {})}
    new = lambda o: len({pg for x in o if x not in there for pg in PAGES.get(x, {})} - have)
    return out(min(idx, key=lambda i: (new(ops[i]), i)))


def cubierta(x, have):
    """Whether piece x is in a form of a materia or an equivalence while another form, one without x, is all in `have`."""
    return any(x in f and any(g and x not in g and set(g) <= have and cubre(z, g, f) for g in fs) for z, fs in OPTIONS.items() for f in fs)


def closure(starts, have=(), prefer=(), tipos="orden", skip=False, excl=()):
    """The pieces `starts` need, themselves included, following fuerte edges of the types `tipos` (by default `usa` and
    `madurez`, the order of the lists; `USA` for the minimum, `USA_MAD` for the advised cost, "ref" also through what is
    consulted). Unit 0 stays out. A requirement to a materia or an equivalence brings the way `pick_option` chooses: what
    is gathered and what is in `have` (what an earlier step already placed) count as there, and `prefer` (the route's own
    pieces) is the way to take when it completes one. A start can be such a requirement too (a destination: a materia,
    an exam block). With `skip`, what is in `have` is not walked either: its requirements are met already (a step of a
    plan). `excl` is the review of the costs: it is not walked and it meets no requirement (`pick_option`); a requirement
    to a piece of review is met by what it repeats, a form all in `have`, or else the form `pick_option` chooses of its
    equivalence, which is walked."""
    strong, mreq_ = ADJ[tipos]
    have, excl, seen, todo, mreq = set(have), set(excl), set(), [x for x in starts if not isOpt(x)], [x for x in starts if isOpt(x)]
    while True:
        while todo:
            x = todo.pop()
            if x in seen or (skip and x in have): continue
            if x in excl:
                if not cubierta(x, have): mreq += [e for e in EQ_OF.get(x, ()) if e not in mreq]
                continue
            seen.add(x); todo += strong.get(x, [])
            mreq += [m for m in mreq_.get(x, []) if m not in mreq]
        for m in mreq: todo += pick_option(m, seen | have, prefer, excl)
        if not todo: break
    seen.discard(CERO)
    return seen


def strong_cycles():
    """Cycles of fuerte edges, as lists of pieces (Tarjan's strongly connected components with more than one node)."""
    index, low, stack, on, out, n = {}, {}, [], set(), [], [0]
    sys.setrecursionlimit(10000)
    def visit(v):
        index[v] = low[v] = n[0]; n[0] += 1; stack.append(v); on.add(v)
        for w in STRONG.get(v, []) + [z for m in MREQ.get(v, []) for o in WAYS.get(m, []) for z in o]:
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


for lid, d in LEC.items():
    for t in (d.get("lee_tramos") or {}).get("tramos", []):
        if t not in ROW: fail(f"{lid}: lee_tramos nombra {t}, que no existe")


# ---------- 3. Each route ----------

def own(p):
    """The route's own required pieces: its required units and its whole goal."""
    return {"l:" + u["lectura"] for u in p["units"] if not u.get("opt")} | {"t:" + r["id"] for r in p["tramos"]}


def listed(p):
    """Everything the route lists: its units, optional ones included, and its goal."""
    return {"l:" + u["lectura"] for u in p["units"]} | {"t:" + r["id"] for r in p["tramos"]}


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
            for x in sorted(named[k] - placed - have, key=pos.get):  # a unit already read is not repeated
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
    for j, k in enumerate(m["camino"]):
        MAT_POS.setdefault(k, (i, j))


def topo(keys):
    """`keys` in an order that respects their fuerte edges: base pieces by materia and path, then the rest."""
    keys = set(keys)
    waiting = {k: {z for z in STRONG.get(k, []) + [y for m in MREQ.get(k, []) for o in WAYS[m] for y in o] if z in keys} for k in keys}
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
    """Whose step it is, seen from route p: the route's (one of its units or of its tramos) or the base's, with its
    materia (the only container since stage C: a piece another route reads is of its materia)."""
    return {"de": "ruta", "m": PIECE_MAT[k]} if k in listed(p) else {"de": "base", "m": PIECE_MAT[k]}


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
# («repaso»): it is shown apart, with its hours, it is not added, it does not bring its own requirements and it meets
# none (a requirement to it is met by the form that stays, which is walked: the two costs are closed). What is only
# consulted (`consulta`) is in no cost. The same functions give a route from scratch, a route after Medida and each step
# of «Mi plan» (the page has them in site/src/js/modelo.js: planStep).
USES = ADJ[USA][0]  # what each piece uses, directly: a piece of a materia that something else uses is never review


def repaso_de(cl, have, pos, prefer=(), goal=()):
    """The pieces of `cl` that repeat content already there: a form of an equivalence or of a materia whose other form is
    complete in `have` (done before). Inside one step, for an equivalence: when two of its forms are in `have | cl`,
    the one that is the step's own (in `prefer`, the route's own pieces) stays, or else the one with a piece of the goal
    (`goal`: Aluffi II when Aluffi and a book that asks for Artin's groups are one step), or else the one that completes
    first (by `pos`, the step's order), and the other is review (Evans 5–6 after Brezis 8–9 in Funcional); in an
    equivalence from less to more, the last one stays (`cubre`). A form with something in `have` was started and is not
    review; nor a form that no form there covers; nor a piece of a materia that is in a complete way through it, or that
    something else in `have | cl` uses (`usa`) from outside its form.
    Since stage E (A4), a materia too inside one step, as an equivalence: when two of its forms are complete in
    `have | cl` (without what is review already), the one that stays is chosen as an equivalence's, and a piece of the
    other is review unless it is in the form that stays, of the goal or the step's own, a form of an equivalence (it
    follows the equivalence's choice), or used (`usa`) by something there from outside its form or from the form that
    stays. The exam's «todo» of Álgebra read both ways through Módulos, Artin's and Aluffi's, and counted both; after
    Atiyah–Macdonald, which completes Artin's, Aluffi's was review. A form read only in part inside the step is not review
    (see site/src/pruebas/monotonia.js for why)."""
    allp, rep, prefer, goal = have | cl, set(), set(prefer), set(goal)
    elige = lambda forms: lambda f: (not set(f) <= prefer | have, not set(f) & goal, max(pos.get(k, 1 << 20) for k in f if k not in have), forms.index(f))
    for z, forms in OPTIONS.items():
        forms = [f for f in forms if f]
        done = [f for f in forms if set(f) <= have]
        if not done:
            if not z.startswith("e:"): continue
            inside = [f for f in forms if set(f) <= allp]
            if not inside: continue
            done = [max(inside, key=forms.index)] if z in SUBE else [min(inside, key=elige(forms))]
        for f in forms:
            if f in done or set(f) & have or not any(cubre(z, g, f) for g in done): continue
            for k in set(f) & cl:
                if z.startswith("m:"):
                    if any(k in g for g in done): continue
                    if any(x not in f and k in USES.get(x, ()) for x in allp): continue
                rep.add(k)
    there = allp - rep
    for z, forms in OPTIONS.items():
        if not z.startswith("m:"): continue
        forms = [f for f in forms if f]
        if any(set(f) <= have for f in forms): continue
        inside = [f for f in forms if set(f) <= there]
        if len(inside) < 2: continue
        g = min(inside, key=elige(forms))
        for f in inside:
            if f is g or set(f) & have: continue
            for k in set(f) & cl - rep:
                if k in g or k in goal or k in prefer or k in EQ_OF: continue
                if any((x not in f or x in g) and k in USES.get(x, ()) for x in there): continue
                rep.add(k)
    return rep


def otra_forma(k, H):
    """The materias and equivalences («m:…», «e:…») of which piece k is in a form while another form, one without k, is
    complete in `H`, apart from what the two forms share: an alternative of a materia can share pieces with its path
    (Aluffi IV is in both ways through Grupos y anillos, so Aluffi III.1–III.4 repeats Artin once Artin is there)."""
    out = []
    for z, forms in OPTIONS.items():
        for f in forms:
            if k not in f: continue
            if any(g is not f and k not in g and (d := set(g) - set(f)) and d <= H and cubre(z, g, f) for g in forms):
                out.append(z); break
    return out


def repaso_trae(rep, cl, have, mn):
    """What review brings (stage C): a piece of review brings what its form needs. The requirements (fuerte, `usa`, the
    tramo before in the book included) of a piece of review that are not in the closure `cl` nor in `have`, and are
    themselves another form of a materia or an equivalence already complete in the minimum `mn` (or in `have`), are
    review too, and so are theirs, by the same rule. They are listed apart, with their hours, and add to no cost:
    Aluffi III.1–III.4, which Aluffi III.5–III.7 reads first, once Artin's groups and rings are there."""
    H, out, todo = set(have) | set(mn), set(), list(rep)
    while todo:
        x = todo.pop()
        for z in USES.get(x, ()):
            if z in cl or z in have or z in rep or z in out or z == CERO: continue
            if otra_forma(z, H): out.add(z); todo.append(z)
    return out


def _minimo(R, have, prefer, pos):
    """The minimum and its review: the review found in one pass is excluded from the next (`closure`'s `excl`), so that it
    walks nothing and meets nothing, the form that stays is walked and the minimum is closed."""
    have, rep = set(have), set()
    while True:
        cm = closure(R, have, prefer, USA, skip=True, excl=rep) - have - rep
        new = repaso_de(cm, have, pos, prefer, R) - rep
        if not new: return cm, rep
        rep |= new


def minimo(R, have=(), prefer=(), pos=None):
    """(what the goal `R` adds to `have` following `usa`, its review, with what that review brings)."""
    cm, rep = _minimo(R, set(have), prefer, pos or {})
    return cm, rep | repaso_trae(rep, cm, have, cm)


def repaso_rol(S, have):
    """The pieces with the role of review in their materia that something of `S` advises for maturity (`madurez`): they
    do not enter the advised cost; they are shown as its review, apart, and bring nothing (stage C)."""
    return {z for x in S for z, w, _, _, t in GRAFO.get(x, []) if w == "fuerte" and t == "madurez" and z in REPASO and z not in S and z not in have}


def aconsejado(R, have=(), prefer=(), pos=None):
    """(the minimum, its review, the advised cost and its review), with `have` what is done: the advised cost is the
    closure through `usa` and `madurez` of the goal and its minimum; a piece it adds that repeats a form the minimum (or
    `have`) already has complete is review, and so is a piece of review of its materia that it would read for maturity.
    Each review comes with what it brings (`repaso_trae`), which walks nothing: the two costs stay as they were."""
    have, pos = set(have), pos or {}
    mn, rm = _minimo(R, have, prefer, pos)
    rep = set(rm)
    while True:
        S = closure(list(R) + sorted(mn), have, prefer, USA_MAD, skip=True, excl=rep) - have - rep
        new = (repaso_de(S - mn, have | mn, pos, prefer) | repaso_rol(S, have)) - rep
        if not new: return mn, rm | repaso_trae(rm, mn, have, mn), S, rep | repaso_trae(rep, S, have, mn)
        rep |= new


def no_cerrado(S, have=(), R=()):
    """What leaves a minimum or an advised cost `S` (with `have` there already) not closed: each start of `R` and each
    fuerte requirement of type `usa` (the tramo before in its book included) of each piece of S has to be met inside
    S | have: the piece is there, or it is of a form of an equivalence or a materia whose other form is whole there
    (review: since stage E a materia's too, inside one step), when that form covers it (`cubre`); a materia or an equivalence, when a
    form of it has each piece there in that sense (an equivalence between materias: Stein–Shakarchi's Fourier, review once
    Grafakos §§2.1–2.2 and 3.1–3.3 are there, does not leave Fourier elemental without its form). Unit 0, which every
    closure leaves out, counts as there."""
    H, have = set(S) | set(have) | {CERO}, set(have)
    def hay(k):
        if k in H: return True
        return any(k in f and any(g and k not in g and set(g) <= H and cubre(e, g, f) for g in fs) for e, fs in OPTIONS.items() for f in fs)
    def ok(z):
        if isOpt(z): return any(f and all(hay(k) for k in f) for f in WAYS[z])
        return hay(z)
    strong, mreq = ADJ[USA]
    return [r for r in R if not ok(r)] + [f"{x} → {z}" for x in sorted(S) for z in strong.get(x, []) + mreq.get(x, []) if not ok(z)]


def cerrado(where, R, mn=None, ac=None, have=(), have_ac=None):
    """Fails if the minimum `mn` or the advised cost `ac` of the goal `R` is not closed (no_cerrado), with `have` there
    already (`have_ac` for the advised cost, if it is another). For the advised cost the minimum counts as there, as in
    `aconsejado`: a piece of a form of a materia whose other form is whole in the minimum is review there (since stage E:
    Matsumura §§16–18 advise homological algebra for maturity)."""
    for name, S, H in (("el mínimo", mn, have), ("el aconsejado", ac, set(have if have_ac is None else have_ac) | set(mn or ()))):
        if S is not None and (bad := no_cerrado(S, H, R)): fail(f"{where}: {name} no es cerrado: {', '.join(bad[:4])}{' …' if len(bad) > 4 else ''}")


def objetivo(p):
    """What route p studies for its own sake: its goal tramos and the required units that none of its own pieces asks for
    (fuerte, of type `usa` or `madurez`, or to consult). A unit that one of them asks for is a requirement like any other:
    its type says in which cost it goes (Reid, for Shafarevich, is advised)."""
    o = own(p); strong, mreq = ADJ["ref"]
    asked = {z for k in o for z in strong.get(k, [])} | {x for k in o for m in mreq.get(k, []) for f in WAYS[m] for x in f}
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
                    way = max((f for f in WAYS[z] if f), key=lambda f: (len(set(f) & inset), -WAYS[z].index(f)))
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
            if z == k or (isOpt(z) and any(k in f for f in WAYS[z])):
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
        cerrado(p["id"], R, mn, ac)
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
    # equivalences whose other form is already there (review), or, for a piece its materia lists as review that the route
    # would read for maturity, that materia (`rol`) and the `por` of those requirements; for a piece that a piece of
    # review needs (`repaso_trae`), the pieces of review that use it (`para`) and what it is another form of.
    def razon(k, t):
        if t == "repaso":
            de = sorted(z for z, fs in OPTIONS.items() if any(k in f and any(set(g) <= (mn | ac) and k not in g and cubre(z, g, f) for g in fs) for f in fs))
            para = sorted(x for x in ra if k in USES.get(x, ())) if not de else []
            if para and k not in REPASO: return {"de": sorted(otra_forma(k, mn)), "para": para}
            if de or ROLE.get(k) != "repaso": return {"de": de}
            return {"de": [], "rol": PIECE_MAT[k], **({"por": por} if (por := motivo(p, k, "madurez", ac, None)) else {})}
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
    cerrado(f"{p['id']}, tras Medida", R, mnM, acM, mm["mn"], mm["ac"])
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
    # What it asks for: the materias of the base whose pieces it needs (fuerte, in the minimum), and what its own pieces
    # only consult (puntual). Since stage C every piece is of a materia, also the readings the route lists as units and
    # the tramos of other goals; the route's own tramos do not count. Apart, the routes whose goal tramos it needs
    # (fuerte) or consults (puntual): «se apoya en», and the order of the routes in «Mi plan». The hours of the minimum
    # split in two: its own pieces and the rest, which is the base (each page once).
    c = mn
    base_f, rut_f, base_p, rut_p = {}, set(), {}, set()
    for k in c - {x for x in o if x.startswith("t:")}:
        base_f.setdefault(PIECE_MAT[k], set()).add(k)
        if k.startswith("t:") and ROW[k[2:]][0] != p["id"] and ROW[k[2:]][0] in RUTA_IDS: rut_f.add(ROW[k[2:]][0])
    for k in o:
        for z, w, _, _, _ in GRAFO.get(k, []):
            if w != "puntual" or z in c or z in o or z == CERO: continue
            if isOpt(z):
                got = pick_option(z, c | o)
                if not got: continue
                if z.startswith("m:"): base_p.setdefault(mat_id(z), set()).add(z); continue
                targets = got
            else: targets = [z]
            for y in targets:
                base_p.setdefault(PIECE_MAT[y], set()).add(y)
                if y.startswith("t:") and ROW[y[2:]][0] != p["id"] and ROW[y[2:]][0] in RUTA_IDS: rut_p.add(ROW[y[2:]][0])
    morder = {m["id"]: i for i, m in enumerate(MATERIAS)}
    rorder = lambda r: BY_ID[r].get("order", 99)
    h_own, h_base = split_hours([o & c, c - o], fixed=1)
    if h_own != hp or h_own + h_base != hc: fail(f"{p['id']}: las horas propias y las de la base no suman el costo mínimo")
    p["resumen"] = {
        "base": {"fuerte": [{"m": mid, "piezas": len(ks), "horas": cost(ks)[1]} for mid, ks in sorted(base_f.items(), key=lambda kv: morder[kv[0]])],
                 "puntual": [{"m": mid, "piezas": len(ks)} for mid, ks in sorted(base_p.items(), key=lambda kv: morder[kv[0]]) if mid not in base_f],
                 "horas": h_base},
        "rutas": {"fuerte": sorted(rut_f, key=rorder), "puntual": sorted(rut_p - rut_f, key=rorder)}}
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

for m in MATERIAS:
    keys = list(m["camino"])
    pos = {k: i for i, k in enumerate(keys)}
    waiting = {k: {z for z in closure([k]) if z in pos and z != k} for k in keys}
    order = []  # the path in its order, moving a piece after what it requires
    while len(order) < len(keys):
        k = min((x for x in keys if x not in order and waiting[x] <= set(order)), key=pos.get)
        order.append(k)
    m["_camino"] = order
    pp, hh = cost(keys)
    m["costo"] = {"paginas": pp, "horas": hh}
    # its stage: the highest of the goal tramos of its path (a reading is of the licenciatura, G)
    m["etapa"] = max((BY_ID[ROW[k[2:]][0]]["tramos"][ROW[k[2:]][1]].get("etapa") or "P1" for k in keys if k.startswith("t:")), key=ETAPAS.index, default="G")
    m["problemas"] = sum(len(LEC[k[2:]].get("control", [])) if k.startswith("l:") else len(BY_ID[ROW[k[2:]][0]]["tramos"][ROW[k[2:]][1]].get("control", [])) for k in keys)
    for a in m.get("alternativas", []):
        ap, ah = cost(a["piezas"])
        a["costo"] = {"paginas": ap, "horas": ah}
    m["rutas"] = {"fuerte": [p["id"] for p in ROUTES if any(x["m"] == m["id"] for x in p["resumen"]["base"]["fuerte"])],
                  "puntual": [p["id"] for p in ROUTES if any(x["m"] == m["id"] for x in p["resumen"]["base"]["puntual"])]}
seen_path = {}
for m in MATERIAS:
    for k in m["_camino"]:
        if k in seen_path: fail(f"materias: {k} está en el camino de {seen_path[k]} y de {m['id']}")
        seen_path[k] = m["id"]


# ---------- 4b. The level of each materia, measured ----------

# progtool/examenes.json says which exams take each materia: the five general qualifying exams and two references of the
# undergraduate level, with a mark per materia (1, 0.5 or 0.25, or «supone»: they take it as known), the exams of one
# area, and to which class of exam each problem of «Comprobá» belongs (by the start of its title, the longest prefix
# wins). The level is measured with the rule of the design of model v4 (section 4.1), the first that holds deciding;
# the generator fails if it is not the one stored in the materia's file, and says why in `nivel_por`.
EXAMENES = json.load(open(os.path.join(HERE, "examenes.json")))
UMBRAL = EXAMENES.get("umbral", 2.5)
MARCAS = (1, 0.5, 0.25, "supone")
CLASES = {c: v if isinstance(v, dict) else {"t": v} for c, v in EXAMENES.get("clases", {}).items()}  # the name of each class, as {t}
for x in EXAMENES.get("programas", []):
    w = f"examenes.json, programa {x.get('id')}"
    if x.get("clase") not in ("general", "grado"): fail(f"{w}: clase {x.get('clase')!r}, no general ni grado")
    for k in ("id", "t", "examen", "url", "leido", "como_se_rinde"):
        if not (isinstance(x.get(k), str) and x[k].strip()): fail(f"{w}: falta «{k}»")
    for mid, v in (x.get("materias") or {}).items():
        if mid not in MAT_BY_ID: fail(f"{w}: la materia «{mid}» no está en progtool/materias/")
        if not isinstance(v, dict) or v.get("marca") not in MARCAS: fail(f"{w}, {mid}: la marca es 1, 0.5, 0.25 o \"supone\"")
        # what the program asks under the materia that its path does not bring, with the piece that teaches it (or null)
        for y in v.get("fuera") or []:
            if not (isinstance(y, dict) and isinstance(y.get("t"), str) and y["t"].strip()): fail(f"{w}, {mid}: cada «fuera» lleva su tema («t»)")
            if y.get("en") is not None and not piece_exists(y["en"]): fail(f"{w}, {mid}: «fuera» nombra la pieza {y['en']!r}, que no existe")
for b in EXAMENES.get("bloques", []):
    for mid in b.get("materias", []):
        if mid not in MAT_BY_ID: fail(f"examenes.json, bloque {b.get('id')}: la materia «{mid}» no está en progtool/materias/")
for e in EXAMENES.get("examenes_de_area", []):  # by hand, only where the path has no problem of the exam (with its source)
    if not (isinstance(e.get("fuente"), str) and e["fuente"].startswith("https://")): fail(f"examenes.json, examen de área «{e.get('t')}»: falta su fuente (https)")
    for mid in e.get("materias", []):
        if mid not in MAT_BY_ID: fail(f"examenes.json, examen de área «{e.get('t')}»: la materia «{mid}» no está en progtool/materias/")
for e in EXAMENES.get("examenes_comprueba", []):
    if e.get("clase") not in CLASES: fail(f"examenes.json: el prefijo «{e.get('prefijo')}» tiene la clase {e.get('clase')!r}, que no está en «clases»")
GENERALES = [x for x in EXAMENES.get("programas", []) if x.get("clase") == "general"]
GRADO_Q = [x for x in EXAMENES.get("programas", []) if x.get("clase") == "grado"]
_PREFIJOS = sorted(EXAMENES.get("examenes_comprueba", []), key=lambda e: -len(e["prefijo"]))


def prefijo_de(t):
    """The entry of `examenes_comprueba` of a problem of «Comprobá»: the longest prefix of its title (None if none)."""
    return next((e for e in _PREFIJOS if t.startswith(e["prefijo"])), None)


def clase_de(t):
    """The class of exam of a problem of «Comprobá», by the longest prefix of its title (None if none matches)."""
    return (prefijo_de(t) or {}).get("clase")


def examen_nombre(t):
    """The name of the exam of a problem of «Comprobá»: its title up to the date, without the part («UCLA, lógica» from
    «UCLA, lógica, Fall 2001, problema 7»; «UNAM, examen general de Topología Algebraica» from «…, semestre 2024-1,
    problema 3»; «…, examen preliminar de probabilidad» from «…, examen preliminar de probabilidad (parte I), …»)."""
    out = []
    for s in t.split(", "):
        if re.search(r"\b\d{4}\b|sin fecha", s): break
        out.append(s)
    return re.sub(r"\s*\(parte [IVX\d]+\)$", "", ", ".join(out))


def examenes_de_area(m):
    """The exams of one area that take materia m, measured, as [{t, url}]: those with problems of class A
    (`examenes_comprueba`) in its path, by name, with the link of the first of them; and, only for a materia whose path
    has none, the ones progtool/examenes.json lists by hand («examenes_de_area»), with their source."""
    ex = {}
    for k in m["_camino"]:
        for c in control_of(k):
            if clase_de(c.get("t", "")) == "A": ex.setdefault(examen_nombre(c["t"]), c.get("url"))
    for e in EXAMENES.get("examenes_de_area", []):
        if m["id"] in e.get("materias", []): ex.setdefault(e["t"], e["fuente"])
    return [{"t": t, **({"url": u} if u else {})} for t, u in sorted(ex.items())]


def control_of(k):
    """The exam problems of «Comprobá» of a piece."""
    if k.startswith("l:"): return [c for c in LEC[k[2:]].get("control") or [] if isinstance(c, dict)]
    return [c for c in BY_ID[ROW[k[2:]][0]]["tramos"][ROW[k[2:]][1]].get("control") or [] if isinstance(c, dict)]


_num = lambda x: f"{x:g}".replace(".", ",")
_base = lambda t: re.sub(r"\s*\(.*\)$", "", t)  # «UCLA (áreas)» -> «UCLA»
_lista = lambda xs: ", ".join(xs[:-1]) + " y " + xs[-1] if len(xs) > 1 else "".join(xs)
_ETAPA_ORD = {"G": 0, "P1": 1, "P2": 2}


def nivel_de(m):
    """The measured level of a materia, why, its score (the sum of its marks in the five general exams) and the share of
    the hours of its path that have exam problems of each class. The rule, in order (the first that holds decides):
    1. calificación: its syllabus is in at least 2.5 of the 5 general qualifying exams;
    2. especialidad: if not, when some text of its path is of stage P2;
    3. grado: if not, when the undergraduate references take it (Berkeley's prelim, UCLA's Basic) or a general exam takes it
       as known;
    4. área: if not, when one or two general exams take it (a score of at least 1), an exam of one area does, its path has
       qualifying problems (general or of an area) in half its hours, or Part III problems in half its hours with no P2 text;
    5. by default, grado if it is a materia of the licenciatura, its path has a G text that is not only readings, or final
       or undergraduate prelim problems cover half its hours; if not, área, with no data."""
    mid = m["id"]
    marks = {x["id"]: x["materias"][mid]["marca"] for x in EXAMENES.get("programas", []) if mid in (x.get("materias") or {})}
    name = {x["id"]: _base(x["t"]) for x in EXAMENES.get("programas", [])}
    exam = {x["id"]: x.get("examen", "") for x in EXAMENES.get("programas", [])}
    full = {x["id"]: x["t"] for x in EXAMENES.get("programas", [])}
    gen = [x["id"] for x in GENERALES if x["id"] in marks and marks[x["id"]] != "supone"]
    score = math.fsum(marks[g] for g in gen)
    sabido = [p for p, v in marks.items() if v == "supone"]
    grado = [x["id"] for x in GRADO_Q if x["id"] in marks and marks[x["id"]] != "supone"]
    keys = m["camino"]; H = math.fsum(sorted(cost([k])[1] for k in keys)) or 1
    cov = collections.Counter()
    for k in keys:
        cls = {clase_de(c.get("t", "")) for c in control_of(k)} - {None}
        for c in cls: cov[c] += cost([k])[1]
        if cls & {"G", "A"}: cov["GA"] += cost([k])[1]
    f = {c: v / H for c, v in cov.items()}
    et = max((_ETAPA_ORD[BY_ID[ROW[k[2:]][0]]["tramos"][ROW[k[2:]][1]].get("etapa") or "P1"] for k in keys if k.startswith("t:")), default=0)
    solo_lecturas = all(k.startswith("l:") for k in keys)
    areaex = [e["t"] for e in examenes_de_area(m)]
    quien = _lista([name[g] + ("" if marks[g] == 1 else " en parte") for g in gen])
    temario = f"temario de {_num(score)} de las {len(GENERALES)} calificaciones generales" + (f" ({quien})" if gen else "")
    if score >= UMBRAL: return "calificacion", temario, score, f
    if et == 2:
        return "especialidad", "un texto de su camino es de especialidad (P2)" + (f"; {temario}" if gen else ", y ninguna calificación general la toma"), score, f
    if grado or sabido:
        parts = []
        if grado: parts.append("la toma" + ("n" if len(grado) > 1 else "") + " " + _lista([f"{name[x]} ({exam[x]}" + ("" if marks[x] == 1 else ", en parte") + ")" for x in grado]))
        if sabido: parts.append("la da" + ("n" if len(sabido) > 1 else "") + " por sabida " + _lista([full[x] for x in sabido]))
        return "grado", "; ".join(parts), score, f
    if score >= 1 or areaex or f.get("GA", 0) >= 0.5:
        parts = []
        if score >= 1: parts.append(temario)
        if areaex: parts.append(("exámenes de área: " if len(areaex) > 1 else "examen de área: ") + _lista([f"«{x}»" for x in areaex]))
        if not parts: parts.append(f"problemas de calificación en el {round(100 * f['GA'])} % de sus horas")
        return "area", "; ".join(parts), score, f
    if f.get("P3", 0) >= 0.5 and et <= 1:
        return "area", f"problemas de Part III (primer año de posgrado) en el {round(100 * f['P3'])} % de sus horas", score, f
    if m.get("licenciatura"): return "grado", "materia de la licenciatura", score, f
    if et == 0 and not solo_lecturas: return "grado", "texto de grado (G)", score, f
    if f.get("GB", 0) + f.get("C", 0) >= 0.5: return "grado", "problemas de finales o del prelim de grado en la mitad de sus horas", score, f
    return "area", "sin dato de examen: nivel por defecto", score, f


BORDE = 3  # from the threshold up to 3 of 5: what only some programs take («lo que piden algunos»)
for m in MATERIAS:
    nv, por, score, f = nivel_de(m)
    if nv != m["nivel"]: fail(f"materias/{m['id']}.json: su nivel guardado es {m['nivel']}, pero el medido es {nv} ({por})")
    m["nivel_por"], m["puntaje"] = por, round(score, 2)
    if nv == "calificacion" and score < BORDE: m["borde"] = True


# ---------- 4c. The ficha of each materia, and the exams as destinations ----------

# site/data/materias.json has, for each materia, what its page shows beyond the index: why its level (`nivel_por`,
# `puntaje`, `piden` by program, the exams of one area), its syllabus and «al terminar», its texts with their labels
# (exigencia, solutions, free), «con qué corregirte» (the books with solutions of its pieces, the readings at the side
# included), what it asks of other materias (whole or in part, in the minimum and in the advised cost), the exam problems
# of its path by class (as [piece, index in its «Comprobá»]), its hours from scratch and, for a materia of specialty, the
# routes whose goal it is a piece of. site/data/examenes.json has the exams as destinations: each block of the qualifying
# exam and each program with what is common and what only some take, with the minimum and the advised cost from scratch,
# and the mock exams (`simulacro`): the problems of one exam, grouped, with their pieces.
MORDER = {m["id"]: i for i, m in enumerate(MATERIAS)}
CLASE_ORDER = list(CLASES)


def desde_cero(R, where, prefer=()):
    """Pages and hours from scratch of a goal (pieces, or materias as «m:<id>», each in any of its forms): the minimum and
    the advised cost; and the two sets. The reading of proofs (CERO) is left out of every cost, unless it is the goal
    itself (the materia Lenguaje y demostración): then it is what is read. Fails if one of the two is not closed.
    `prefer`: pieces whose forms win a choice (the exam's «todo» prefers what «lo común» chose, so it never costs less)."""
    mn, rm, ac, ra = aconsejado(list(R), prefer=set(prefer))
    cerrado(where, R, mn, ac)
    if any(r == CERO or CERO in {x for f in WAYS.get(r, []) for x in f} for r in R): mn, ac = set(mn) | {CERO}, set(ac) | {CERO}
    (pm, hm), (pa, ha) = cost(mn), cost(ac)
    return {"minimo": {"paginas": pm, "horas": hm}, "aconsejado": {"paginas": pa, "horas": ha}}, mn, ac


def by_materia(keys, own_id):
    """Pieces grouped by their materia, in the order of the base: [{m, entera} when a way through it is all there (its path,
    or the alternative `forma`, counted from 1), with `ademas` for the rest of what is needed of it, or {m, piezas}]. Last,
    the materia's own pieces outside its path that its path needs ({m: own_id, piezas}: a first pass, an optional, a review
    or an alternative of its own, as the first pass of Cardinales grandes or Durrett 1–2 in Probabilidad), which until
    stage C only the paragraph «Pide además, fuera de los caminos de la base» of its page said."""
    by, own_path = {}, set(MAT_BY_ID[own_id]["camino"]) if own_id in MAT_BY_ID else set()
    for k in keys:
        if k != CERO and k not in own_path: by.setdefault(PIECE_MAT[k], set()).add(k)
    out = []
    for mid in sorted(by, key=lambda x: (x == own_id, MORDER.get(x))):
        ks = by[mid]
        if mid == own_id: out.append({"m": mid, "piezas": topo(ks)}); continue
        forms = OPTIONS["m:" + mid]
        i = next((i for i, f in enumerate(forms) if f and set(f) <= ks), None)
        if i is None: out.append({"m": mid, "piezas": topo(ks)}); continue
        whole, e = forms[i], {"m": mid, "entera": True, **({"forma": i} if i else {})}
        if ks - set(whole): e["ademas"] = topo(ks - set(whole))
        out.append(e)
    return out


def _book_entry(r, papel=None):
    return {"t": r["book"], **({"papel": papel} if papel else {}), **({"exigencia": r["exigencia"]} if r.get("exigencia") else {}),
            **{k: r[k] for k in ("soluciones", "soluciones_url", "libre") if r.get(k) and r.get(k) != "ninguna"}}


def textos_de(m):
    """The books of a materia's pieces, each once, with the role of the first piece that reads it, and the books with
    solutions of its pieces, those read at the side included («con qué corregirte»)."""
    main, corr = {}, {}
    for k, role in materia_pieces(m):
        if k.startswith("l:"):
            d = LEC[k[2:]]; rows, side = d.get("main") or [], (d.get("comp") or []) + (d.get("alt") or []) + (d.get("optr") or [])
        else:
            r = BY_ID[ROW[k[2:]][0]]["tramos"][ROW[k[2:]][1]]
            rows, side = [{**{x: r[x] for x in ("soluciones", "soluciones_url", "libre", "exigencia") if r.get(x)}, "book": r["bname"]}], r.get("lado") or []
        for r in rows:
            if r.get("book") and r["book"] not in main: main[r["book"]] = _book_entry(r, role)
        for r in rows + side:
            if r.get("book") and r.get("soluciones") in ("seleccionadas", "completas") and r["book"] not in corr: corr[r["book"]] = _book_entry(r)
    return list(main.values()), list(corr.values())


def _num_marca(v):
    """Whether a mark of progtool/examenes.json asks for the materia (1, 0.5 or 0.25), not «supone»."""
    return isinstance(v.get("marca"), (int, float))


def _fuera_out(v):
    """What the page needs of the `fuera` of a mark: each topic, the piece that teaches it (absent when none does yet) and
    its note. Only under a numeric mark: a materia a program takes as known asks nothing."""
    if not _num_marca(v): return []
    return [{"t": y["t"], **({"en": y["en"]} if y.get("en") else {}), **({"nota": y["nota"]} if y.get("nota") else {})} for y in v.get("fuera") or []]


def fuera_de(mids, progs):
    """What the programs `progs` (ids, in order) ask under the materias `mids` that their paths do not bring (`fuera` of
    their numeric marks): the pieces of the site that teach it, the most asked first and then as they come, as
    [(piece, [programs that ask it])], and the topics no piece teaches yet, {topic: [programs]}. The page does the same
    (fueraDe, in materias-calculo.js)."""
    marks = {x["id"]: x.get("materias") or {} for x in EXAMENES.get("programas", [])}
    P, S = {}, {}
    for mid in mids:
        for pid in progs:
            v = marks.get(pid, {}).get(mid)
            if not v or not _num_marca(v): continue
            for y in v.get("fuera") or []:
                d = P.setdefault(y["en"], []) if y.get("en") else S.setdefault(y["t"], [])
                if pid not in d: d.append(pid)
    return sorted(P.items(), key=lambda kv: -len(kv[1])), S


# Since stage E the forms of an equivalence can be in different materias (Munkres 5–8 in Formas en ℝⁿ and Lee *Smooth*
# 14–16 in Formas de de Rham; Stein–Shakarchi's Fourier and Grafakos §§2.1–2.2 and 3.1–3.3). Each such equivalence is
# tried with both forms: its materias in one step, and each after another one, are closed in the two costs.
for _e in EQUIV:
    _ms = sorted({PIECE_MAT[k] for f in OPTIONS["e:" + _e["id"]] for k in f if k in PIECE_MAT}, key=MORDER.get)
    if len(_ms) < 2: continue
    desde_cero(["m:" + m for m in _ms], f"la equivalencia {_e['id']}, con sus materias en un paso")
    for _m in _ms:
        _mn0, _, _ac0, _ = aconsejado(["m:" + _m])
        for _o in _ms:
            if _o == _m: continue
            _mn1, _, _, _ = aconsejado(["m:" + _o], _mn0)
            _, _, _ac1, _ = aconsejado(["m:" + _o], _ac0)
            cerrado(f"la equivalencia {_e['id']}, {_o} después de {_m}", ["m:" + _o], _mn1, _ac1, _mn0, _ac0)

FICHAS = {}
for m in MATERIAS:
    mid = m["id"]
    piden = [{"p": x["id"], **{k: v for k, v in x["materias"][mid].items() if v not in (None, [], False) and k != "fuera"},
              **({"fuera": _fuera_out(x["materias"][mid])} if _fuera_out(x["materias"][mid]) else {})}
             for x in EXAMENES.get("programas", []) if mid in (x.get("materias") or {})]
    probs, seenp = {}, set()
    for k in m["_camino"]:
        for i, c in enumerate(control_of(k)):
            key = (c.get("t"), c.get("url"))
            if key in seenp: continue
            seenp.add(key); probs.setdefault(clase_de(c.get("t", "")) or "?", []).append([k, i])
    hrs, mn, ac = desde_cero(m["camino"], f"la materia {mid}")
    textos, corr = textos_de(m)
    f = {"nivel_por": m["nivel_por"], "puntaje": m["puntaje"], **({"borde": True} if m.get("borde") else {}), "piden": piden,
         "examenes_de_area": examenes_de_area(m),
         "temario": m["temario"], "al_terminar": m["al_terminar"], "provisorio": bool(m.get("provisorio")), "canon": m.get("canon", ""),
         "textos": textos, "corregir": corr, "pide": by_materia(mn, mid), "aconseja": by_materia(ac - mn, mid),
         "problemas": {c: probs[c] for c in CLASE_ORDER + ["?"] if c in probs}, "desde_cero": hrs}
    if m["nivel"] == "especialidad":
        f["meta"] = sorted({ROW[k[2:]][0] for k in m["camino"] if k.startswith("t:")} & RUTA_IDS, key=lambda r: BY_ID[r].get("order", 99))
    FICHAS[mid] = {k: v for k, v in f.items() if v not in ([], {}, "")}

# The blocks of the qualifying exam: common (at least 3 of the 5 general exams) and what only some take (from 2.5 to 3).
# A block can name other materias of its area too: only those of the level calificacion count here; the page takes all
# of them (`materias`) to say what the programs one chooses ask of the block.
# «Lo que piden todos», two rules. This summary (`comun`, `algunos`, `calificacion`, and in a program `entera` and
# `en_parte`) uses 3 of 5, the level's border; the page shows none of its lists or figures: #examen computes its own with
# the programs one chooses (destinoDe: all those that evaluate the block, «en parte» counting as asking). Only the tests
# read this summary, to check that the page counts the same hours (desdeCero), and bloqueDeSim takes the `comun` of each
# block to break a tie, a core that does not change with the chosen programs.
# What the programs ask under a block's materias that their paths do not bring (`fuera` of the marks, fuera_de) goes in
# `fuera`: its pieces add to the hours of everything (`todo`), never to those of `comun`, which are materias. On the page
# they add to «todo» too and, those that every chosen program asks, to «lo común».
_calif = [m["id"] for m in MATERIAS if m["nivel"] == "calificacion"]
_en_bloque = [x for b in EXAMENES.get("bloques", []) for x in b.get("materias", [])]
for x in _calif:
    if _en_bloque.count(x) != 1: fail(f"examenes.json: la materia de calificación {x} está en {_en_bloque.count(x)} bloques, no en uno")


def destino(where, comun, algunos, fuera=()):
    """A destination of the exam: its materias (common and only some) and the pieces asked outside them (`fuera`), with
    the minimum and the advised cost from scratch of the common materias and of everything."""
    order = lambda xs: sorted(xs, key=MORDER.get)
    out = {"comun": order(comun), "algunos": order(algunos), **({"fuera": list(fuera)} if fuera else {}),
           "horas": {}}
    hc, mc, _ = desde_cero(["m:" + x for x in comun], f"{where}, lo común")
    out["horas"]["comun"] = hc
    # everything starts from the forms lo común chose: with free choices a bigger goal could pick a cheaper form and cost less
    if algunos or fuera: out["horas"]["todo"] = desde_cero(["m:" + x for x in comun + algunos] + list(fuera), f"{where}, todo", mc)[0]
    return out


GEN_IDS = [x["id"] for x in GENERALES]
BLOQUES_OUT = []
for b in EXAMENES.get("bloques", []):
    ms = [x for x in b.get("materias", []) if x in MAT_BY_ID and MAT_BY_ID[x]["nivel"] == "calificacion"]
    todas = [x for x in b.get("materias", []) if x in MAT_BY_ID]
    BLOQUES_OUT.append({"id": b["id"], "t": b["t"], "materias": todas, **destino(f"el bloque {b['id']}", [x for x in ms if MAT_BY_ID[x]["puntaje"] >= BORDE], [x for x in ms if MAT_BY_ID[x]["puntaje"] < BORDE],
                                                                                [k for k, _ in fuera_de(todas, GEN_IDS)[0]])})
CALIF_OUT = destino("el examen de calificación", [x for b in BLOQUES_OUT for x in b["comun"]], [x for b in BLOQUES_OUT for x in b["algunos"]], list(dict.fromkeys(k for b in BLOQUES_OUT for k in b.get("fuera", []))))
# Each program: what it takes whole (mark 1) and in part (0.5 or 0.25), with their costs, what it asks outside them
# (`fuera`, which adds to `todo`) and what it takes as known.
PROGRAMAS_OUT = []
for x in EXAMENES.get("programas", []):
    ms = {k: v["marca"] for k, v in (x.get("materias") or {}).items() if k in MAT_BY_ID}
    d = destino(f"el programa {x['id']}", [k for k, v in ms.items() if v == 1], [k for k, v in ms.items() if v in (0.5, 0.25)], [k for k, _ in fuera_de(list(ms), [x["id"]])[0]])
    PROGRAMAS_OUT.append({k: x[k] for k in ("id", "t", "examen", "clase", "url", "leido", "como_se_rinde")} | {"entera": d["comun"], "en_parte": d["algunos"],
                         **({"fuera": d["fuera"]} if d.get("fuera") else {}),
                         "supone": sorted([k for k, v in ms.items() if v == "supone"], key=MORDER.get), "horas": {"entera": d["horas"]["comun"], **({"todo": d["horas"]["todo"]} if "todo" in d["horas"] else {})}})
# The mock exams: the problems of «Comprobá» grouped by exam (its title without «, problema …»), only exams with two or
# more, each problem with what follows the exam's title, its pieces and its link when it is not the exam's.
_exam_id = lambda t: re.sub(r',\s*(problema|ejercicio|pregunta|question|paper|parte)\b.*$', '', t, flags=re.I).strip()
_ex = {}
for k in [("l:" + x) for x in LEC] + [("t:" + r["id"]) for p in ROUTES + SIN_RUTA for r in p["tramos"]]:
    for c in control_of(k):
        t = c.get("t", ""); e = _exam_id(t)
        q = _ex.setdefault(e, {}).setdefault((t, c.get("url")), [])
        if k not in q: q.append(k)
SIMULACRO = []
for e, ps in _ex.items():
    if len(ps) < 2: continue
    urls = [u for (_, u) in ps]; url = max(set(urls), key=lambda u: (urls.count(u), u or ""))
    pre = prefijo_de(next(iter(ps))[0]) or {}
    SIMULACRO.append({"t": e, "clase": pre.get("clase") or "?", **({"prog": pre["programa"]} if pre.get("programa") else {}), "url": url,
                      "p": [[t[len(e):].lstrip(", ") or t, ks] + ([u] if u != url else []) for (t, u), ks in ps.items()]})
SIMULACRO.sort(key=lambda x: ((CLASE_ORDER + ["?"]).index(x["clase"]), x["t"]))
EXAMENES_OUT = {"umbral": UMBRAL, "borde": BORDE, "clases": CLASES, "bloques": BLOQUES_OUT, "calificacion": CALIF_OUT, "programas": PROGRAMAS_OUT,
                "examenes_de_area": [{"t": t, "materias": [m["id"] for m in MATERIAS if t in {e["t"] for e in FICHAS[m["id"]].get("examenes_de_area", [])}]}
                                     for t in sorted({e["t"] for f in FICHAS.values() for e in f.get("examenes_de_area", [])})], "simulacro": SIMULACRO}
# Each goal book as a destination (model v4, stage D): all its goal tramos, in every route, with the minimum and the advised
# cost from scratch and the two sets of pieces. check/contratos.py holds them against the book's contract
# (progtool/destinos.json: the materias it uses, whole in the minimum; those it advises, in the advised cost). Only in
# .build/programs.json: the page does not show it. The tramos go in the order of the book (by their first page; a book
# that is not in the folder keeps the order of the routes), and `piezas` is the whole destination: its tramos and those of
# the books that are part of it (`parte_de`: the second volume of Shafarevich, Bump after Hall). A destination that is
# the goal of no route (Atiyah–Macdonald, Artin, Lee's Topological Manifolds, Folland, Humphreys) has its pieces in its
# `objetivo`, in destinos.json.
# An optional tramo (one that its materia has among its `opcionales`: Forster 28–31, Weibel §10.9) does not count by
# itself, as in the materias, whose figures leave their optionals out (stage E): neither in the minimum nor in the
# advised cost. It stays in `piezas` only when another piece of the destination uses it (Fulton–Harris 6 uses 4–5), and
# then it is in the minimum because of that; if not, it goes to `opcionales`, which the page shows apart. A stop or a
# step of a plan ends at a piece of `piezas`. The contract is held against all the tramos (`tramos`, with their minimum
# and advised cost here): what the book uses in what the site reads of it, optionals too.
DESTINOS = json.load(open(os.path.join(HERE, "destinos.json")))["libros"]


def libros_meta():
    tramos = {}
    for p in ROUTES + SIN_RUTA:
        for r in p["tramos"]: tramos.setdefault(r["book"], []).append(r)
    tramos = {b: ["t:" + r["id"] for r in sorted(rs, key=lambda r: (r["a"] is None, r["a"] or 0))] for b, rs in tramos.items()}
    out = {}
    opcional = lambda k: ROLE.get(k) == "opcionales"
    for b, ts in sorted(tramos.items()):
        h, mn, ac = desde_cero(ts, f"el libro meta {b}")
        partes = [x for x, e in sorted(DESTINOS.items()) if e.get("parte_de") == b]
        todas = ts + [k for x in partes for k in tramos.get(x, [])]
        R = [k for k in todas if not opcional(k)]
        usadas = desde_cero(R, f"el destino {b}")[1] if len(R) < len(todas) else set()
        ps = [k for k in todas if not opcional(k) or k in usadas]
        if not ps: fail(f"el libro meta {b}: todos sus tramos son opcionales en su materia, y un destino necesita al menos una pieza que cuente")
        out[b] = {"tramos": ts, "piezas": ps, **({"opcionales": [k for k in todas if k not in ps]} if len(ps) < len(todas) else {}),
                  "horas": h, "minimo": sorted(mn), "aconsejado": sorted(ac)}
    for b, e in sorted(DESTINOS.items()):
        if "objetivo" not in e: continue
        if b in out: fail(f"destinos.json {b}: es libro meta de una ruta; sus piezas salen de sus tramos, no de `objetivo`")
        if not (e["objetivo"] and all(piece_exists(k) for k in e["objetivo"])): fail(f"destinos.json {b}: `objetivo` tiene piezas que no existen")
        h, mn, ac = desde_cero(e["objetivo"], f"el destino {b}")
        out[b] = {"tramos": [], "piezas": list(e["objetivo"]), "horas": h, "minimo": sorted(mn), "aconsejado": sorted(ac)}
    return out


LIBROS_META = libros_meta()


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
    mats = [m for m in MATERIAS if m["nivel"] == "calificacion"]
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
            for k in a["piezas"]:
                if k not in inb: alt_of.setdefault(k, set()).update(m["_camino"])
    before = {}
    for k in items:
        found, todo, seen = {z for m in MREQ.get(k, []) for z in WAYS[m][0] if z in inb}, list(STRONG.get(k, [])), set()
        while todo:
            d = todo.pop()
            if d in seen: continue
            seen.add(d)
            if d in inb: found.add(d)
            elif d in alt_of: found |= alt_of[d]; continue
            todo += STRONG.get(d, [])
            for m in MREQ.get(d, []): found |= {z for z in WAYS[m][0] if z in inb}  # a materia: its path, as the base reads it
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
    if not f.get("url", "").startswith("https://"): fail(f"base.json: la fuente {f.get('t')} no tiene un enlace https")


# ---------- 6. How a route starts («arranque») ----------

# From the data: what its first step asks of the base and of other routes, at what level, and how it climbs. A reading of
# the base or of another route is a topic of the licenciatura; a goal tramo is at its stage (G is still the licenciatura,
# P1 and P2 the qualifying-exam level and beyond). Unit 0 does not count: the home page asks about it. An optional guided
# unit before the first required step is a «primera vuelta»: the route can start there, and `luego` says what the
# required path asks after it. `rampa` is the demand of the first book; `directo`, that the first step is the goal itself.
# When it is, `puente` lists what that first tramo advises to read before (fuerte, of type `madurez`) outside the route,
# with the demand of each (`ex`): since stage B of model v4 a bridge can be a piece of another route, as Leinster 4–5 for
# Vakil in Esquemas, and not only a unit (check/saltos.py).
NIVELES = ("libre", "carrera", "examen")
def exig_of(z):
    if z.startswith("l:"): return LEC[z[2:]]["exigencia"]
    if z.startswith("t:"): return BY_ID[ROW[z[2:]][0]]["tramos"][ROW[z[2:]][1]].get("exigencia")
    return None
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
                if pick_option(z, mine): pide.append({"k": z, z[0]: mat_id(z) if z[0] == "m" else z[2:], **({"hasta": hasta_de(z)} if hasta_de(z) else {})}); lv = max(lv, 1)
                continue
            mk = mark(p, z)
            e = {"k": z, **{x: mk[x] for x in ("m", "r") if x in mk}}
            pide.append(e)
            lv = max(lv, 1 if z.startswith("l:") or BY_ID[ROW[z[2:]][0]]["tramos"][ROW[z[2:]][1]].get("etapa") == "G" else 2)
        out = {"nivel": NIVELES[lv], "pide": pide, "rampa": ex, "directo": k.startswith("t:")}
        if out["directo"]:
            puente = []
            for z, w, _, _, t in GRAFO.get(k, []):
                if w != "fuerte" or t != "madurez" or z in mine or z == CERO or isOpt(z): continue
                mk = mark(p, z)
                puente.append({"k": z, **{x: mk[x] for x in ("m", "r") if x in mk}, "ex": exig_of(z)})
            if puente: out["puente"] = puente
        return out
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
    ids, seen, out = set(RUTA_IDS), {}, []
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
        if m["area"] not in {a["t"] for a in spec["areas"]}: fail(f"materias/{m['id']}.json: el área {m['area']} no es de las rutas")
    return {"areas": out, "tambien": spec.get("tambien", {})}


AREAS = areas()

TOK = re.compile(r"\[\[([lmtr]):([^\]|]+)(?:\|[^\]]*)?\]\]")
def check_links(obj, where):
    if isinstance(obj, str):
        for kind, v in TOK.findall(obj):
            ok = (kind == "l" and v in LEC) or (kind == "t" and v in ROW) or (kind == "m" and v in MAT_BY_ID) or (kind == "r" and v in RUTA_IDS)
            if not ok: fail(f"{where}: el enlace [[{kind}:{v}]] no apunta a nada")
    elif isinstance(obj, list):
        for x in obj: check_links(x, where)
    elif isinstance(obj, dict):
        for x in obj.values(): check_links(x, where)
for pid, s in SPECS.items(): check_links(s, "ruta " + pid)
for q in SIN_RUTA: check_links(q["tramos"], q["id"])
for lid, d in CATALOGO.items(): check_links(d, "lectura " + lid)
check_links(MAT, "base.json")
for m in MATERIAS: check_links({k: v for k, v in m.items() if not k.startswith("_")}, f"materias/{m['id']}.json")


# The reference bibliography (progtool/referencia.json): one book per materia and level, the one that comes next, the
# usual alternatives, the books in Spanish that the readings already use (`castellano`) and the books many university
# programs use. It lives only there: the README gets it between its two marks (written at the end of this file) and the
# page, in «Acerca de» (indice.json, `referencia`). Each row names the materias of progtool/materias/ it describes
# (`materias`, a list, empty for the topics that are not in the base), its four cells are lists of books ({t, libro}: the
# text shown and the key of the book in progtool/libros/), and it may carry a note (`nota`). The page gets every book with
# the tags of its registry entry (REF_TAGS); check/referencia.py checks that every book is used somewhere and that every
# materia of the qualifying exams (nivel calificacion) has a row.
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
            if m not in MAT_BY_ID: fail(f"{where}: la materia «{m}» no está en progtool/materias/")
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

MAT_INDEX = ("id", "t", "area", "nivel", "borde", "etapa", "varia", "nota", "camino", "alternativas", "primera_vuelta", "opcionales", "repaso",
             "costo", "problemas", "rutas")


def materia_out(m):
    """What the page's index needs of a materia (indice.json): its pieces by role, its level and stage, its costs and the
    routes that ask for it. The rest of its ficha goes to site/data/materias.json. Its card in the catalog says the hours
    of its path and, as the row «Horas» of its ficha, the hours from scratch, with what it asks before (`desde_cero` of
    the ficha): `horas_desde_cero`, the minimum, and `horas_aconsejado`, only when the advised cost is more."""
    out = {k: v for k, v in m.items() if not k.startswith("_") and k != "camino"}
    out["camino"] = m["_camino"]
    z = FICHAS[m["id"]]["desde_cero"]
    out["costo"] = {**m["costo"], "horas_desde_cero": z["minimo"]["horas"],
                    **({"horas_aconsejado": z["aconsejado"]["horas"]} if z["aconsejado"]["horas"] > z["minimo"]["horas"] else {})}
    for key in ("primera_vuelta", "opcionales", "repaso", "alternativas"):
        if not m.get(key): out.pop(key, None)
    return {k: out[k] for k in MAT_INDEX if k in out}


# Each edge [piece, weight] (type `usa`), with a third element for the rule of the book («libro», also `usa») or for
# another type («madurez», «consulta»), followed by why (`por`).
GRAFO_OUT = {k: [[z, w] + (["libro"] if libro else [t, por] if t != "usa" else []) for z, w, por, libro, t in v]
             for k, v in sorted(GRAFO.items()) if v}
EQUIV_OUT = [{"id": e["id"], "t": e["t"], "formas": [{"t": fo["t"], "piezas": _ks(fo)} for fo in e["formas"]], "por": e["por"],
              **({"de_menos_a_mas": True} if e.get("de_menos_a_mas") else {})} for e in EQUIV]
CERO_OUT = {"k": CERO, "m": "demostraciones", "paginas": len(PAGES.get(CERO, {})), "horas": round(math.fsum(sorted(PAGES.get(CERO, {}).values())))}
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
    for p in ROUTES + SIN_RUTA:
        for r in p["tramos"]: add(r.get("control"), "tramos")
    return {"distintos": len(seen), "lugares": lugares, "con_sol": sum(s["sol"] for s in seen.values()),
            "con_ref": sum(s["ref"] and not s["sol"] for s in seen.values()), "lecturas": piezas["lecturas"],
            "tramos": piezas["tramos"], "max_lectura": most["lecturas"], "max_tramo": most["tramos"]}


PROBLEMAS_OUT = problemas_out()
# The destinations and the suggested plans (model v4, stage D): progtool/planes.py, with the costs of this build.
import planes
PLANES_OUT, DESTINOS_OUT = planes.armar(globals())
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump({"rutas": ROUTES, "lecturas": LEC, "materias": MATERIAS_OUT, "equivalencias": EQUIV_OUT, "grafo": GRAFO_OUT, "hasta": HASTA, "base": BASE,
           "areas": AREAS, "cero": CERO_OUT, "fichas": FICHAS, "examenes": EXAMENES_OUT, "libros_meta": LIBROS_META,
           "planes": PLANES_OUT, "destinos": DESTINOS_OUT, "sin_ruta": SIN_RUTA},
          open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))

# Split output for the page (site/data/):
# - indice.json: what the home page, the base, «Mi plan» and the progress need, for every route, reading and materia (no
#   long texts), the ways of each requirement to the beginning of a materia's path (`hasta`: «m:<id>@<piece>» → its
#   forms, each cut after the piece) and the figures of «Acerca de» on the exam problems (`problemas`);
# - rutas/<id>.json: the long texts of one route (its own notes on each unit, and its tramos), loaded when it is opened;
# - lecturas.json: the long texts of every reading (topics, key results, the other readings, exam problems);
# - busqueda.json: titles, topics and key results of every reading and tramo, for searching.
# - materias.json: the ficha of every materia, loaded when its page opens (section 4c);
# - examenes.json: the exams as destinations, their blocks and programs, and the mock exams (section 4c);
# - planes.json and destinos.json: the index of the suggested plans and of the destinations (model v4, stage D, from
#   progtool/planes.py), what the home page, «Planes sugeridos», «Destinos» and the redirection of the old route links
#   need; planes/<id>.json and destinos/<libro>.json, each one whole, loaded when its page opens (destinos/materias.json:
#   the four books read as a materia, with their contract and the texts of their routes).
DETAIL_ROUTE = ("examenes", "phases", "after", "alternatives", "similar", "similar_title", "footnote", "buy", "note", "divulga", "tipos", "por_que")
DETAIL_UNIT = ("nota", "uses", "obj", "carrera", "trata")
DETAIL_ROW = ("needs", "side", "ej", "lado", "trata", "temas", "clave", "aprender", "note", "control", "requiere", "sin_anterior")
INDEX_LEC = ("t", "corto", "temas", "main", "pg", "paginas", "horas", "exigencia", "en", "lee_tramos")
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
os.makedirs(os.path.join(DATA, "sin_ruta"), exist_ok=True)
sin_ruta_index = []
for q in SIN_RUTA:
    sin_ruta_index.append({"id": q["id"], "libro": q["libro"], "tramos": [{k: v for k, v in r.items() if k not in DETAIL_ROW} for r in q["tramos"]]})
    _dump({"rows": [{"id": r["id"], **{k: r[k] for k in DETAIL_ROW if k in r}} for r in q["tramos"]]}, os.path.join(DATA, "sin_ruta", q["libro"] + ".json"))
    for r in q["tramos"]:
        search_t.append({"id": r["id"], "p": q["id"], "num": r["num"], "t": r["name"], "temas": r.get("temas"), "clave": r.get("clave")})
for f in os.listdir(os.path.join(DATA, "sin_ruta")):  # a book that no longer has its file leaves nothing behind
    if f[:-5] not in {q["libro"] for q in SIN_RUTA}: os.remove(os.path.join(DATA, "sin_ruta", f))
lec_index = {lid: {k: d[k] for k in INDEX_LEC if k in d and d[k] not in (None, [])} for lid, d in LEC.items()}
lec_detail = {lid: {k: v for k, v in d.items() if k not in INDEX_LEC + ("id",)} for lid, d in LEC.items()}
search_l = [{"id": lid, "t": d["t"], "m": PIECE_MAT["l:" + lid], "temas": d.get("temas_lista") or d.get("temas"), "clave": d.get("clave"), "en": d["en"]} for lid, d in LEC.items()]
_dump({"rutas": index, **({"sin_ruta": sin_ruta_index} if sin_ruta_index else {}), "lecturas": lec_index, "materias": MATERIAS_OUT, "equivalencias": EQUIV_OUT, "grafo": GRAFO_OUT, "hasta": HASTA, "base": BASE,
       "areas": AREAS, "cero": CERO_OUT, "referencia": REFERENCIA,
       "problemas": PROBLEMAS_OUT}, os.path.join(DATA, "indice.json"))
_dump(lec_detail, os.path.join(DATA, "lecturas.json"))
_dump(FICHAS, os.path.join(DATA, "materias.json"))
_dump(EXAMENES_OUT, os.path.join(DATA, "examenes.json"))
PLAN_INDEX = ("id", "t", "grupo", "familia", "extiende", "rutas", "desde_cero", "despues", "base", "lo_comun", "todo", "materias")
for d in ("planes", "destinos"): os.makedirs(os.path.join(DATA, d), exist_ok=True)
# where a plan cuts the one it continues, by name (`hasta_t`: the step's title, its parts in parallel joined with «y»)
_PASO_T = {p["id"]: {r["id"]: r.get("t") or r["id"] for r in p["pasos"]} for p in PLANES_OUT["planes"]}
def _y(xs): return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]
def _ext(e): return {**e, "hasta_t": _y(_PASO_T[e["plan"]][e["hasta"]].split(" ∥ "))} if e.get("hasta") else e
_dump({"planes": [{**{k: p[k] for k in PLAN_INDEX if k in p}, **({"extiende": [_ext(e) for e in p["extiende"]]} if p.get("extiende") else {}), "pasos": len(p["pasos"]), **({"conviene": p["te_conviene_si"]} if p.get("te_conviene_si") else {}),
                   **({"bloques": [{"id": b["id"], "t": b["t"]} for b in p["bloques"]]} if "bloques" in p else {})}
                  for p in PLANES_OUT["planes"]], "rutas": PLANES_OUT["rutas"], "lecturas": PLANES_OUT["lecturas"]}, os.path.join(DATA, "planes.json"))
for p in PLANES_OUT["planes"]: _dump(p, os.path.join(DATA, "planes", p["id"] + ".json"))
_dump({"libros": {b: {"t": x["t"], "minimo": x["minimo"], "aconsejado": x["aconsejado"], "repaso": x["repaso"],
                      "paradas": [{k: y[k] for k in ("hasta", "t", "minimo", "aconsejado")} for y in x["paradas"]],
                      **({"partes": x["partes"]} if "partes" in x else {}), "planes": list(dict.fromkeys(y["plan"] for y in x["planes"])),
                      "en_planes": x["en_planes"], "rutas": list(dict.fromkeys(t["ruta"] for t in x["textos"])), "piezas": len(x["piezas"]), "primera": x["piezas"][0]}
                  for b, x in DESTINOS_OUT["libros"].items()},
       "materias": {m: {"libro": x["libro"]} for m, x in DESTINOS_OUT["materias"].items()}}, os.path.join(DATA, "destinos.json"))
for b, x in DESTINOS_OUT["libros"].items(): _dump(x, os.path.join(DATA, "destinos", b + ".json"))
_dump(DESTINOS_OUT["materias"], os.path.join(DATA, "destinos", "materias.json"))
_dump({"lecturas": search_l, "tramos": search_t}, os.path.join(DATA, "busqueda.json"))
_a, _b = _readme.index(REF_MARKS[0]) + len(REF_MARKS[0]), _readme.index(REF_MARKS[1])
_cell = lambda f, c: f[c] if isinstance(f[c], str) else "; ".join(x["t"] for x in f[c]) or "—"
_table = "\n".join(["| " + " | ".join(REF_HEAD) + " |", "|" + "---|" * len(REF_HEAD)] + ["| " + " | ".join(_cell(f, c) for c in REF_COLS) + " |" for f in REFERENCIA])
_notas = [f"- **{f['materia']}.** {f['nota']}" for f in REFERENCIA if f.get("nota")]
if _notas: _table += "\n\nNotas de la tabla:\n" + "\n".join(_notas)
if _readme[_a:_b] != "\n" + _table + "\n":  # the README's reference table, rewritten only when it changes
    open(README, "w").write(_readme[:_a] + "\n" + _table + "\n" + _readme[_b:])
for f in os.listdir(os.path.join(DATA, "rutas")):  # a route that no longer exists leaves no file behind
    if f[:-5] not in RUTA_IDS: os.remove(os.path.join(DATA, "rutas", f))
for d, ids in (("planes", {p["id"] for p in PLANES_OUT["planes"]}), ("destinos", set(DESTINOS_OUT["libros"]) | {"materias"})):
    for f in os.listdir(os.path.join(DATA, d)):  # nor a plan or a destination
        if f[:-5] not in ids: os.remove(os.path.join(DATA, d, f))
for p in ROUTES:
    c = p["costo"]
    print(f"{p['id']}: {len(p['units'])} unidades, {len(p['tramos'])} tramos, {c['propias']} páginas propias, {c['desde_cero']} desde cero")
for q in SIN_RUTA: print(f"{q['id']}: {len(q['tramos'])} tramos, sin ruta")
print(f"{len(LEC)} lecturas, {len(ROW)} tramos, {len(MATERIAS)} materias -> {os.path.relpath(OUT, ROOT)} y site/data/")

# Cache which entries start mid-page, so a checkout without the extracted texts resolves the same pages.
mid = dict(MID_CACHE)
for k in BOOKS:
    if _text(k): mid[k] = sorted(MID_SEEN.get(k, set()))
json.dump({k: v for k, v in sorted(mid.items()) if v}, open(_MID_FILE, "w"), indent=0)
