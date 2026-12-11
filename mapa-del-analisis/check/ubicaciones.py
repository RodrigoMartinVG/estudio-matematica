"""The location the generator reads from each book's table of contents (progtool/ubicacion.py) agrees with what the
reading says: a label that starts with «Caps. 4–6», «Cap. 2», «§§1–3», «Lecciones 1–3», «Partes I–II» or «Apéndice A»
must name the same first and last numbers, and so must each goal tramo's number (without its prefix: «B4–B5» is 4–5).
It reads every reading of the catalog once, every goal tramo (of a route or of a book without a route), every reading at the side of a tramo (`lado`) and every
place where an exam problem is proved (`ref`, in the `control` of readings and tramos), written like a reading at the side. A reading the titles give no number for is listed, not counted as a problem. Chapters in Roman and Arabic
numerals are the same («cap. VII», «cap. 7»), and a label can name the chapter and its sections («Cap. VII, §§1–3»):
those agree. The page shows the location next to the label only when the label does not already say it (`rloc` and
`locSays` in site/src/js/texto.js, copied here as `loc_canon` and `loc_says`, and site/src/pruebas/ubicaciones.js checks
that both give the same on every label of site/data/); the cases it would still show twice are listed."""
import glob, json, os, re, sys
sys.path.insert(0, "progtool")
import books, ubicacion
from catalogo import CATALOGO, goal_specs

KIND = {"cap": "cap", "caps": "cap", "capítulo": "cap", "capítulos": "cap", "§": "§", "§§": "§", "lección": "lec", "lecciones": "lec",
        "lecture": "lec", "lectures": "lec", "parte": "parte", "partes": "parte", "apéndice": "ap", "apéndices": "ap"}
N = r"[0-9IVXLC]+(?:\.[0-9A-Z]+)*[A-Z]?"
LOC = re.compile(r"(?i)(?<![\w.])(caps?\.|cap[ií]tulos?|§§?|lecci[oó]n(?:es)?|lectures?|partes?|ap[eé]ndices?)\s*(" + N + r")(?:\s*[–-]\s*(" + N + r"))?(?![\w-])")


ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


# The page's `locCanon` and `locSays` (site/src/js/texto.js), line by line: does the label already say the location?
def _romn(r):
    v = 0
    for i, c in enumerate(r):
        a, b = ROMAN[c], ROMAN.get(r[i + 1], 0) if i + 1 < len(r) else 0
        v += -a if b > a else a
    return v


def loc_canon(t):
    s = re.sub(r"\s*\([^)\d]*\)", "", (t or "").split(":")[0].replace("*", ""))
    s = re.sub(r"(§§?\s*)(\d+)-(\d+)(?:(\s*(?:a|y)\s*)(\d+)-(\d+))?", lambda m: m[1] + m[2] + "." + m[3] + ("–" + m[5] + "." + m[6] if m[4] else ""), s)
    s = re.sub(r"(?<![A-Za-z0-9_])de §\s*(\S+?) a §\s*(\S+)", r"§§\1–\2", s)
    s = re.sub(r"(?<![A-Za-z0-9_])([IVXLC]+)(?=[.\s,)–-]|$)", lambda m: str(_romn(m[1])), s)
    s = re.sub(r"(?i)caps?\.\s*(\d+)\s*,\s*§§?\s*(\d+)(?![\d.])(?:\s*[–-]\s*(\d+)(?![\d.]))?", lambda m: "§§" + m[1] + "." + m[2] + ("–" + m[1] + "." + m[3] if m[3] else ""), s)
    s = re.sub(r"caps?\.|cap[ií]tulos?|§§?|lecci[oó]n(es)?|partes?|ap[eé]ndices?|ap\.", " ", s.lower())
    s = re.sub(r"\s*([–.,-])\s*", lambda m: ", " if m[1] == "," else m[1], re.sub(r"\s+", " ", s)).replace("-", "–")
    return re.sub(r"(\d) y (\d)", r"\1–\2", s).strip()


STRUCT = re.compile(r"(teorema|lema|proposici[oó]n|corolario|definici[oó]n|ejemplos?|ejercicios?|problemas?|figura|tabla) ")


def loc_says(txt, u):
    L, U = loc_canon(txt), loc_canon(u)
    if not U: return True
    i = L.find(U)
    while i >= 0:
        pre, post = L[:i], L[i + len(U):i + len(U) + 1]
        if not (post and re.match(r"[^\W_]|[.–]", post)):
            if not pre or pre.endswith(", ") or (re.fullmatch(r"\S+ ", pre) and not STRUCT.fullmatch(pre)): return True
        i = L.find(U, i + 1)
    return False


def roman(t):
    v = 0
    for a, b in zip(t, t[1:] + " "): v += -ROMAN[a] if ROMAN.get(b, 0) > ROMAN[a] else ROMAN[a]
    return v


def norm(n):
    """«VII» and «7» are the same chapter; «VII.3» is «7.3»."""
    n = n.strip(".").upper()
    head, dot, rest = n.partition(".")
    return (str(roman(head)) if re.fullmatch(r"[IVXLC]+", head) else head) + dot + rest


def from_label(lab):
    """Every location the label names before its colon, as (kind, first, last): «Cap. VII, §§1–3» names chapter VII
    and its sections 1–3, and the index can give either."""
    head = lab.split(":")[0]  # the location goes before the colon; later ones belong to other books («…siguen en Artin, cap. 14»)
    head = re.sub(r"\bde §\s*(\S+?) a §\s*(\S+?)(?=[\s,:]|$)", r"§§\1–\2", head)  # «de §1.1 a §3.2»
    if "§" in head: head = re.sub(r"(?<=\d)-(?=\d)", ".", head).replace(" y ", "–")  # do Carmo: «§§4-6 y 4-7»
    out = []
    for m in LOC.finditer(head):
        k = KIND.get(m.group(1).lower().rstrip("."), KIND.get(m.group(1).lower()))
        out.append((k, norm(m.group(2)), norm(m.group(3) or m.group(2))))
    return out or None


