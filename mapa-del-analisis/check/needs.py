"""Check that every required unit is in the closure of the first goal tramo its `uses` mentions (run after
build_programs.py): that tramo needs it, so the route's order puts it before.
What a row covers comes from its location in the book (`ubic.d`, read by the generator from the table of contents:
chapters, sections, lectures, also with Roman numerals); a unit whose `uses` names no row the check can place is
listed as not checked, never skipped in silence. The tramos of a book without a route (progtool/tramos/<libro>.json)
have no units: they enter only through the graph, as requirements of the units and tramos that name them."""
import json, re
B = json.load(open(".build/programs.json"))
P = B["rutas"]
# A requirement to a materia («m:<id>») is met by its path or any alternative, one to the beginning of its path ({"m",
# "hasta"}) by any of them cut after that piece, one to an equivalence («e:<id>») by any of its forms: here it reaches
# every piece of every way. A unit that the tramo only consults (type `consulta`, model v4)
# is named by its requirement too, though the order need not put it before.
WAYS = {"m:" + m["id"]: list(m["camino"]) + [y for a in m.get("alternativas", []) for y in a["piezas"]] for m in B["materias"]}
WAYS.update({"e:" + e["id"]: [y for f in e["formas"] for y in f["piezas"]] for e in B["equivalencias"]})
WAYS.update({k: [y for f in fs for y in f] for k, fs in B.get("hasta", {}).items()})  # the beginning of a materia's path
STRONG = {k: [y for z, w, *r in v if w == "fuerte" or r[:1] == ["consulta"] for y in WAYS.get(z, [z])] for k, v in B["grafo"].items()}
def closure(k):
    seen, todo = set(), [k]
    while todo:
        x = todo.pop()
        if x not in seen: seen.add(x); todo += STRONG.get(x, [])
    return seen
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
def roman(s):
    if not re.fullmatch(r"[IVXLC]+", s): return None
    v = 0
    for a, b in zip(s, s[1:] + " "): v += -ROMAN[a] if b != " " and ROMAN[a] < ROMAN.get(b, 0) else ROMAN[a]
    return v
def num(s):
    return int(s) if s.isdigit() else roman(s)
def row_cover(r):
    """Set of (vol, chap, sec) keys a row covers; sec None = whole chapter."""
    m = re.match(r"T\. (\d+), cap\. (\d+)", r["num"])
    if m: return [(int(m.group(1)), int(m.group(2)), None)]
    out = []
    for kind, a, b in (r.get("ubic") or {}).get("d", []):
        if kind in ("cap", "lec") or (kind == "§" and "." not in a + b):  # chapters, lectures, sections numbered through the book (Matsumura)
            x, y = num(a), num(b)
            if x and y: out += [(1, c, None) for c in range(x, y + 1)]
        elif kind == "§":
            ca, sa = a.split(".", 1); cb, sb = b.split(".", 1); x, y = num(ca), num(cb)
            if not (x and y and sa.isdigit() and sb.isdigit()): continue
            for c in range(x, y + 1):
                lo = int(sa) if c == x else 1; hi = int(sb) if c == y else 99
                out += [(1, c, s) for s in range(lo, hi + 1)]
    return out
def tokens(uses):
    uses = re.split(r"(?i)después|Folland|Vakil", uses)[0]
    out = []
    for m in re.finditer(r"tomo (\d+), caps?\. (\d+)(?:–(\d+))?", uses):
        out += [(int(m.group(1)), c, None) for c in range(int(m.group(2)), int(m.group(3) or m.group(2)) + 1)]
    uses = re.sub(r"tomo \d+, caps?\. [\d–]+", "", uses)
    for m in re.finditer(r"(?<![A-Za-z])([IVXLC]+)\.(\d+)(?:–(?:[IVXLC]+\.)?(\d+))?", uses):  # Roman sections, «III.2–III.4»
        c = roman(m.group(1))
        if c: out += [(1, c, s) for s in range(int(m.group(2)), int(m.group(3) or m.group(2)) + 1)]
    uses = re.sub(r"(?<![A-Za-z])[IVXLC]+\.\d+(?:–(?:[IVXLC]+\.)?\d+)?", "", uses)
    for m in re.finditer(r"cap\. ([IVXLC]+)\b", uses):
        c = roman(m.group(1))
        if c: out.append((1, c, None))
    uses = re.sub(r"cap\. [IVXLC]+\b", "", uses)
    for m in re.finditer(r"cap\. (\d+)", uses): out.append((1, int(m.group(1)), None))
    uses = re.sub(r"cap\. \d+", "", uses)
    for m in re.finditer(r"(?<![A-Za-z\d])(\d+)(?!-[^\W\d])(?:\.(\d+))?[A-Z]?(?:–(\d+)(?:\.(\d+))?)?", uses):  # not «R1–R3» (another book's tramo) nor «1-formas»
        c, s = int(m.group(1)), (int(m.group(2)) if m.group(2) else None)
        out.append((1, c, s))
    return out
def first_row(rows, tok):
    v, c, s = tok
    for i, r in enumerate(rows):
        for (rv, rc, rs) in row_cover(r):
            if rv == v and rc == c and (s is None or rs is None or rs == s): return i
    return None
# Checked by hand: the `uses` names chapters of another book, or a reading that runs alongside a chapter without being
# needed before it.
KNOWN = {("superficies-riemann", "continuacion-analitica"): "acompaña el cap. 1 de Forster («hace lo mismo con el lenguaje moderno»): no es requisito de §§1–2"}
bad, unchecked = 0, []
for p in P:
    rows = p["tramos"]
    if not rows: continue
    for u in p["units"]:
        if u.get("opt"): continue
        uses = B["lecturas"][u["lectura"]].get("uses", "") if not u.get("uses") else u["uses"]
        idx = [first_row(rows, t) for t in tokens(uses)]
        idx = [i for i in idx if i is not None]
        if not idx: unchecked.append(f'{p["id"]} {u["lectura"]}'); continue
        i = min(idx)
        if "l:" + u["lectura"] not in closure("t:" + rows[i]["id"]) and (p["id"], u["lectura"]) not in KNOWN:
            bad += 1; print(f'{p["id"]}: {u["lectura"]} se usa en {rows[i]["num"]}, pero ese tramo no la requiere (hasta acá: {", ".join(rows[i]["hasta"])})')
if unchecked: print(f"sin comprobar ({len(unchecked)}: su «uses» no nombra un tramo que el chequeo ubique): " + ", ".join(unchecked))
print(f"tramos de libros sin ruta, sin unidades que comprobar: {sum(len(q['tramos']) for q in B.get('sin_ruta', []))}")
print("problemas", bad)
raise SystemExit(1 if bad else 0)
