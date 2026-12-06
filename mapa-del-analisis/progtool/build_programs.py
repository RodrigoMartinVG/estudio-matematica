"""Build site/programs.json from every spec in progtool/programs/*.json.

A spec is a goal-oriented syllabus: phases, units (each with main/comp/optional/alternative readings,
exercises, objective and what the goal book uses), the goal book chapter by chapter, what comes after,
alternatives and similar books. Readings point to a registered book plus regexes over its TOC titles;
this script resolves them to exact PDF page ranges (see books.py).
"""
import json, math, os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from books import resolve, BOOKS, _find, _end, _text, MID_CACHE, MID_SEEN, _MID_FILE
from catalogo import load_spec  # route units are expanded from the catalog of readings (progtool/lecturas/)
from ubicacion import locate  # chapters or sections a reading covers, read from the book's table of contents
from impresas import printed as printed_page  # printed page numbers from the PDF pages

HERE = os.path.dirname(os.path.abspath(__file__))
ETAPAS = ["G", "P1", "P2"]
# Estimated study time: PDF pages per hour, exercises included, by how demanding the book is (progtool/libros, `exigencia`).
# A rough first guess, to compare routes and plan; the page also shows the reader's real pace from the dates of the marks.
PAGINAS_POR_HORA = {"guiada": 2.5, "estandar": 1.5, "densa": 1.0}
def _hours(pages, exig):
    return pages / PAGINAS_POR_HORA.get(exig or "estandar", 1.5)  # grado avanzado, posgrado básico (exámenes de calificación), especialidad
OUT = os.path.join(os.path.dirname(HERE), "site", "programs.json")

# Tags of every program ("MIRA", "Geometría", ...): a needs text names another route's units as "<Tag>, unidad 14".
TAGS = [json.load(open(f)).get("tag") for f in glob.glob(os.path.join(HERE, "programs", "*.json")) if not os.path.basename(f).startswith("_")]
_OTHER = re.compile(r"\b(?:%s),\s*unidad(?:es)?\s+[0-9][0-9–\-, y]*" % "|".join(re.escape(t) for t in TAGS if t))

def _unit_numbers(text):
    """Unit numbers mentioned as 'unidad 5', 'unidades 1–4', 'unidades 8, 10 y 11' in a needs text.
    Mentions of other routes' units ("Geometría algebraica, unidad 14") are skipped."""
    out = []
    text = _OTHER.sub("", text)
    for m in re.finditer(r"[Uu]nidad(?:es)?\s+([0-9][0-9–\-, y]*)", text):
        for part in re.split(r",|\by\b", m.group(1)):
            part = part.strip()
            if re.fullmatch(r"\d+[–-]\d+", part):
                a, z = map(int, re.split("[–-]", part)); out += [str(i) for i in range(a, z + 1)]
            elif part.isdigit():
                out.append(part)
    return out

def _route(spec, rows):
    """Interleaved study path: units in phase order (then by number), each goal row placed as soon as
    everything in its `upto` is done; goal rows keep the book's order. Optional units appear but block nothing;
    an optional unit goes at the latest right before the first goal row that names it (once its `pre` are done).
    With "goal_steps": "rows" in the spec, every goal row is a step of its own instead of a block of consecutive rows."""
    phase = {}
    for lane in spec.get("phases", {}).get("lanes", []):
        for col, cell in enumerate(lane["cells"]):
            if cell:
                for n in _unit_numbers("unidades " + re.sub(r"\(.*?\)", "", cell["t"]).replace("Unidad ", "").replace("Unidades ", "")):
                    phase.setdefault(n, col)
    last = 0  # a unit not named in the phase grid goes with the closest lower-numbered unit
    for u in sorted(spec["units"], key=lambda u: int(u["n"])):
        last = phase.setdefault(u["n"], last)
    units = sorted(spec["units"], key=lambda u: (phase[u["n"]], u.get("order", int(u["n"]))))  # `order` places a unit without renumbering
    opt = {u["n"]: u for u in spec["units"] if u.get("opt")}
    named = [set(_unit_numbers(r["needs"])) & set(opt) for r in rows]  # optional units each goal row names
    done, placed, route, k = set(), set(), [], 0
    def flush():
        nonlocal k
        grp = []
        while k < len(rows) and set(rows[k]["upto"]) <= done:
            early = sorted((n for n in named[k] - placed if set(opt[n].get("pre", [])) <= done | placed), key=int)
            if early:  # optional units this row names go right before it
                if grp: route.append({"t": "goal", "rows": grp}); grp = []
                for n in early: route.append({"t": "unit", "n": n, "opt": True}); placed.add(n)
            if grp and rows[k]["book"] != rows[grp[0]]["book"]:  # one step per book
                route.append({"t": "goal", "rows": grp}); grp = []
            grp.append(k); k += 1
            if spec.get("goal_steps") == "rows":  # each tramo is its own step, with its own checkbox
                route.append({"t": "goal", "rows": grp}); grp = []
        if grp: route.append({"t": "goal", "rows": grp})
    flush()
    for u in units:
        if u["n"] in placed: continue  # an optional unit already placed before a goal row
        route.append({"t": "unit", "n": u["n"], "opt": bool(u.get("opt"))})
        if u.get("opt"): placed.add(u["n"])
        else: done.add(u["n"])
        flush()
    if k < len(rows): route.append({"t": "goal", "rows": list(range(k, len(rows)))})
    return route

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

