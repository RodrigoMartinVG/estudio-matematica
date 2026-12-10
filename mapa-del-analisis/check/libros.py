"""Every book the routes use says how demanding it is and whether it has solutions, with a note that justifies it:
`exigencia` (guiada, estandar or densa) with `exigencia_nota`, and `soluciones` (completas, seleccionadas or ninguna),
in progtool/libros/<key>.json. The criteria are in DISENO-MODELO-DE-DATOS.md, section 6. A book marked `libre` (free and
legal) needs an https link and a note saying who offers it. So does `soluciones_url`, the page where its authors or its
publisher publish solutions of its exercises, which count as solutions (EXIGENCIA-Y-SOLUCIONES.md): a book with that link
cannot say `soluciones: ninguna`. A book that is not in the library (`buy`) can be a
complement, an alternative or an optional reading, but never the main reading of a lectura nor the book of a tramo.
Every goal book (the book of a tramo) says whether there is a later edition than the one its pages refer to:
`ed_posterior` is that edition, with its year («3ª ed., 2014»), or false when it was checked that there is none; the page
shows it next to the book wherever it appears.
The table of contents of every registered book (used or not) feeds the page ranges (books._find, books._end), so every
entry has a whole page inside the book (0 to n − 1), no title carries control characters (NUL padding or line breaks
of the PDF bookmarks; tools/tocx.swift removes them when it extracts an outline) and the pages never go back from one
entry to the next. A book that really goes back (an appendix or a preface listed out of order by the book itself) is
declared in RETROCESOS, entry by entry, with the reason."""
import glob, json, os, re, sys, unicodedata
sys.path.insert(0, "progtool")
import books

# Entries whose page is lower than the previous entry's, on purpose: (book, title of the entry that goes back): reason.
RETROCESOS = {}

EXIG, SOL = {"guiada", "estandar", "densa"}, {"completas", "seleccionadas", "ninguna"}
used = set()
for f in glob.glob("progtool/programs/*.json") + glob.glob("progtool/lecturas/*.json"):
    if os.path.basename(f).startswith("_"): continue
    used |= set(re.findall(r'"book": "([a-z0-9_]+)"', open(f).read()))
bad, count = [], {"exigencia": {}, "soluciones": {}}
for k in sorted(used & set(books.BOOKS)):
    d = json.load(open(os.path.join(books.LIB, k + ".json")))
    e, s = d.get("exigencia"), d.get("soluciones")
    if e not in EXIG: bad.append(f"{k}: exigencia inválida o ausente ({e})")
    elif not (d.get("exigencia_nota") or "").strip(): bad.append(f"{k}: falta exigencia_nota")
    if s not in SOL: bad.append(f"{k}: soluciones inválidas o ausentes ({s})")
    lib = d.get("libre")
    if lib is not None and not (isinstance(lib, dict) and str(lib.get("url", "")).startswith("https://") and (lib.get("nota") or "").strip()):
        bad.append(f"{k}: «libre» tiene que tener un enlace https y una nota")
    su = d.get("soluciones_url")
    if su is not None:
        if not (isinstance(su, dict) and set(su) == {"url", "nota"} and str(su.get("url", "")).startswith("https://") and (su.get("nota") or "").strip()):
            bad.append(f"{k}: «soluciones_url» tiene que tener un enlace https y una nota, y nada más")
        elif s == "ninguna":
            bad.append(f"{k}: tiene soluciones en línea (soluciones_url), así que no puede decir «soluciones: ninguna»")
    count["exigencia"][e] = count["exigencia"].get(e, 0) + 1; count["soluciones"][s] = count["soluciones"].get(s, 0) + 1
for f in sorted(glob.glob("progtool/lecturas/*.json")):
    d = json.load(open(f))
    for r in d.get("main") or []:
        if books.BOOKS.get(r.get("book"), {}).get("buy"):
            bad.append(f"{d['id']}: la lectura principal es {r['book']}, que no está en la biblioteca (buy)")
for f in sorted(glob.glob("progtool/programs/*.json")):
    if os.path.basename(f).startswith("_"): continue
    p = json.load(open(f)); nx = p.get("next") or {}
    for row in nx.get("rows") or []:
        b = row.get("book") or nx.get("book")
        if books.BOOKS.get(b, {}).get("buy"):
            bad.append(f"{p['id']}: el tramo {row.get('id') or row.get('num')} es de {b}, que no está en la biblioteca (buy)")
metas = set()
for f in sorted(glob.glob("progtool/programs/*.json")):
    if os.path.basename(f).startswith("_"): continue
    nx = json.load(open(f)).get("next") or {}
    metas |= {row.get("book") or nx.get("book") for row in nx.get("rows") or []}
for k in sorted(books.BOOKS):
    v = json.load(open(os.path.join(books.LIB, k + ".json"))).get("ed_posterior")
    if v is None:
        if k in metas: bad.append(f"{k}: es libro meta y no dice si hay una edición posterior (ed_posterior: la edición, o false)")
    elif v is not False and not (isinstance(v, str) and re.search(r"\b(1[89]|20)\d\d\b", v)):
        bad.append(f"{k}: ed_posterior tiene que ser la edición con su año («3ª ed., 2014») o false")
entradas, declarados = 0, set()
for f in sorted(glob.glob(os.path.join(books.LIB, "*.json"))):
    d = json.load(open(f)); k, n, prev = d["clave"], d["n"], None
    for t, p, _ in d["toc"]:
        entradas += 1
        if any(unicodedata.category(c) == "Cc" for c in t):
            bad.append(f"{k}: el título {t[:50]!r} tiene caracteres de control")
        if isinstance(p, bool) or not isinstance(p, int):
            bad.append(f"{k}: «{t[:50]}» no tiene página ({p!r})"); continue
        if not 0 <= p < n:
            bad.append(f"{k}: «{t[:50]}» está en la página {p}, fuera del libro (0 a {n - 1})")
        if prev and p < prev[1]:
            if (k, t) in RETROCESOS: declarados.add((k, t))
            else: bad.append(f"{k}: «{t[:50]}» (página {p}) retrocede desde «{prev[0][:50]}» (página {prev[1]})")
        prev = (t, p)
for k, t in sorted(set(RETROCESOS) - declarados):
    bad.append(f"{k}: «{t[:50]}» está en RETROCESOS pero ya no retrocede: hay que sacarlo")
print("\n".join(bad[:40]) + ("\n…" if len(bad) > 40 else "") if bad else "sin problemas")
print(f"libros usados: {len(used & set(books.BOOKS))}; metas con la edición posterior revisada: {len(metas)}; exigencia {count['exigencia']}; soluciones {count['soluciones']}")
print(f"índices: {len(books.BOOKS)} libros, {entradas} entradas, retrocesos declarados {len(RETROCESOS)}; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
