"""Structured location of a reading: which chapters, sections or lectures of the book it covers, read from the titles
of the table of contents between `first` and `last` (never written by hand).

    locate({"book": "hatcher", "first": "^4\\.1", "last": "^4\\.2"})
    -> {"t": "§§4.1–4.2", "d": [["§", "4.1", "4.2"]]}

`d` lists the pieces in order, as [kind, from, to]: kind is "cap", "§", "lec" (lecture), "parte" or "ap" (appendix).
A reading that starts with a whole chapter and ends inside a later one gives two pieces: "cap. 1 y §§2.1–2.3".
Titles are numbered in many ways ("Chapter 1:", "CHAPTER ONE", "1 Groups", "III.4", "§12", "Lecture 3", "1A", "Part II");
a section numbered "1." under "Chapter I" is §I.1. Books whose chapters carry no number in the outline either number
them through their exercises ("Exercises 1A", as Axler does) or declare `caps_por_orden` in progtool/libros/<key>.json:
{"desde": regex, "hasta": regex, "excluir": regex}, the outline entries at that level numbered 1, 2, … in order.
Books that number their sections through the whole book («7 Flatness» under «Chapter 3», as Matsumura does) declare
`secciones_globales`: true, and such a section is §7, not §3.7.
Returns None when the titles give no number (check/ubicaciones.py lists those readings).
"""
import json, os, re
import books

WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                    "fifteen sixteen seventeen eighteen nineteen twenty".split())}
KW = {"chapter": "cap", "capitulo": "cap", "capítulo": "cap", "lecture": "lec", "leccion": "lec", "lección": "lec",
      "part": "parte", "parte": "parte", "section": "§", "seccion": "§", "sección": "§", "appendix": "ap", "apendice": "ap",
      "apéndice": "ap", "book": "parte", "libro": "parte"}
NAMES = {"cap": ("cap.", "caps."), "§": ("§", "§§"), "lec": ("lección", "lecciones"), "parte": ("parte", "partes"),
         "ap": ("apéndice", "apéndices")}
ROMAN = r"[IVXLC]+"
_ORDER = {}
_GLOBAL = {}


def _clean(t):
    return re.sub(r"\s+", " ", t.replace("\x00", "").replace("_", " ").replace("\r", " ")).strip()


def _parse(t):
    """(kind, number, has_keyword) from one title, or None. A bare number is a chapter for now (see _num)."""
    t = _clean(t)
    if re.fullmatch(r"(?i)[0-9IVXLC]+\s+(problems|exercises|notes|remarks|references)", t):
        return None  # «1 Problems», «III Exercises»: the end matter of a chapter, not a numbered section
    m = re.match(r"(?i)(chapter|cap[ií]tulo|lecture|lecci[oó]n|part|parte|section|secci[oó]n|appendix|ap[eé]ndice|book|libro)"
                 r"[\s:.]*(\d+|" + ROMAN + r"\b|[A-Z]\b|" + "|".join(WORDS) + r")\b", t)
    if m:
        k = KW[m.group(1).lower()]; n = m.group(2)
        return k, str(WORDS.get(n.lower(), n)) if n.lower() in WORDS else n, True
    if (m := re.match(r"§+\s*(\d+(?:\.\d+)*)", t)): return "§", m.group(1), True
    if (m := re.match(r"(\d+(?:\.(?:\d+|[A-Z]\b))+)\.?\*{0,2}(?:\s|$)", t)): return "§", m.group(1), False   # 4.1, 2.C, 1.A, 1.6* (Vakil)
    if (m := re.match(r"(" + ROMAN + r")\.(\d+)\b", t)): return "§", f"{m.group(1)}.{m.group(2)}", False  # III.4
    if (m := re.match(r"(\d+)-(\d+)\s+[A-Za-z]", t)): return "§", f"{m.group(1)}.{m.group(2)}", False  # 4-1 (do Carmo)
    if (m := re.match(r"([A-Z])\.(\d+)\b", t)): return "§", f"{m.group(1)}.{m.group(2)}", False        # A.1 (Hatcher)
    if (m := re.match(r"(\d+[A-Z])\b", t)): return "§", m.group(1), False                              # 1A (Moschovakis)
    if (m := re.match(r"(\d+)(?:\.|:)?(?:\s|$)", t)): return "cap", m.group(1), False
    if (m := re.match(r"([CL])(?:\.|:)?\s", t)): return "ap", m.group(1), True  # «C. …» is appendix C, not chapter 100
    if (m := re.match(r"(" + ROMAN + r")(?:\.|:)?\s", t)): return "cap", m.group(1), False
    if (m := re.search(r"(?i)^[\d-]+ chapter (\d+)$", t)): return "cap", m.group(1), True  # «978-0-387-72831-5 Chapter 4»
    return None


def _order(book):
    """Numbers for the chapters of a book that declares caps_por_orden."""
    if book not in _ORDER:
        _ORDER[book] = {}
        f = os.path.join(books.LIB, book + ".json")
        spec = json.load(open(f)).get("caps_por_orden") if os.path.exists(f) else None
        if spec:
            es = books.BOOKS[book]["es"]; on, n = False, 0
            lv = next(e["level"] for e in es if re.search(spec["desde"], e["title"]))
            for i, e in enumerate(es):
                if e["level"] != lv: continue
                if re.search(spec["desde"], e["title"]): on = True
                if on and not (spec.get("excluir") and re.search(spec["excluir"], e["title"])):
                    n += 1; _ORDER[book][i] = str(n)
                if on and re.search(spec["hasta"], e["title"]): break
    return _ORDER[book]


def _global(book):
    if book not in _GLOBAL:
        f = os.path.join(books.LIB, book + ".json")
        with open(f) if os.path.exists(f) else open(os.devnull) as fh:
            _GLOBAL[book] = bool(os.path.exists(f) and json.load(fh).get("secciones_globales", False))
    return _GLOBAL[book]


