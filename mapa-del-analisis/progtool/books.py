"""Registry of books usable in study programs: one data file per book in progtool/libros/<key>.json.

Each file holds the book's name, its number of PDF pages (`n`) and its table of contents (`toc`: [title, page, level],
page = 0-based physical PDF page), plus optional fields: `ed` (the edition of the PDF the pages refer to, "2ª"),
`impresas` (printed page numbers, from progtool/impresas.py), `anio` (the year of that edition, from progtool/ediciones.py),
`ed_posterior` (a later edition than the one the pages refer to, «3ª ed., 2014», with an optional `ed_posterior_nota`; false
when it was checked that there is none: every goal book says one or the other, see check/libros.py),
`libre` ({url, nota}: the author or publisher offers the whole book free and legally, checked on their page),
`caps_por_orden` (see ubicacion.py), `exigencia` with `exigencia_nota` and `soluciones` with `soluciones_nota`
(see check/libros.py), `soluciones_url` ({url, nota}: the authors or the publisher publish solutions of its exercises
online, checked on their page; they count as solutions, EXIGENCIA-Y-SOLUCIONES.md), `printed` (pages are the printed ones, because there is no
usable PDF), `buy` (the book is not in the library), `mid_force` / `mid_never` (pages whose entries start, or do not
start, below the top of the page, when the text test gets it wrong) and `notes` (where the table of contents came from).

To add a book: extract its outline (tools/tocx, or a table of contents found in the text), and write its file with
save_book(); outlines/ keeps raw bookmark outlines of books not registered yet. check/libros.py checks every table of
contents: each entry has a page inside the book, no title carries control characters and the pages never go back.
"""
import glob, json, os, re

SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root, with progtool/, check/text, alg/text, top/text
LIB = os.path.join(SP, "progtool", "libros")
BOOKS, MID_FORCE, MID_NEVER, NOTES = {}, {}, {}, {}

for _f in sorted(glob.glob(os.path.join(LIB, "*.json"))):
    _d = json.load(open(_f)); _k = _d["clave"]
    BOOKS[_k] = {"name": _d["name"], "es": [{"level": l, "title": t, "page": p} for t, p, l in _d["toc"]], "n": _d["n"],
                 "printed": bool(_d.get("printed")), "buy": bool(_d.get("buy")), "ed": _d.get("ed"), "impresas": _d.get("impresas"), "anio": _d.get("anio"), "libre": _d.get("libre"),
                 "ed_posterior": _d.get("ed_posterior"), "ed_posterior_nota": _d.get("ed_posterior_nota"), "exigencia": _d.get("exigencia"), "soluciones": _d.get("soluciones"),
                 "soluciones_url": _d.get("soluciones_url")}
    if _d.get("mid_force"): MID_FORCE[_k] = set(_d["mid_force"])
    if _d.get("mid_never"): MID_NEVER[_k] = set(_d["mid_never"])
    if _d.get("notes"): NOTES[_k] = _d["notes"]


def save_book(key, name, toc, n, printed=False, buy=False, notes=None, mid_force=None, mid_never=None, **extra):
    """Write progtool/libros/<key>.json (toc: [title, 0-based PDF page, level]), one entry per line so diffs stay readable.
    `extra` holds the other fields of the book (ed, caps_por_orden, ...)."""
    head = {"clave": key, "name": name, "n": n, **{k: v for k, v in extra.items() if v is not None}}
    if printed: head["printed"] = True
    if buy: head["buy"] = True
    if notes: head["notes"] = notes
    if mid_force: head["mid_force"] = sorted(mid_force)
    if mid_never: head["mid_never"] = sorted(mid_never)
    lines = ["{"] + [f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}," for k, v in head.items()] + [' "toc": [']
    lines += ["  " + json.dumps(list(t), ensure_ascii=False) + ("," if i < len(toc) - 1 else "") for i, t in enumerate(toc)]
    open(os.path.join(LIB, key + ".json"), "w").write("\n".join(lines + [" ]", "}"]) + "\n")


def update_book(key, **fields):
    """Set (or, with None, remove) fields of progtool/libros/<key>.json, keeping the rest."""
    d = json.load(open(os.path.join(LIB, key + ".json")))
    for k, v in fields.items():
        if v is None: d.pop(k, None)
        else: d[k] = v
    base = {k: d.pop(k) for k in ("name", "toc", "n")}; d.pop("clave")
    opt = {k: d.pop(k, None) for k in ("printed", "buy", "notes", "mid_force", "mid_never")}
    save_book(key, base["name"], base["toc"], base["n"], **{k: v for k, v in opt.items() if v}, **d)


