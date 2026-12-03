"""Registry of books usable in study programs: where each table of contents lives and how to map pages to the PDF.

Each book is a list of TOC entries {level, title, page} with page = 0-based physical PDF page (after offset).
To add a book: extract its TOC (tools/tocx for PDF bookmarks, or a parsed printed TOC) and register it below.
"""
import json, os, re

SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # scratchpad root with toc/, grad/, toc_parsed/
BOOKS = {}

def _load(path, key="outline"):
    """Prefer the outline-only copy in outlines/ (what the public repository ships); fall back to the full extraction."""
    mirror = os.path.join(SP, "outlines", os.path.relpath(path, SP))
    d = json.load(open(mirror if os.path.exists(mirror) else path))
    return d[key], d.get("pageCount", 0)

def register(key, name, entries, npages, off=0, printed=False, buy=False):
    """printed=True: pages are the book's printed page numbers (no PDF in the Drive); buy=True: not in the Drive."""
    es = []
    for e in entries:
        p = e.get("page")
        p = None if (p is None or p < 0) else p + off
        es.append({"level": int(e.get("level", 0)), "title": str(e.get("title", "")).strip(), "page": p})
    BOOKS[key] = {"name": name, "es": es, "n": npages, "printed": printed, "buy": buy}

def _outline(key, name, rel, **kw):
    o, n = _load(os.path.join(SP, rel)); register(key, name, o, n, **kw)

# --- PDF bookmarks (physical pages)
_outline("abbott", "Abbott, *Understanding Analysis*", "toc/abbott__0.json")
_outline("lind", "Lindstrøm, *Spaces*", "toc/lindstrom__0.json")
_outline("terrell", "Terrell, *A Passage to Modern Analysis*", "toc/terrell__0.json")
_outline("tao2", "Tao, *Analysis II*", "toc/tao__1.json")
_outline("pugh", "Pugh, *Real Mathematical Analysis*", "toc/pugh__0.json")
_outline("ladr", "Axler, *Linear Algebra Done Right*", "grad/toc/ladr4.json")
_outline("vell", "Velleman, *How to Prove It*", "grad/toc/velleman.json")
_outline("sasane", "Sasane y Sasane, *A Friendly Approach to Complex Analysis*", "grad/toc/sasane_c.json")
_outline("needham", "Needham, *Visual Complex Analysis*", "grad/toc/needham.json")
_outline("stewart_tall", "Stewart y Tall, *Complex Analysis* (2ª ed.)", "grad/toc/stewart_tall.json")
_outline("howie", "Howie, *Complex Analysis*", "grad/toc/howie.json")
_outline("mira", "Axler, *MIRA*", "grad/toc/axler_mira.json")
# --- printed TOCs (page offset measured from the PDF's page numbers)
register("tb", "Thomson–Bruckner, *Elementary Real Analysis*", json.load(open(os.path.join(SP, "toc_parsed/thomson_bruckner__0.json")))["entries"], 683, off=15)
register("halmos", "Halmos, *Naive Set Theory*", [{"level": 0, "title": f"Section {i}" if i <= 25 else "Index", "page": p} for i, p in
         [(1,1),(2,4),(3,7),(4,10),(5,14),(6,18),(7,22),(8,25),(9,28),(10,31),(11,35),(12,39),(13,42),(14,46),(15,50),(16,53),(17,56),(18,59),(19,62),(20,65),(21,68),(22,72),(23,75),(24,78),(25,82),(26,85)]], 96, off=5)
register("stein2", "Stein–Shakarchi, *Complex Analysis*", [{"level": 0, "title": f"Chapter {i}", "page": p} for i, p in [(1,1),(2,32),(3,71),(4,111),(5,134)]], 398, off=18)