def build(spec):
    if spec.get("entrada", True) is not True: sys.exit(f"{spec['id']}: entrada solo puede ser true")
    dv = spec.get("divulga")  # the plain-language description: a few short paragraphs
    if dv is not None and not (isinstance(dv, list) and dv and all(isinstance(x, str) and x.strip() for x in dv) and sum(map(len, dv)) <= 1400):
        sys.exit(f"{spec['id']}: divulga son párrafos de texto, 1.400 caracteres en total como mucho")
    p = dict(spec)
    units = []
    required = 0
    for u in spec["units"]:
        uu = dict(u)
        for key in ("main", "comp", "optr", "alt"):
            if key in u:
                uu[key] = [_resolve(r) for r in u[key]]
        uu["pages"] = sum(r.get("n", 0) for r in uu["main"])
        uu["horas"] = round(sum(_hours(r.get("n", 0), r.get("exigencia")) for r in uu["main"]), 1)
        if not u.get("opt"): required += uu["pages"]
        units.append(uu)
    p["units"] = units
    p["required_pages"] = required
    if spec.get("next"):
        nx = spec["next"]; rows = []
        for row in nx["rows"]:
            if isinstance(row, list):  # [num, name, regex, needs, side]
                row = dict(zip(("num", "name", "first", "needs", "side"), row))
            bk = row.get("book", nx["book"])
            if bk in BOOKS and row.get("first"):
                i = _find(bk, row["first"]); j = _find(bk, row["last"]) if row.get("last") else i
                a, b = BOOKS[bk]["es"][i]["page"] + 1, _end(bk, j)
                bname, flags = BOOKS[bk]["name"], {k: True for k in ("printed", "buy") if BOOKS[bk].get(k)}
                if (loc := locate(dict(row, book=bk))): flags["ubic"] = loc
                flags.update(_pp(bk, a, b))
                flags.update({k: BOOKS[bk][k] for k in ("ed", "anio", "libre", "exigencia", "soluciones") if BOOKS[bk].get(k)})
            else:  # a goal book not in the Drive yet and without a known table of contents: no pages
                a = b = None
                bname, flags = row.get("book_name", bk), {"buy": True}
            rows.append({"num": row["num"], "name": row["name"], "a": a, "b": b, "needs": row["needs"], "side": row["side"], "book": bk, "bname": bname,
                         **flags, **{k: row[k] for k in ("id", "etapa", "trata", "temas", "clave", "aprender", "note", "ext", "control") if row.get(k)}})
            if row.get("lado"):  # readings at the side, with pages: the support in a jump of exigencia (see `saltos` below)
                rows[-1]["lado"] = [_resolve(x) for x in row["lado"]]
        # Units required up to each row: this row's and earlier rows' needs, closed under each unit's `pre`.
        # Optional units can be named in a needs text but never enter `upto`: the route never waits for them.
        pre = {u["n"]: u.get("pre", []) for u in spec["units"]}
        opt = {u["n"] for u in spec["units"] if u.get("opt")}
        acc = set()
        for row in rows:
            todo = [n for n in _unit_numbers(row["needs"]) if n in pre]
            while todo:
                n = todo.pop()
                if n not in acc and n not in opt:
                    acc.add(n); todo += pre.get(n, [])
            row["upto"] = sorted(acc, key=int)
            # the units this row itself names (not closed under `pre`): what a tramo of another route brings along in
            # «Mi plan», the same rule as `req` (see _costs)
            row["nu"] = sorted({n for n in _unit_numbers(row["needs"]) if n in pre and n not in opt}, key=int)
        for r in rows: r["horas"] = round(_hours((r["b"] - r["a"] + 1) if r.get("a") else 0, r.get("exigencia")), 1)
        p["next"] = {"title": nx["title"], "rows": rows}
        # Stage of the route: from its lowest to its highest tramo (G, P1, P2; see check/etapas.py)
        st = sorted({r["etapa"] for r in rows if r.get("etapa")}, key=ETAPAS.index)
        if st: p["etapa"] = {"desde": st[0], "hasta": st[-1]}
        p["route"] = _route(spec, rows)
        # Two-level jumps of exigencia: dense tramos whose units (`upto`) are all read in guided books. Consecutive
        # tramos of one book form one jump; check/saltos.py asks a reading at the side (`lado`) in its first tramo.
        O = {"guiada": 0, "estandar": 1, "densa": 2}; byn = {u["n"]: u for u in units}; saltos = []
        for i, r in enumerate(rows):
            lv = [O[x["exigencia"]] for n in r["upto"] for x in byn[n].get("main", []) if x.get("exigencia") in O]
            if r.get("exigencia") != "densa" or not lv or max(lv) != 0: continue
            last = saltos[-1] if saltos else None
            if last and last["book"] == r["book"] and last["_i"] == i - 1: last["rows"].append(r["num"]); last["_i"] = i
            else: saltos.append({"book": r["book"], "bname": r["bname"], "rows": [r["num"]], "_i": i})
        if saltos: p["saltos"] = [{k: v for k, v in x.items() if k != "_i"} for x in saltos]
    return p

programs = [build(load_spec(f)) for f in sorted(glob.glob(os.path.join(HERE, "programs", "*.json")))
            if not os.path.basename(f).startswith("_")]  # _plantilla.json and drafts are skipped
programs.sort(key=lambda p: p.get("order", 99))