def _find(book, pat, scope=None):
    es = BOOKS[book]["es"]; rx = re.compile(pat); lo, hi = 0, len(es)
    if scope:
        srx = re.compile(scope)
        for i, e in enumerate(es):
            if srx.search(e["title"]):
                lo = i + 1
                hi = next((j for j in range(i + 1, len(es)) if es[j]["level"] <= e["level"]), len(es))
                break
        else:
            raise ValueError(f"scope {scope!r} not found in {book}")
    for i in range(lo, hi):
        if rx.search(es[i]["title"]) and es[i]["page"] is not None:
            return i
    raise ValueError(f"{pat!r} not found in {book} (scope {scope!r})")

_TEXT = {}
_MID_FILE = os.path.join(SP, "progtool", "midpages.json")
MID_CACHE = json.load(open(_MID_FILE)) if os.path.exists(_MID_FILE) else {}
MID_SEEN = {}  # filled while resolving pages from extracted text; build_programs.py saves it to midpages.json
def _text(book):
    """Page texts extracted from the book's PDF (alg/text, top/text or check/text), if any."""
    if book not in _TEXT:
        _TEXT[book] = None
        for d in ("alg/text", "top/text", "check/text"):
            f = os.path.join(SP, d, book + ".json")
            if os.path.exists(f):
                _TEXT[book] = json.load(open(f)); break
    return _TEXT[book]


def _starts_mid_page(book, entry):
    """True when the entry's heading is found on its page but below the top, so that page also ends the previous section."""
    if entry["page"] in MID_FORCE.get(book, ()): return True
    if entry["page"] in MID_NEVER.get(book, ()): return False
    if entry["level"] == 0 or re.match(r"(?i)(chapter|cap[ií]tulo|part|parte|appendix|ap[ée]ndice)\b", entry["title"]):
        return False  # chapters start on a new page
    t = _text(book)
    if not t:  # no extracted text (e.g. the public repository): use the decisions cached in midpages.json
        return entry["page"] in MID_CACHE.get(book, [])
    if BOOKS[book]["printed"] or entry["page"] >= len(t): return False
    page = t[entry["page"]].replace("ﬁ", "fi").replace("ﬀ", "ff").replace("ﬃ", "ffi").replace("ﬂ", "fl")
    words = [w for w in re.findall(r"[A-Za-zÀ-ÿ]{4,}", entry["title"]) if w.lower() not in ("chapter", "section", "part")]
    if not words: return False
    m = re.search(r"(?:\W+\w{1,3})*\W+".join(re.escape(w) for w in words[:3]), page)
    mid = bool(m) and m.start() > 250
    if mid: MID_SEEN.setdefault(book, set()).add(entry["page"])
    return mid

def _end(book, i):
    """Last PDF page (1-based) of entry i: the page before the next entry at the same or a higher level,
    or that entry's own page when it starts mid-page."""
    es = BOOKS[book]["es"]; lv = es[i]["level"]
    for j in range(i + 1, len(es)):
        if es[j]["level"] <= lv and es[j]["page"] is not None and es[j]["page"] > es[i]["page"]:
            return es[j]["page"] + (1 if _starts_mid_page(book, es[j]) else 0)
    return BOOKS[book]["n"]

SOLUCIONES = ("ninguna", "seleccionadas", "completas")


def resolve(r):
    """Reading spec -> {book, label, a, b, n} (PDF pages) or {book, label, note} for books without a registered TOC."""
    if "book" not in r or r["book"] not in BOOKS:
        return {"book": r.get("book_name", r.get("book", "")), "label": r["label"], "note": r.get("note", "")}
    i = _find(r["book"], r["first"], r.get("scope"))
    j = _find(r["book"], r["last"], r.get("scope")) if r.get("last") else i
    a = BOOKS[r["book"]]["es"][i]["page"]; b = _end(r["book"], j)
    bk = BOOKS[r["book"]]; out = {"book": bk["name"], "label": r["label"], "a": a + 1, "b": b, "n": b - a}
    for k in ("ed", "anio", "ed_posterior", "ed_posterior_nota", "libre", "exigencia", "soluciones", "soluciones_url"):
        if bk.get(k): out[k] = bk[k]
    if "soluciones" in r:  # the book has solutions only for some chapters: this range says its own
        if r["soluciones"] not in SOLUCIONES: raise ValueError(f"{r['book']}: soluciones «{r['soluciones']}» no es una de {SOLUCIONES}")
        out["soluciones"] = r["soluciones"]
        if r["soluciones"] == "ninguna": out.pop("soluciones_url", None)
    if bk["printed"]: out["printed"] = True
    if bk["buy"]: out["buy"] = True
    return out
