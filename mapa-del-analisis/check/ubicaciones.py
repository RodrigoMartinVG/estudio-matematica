"""The location the generator reads from each book's table of contents (progtool/ubicacion.py) agrees with what the
reading says: a label that starts with «Caps. 4–6», «Cap. 2», «§§1–3», «Lecciones 1–3», «Partes I–II» or «Apéndice A»
must name the same first and last numbers, and so must each goal tramo's number (without its prefix: «B4–B5» is 4–5).
A reading the titles give no number for is listed, not counted as a problem."""
import glob, json, os, re, sys
sys.path.insert(0, "progtool")
import books, ubicacion
from catalogo import load_spec

KIND = {"cap": "cap", "caps": "cap", "capítulo": "cap", "capítulos": "cap", "§": "§", "§§": "§", "lección": "lec", "lecciones": "lec",
        "lecture": "lec", "lectures": "lec", "parte": "parte", "partes": "parte", "apéndice": "ap", "apéndices": "ap"}
N = r"[0-9IVXLC]+(?:\.[0-9A-Z]+)*[A-Z]?"
LOC = re.compile(r"(?i)(?<![\w.])(caps?\.|cap[ií]tulos?|§§?|lecci[oó]n(?:es)?|lectures?|partes?|ap[eé]ndices?)\s*(" + N + r")(?:\s*[–-]\s*(" + N + r"))?(?![\w-])")


def norm(n):
    return n.strip(".").upper()


def from_label(lab):
    head = lab.split(":")[0]  # the location goes before the colon; later ones belong to other books («…siguen en Artin, cap. 14»)
    if "§" in head: head = re.sub(r"(?<=\d)-(?=\d)", ".", head).replace(" y ", "–")  # do Carmo: «§§4-6 y 4-7»
    m = LOC.search(head)
    if not m: return None
    k = KIND.get(m.group(1).lower().rstrip("."), KIND.get(m.group(1).lower()))
    return k, norm(m.group(2)), norm(m.group(3) or m.group(2))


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


bad, unlocated, compared, skipped = [], [], 0, 0
for f in sorted(glob.glob("progtool/programs/*.json")):
    if os.path.basename(f).startswith("_"): continue
    s = load_spec(f)
    items = [(f"U{u['n']} {k}", r, r.get("label", "")) for u in s.get("units", []) for k in ("main", "comp", "optr", "alt") for r in u.get(k) or []]
    nx = s.get("next")
    items += [(f"tramo {r['num']}", dict(r, book=r.get("book", nx["book"])), None) for r in (nx or {}).get("rows", [])]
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
        res = agree(loc["d"], *got) if got else None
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
if unlocated: print(f"sin ubicación ({len(unlocated)}): " + "; ".join(unlocated))
print(f"comparadas {compared}, sin dato para comparar {skipped}; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