# A program without a goal book (Complementos) is a catalog: its units lean on units of the goal routes through
# `pre_ext` ([{"p": program id, "n": unit}]) instead of `pre`.
# An entry can also be a tramo of another route's goal book: {"p": "mira", "meta": "12"} (the row's `num`).
_units = {(p["id"], u["n"]) for p in programs for u in p["units"]}
_rows = {(p["id"], r["num"]) for p in programs if p.get("next") for r in p["next"]["rows"]}
def _ext_ok(e):
    return (e["p"], e["meta"]) in _rows if "meta" in e else (e["p"], e.get("n")) in _units
for p in programs:
    for u in p["units"]:
        for e in u.get("pre_ext", []):
            if not _ext_ok(e): sys.exit(f"{p['id']} unidad {u['n']}: pre_ext apunta a {e}, que no existe")
    for r in (p.get("next") or {}).get("rows", []):  # a goal tramo can also need units or tramos of other routes
        for e in r.get("ext", []):
            if not _ext_ok(e): sys.exit(f"{p['id']} tramo {r['num']}: ext apunta a {e}, que no existe")

# Units that share main-reading pages with units of other programs (shown on the page and used for progress)
def _pages(u):
    return {(r["book"], i) for r in u["main"] if "a" in r for i in range(r["a"], r["b"] + 1)}
for p in programs:
    for u in p["units"]:
        mine = _pages(u)
        u["shared"] = [{"id": q["id"], "n": v["n"]} for q in programs if q is not p
                       for v in q["units"] if mine & _pages(v)]  # _plantilla.json and drafts are skipped
# Dependency graph across programs: units with identical main readings become one node; edges are `pre`
# (transitively reduced), "incluye" when one unit's pages contain another's, and goal edges from the
# units that nothing else in the goal's requirements depends on.
#
# How far a reference to another route reaches depends on its weight (`w`):
# - a unit referenced as fuerte brings its own requirements; as puntual or opt it is only consulted;
# - a tramo of another goal ({"p": "mira", "meta": "9"}) referenced as puntual or opt is only that tramo; as fuerte it
#   is that tramo and the earlier tramos of the same book (goal books are read in order), with the units those tramos
#   need and whatever they reference as fuerte.
# A cross-route edge carries `w` when it is not fuerte; an edge from another goal carries `t`, {tramo num: weight}.
# `need` gives, for each tramo referenced as fuerte, what it brings: "x" to follow further, "v" only consulted.
W_RANK = {"opt": 0, "puntual": 1, "fuerte": 2}
def _wmax(a, b):
    return a if b is None or W_RANK[a] >= W_RANK[b] else b

def _num_key(n):  # "9" < "12"; "B4–B5", "§§1–2", "VII.3–VII.5" keep their text order after the numbers
    m = re.match(r"\d+", n)
    return (0, int(m.group()), n) if m else (1, 0, n)

def _tramo_needs(programs, key_of, refs):
    """What a fuerte reference to a goal tramo brings, for every tramo referenced as fuerte (and, in turn, every
    tramo those reference as fuerte): {"g:mira|9": {"x": [...], "v": [...]}}. "x" holds unit nodes and tramo keys
    to follow further (the units that tramo and the earlier tramos of its book need, and their fuerte references);
    "v" holds what they reference as puntual or opt, which is only consulted."""
    by_id = {p["id"]: p for p in programs}
    todo = [f"{a}|{n}" for a, x in refs for n, w in x.get("t", {}).items() if w == "fuerte"]
    out = {}
    while todo:
        key = todo.pop()
        if key in out: continue
        pid, num = key[2:].split("|", 1)
        p = by_id[pid]; rows = p["next"]["rows"]
        i = next(j for j, r in enumerate(rows) if r["num"] == num)
        mine = [r for r in rows[:i + 1] if r["book"] == rows[i]["book"]]
        pre = {u["n"]: u.get("pre", []) for u in p["units"]}
        opt = {u["n"] for u in p["units"] if u.get("opt")}
        units, stack = set(), [n for r in mine for n in _unit_numbers(r["needs"]) if n in pre]
        while stack:
            n = stack.pop()
            if n not in units and n not in opt: units.add(n); stack += pre[n]
        below = {m for n in units for m in pre[n]}
        x, v = [key_of[(pid, n)] for n in sorted(units - below, key=int)], []
        for r in mine:
            for e in r.get("ext", []):
                if "meta" in e and e["w"] == "fuerte":
                    k = f"g:{e['p']}|{e['meta']}"; x.append(k); todo.append(k)
                elif "meta" in e: v.append("g:" + e["p"])
                elif e["w"] == "fuerte": x.append(key_of[(e["p"], e["n"])])
                else: v.append(key_of[(e["p"], e["n"])])
        x = list(dict.fromkeys(x)); out[key] = {"x": x, "v": [y for y in dict.fromkeys(v) if y not in x]}
    return dict(sorted(out.items()))