# --- algebra / algebraic geometry (alg/toc, extracted by alg/run.py)
for _k, _n, _f in [
    ("artin2", "Artin, *Algebra* (2ª ed.)", "artin2"), ("aluffi0", "Aluffi, *Algebra: Chapter 0*", "aluffi0"),
    ("aluffi_nu", "Aluffi, *Algebra: Notes from the Underground*", "aluffi_nu"), ("am", "Atiyah–Macdonald, *Introduction to Commutative Algebra*", "am"),
    ("reid", "Reid, *Undergraduate Algebraic Geometry*", "reid"), ("bag1", "Shafarevich, *Basic Algebraic Geometry 1*", "bag1"),
    ("bag2", "Shafarevich, *Basic Algebraic Geometry 2*", "bag2"), ("vakil", "Vakil, *The Rising Sea*", "vakil"),
    ("casas", "Casas-Alvero, *Analytic Projective Geometry*", "casas"), ("fortuna", "Fortuna–Frigerio–Pardini, *Projective Geometry*", "fortuna"),
    ("richter", "Richter-Gebert, *Perspectives on Projective Geometry*", "richter"), ("shaf_la", "Shafarevich–Remizov, *Linear Algebra and Geometry*", "shaf_la"),
    ("cox_iva", "Cox–Little–O'Shea, *Ideals, Varieties, and Algorithms*", "cox_iva"), ("stewart_galois", "Stewart, *Galois Theory*", "stewart_galois"),
    ("gw1", "Görtz–Wedhorn, *Algebraic Geometry I*", "gw1"), ("rowen_c", "Rowen, *Graduate Algebra: Commutative View*", "rowen_c"),
    ("roman_ala", "Roman, *Advanced Linear Algebra*", "roman_ala"), ("munkres", "Munkres, *Topology*", "munkres"),
    ("sancho", "Sancho y Sancho, *Geometría algebraica*", "sancho_ga"), ("garrity", "Garrity et al., *Algebraic Geometry: A Problem Solving Approach*", "garrity"),
]:
    _outline(_k, _n, f"alg/toc/{_f}.json")
_C = lambda pairs: [{"level": 0, "title": t, "page": p} for t, p in pairs]
register("ferretti", "Ferretti, *Commutative Algebra*", _C([("1 Basics", 1), ("2 Finiteness Conditions", 45), ("3 Factorization", 67),
         ("4 Computational Methods", 101), ("5 Integral Dependence", 127), ("6 Lattice Methods", 147), ("7 Metric and Topological Methods", 183),
         ("8 Geometric Dictionary", 229), ("9 Dimension Theory", 257), ("10 Local Structure", 279), ("A Fields", 317), ("Bibliography", 359)]), 392, off=16)
register("roman_field", "Roman, *Field Theory*", _C([("3 Embeddings and Separability", 72), ("4 Algebraic Independence", 93), ("5 Galois Theory I", 113)]), 330, off=8)
register("castellet", "Castellet–Llerena, *Álgebra lineal y geometría*", _C([("I Divisibilidad en los números enteros", 12), ("III Grupos", 44), ("IV Espacios vectoriales", 70),
         ("IX Espacios afines", 185), ("Índice alfabético", 333)]), 338)
# --- Fernando Pablos Romo (Universidad de Salamanca): not in the Drive; printed pages from the tables of contents in Downloads
register("romo1", "Pablos Romo, *Álgebra Lineal y Geometría I*", _C([("1 Nociones Preliminares", 17), ("2 Espacios Vectoriales", 39),
         ("3 Aplicaciones Lineales", 93), ("4 Diagonalización de Endomorfismos", 139), ("5 Espacio Dual", 155), ("6 Geometría Afín", 179),
         ("7 Espacios Vectoriales Euclídeos", 255), ("8 Geometría Euclídea", 313), ("Bibliografía", 397)]), 400, off=-1, printed=True, buy=True)
register("romo2", "Pablos Romo, *Álgebra Lineal y Geometría II*", _C([("1 Estructuras Algebraicas", 17), ("2 Álgebra Lineal Básica", 81),
         ("3 Aplicaciones Multilineales y Tensores", 123), ("4 Espacio Vectorial Cociente", 199), ("5 Clasificación de Endomorfismos", 235),
         ("6 Clasificación de Métricas", 303), ("7 Clasificación de Formas Cuadráticas, Cónicas y Cuádricas", 359), ("A Teoría de Retículos", 417),
         ("B Productos y Límites en Álgebra Lineal", 427), ("C Categorías y Functores en Álgebra Lineal", 449), ("Bibliografía", 481)]), 484, off=-1, printed=True, buy=True)
register("romo_ac", "Pablos Romo, *Álgebra Conmutativa y Geometría Algebraica Local*", _C([("1 Espectro de un anillo", 19), ("2 Localización", 39),
         ("3 Geometría de los módulos sobre el espectro", 63), ("4 Complementos de teoría de módulos", 81), ("5 Condiciones de finitud", 93),
         ("6 Diferenciales y derivaciones", 115), ("7 Descomposición primaria", 131), ("8 Filtraciones y completaciones", 153), ("9 Teoría de la dimensión", 181),
         ("10 Anillos regulares y puntos no singulares", 203), ("11 Morfismos finitos y enteros", 221), ("12 Valoraciones. Anillos de valoración", 237),
         ("13 Puntos singulares de las curvas algebraicas", 269), ("14 Revestimientos de variedades afines", 307), ("A Módulos", 339)]), 362, off=-1, printed=True, buy=True)