def agree(d, k, a, b):
    """None if not comparable, else True/False."""
    same = [p for p in d if p[0] == k]
    if same: return norm(same[0][1]) == a and norm(same[-1][2]) == b
    if k == "cap" and d[0][0] == "§":  # «Cap. VI, §§1–12» against §§VI.1–VI.12
        return norm(d[0][1]).startswith(a + ".")
    return None


def from_num(num):
    """«B4–B5» -> (4, 5); «E1–E2.3» -> (1, 2.3); «§§1–2» -> (1, 2); None when it is not a plain range.
    The kind is "§" for «§§37–38», None (any) otherwise."""
    if not re.fullmatch(r"(?:MS |§§|§)?[A-Z]?[0-9IVXLC][0-9A-Z.]*(?:\s*[–-]\s*[A-Z]?[0-9IVXLC][0-9A-Z.]*)?(?:, [0-9A-Z.]+)?", num): return None
    toks = re.findall(r"[0-9IVXLC]+(?:\.[0-9A-Z]+)*[A-Z]?", re.sub(r"^(MS |§§|§)", "", num))
    strip = lambda t: re.sub(r"^[A-Z](?=\d)", "", t)  # B4, E2.3, D1, L1, R10
    return ("§" if num.startswith("§") else None), norm(strip(toks[0])), norm(strip(toks[-1]))


bad, unlocated, compared, skipped, written = [], [], 0, 0, []
refs = lambda d: [c["ref"] for c in d.get("control") or [] if isinstance(c, dict) and isinstance(c.get("ref"), dict)]  # where each exam problem is proved
groups = [(f"lectura {lid}", [(k, r, r.get("label", "")) for k in ("main", "comp", "optr", "alt") for r in d.get(k) or []]
           + [("dónde se prueba", x, x.get("label", "")) for x in refs(d)]) for lid, d in CATALOGO.items()]
for pid, nx in goal_specs():  # the routes, and the books without a route (progtool/tramos/<libro>.json)
    items = [(f"tramo {r['num']}", dict(r, book=r.get("book", nx.get("book"))), None) for r in nx.get("rows", [])]
    items += [(f"tramo {r['num']} al lado", x, x.get("label", "")) for r in nx.get("rows", []) for x in r.get("lado") or []]
    items += [(f"tramo {r['num']} dónde se prueba", x, x.get("label", "")) for r in nx.get("rows", []) for x in refs(r)]
    groups.append((pid, items))
for name, items in groups:
    s = {"id": name}
    for where, r, lab in items:
        if r.get("book") not in books.BOOKS or not r.get("first"): continue
        loc = ubicacion.locate(r)
        if not loc: unlocated.append(f"{s['id']} {where} ({r['book']})"); continue
        if lab is None:
            ab = from_num(r["num"])
            if not ab: skipped += 1; continue
            d = loc["d"]; k, a, b = ab
            if k == "§" and d[0][0] != "§": skipped += 1; continue  # Munkres «§§37–38» is chapter 5 of the book
            if d[0][0] == "cap" and len(d) == 1 and "." in a:  # «I.1–I.5» is the whole chapter I
                ok = a.split(".")[0] == norm(d[0][1]) and b.split(".")[0] == norm(d[0][2])
            else:
                ok = norm(d[0][1]) == a and norm(d[-1][2]) == b
            compared += 1
            if not ok: bad.append(f"{s['id']} {where}: el índice da {loc['t']}")
            continue
        got = from_label(lab)
        res = [agree(loc["d"], *g) for g in got] if got else []
        res = True if True in res else (False if False in res else None)
        # the same place written differently («cap. VII» and «cap. 7»): right, and the page shows only the label; listed if
        # the page's `rloc` would still show both
        head = lab.split(":")[0]
        nloc = lambda t: re.sub(r"\s+", "", t.lower())
        if res and nloc(loc["t"]) not in nloc(lab) and not loc_says(lab, loc["t"]):
            written.append(f"{s['id']} {where}: «{head[:45]}» y «{loc['t']}»")
        if res is None: skipped += 1; continue
        compared += 1
        if not res: bad.append(f"{s['id']} {where}: la lectura dice «{lab[:50]}», el índice da {loc['t']}")
# Editions: a book whose name says «(2ª ed.)» carries the same `ed`; used books without a known edition are listed.
used, no_ed = set(), []
for f in glob.glob("progtool/programs/*.json") + glob.glob("progtool/lecturas/*.json"):
    used |= set(re.findall(r'"book": "([a-z0-9_]+)"', open(f).read()))
for k in sorted(used & set(books.BOOKS)):
    b = books.BOOKS[k]; m = re.search(r"\((\d+)ª ed\.\)", b["name"])
    if m and b["ed"] != m.group(1) + "ª": bad.append(f"libro {k}: el nombre dice {m.group(1)}ª edición y `ed` dice {b['ed']}")
    if not b["ed"] and not b["printed"]: no_ed.append(k)
print("\n".join(bad) if bad else "sin problemas")
if no_ed: print(f"libros usados sin edición conocida ({len(no_ed)}): " + ", ".join(no_ed))
if written: print(f"la misma ubicación escrita distinto, que la página muestra dos veces ({len(written)}): " + "; ".join(written))
if unlocated: print(f"sin ubicación ({len(unlocated)}): " + "; ".join(unlocated))
print(f"comparadas {compared}, sin dato para comparar {skipped}; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