def _graph(programs):
    nodes, key_of, by_pages = [], {}, {}
    for p in programs:
        for u in p["units"]:
            pg = frozenset(_pages(u))
            if pg and pg in by_pages:
                nid = by_pages[pg]
            else:
                nid = f"n{len(nodes)}"
                nodes.append({"id": nid, "title": u["t"], "members": [], "opt": True, "pages": u["pages"], "horas": u.get("horas", 0)})
                if pg: by_pages[pg] = nid
            node = next(x for x in nodes if x["id"] == nid)
            node["members"].append({"p": p["id"], "n": u["n"]})
            node["opt"] = node["opt"] and bool(u.get("opt") or not p.get("next"))  # catalog units are optional for every goal
            key_of[(p["id"], u["n"])] = nid
    def add(store, a, z, e=None):  # e: the reference (with its weight); None for a unit's own `pre`
        if a == z: return
        x = store.setdefault((a, z), {})
        w = e["w"] if e else "fuerte"
        if e and "meta" in e: x.setdefault("t", {})[e["meta"]] = _wmax(w, x.get("t", {}).get(e["meta"]))
        else: x["w"] = _wmax(w, x.get("w"))
    def ref_node(e):  # a goal tramo of another route points from that route's goal node
        return ("g:" + e["p"]) if "meta" in e else key_of[(e["p"], e["n"])]
    edges = {}
    for p in programs:
        for u in p["units"]:
            for n in u.get("pre", []): add(edges, key_of[(p["id"], n)], key_of[(p["id"], u["n"])])
            for e in u.get("pre_ext", []): add(edges, ref_node(e), key_of[(p["id"], u["n"])], e)
    # Transitive reduction keeps what each node brings: an edge goes only if its end is reached anyway through edges
    # that are followed (a unit's `pre` and fuerte references to units). Edges from another goal always stay.
    follow = {}
    for (a, z), x in edges.items():
        if x.get("w") == "fuerte": follow.setdefault(a, set()).add(z)
    def reach(a, skip):
        seen, todo = set(), [x for x in follow.get(a, ()) if (a, x) != skip]
        while todo:
            x = todo.pop()
            if x not in seen: seen.add(x); todo += list(follow.get(x, ()))
        return seen
    pre_edges = {k: x for k, x in edges.items() if "w" not in x or k[1] not in reach(k[0], k)}
    goal_edges = {}
    for p in programs:
        if not p.get("next"): continue  # catalogs have no goal book
        gid = "g:" + p["id"]
        nodes.append({"id": gid, "title": p["goal_short"].strip("*"), "goal": True, "members": [{"p": p["id"]}], "opt": False, "pages": 0})
        need = set(p["next"]["rows"][-1]["upto"]) if p.get("next") else set()
        pre = {u["n"]: set(u.get("pre", [])) for u in p["units"]}
        used = set().union(*[pre[n] for n in need]) if need else set()
        for n in sorted(need - used, key=int):
            add(goal_edges, key_of[(p["id"], n)], gid)
    for p in programs:  # other routes' units or goals that a goal tramo needs (`ext`) point at this goal
        for r in (p.get("next") or {}).get("rows", []):
            for e in r.get("ext", []): add(goal_edges, ref_node(e), "g:" + p["id"], e)
    tramo_need = _tramo_needs(programs, key_of, [(a, x) for (a, z), x in list(edges.items()) + list(goal_edges.items())])
    pages = {key_of[(p["id"], u["n"])]: frozenset(_pages(u)) for p in programs for u in p["units"]}
    incl = sorted({(a, z) for a in pages for z in pages if a != z and pages[z] and pages[z] < pages[a]})
    # layers: longest path over pre and goal edges
    level = {n["id"]: 0 for n in nodes}
    dag = sorted(pre_edges) + sorted(goal_edges)
    for _ in range(len(nodes)):
        changed = False
        for a, z in dag:
            if level[z] < level[a] + 1: level[z] = level[a] + 1; changed = True
        if not changed: break
    order_prog = {p["id"]: i for i, p in enumerate(programs)}
    def k0(n):
        m = n["members"][0]
        return (order_prog[m["p"]], int(m.get("n", 99)))
    layers = {}
    for n in sorted(nodes, key=k0): layers.setdefault(level[n["id"]], []).append(n["id"])
    pos = {nid: i for L in layers.values() for i, nid in enumerate(L)}
    nb_up = {}; nb_dn = {}
    for a, z in dag + incl: nb_up.setdefault(z, []).append(a); nb_dn.setdefault(a, []).append(z)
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
    def out(k, store):
        res = []
        for (a, z), x in sorted(store.items()):
            e = {"a": a, "z": z, "k": k}
            if x.get("w", "fuerte") != "fuerte": e["w"] = x["w"]
            if x.get("t"): e["t"] = dict(sorted(x["t"].items(), key=lambda kv: _num_key(kv[0])))
            res.append(e)
        return res
    return {"nodes": nodes, "edges": out("pre", pre_edges) + out("meta", goal_edges) + [{"a": a, "z": z, "k": "incluye"} for a, z in incl],
            "need": tramo_need}

_pend_file = os.path.join(HERE, "pendientes.json")
pending = json.load(open(_pend_file)) if os.path.exists(_pend_file) else None
GRAPH = _graph(programs)

