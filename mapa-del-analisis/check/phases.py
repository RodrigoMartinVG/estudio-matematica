"""Check that each route's phase plan agrees with its computed order.

For every cell of the plan that names part of the goal book («Caps. 1–5», «§§6–11», «Lecciones 9–13»...),
find the goal rows it covers and their `hasta` (the route's required units in each row's closure, computed by
build_programs.py). A row placed in phase F must not need a unit that the plan puts only in a later phase. Units in the
same phase count as parallel and are not flagged. The cells that hold units name them in `l`; every unit of the route is
in one (unit 0, «Lenguaje y demostración», is outside the order by its own rule), and the columns follow the route's
steps. A cell whose text names units («después de [[l:…]]») must not fall short of what its rows need.
The tramos of a book without a route (progtool/tramos/<libro>.json) are in no phase plan: no route reads them as its goal.
"""
import json, re

B = json.load(open(".build/programs.json"))
P = B["rutas"]
CERO = B["cero"]["k"][2:]
MAT = {m["id"]: m["camino"] for m in B["materias"]}  # a link to a materia names the pieces of its path
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10, "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15}
# Forster's chapters, in sections (the plan names chapters 2 and 3; the rows are §§ ranges)
CHAPTER_SECTIONS = {"forster": {1: (1, 13), 2: (14, 21), 3: (22, 31)}}


def num(x):
    return ROMAN[x] if x in ROMAN else int(x)


def row_main(r):
    """(volume, set of chapter/section numbers) a goal row covers: from its location in the book (`ubic.d`, chapters,
    lectures, sections numbered through the book, «4.1» counting as chapter 4), else read from its label."""
    n = r["num"] if isinstance(r, dict) else r
    m = re.match(r"T\. (\d+), cap\. (\d+)", n)
    if m: return int(m.group(1)), {int(m.group(2))}
    out = set(row_main_label(n)[1])  # the label too: Munkres's rows are «§§39–42» but located as chapter 6
    for kind, a, b in ((r.get("ubic") or {}).get("d", []) if isinstance(r, dict) else []):
        ma, mb = re.match(r"[IVX]+|\d+", a), re.match(r"[IVX]+|\d+", b)  # «4.1» and «1A» (Moschovakis) count as chapters 4 and 1
        if kind in ("cap", "lec", "§") and ma and mb and all(x.group(0) in ROMAN or x.group(0).isdigit() for x in (ma, mb)):
            out |= set(range(num(ma.group(0)), num(mb.group(0)) + 1))
    return 1, out


def row_main_label(n):
    m = re.match(r"T\. (\d+), cap\. (\d+)", n)
    if m: return int(m.group(1)), {int(m.group(2))}
    s = re.sub(r"^(§§|[RBDEL])", "", n.split(",")[0].strip())
    m = re.fullmatch(r"([IVX]+)\.\d+(?:–[IVX]+\.\d+)?", s)
    if m: return 1, {num(m.group(1))}
    m = re.fullmatch(r"([IVX]+|\d+)(?:–(?:[RBDEL])?([IVX]+|\d+))?", s)
    if m:
        a = num(m.group(1)); b = num(m.group(2)) if m.group(2) else a
        return 1, set(range(a, b + 1))
    m = re.fullmatch(r"(\d+)\.\w+(?:–\d+\.\w+)?", s)
    if m: return 1, {int(m.group(1))}
    return 1, set()


def tokens(s):
    return {w for w in re.findall(r"[a-záéíóúñ]{4,}", re.sub(r"\*", "", s.lower())) if w not in ("introduction", "theory", "course", "algebraic", "basic", "first")}