def _parent(es, i):
    for k in range(i - 1, -1, -1):
        if es[k]["level"] < es[i]["level"]: return k
    return None


def _children(es, i):
    k = i + 1
    while k < len(es) and es[k]["level"] > es[i]["level"]:
        yield k; k += 1


def _is_chapter(es, k):
    """A bare-numbered entry whose own entries are numbered k.1, k.2, …: a chapter, not a section (Freitag's «1.» under «VI.»)."""
    c = _parse(es[k]["title"])
    if not (c and c[0] == "cap" and re.fullmatch(r"\d+", c[1])): return False
    return any((g := _parse(es[x]["title"])) and g[0] == "§" and g[1].startswith(c[1] + ".") for x in _children(es, k))


def _num(book, i):
    """(kind, number) of TOC entry i, with sections qualified by their chapter (a «1.» under «Chapter I» is §I.1)."""
    es = books.BOOKS[book]["es"]
    if i in _order(book): return "cap", _order(book)[i]
    p = _parse(es[i]["title"])
    if p is None:  # Axler: unnumbered titles, numbered through their exercises («Exercises 1A»)
        for k in _children(es, i):
            m = re.match(r"Exercises (\d+)([A-Z])?\b", _clean(es[k]["title"]))
            if m: return ("cap", m.group(1)) if es[i]["level"] == 0 or not m.group(2) else ("§", m.group(1) + m.group(2))
        return None
    kind, n, kw = p
    if kind == "cap" and not kw:
        q = _parent(es, i)
        if q is not None and (pq := _num(book, q)) and pq[0] == "cap":
            if _global(book): return "§", n      # Matsumura: «7 Flatness» under «Chapter 3» is §7
            return "§", f"{pq[1]}.{n}"          # Neukirch: «1. The Gaussian Integers» under «Chapter I»
        if re.fullmatch(ROMAN, n) and any(_is_chapter(es, k) for k in _children(es, i)):
            return "parte", n                     # McDuff–Salamon: «I Foundations» over chapters 1, 2, … (each with 1.1, 1.2, …)
    return kind, n


def _pieces(book, i, j):
    es = books.BOOKS[book]["es"]
    li, lj = es[i]["level"], es[j]["level"]
    if li == lj:
        nums = [x for k in range(i, j + 1) if es[k]["level"] == li and (x := _num(book, k))]
        if any(x[0] == "parte" and any(y[0] != "parte" for y in nums[k + 1:]) for k, x in enumerate(nums)):
            nums = [x for x in nums if x[0] != "parte"]  # Fulton–Harris: parts between the lectures they hold
        caps = {x[1] for x in nums if x[0] == "cap"}
        nums = [x for x in nums if not (x[0] == "§" and x[1].split(".")[0] in caps)]  # «6.14 Exercises» beside chapter 6
        if nums and {x[0] for x in nums} == {"parte"}:  # Cannas: «Part I» … «Part II» is said by its chapters, «caps. 1–5»
            inner = [x for k in range(i, j + 1) for x in [_num(book, k)] if es[k]["level"] == li + 1 and x and x[0] == "cap"]
            last = [x for k in _children(es, j) if es[k]["level"] == li + 1 and (x := _num(book, k)) and x[0] == "cap"]
            if inner: nums = [inner[0], (last or inner)[-1]]
        out = []
        for kind, n in nums:  # Davey: «11» and «Appendix A» give «cap. 11 y apéndice A»
            if out and out[-1][0] == kind: out[-1][2] = n
            else: out.append([kind, n, n])
        return out or None
    if li < lj:  # whole chapters, then the sections of the last one up to j
        ni, nj = _num(book, i), _num(book, j)
        if ni and nj and ni[0] == "parte" and nj[0] == "cap":  # Cannas: from «Part I» to chapter 5 is «caps. 1–5»
            first = next((x for k in _children(es, i) if (x := _num(book, k)) and x[0] == "cap"), None)
            if first: return [["cap", first[1], nj[1]]]
        q = j
        while es[q]["level"] > li: q = _parent(es, q)
        full = [x for k in range(i, q) if es[k]["level"] == li and (x := _num(book, k))]
        same = [k for k in _children(es, q) if es[k]["level"] == lj]
        secs = [k for k in same if _num(book, k)]
        out = [[full[0][0], full[0][1], full[-1][1]]] if full else []
        cq = _num(book, q)
        if same and same[-1] == j and cq:  # j closes its chapter (even an unnumbered «Supplementary Exercises»): the chapter is whole
            if out and out[-1][0] == cq[0]: out[-1][2] = cq[1]
            else: out.append([cq[0], cq[1], cq[1]])
        elif secs:
            a, b = _num(book, secs[0]), _num(book, j)
            if not (a and b): return None
            out.append(["§", a[1], b[1]])
        return out or None
    return None  # starts inside a chapter and ends on a whole later one: not used by any reading


def _text(pieces):
    parts = []
    for k, a, b in pieces:
        one, many = NAMES[k]
        if a == b: parts.append(f"{one} {a}" if k != "§" else f"§{a}")
        else: parts.append(f"{many} {a}–{b}" if k != "§" else f"§§{a}–{b}")
    return " y ".join(parts)


def locate(r):
    """The location of a reading spec (book, first, last, scope), or None."""
    if r.get("book") not in books.BOOKS or not r.get("first"): return None
    i = books._find(r["book"], r["first"], r.get("scope"))
    j = books._find(r["book"], r["last"], r.get("scope")) if r.get("last") else i
    p = _pieces(r["book"], i, j)
    return {"t": _text(p), "d": p} if p else None