# Cost of each route in PDF pages, following only fuerte references (as the map does):
# - propias: its required units and its whole goal;
# - desde_cero: that plus everything it needs from other routes (units, and goal tramos with the earlier tramos of
#   their book), each unit or tramo counted once even if several routes share it;
# - tras_medida: desde_cero minus what Medida covers (its required units and MIRA), the base most routes rest on.
def _costs(programs, graph):
    by_id = {p["id"]: p for p in programs}
    node_pages = {n["id"]: n.get("pages", 0) for n in graph["nodes"] if not n.get("goal")}
    node_hours = {n["id"]: n.get("horas", 0) for n in graph["nodes"] if not n.get("goal")}
    unit_node = {(m["p"], m["n"]): n["id"] for n in graph["nodes"] for m in n["members"] if "n" in m}
    def tramo_pages(pid, i):
        r = by_id[pid]["next"]["rows"][i]
        return (r["b"] - r["a"] + 1) if r.get("a") else 0
    def tramo_hours(pid, i):
        return by_id[pid]["next"]["rows"][i].get("horas", 0)
    # Pages as (book, page), each with its hours (by the exigencia of its reading), keyed as the page does (`UP`,
    # `rowPages`): two readings of different routes that share chapters (Medida 9 and Geometría algebraica 2 both read
    # Axler, *LADR*, caps. 5–7) count once, so the cost agrees with «Mi plan».
    rate = lambda exig: 1 / PAGINAS_POR_HORA.get(exig or "estandar", 1.5)
    unit_of = {(p["id"], u["n"]): u for p in programs for u in p["units"]}
    node_set = {}
    for n in graph["nodes"]:
        if n.get("goal") or not n.get("members"): continue
        m = next((m for m in n["members"] if "n" in m), None); u = m and unit_of.get((m["p"], m["n"]))
        node_set[n["id"]] = {(r["book"], i): rate(r.get("exigencia")) for r in (u or {}).get("main", []) if r.get("a") for i in range(r["a"], r["b"] + 1)}
    def tramo_set(pid, i):
        r = by_id[pid]["next"]["rows"][i]
        return {(r.get("bname") or r["book"], j): rate(r.get("exigencia")) for j in range(r["a"], r["b"] + 1)} if r.get("a") else {}
    # What a route needs: its required units and its whole goal, and what they ask for, following fuerte references.
    # A unit brings its own `pre` (not the optional ones) and its fuerte `pre_ext`; another route's goal tramo brings the
    # earlier tramos of its book, the units their `needs` name (with their `pre`) and their fuerte `ext`. It follows the
    # prerequisites of the unit referenced, not those of every route that reads the same pages: Lee, caps. 2–4, asks for
    # groups in Topología algebraica (its unit 4) but not in Topología general (its unit 2).
    def ref(e):
        if e.get("n") is not None: return ("u", e["p"], e["n"])
        rows = by_id[e["p"]]["next"]["rows"]
        return ("t", e["p"], next(j for j, r in enumerate(rows) if r["num"] == e["meta"]))
    strong = lambda e: e.get("w", "fuerte") == "fuerte"
    def closure(p):
        units, tramos, seen = set(), set(), set()
        todo = [(("t", p["id"], j), False) for j in range(len(p["next"]["rows"]))]
        todo += [(("u", p["id"], u["n"]), True) for u in p["units"] if not u.get("opt")]
        while todo:
            (kind, pid, x), own = todo.pop()
            q = by_id.get(pid)
            if q is None or (kind, pid, x) in seen: continue
            if kind == "u":
                u = next((v for v in q["units"] if v["n"] == x), None)
                if u is None or (own and u.get("opt")): continue
                seen.add((kind, pid, x)); units.add(unit_node[(pid, x)])
                todo += [(("u", pid, m), True) for m in u.get("pre", [])]
                todo += [(ref(e), False) for e in u.get("pre_ext", []) if strong(e)]
            else:
                seen.add((kind, pid, x)); rows = q["next"]["rows"]
                for j in range(x + 1):
                    if rows[j]["book"] != rows[x]["book"] or (pid, j) in tramos: continue
                    tramos.add((pid, j))
                    if pid != p["id"]: todo += [(("u", pid, n), True) for n in _unit_numbers(rows[j]["needs"])]
                    todo += [(ref(e), False) for e in rows[j].get("ext", []) if strong(e)]
        return units, tramos
    base_units = {unit_node[("mira", u["n"])] for u in by_id["mira"]["units"] if not u.get("opt")}
    base_tramos = {("mira", j) for j in range(len(by_id["mira"]["next"]["rows"]))}
    for p in programs:
        own_u = {unit_node[(p["id"], u["n"])] for u in p["units"] if not u.get("opt")}
        own_t = {(p["id"], j) for j in range(len((p.get("next") or {}).get("rows", [])))}
        u, t = closure(p) if p.get("next") else (set(), set())
        u |= own_u; t |= own_t
        def merged(us, ts):
            out = {}
            for x in us: out.update(node_set.get(x, {}))
            for k in ts: out.update(tramo_set(*k))
            return out
        pages = lambda us, ts: len(merged(us, ts))
        # math.fsum: an exact sum, so the order of the sets (which changes from run to run) cannot move the rounding
        hours = lambda us, ts: round(math.fsum(sorted(merged(us, ts).values())))
        p["costo"] = {"propias": pages(own_u, own_t), "desde_cero": pages(u, t), "tras_medida": pages(u - base_units, t - base_tramos),
                      "horas_propias": hours(own_u, own_t), "horas_desde_cero": hours(u, t), "horas_tras_medida": hours(u - base_units, t - base_tramos)}
        # what the route needs, for adding several routes up without counting shared readings twice («Mi plan» in the page)
        p["req"] = {"u": sorted(u), "t": sorted(by_id[q]["next"]["rows"][j]["id"] for q, j in t)}
_costs(programs, GRAPH)

# A unit can name the guided first pass of its topic, an optional unit of another route (`primera_vuelta`: {"p", "n"};
# Topología algebraica, unidad 2, names Pinter, Álgebra, unidad 1). «Mi plan» can add it right before the unit.
for p in programs:
    for u in p["units"]:
        v = u.get("primera_vuelta")
        if not v: continue
        q = next((x for x in programs if x["id"] == v.get("p")), None)
        t = q and next((w for w in q["units"] if w["n"] == v.get("n")), None)
        if not t or not t.get("opt"):
            sys.exit(f"{p['id']}, unidad {u['n']}: primera_vuelta apunta a {v}, que no es una unidad opcional de otra ruta")