# --- algebraic topology (top/toc, extracted by top/run.py)
_outline("munkres_eat", "Munkres, *Elements of Algebraic Topology*", "top/toc/munkres_eat.json")
_outline("tomdieck", "tom Dieck, *Algebraic Topology*", "top/toc/tomdieck.json")
_H = [("Chapter 0. Some Underlying Geometric Notions", 1, 0), ("Chapter 1. The Fundamental Group", 21, 0), ("1.1 Basic Constructions", 25, 1),
      ("1.2 Van Kampen's Theorem", 40, 1), ("1.3 Covering Spaces", 56, 1), ("1.A Graphs and Free Groups", 83, 1), ("1.B K(G,1) Spaces and Graphs of Groups", 87, 1),
      ("Chapter 2. Homology", 97, 0), ("2.1 Simplicial and Singular Homology", 102, 1), ("2.2 Computations and Applications", 134, 1), ("2.3 The Formal Viewpoint", 160, 1),
      ("2.A Homology and Fundamental Group", 166, 1), ("2.B Classical Applications", 169, 1), ("2.C Simplicial Approximation", 177, 1),
      ("Chapter 3. Cohomology", 185, 0), ("3.1 Cohomology Groups", 190, 1), ("3.2 Cup Product", 206, 1), ("3.3 Poincaré Duality", 230, 1),
      ("3.A Universal Coefficients for Homology", 261, 1), ("3.B The General Künneth Formula", 268, 1), ("3.C H-Spaces and Hopf Algebras", 281, 1),
      ("3.D The Cohomology of SO(n)", 292, 1), ("3.E Bockstein Homomorphisms", 303, 1), ("3.F Limits and Ext", 311, 1), ("3.G Transfer Homomorphisms", 321, 1),
      ("3.H Local Coefficients", 327, 1), ("Chapter 4. Homotopy Theory", 337, 0), ("4.1 Homotopy Groups", 340, 1), ("4.2 Elementary Methods of Calculation", 360, 1),
      ("4.3 Connections with Cohomology", 393, 1), ("4.A Basepoints and Homotopy", 421, 1), ("Appendix. Topology of Cell Complexes", 519, 0), ("Bibliography", 533, 0)]
register("hatcher", "Hatcher, *Algebraic Topology*", [{"level": l, "title": t, "page": p} for t, p, l in _H], 553, off=8)
# Lee, Introduction to Topological Manifolds, 2nd ed.: the Drive copy with text is a reflowed ebook without page numbers, so printed pages are used
register("lee_tm", "Lee, *Introduction to Topological Manifolds* (2ª ed.)", _C([("1 Introduction", 1), ("2 Topological Spaces", 19), ("3 New Spaces from Old", 49),
         ("4 Connectedness and Compactness", 85), ("5 Cell Complexes", 127), ("6 Compact Surfaces", 159), ("7 Homotopy and the Fundamental Group", 183),
         ("8 The Circle", 217), ("9 Some Group Theory", 233), ("10 The Seifert-Van Kampen Theorem", 251), ("11 Covering Maps", 277),
         ("12 Group Actions and Covering Maps", 307), ("13 Homology", 339), ("A Review of Set Theory", 381), ("B Review of Metric Spaces", 395), ("References", 407)]), 430, off=-1, printed=True)

def _add(key, entries, off=0):
    """Add entries (title, printed page, level) to a registered book and keep its TOC sorted by page."""
    es = BOOKS[key]["es"] + [{"level": l, "title": t, "page": p + off} for t, p, l in entries]
    BOOKS[key]["es"] = sorted(es, key=lambda e: (e["page"] if e["page"] is not None else -1, e["level"]))
_add("aluffi0", [("VI.4 Presentations and resolutions", 340, 1), ("VI.5 Classification of finitely generated modules over PIDs", 349, 1),
                 ("VI.6 Linear transformations of a free module", 359, 1), ("VIII.6 Projective and injective modules and the Ext functors", 545, 1)], off=22)
# Munkres' outline only has chapters; the nets exercises at the end of ch. 3 start on PDF p. 189.
_add("munkres", [("Supplementary Exercises: Nets", 188, 1)])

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

def resolve(r):
    """Reading spec -> {book, label, a, b, n} (PDF pages) or {book, label, note} for books without a registered TOC."""
    if "book" not in r or r["book"] not in BOOKS:
        return {"book": r.get("book_name", r.get("book", "")), "label": r["label"], "note": r.get("note", "")}
    i = _find(r["book"], r["first"], r.get("scope"))
    j = _find(r["book"], r["last"], r.get("scope")) if r.get("last") else i
    a = BOOKS[r["book"]]["es"][i]["page"]; b = _end(r["book"], j)
    bk = BOOKS[r["book"]]; out = {"book": bk["name"], "label": r["label"], "a": a + 1, "b": b, "n": b - a}
    if bk["printed"]: out["printed"] = True
    if bk["buy"]: out["buy"] = True
    return out