def cell_rows(p, lane, cell):
    rows = p["tramos"]
    books = {}
    for i, r in enumerate(rows): books.setdefault(r["book"], []).append(i)
    text = f'{lane["name"]} {cell["t"]}'
    score = {b: len(tokens(text) & tokens(rows[ix[0]]["bname"])) for b, ix in books.items()}
    best = max(score.values()) if score else 0
    t = cell["t"]
    if best == 0 or t.startswith("Al lado"): return None  # «Al lado de Hatcher» is a reading beside the goal, not part of it
    hit = [b for b, s in score.items() if (s > 0 if "·" in t else s == best)]
    if "·" in t:  # a cell that names several books covers all their rows
        return [i for b in hit for i in books[b]]
    book = hit[0]
    pool = [i for b in hit for i in books[b]]  # tied books (two volumes of the same work) are filtered together
    m = re.search(r"(?:Caps?\.|Lecciones|§§)\s*([IVX]+|\d+)(?:–([IVX]+|\d+))?", t, re.I)
    vol = int(re.search(r"\b(\d+), caps?\.", t).group(1)) if re.search(r"\b(\d+), caps?\.", t) else 1
    if re.search(r"Partes", t):  # Evans: «Partes I–II», chapters in the subtitle
        m = re.search(r"caps?\.\s*(\d+)(?:–(\d+))?", cell.get("m") or "")
    if not m: return pool
    want = set()
    tail = t[m.start():] if not re.search(r"Partes", t) else (cell.get("m") or "")[m.start():]
    for g in re.finditer(r"([IVX]+|\d+)(?:–([IVX]+|\d+))?", re.split(r"[:(]", tail)[0]):  # every range up to a colon or parenthesis
        if g.group(1) in ROMAN or g.group(1).isdigit():
            a = num(g.group(1)); b = num(g.group(2)) if g.group(2) else a
            want |= set(range(a, b + 1))
    a, b = min(want), max(want)
    if t.startswith("Cap") and book in CHAPTER_SECTIONS and rows[books[book][0]]["num"].startswith("§§"):
        want = set()
        for c in range(a, b + 1):
            if c in CHAPTER_SECTIONS[book]: lo, hi = CHAPTER_SECTIONS[book][c]; want |= set(range(lo, hi + 1))
    out = []
    for i in pool:
        v, ns = row_main(rows[i])
        if v == vol and ns & want: out.append(i)
    if "apéndice B" in t: out += [i for i in books[book] if rows[i]["num"] == "B"]
    return out


bad = 0
for p in P:
    ph = p.get("phases")
    if not ph or not p.get("tramos"): continue
    rows = p["tramos"]
    ucol = {}
    for lane in ph["lanes"]:
        for c, cell in enumerate(lane["cells"]):
            for L in (cell or {}).get("l", []): ucol[L] = min(ucol.get(L, 99), c)
    order = [s["k"][2:] for s in p["pasos"] if s["k"].startswith("l:")]
    pos = {L: i for i, L in enumerate(order)}
    for u in p["units"]:
        if u["lectura"] not in ucol and u["lectura"] != CERO:
            bad += 1; print(f'{p["id"]}: la unidad {u["lectura"]} no está en ninguna celda de la grilla de fases')
    cols = [ucol[L] for L in order if L in ucol]
    if cols != sorted(cols):
        bad += 1; print(f'{p["id"]}: la grilla de fases no sigue el orden de los pasos: {[(L, ucol.get(L)) for L in order]}')
    for lane in ph["lanes"]:
        for c, cell in enumerate(lane["cells"]):
            if not cell or cell.get("l"): continue
            rs = cell_rows(p, lane, cell)
            if rs is None: continue
            if not rs:
                bad += 1; print(f'{p["id"]}: «{cell["t"]}» no corresponde a ningún tramo de la meta'); continue
            late = {}
            for i in rs:
                for L in rows[i].get("hasta") or []:
                    if ucol.get(L, -1) > c: late.setdefault(L, []).append(rows[i]["num"])
            # a «después de [[l:…]]» note must not fall short of what the rows need
            txt = (cell.get("m") or "") + " · " + (cell.get("s") or "")
            said = re.findall(r"\[\[l:([^\]|]+)", txt) + [k[2:] for m in re.findall(r"\[\[m:([^\]|]+)", txt) for k in MAT[m] if k.startswith("l:")]
            said = [L for L in said if L in pos]
            need = [L for i in rs for L in rows[i].get("hasta") or [] if L in pos]
            if said and need and max(map(pos.get, need)) > max(map(pos.get, said)):
                bad += 1
                print(f'{p["id"]}: «{cell["t"]}» dice «{cell.get("m") or cell.get("s")}», pero sus tramos necesitan también {max(need, key=pos.get)}')
            for L, nums in sorted(late.items(), key=lambda x: pos.get(x[0], 99)):
                bad += 1
                print(f'{p["id"]}: «{cell["t"]}» (fase {c + 1}) incluye {", ".join(nums)}, que necesita {L}; el plan la pone en la fase {ucol[L] + 1}')
print(f"tramos de libros sin ruta, fuera de toda grilla de fases: {sum(len(q['tramos']) for q in B.get('sin_ruta', []))}")
print("problemas", bad)
raise SystemExit(1 if bad else 0)