# «Base de posgrado» (progtool/base.json): materias that name catalog readings and goal tramos by id. Each id must exist
# and be read by some route, so the page can link it and share its progress; pages are added for the summary.
def _base(programs):
    spec = json.load(open(os.path.join(HERE, "base.json")))
    unit_pages = {u["lectura"]: u["pages"] for p in programs for u in p["units"]}
    rows = {r["id"]: r for p in programs if p.get("next") for r in p["next"]["rows"]}
    out = []
    for m in spec["materias"]:
        for k in ("previas", "lecturas", "opcionales"):
            for lid in m.get(k, []):
                if lid not in unit_pages: sys.exit(f"base.json, {m['id']}: la lectura {lid} no la lee ninguna ruta")
        for k in ("tramos", "tramos_opcionales"):
            for tid in m.get(k, []):
                if tid not in rows: sys.exit(f"base.json, {m['id']}: el tramo {tid} no existe")
        for alt in m.get("alternativas", []):  # another equivalent way through the same subject
            for lid in alt.get("lecturas", []):
                if lid not in unit_pages: sys.exit(f"base.json, {m['id']}: la alternativa {lid} no la lee ninguna ruta")
            for tid in alt.get("tramos", []):
                if tid not in rows: sys.exit(f"base.json, {m['id']}: el tramo alternativo {tid} no existe")
        pages = sum(unit_pages[l] for l in m.get("lecturas", [])) + sum((rows[t]["b"] - rows[t]["a"] + 1) if rows[t].get("a") else 0 for t in m.get("tramos", []))
        out.append({**{k: v for k, v in m.items() if not k.startswith("_")}, "paginas": pages})
    for f in spec.get("fuentes", []):
        if not f.get("url", "").startswith("https://"): sys.exit(f"base.json: la fuente {f.get('t')} no tiene un enlace https")
    return {"intro": spec["intro"], "explica": spec.get("explica", []), "fuentes": spec.get("fuentes", []), "materias": out}
BASE = _base(programs)

# Suggested ways through the base core («recorridos»): orders of its readings and tramos that respect what each one asks
# before (a unit's `pre` and strong `pre_ext`, a tramo's `upto` and strong `ext`, followed through steps outside the base)
# and, inside a subject, its reading order. The base page shows them in blocks and «Mi plan» takes the chosen one for the
# core's turn. Each one is a list of progress keys; the page groups them by the hours per week of the plan.
AREAS_BASE = ("Fundamentos", "Análisis", "Álgebra", "Geometría y topología")
RECORRIDOS = (
    ("paralelo", "En paralelo, tres frentes", "Análisis, álgebra y geometría avanzan juntos: el paso siguiente sale del área con menos horas hechas, entre los que ya tienen lo que piden. Es lo más parecido a cursar varias materias a la vez."),
    ("etapas", "Por etapas, una materia a la vez", "Primero todo lo de grado avanzado y después lo de examen de calificación, materia por materia en el orden de la base: análisis, álgebra, geometría y topología."),
    ("algebra", "Empezando por álgebra", "Dentro de cada etapa, primero las materias de álgebra y después las demás."),
    ("geometria", "Empezando por geometría y topología", "Dentro de cada etapa, primero topología y geometría y después las demás."))
def _recorridos(programs, base):
    loc = {}  # progress key -> (route, kind, unit or (row index, row)); a reading at its first required unit
    for p in programs:
        for u in p["units"]:
            k = "l:" + u["lectura"]
            if k not in loc or (loc[k][2].get("opt") and not u.get("opt")): loc[k] = (p, "u", u)
    for p in programs:
        for i, r in enumerate((p.get("next") or {}).get("rows", [])): loc["t:" + r["id"]] = (p, "t", (i, r))
    by_id = {p["id"]: p for p in programs}
    def ref(e):
        q = by_id.get(e["p"])
        if not q: return None
        if e.get("n") is not None:
            u = next((x for x in q["units"] if x["n"] == e["n"]), None); return u and "l:" + u["lectura"]
        r = next((x for x in q["next"]["rows"] if x["num"] == e["meta"]), None); return r and "t:" + r["id"]
    def deps(k):
        p, kind, x = loc[k]; out = []
        if kind == "u": out += [ref({"p": p["id"], "n": n}) for n in x.get("pre", [])] + [ref(e) for e in x.get("pre_ext", []) if e.get("w", "fuerte") == "fuerte"]
        else:
            i, r = x; rows = p["next"]["rows"]
            if i > 0: out.append("t:" + rows[i - 1]["id"])  # what comes before in its goal book
            out += [ref({"p": p["id"], "n": n}) for n in r.get("upto", [])] + [ref(e) for e in r.get("ext", []) if e.get("w", "fuerte") == "fuerte"]
        return [d for d in out if d and d in loc and d != k]
    mats = [m for m in base["materias"] if m.get("nucleo")]
    seq = lambda m: (["t:" + t for t in m.get("tramos", [])] + ["l:" + l for l in m.get("lecturas", [])]) if m.get("primero") == "tramos" else (["l:" + l for l in m.get("lecturas", [])] + ["t:" + t for t in m.get("tramos", [])])
    items, info = [], {}
    for mi, m in enumerate(mats):
        for pos, k in enumerate(seq(m)):
            if k in info: continue
            p, kind, x = loc[k]
            info[k] = {"m": m["id"], "mi": mi, "pos": pos, "area": AREAS_BASE.index(m["area"]) if m["area"] in AREAS_BASE else len(AREAS_BASE),
                       "etapa": 0 if m["etapa"] == "G" else 1, "h": (x.get("horas") if kind == "u" else x[1].get("horas")) or 0}
            items.append(k)
    inb = set(items)
    # a step outside the base that is an equivalent way through a base subject (its `alternativas`) stands for that
    # subject's main readings: Hatcher 1.1–1.3 for «Grupo fundamental», Stein–Shakarchi 1–5 for «Variable compleja»
    alt_of = {}
    for m in mats:
        for a in m.get("alternativas", []):
            for k in ["l:" + l for l in a.get("lecturas", [])] + ["t:" + t for t in a.get("tramos", [])]:
                if k not in inb: alt_of.setdefault(k, set()).update(seq(m))
    before = {}
    for k in items:  # the base items each one needs, also through steps outside the base
        found, todo, seen = set(), list(deps(k)), set()
        while todo:
            d = todo.pop()
            if d in seen: continue
            seen.add(d)
            if d in inb: found.add(d)
            elif d in alt_of: found |= alt_of[d]; continue
            todo += deps(d)
        prev = [j for j in items if info[j]["m"] == info[k]["m"] and info[j]["pos"] == info[k]["pos"] - 1]
        before[k] = (found | set(prev)) - {k} - {j for j in items if info[j]["m"] == info[k]["m"] and info[j]["pos"] > info[k]["pos"]}
    out = []
    for rid, t, x in RECORRIDOS:
        done, order, hours = set(), [], [0.0] * (len(AREAS_BASE) + 1)
        while len(order) < len(items):
            ready = [k for k in items if k not in done and before[k] <= done]
            if not ready: sys.exit(f"recorridos de la base, {rid}: dependencias en círculo entre {sorted(set(items) - done)[:6]}")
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
BASE["recorridos"] = _recorridos(programs, BASE)

# How a route starts («arranque», on its card and its page), from the data: what its first step asks of other routes, at
# what level, and how it climbs. A reading of another route is a topic of the licenciatura (each unit says which subject
# covers it); a goal tramo is at its stage: G is still the licenciatura, P1 and P2 are the qualifying-exam level and beyond.
# Unit 0 (writing proofs) does not count: the home page asks about it. An optional guided unit before the first required
# step, as Pinter in Álgebra, is a «primera vuelta»: the route can start there, and `luego` says what the required path
# asks after it. `rampa` is the demand of the first book; `directo`, that the first step is the goal itself.
PROOFS = "lenguaje-y-demostracion"
NIVELES = ("libre", "carrera", "examen")
def _arranque(programs):
    by_id = {p["id"]: p for p in programs}
    unit = lambda p, n: next(x for x in p["units"] if x["n"] == n)
    tema = lambda u: u.get("corto") or (lambda t: t[:1].lower() + t[1:])(u["t"].split(":")[0])
    def info(p, st):
        if st["t"] == "unit":
            u = unit(p, st["n"]); refs, ex = u.get("pre_ext", []), (u["main"][0].get("exigencia") if u.get("main") else None)
        else:
            r = p["next"]["rows"][st["rows"][0]]; refs, ex = r.get("ext", []), r.get("exigencia")
        pide, lv = [], 0
        for e in refs:
            if e["w"] != "fuerte" or e["p"] == p["id"]: continue
            q = by_id[e["p"]]
            if e.get("n") is not None:
                v = unit(q, e["n"])
                if v["lectura"] == PROOFS: continue
                pide.append({"p": e["p"], "n": e["n"], "tema": tema(v)}); lv = max(lv, 1)
            else:
                row = next(x for x in q["next"]["rows"] if x["num"] == e["meta"])
                pide.append({"p": e["p"], "meta": e["meta"]}); lv = max(lv, 1 if row["etapa"] == "G" else 2)
        return {"nivel": NIVELES[lv], "pide": pide, "rampa": ex, "directo": st["t"] == "goal"}
    for p in programs:
        steps = [s for s in p.get("route", []) if not (s["t"] == "unit" and unit(p, s["n"])["lectura"] == PROOFS)]
        req = next((s for s in steps if s["t"] == "goal" or not s.get("opt")), None)
        if req is None: continue
        vuelta = next((s for s in steps[:steps.index(req)] if s["t"] == "unit" and info(p, s)["rampa"] == "guiada"), None)
        a = info(p, vuelta or req)
        if vuelta:
            a["vuelta"] = True
            r = info(p, req)
            if r["pide"]: a["luego"] = {"nivel": r["nivel"], "pide": r["pide"]}
        p["arranque"] = a
        if p.get("entrada") and (a["nivel"] != "libre" or a["rampa"] != "guiada"):
            sys.exit(f"{p['id']}: es de entrada pero no se empieza de una con un libro guiado ({a['nivel']}, {a['rampa']})")
_arranque(programs)
# Areas of the home page and their card (progtool/areas.json): every route in exactly one area, every id real.
def _areas(programs):
    spec = json.load(open(os.path.join(HERE, "areas.json")))
    ids, seen, out = {p["id"] for p in programs}, {}, []
    area_ids = {a["id"] for a in spec["areas"]}
    for a in spec["areas"]:
        for k in ("id", "t", "color", "rutas", "estudia", "subareas"):
            if not a.get(k): sys.exit(f"areas.json, {a.get('id')}: falta {k}")
        for r in a["rutas"]:
            if r not in ids: sys.exit(f"areas.json, {a['id']}: la ruta {r} no existe")
            if r in seen: sys.exit(f"areas.json: {r} está en {seen[r]} y en {a['id']}")
            seen[r] = a["id"]
        for sa in a["subareas"]:
            for r in sa.get("rutas", []):
                if r not in ids: sys.exit(f"areas.json, {a['id']}, «{sa['t']}»: la ruta {r} no existe")
            if not sa.get("rutas") and not sa.get("libros"): sys.exit(f"areas.json, {a['id']}, «{sa['t']}»: sin ruta, tiene que decir con qué libros empezar")
        out.append({k: v for k, v in a.items() if not k.startswith("_")})
    if ids - set(seen): sys.exit(f"areas.json: rutas sin área: {sorted(ids - set(seen))}")
    for r, xs in spec.get("tambien", {}).items():
        if r not in ids: sys.exit(f"areas.json, tambien: la ruta {r} no existe")
        for x in xs:
            if x not in area_ids: sys.exit(f"areas.json, tambien, {r}: el área {x} no existe")
            if x == seen[r]: sys.exit(f"areas.json, tambien, {r}: {x} ya es su área")
    return {"areas": out, "tambien": spec.get("tambien", {})}
AREAS = _areas(programs)
# Goal tramos split in two (progtool/partidos.json, old id -> new ids): the page passes old progress and old links to the
# halves. An old id can no longer be a tramo; every new id has to be one.
def _partidos(programs):
    spec = json.load(open(os.path.join(HERE, "partidos.json")))
    ids = {r["id"] for p in programs for r in (p.get("next") or {}).get("rows", []) if r.get("id")}
    for old, news in spec.items():
        if old.startswith("_"): continue
        if old in ids: sys.exit(f"partidos.json: {old} sigue siendo un tramo")
        for n in news:
            if n not in ids: sys.exit(f"partidos.json: {old} -> {n}, que no es un tramo")
    return {k: v for k, v in spec.items() if not k.startswith("_")}
PARTIDOS = _partidos(programs)
json.dump({"programs": programs, "graph": GRAPH, "pending": pending, "base": BASE, "areas": AREAS, "partidos": PARTIDOS}, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))

# Split output for the page (site/data/): indice.json has what the home page, the map and the progress need, for every
# route; rutas/<id>.json has the long texts of one route, loaded when it is opened; busqueda.json has titles, topics and
# key results of every reading and tramo, for searching. programs.json stays whole, for the checks.
DETAIL_ROUTE = ("examenes", "phases", "after", "alternatives", "similar", "similar_title", "footnote", "buy", "note", "divulga")
DETAIL_UNIT = ("temas_lista", "aprender", "trata", "clave", "nota", "comp", "alt", "temas", "optr", "uses", "obj", "ej", "carrera", "control")
DETAIL_ROW = ("needs", "side", "lado", "trata", "temas", "clave", "aprender", "note", "control")
DATA = os.path.join(os.path.dirname(OUT), "data")
os.makedirs(os.path.join(DATA, "rutas"), exist_ok=True)
def _dump(obj, path):
    json.dump(obj, open(path, "w"), ensure_ascii=False, separators=(",", ":"))
index, search_l, search_t = [], {}, []
for p in programs:
    q = {k: v for k, v in p.items() if k not in DETAIL_ROUTE + ("units", "next")}
    q["units"] = [{k: v for k, v in u.items() if k not in DETAIL_UNIT} for u in p["units"]]
    d = {"ruta": {k: p[k] for k in DETAIL_ROUTE if k in p},
         "units": [{"n": u["n"], **{k: u[k] for k in DETAIL_UNIT if k in u}} for u in p["units"]]}
    if p.get("next"):
        q["next"] = {**{k: v for k, v in p["next"].items() if k != "rows"},
                     "rows": [{k: v for k, v in r.items() if k not in DETAIL_ROW} for r in p["next"]["rows"]]}
        d["rows"] = [{"num": r["num"], **{k: r[k] for k in DETAIL_ROW if k in r}} for r in p["next"]["rows"]]
        for r in p["next"]["rows"]:
            search_t.append({"id": r.get("id"), "p": p["id"], "num": r["num"], "t": r["name"], "temas": r.get("temas"), "clave": r.get("clave")})
    index.append(q); _dump(d, os.path.join(DATA, "rutas", p["id"] + ".json"))
    for u in p["units"]:
        e = search_l.setdefault(u["lectura"], {"id": u["lectura"], "t": u["t"], "temas": u.get("temas_lista") or u.get("temas"), "clave": u.get("clave"), "en": []})
        e["en"].append([p["id"], u["n"]])
_dump({"programs": index, "graph": GRAPH, "pending": pending, "base": BASE, "areas": AREAS, "partidos": PARTIDOS}, os.path.join(DATA, "indice.json"))
_dump({"lecturas": list(search_l.values()), "tramos": search_t}, os.path.join(DATA, "busqueda.json"))
for f in os.listdir(os.path.join(DATA, "rutas")):  # a route that no longer exists leaves no file behind
    if f[:-5] not in {p["id"] for p in programs}: os.remove(os.path.join(DATA, "rutas", f))
for p in programs:
    kind = "páginas obligatorias" if p.get("next") else "páginas de lectura principal (catálogo, ninguna obligatoria)"
    print(f"{p['id']}: {len(p['units'])} unidades, {p['required_pages']} {kind} -> {OUT}")

# Cache which entries start mid-page, so a checkout without the extracted texts resolves the same pages.
mid = dict(MID_CACHE)
for k in BOOKS:
    if _text(k): mid[k] = sorted(MID_SEEN.get(k, set()))
json.dump({k: v for k, v in sorted(mid.items()) if v}, open(_MID_FILE, "w"), indent=0)
