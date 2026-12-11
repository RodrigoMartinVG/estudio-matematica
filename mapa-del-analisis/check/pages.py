"""Check that every PDF-paged reading starts where its TOC entry says (title words on page a) and that the next entry starts at b+1:
every reading of the catalog once, every goal tramo (of a route or of a book without a route), every reading at the side of a tramo (`lado`) and every place where an
exam problem is proved (`ref`, in the `control` of readings and tramos), which is written like a reading at the side.
It needs the books and their texts, so it runs only locally (not in GitHub)."""
import glob, json, os, re, subprocess, sys, unicodedata
sys.path.insert(0, "progtool")
from books import BOOKS, _find, _end
from catalogo import CATALOGO, goal_specs
M = os.environ.get("BOOKS_DIR") or next(iter(glob.glob(os.path.expanduser("~/Library/CloudStorage/GoogleDrive-*/Other computers/My PC/books/matematica"))), "")
N = lambda x: unicodedata.normalize("NFC", x)
files = sorted(os.listdir(M))
paths = {}
for f in ("alg/files.json", "top/files.json"):
    for k, v in json.load(open(f)).items():
        if v: paths[k] = v
paths["ladr"] = os.path.join(M, "axler_LADR4e.pdf")
paths["sancho"] = os.path.join(M, "596447973-Geometria-Algebraica-Fernando-Sancho-y-Pedro-Sancho.pdf")
kw = {"abbott": "Understanding Analysis (", "lind": "Spaces An Introduction", "terrell": "assage to", "tao2": "Analysis II", "pugh": "Real Mathematical Analysis",
      "vell": "How to Prove It", "sasane": "Friendly Approach", "needham": "Visual Complex", "stewart_tall": "Tall", "howie": "Howie",
      "tb": "Elementary Real Analysis, Second", "halmos": "Naive Set Theory", "stein2": "Stein"}
def npages(p):
    try: return int(subprocess.run(["mdls", "-raw", "-name", "kMDItemNumberOfPages", p], capture_output=True, text=True).stdout.strip())
    except Exception: return -1
for k, s in kw.items():
    want = BOOKS[k]["n"]
    for f in files:
        if N(s).lower() in N(f).lower() and f.lower().endswith(".pdf") and npages(os.path.join(M, f)) == want:
            paths[k] = os.path.join(M, f); break
key_of = {b["name"]: k for k, b in BOOKS.items()}
def text(k):
    for d in ("alg/text", "top/text", "check/text"):
        f = f"{d}/{k}.json"
        if os.path.exists(f): return json.load(open(f))
    p = paths.get(k)
    if not p: return None
    out = f"check/text/{k}.json"
    subprocess.run(["tools/pagetext", p, out], capture_output=True)
    return json.load(open(out)) if os.path.exists(out) else None
words = lambda s: [w for w in re.findall(r"[A-Za-zÀ-ÿ]{4,}", N(s).lower()) if w not in {"chapter", "part", "capítulo", "with", "from", "theory", "parte"}]
def squash(s):
    """Letters only, without accents, ligatures or the spaces that some PDFs put inside words ("Num ber The ory", "G r o u p s", "Ap´ eritif")."""
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z]", "", "".join(c for c in s if not unicodedata.combining(c)))
def score(title, page):
    """Share of the title's words found on the page (anywhere: a section can start mid-page)."""
    w = words(title)
    if not w: return 1.0
    t = squash(page)
    stem = lambda x: squash(x)[:max(5, len(squash(x)) - 3)]  # "Appendices" against "Appendix"
    return sum(stem(x) in t for x in w) / len(w)
legible = lambda page: len(re.findall(r"[a-z]{4,}", page.lower())) >= 25  # some PDFs extract as garbage (font encodings)
# Ranges checked by hand whose next TOC entry has no visible heading on its page (PDF bookmarks).
KNOWN = {("tb", 347, 380): "el marcador siguiente es «Volume Two», sin título en la página; el cap. 9 empieza en la p. 382 y en el medio solo hay notas del cap. 8",
         ("hatcher", 528, 541): "la bibliografía empieza en la p. 542 con el subtítulo «Books»; el título «Bibliography» no está en el texto extraído",
         ("hatcher", 538, 541): "ídem: la §A.2 (topología compacto-abierta) termina antes de la bibliografía, que empieza en la p. 542 sin su título en el texto extraído",
         ("hatcher", 106, 142): "Hatcher pone los títulos de sección en el margen y el texto extraído no los trae; la §2.2 empieza en la p. 143 («Now that the basic properties of homology…»)",
         ("hatcher", 143, 168): "ídem: la §2.2 empieza en la p. 143 y la §2.3 en la p. 169",
         ("hatcher", 111, 142): "ídem: la §2.1 sola, de la p. 111 («Simplicial and Singular Homology») a la 142; la §2.2 empieza en la p. 143",
         ("rojo1", 6, 109): "escaneo con dos páginas impresas por página del PDF y la derecha cortada; el cap. 1 empieza en la p. 6 («1.1. IN…», verificado con OCR) y el cap. 7 en la p. 110",
         ("hatcher", 440, 456): "ídem: la §4.D empieza a mitad de la p. 440 y la §4.E arriba de la p. 457 («In Theorem 4.58 in §4.3 we showed…»)",
         ("hatcher", 369, 401): "ídem: la §4.2 empieza a mitad de la p. 369, después de los ejercicios de la §4.1 (escisión y Freudenthal), y la §4.3 arriba de la p. 402",
         ("hatcher", 457, 465): "ídem: la §4.E empieza arriba de la p. 457 («In Theorem 4.58 in §4.3 we showed…») y la §4.G a mitad de la p. 465, después de los ejercicios de la §4.F",
         ("cox_iva", 16, 248): "el texto del PDF sale con las fuentes mal codificadas; con OCR, el cap. 1 empieza en la p. 16 y el cap. 5 en la p. 249"}
B = json.load(open(".build/programs.json"))
specs = dict(goal_specs())  # owner -> its goal: each route's `next`, and each book without a route's file
bad = 0; seen = set()
def check(where, k, r, rs):
    """r: resolved reading or goal row (a, b in PDF pages, 1-based); rs: its spec (book, first, last)."""
    global bad
    sig = (k, r["a"], r["b"])
    if sig in seen: return
    seen.add(sig)
    t = text(k)
    if t is None or not any(x.strip() for x in t): print(f"?? sin texto {k} {r['a']}-{r['b']} (escaneado: se verifica a mano)"); return
    if sum(len(re.findall(r"[a-z]{4,}", x.lower())) for x in t[:60]) < 200: print(f"?? texto ilegible {k} {r['a']}-{r['b']} (codificación de fuentes: se verifica a mano)"); return
    i = _find(k, rs["first"], rs.get("scope")); title = BOOKS[k]["es"][i]["title"]
    s1 = score(title, t[r["a"] - 1]) if r["a"] - 1 < len(t) else 0
    j = _find(k, rs["last"], rs.get("scope")) if rs.get("last") else i
    nxt = next((e for e in BOOKS[k]["es"][j + 1:] if e["page"] is not None and e["page"] + 1 >= r["b"] and e["level"] <= BOOKS[k]["es"][j]["level"]), None)  # >=: it may start on page b
    if sig in KNOWN: print(f"ok* {where:22s} {k:12s} {r['a']}-{r['b']}: {KNOWN[sig]}"); return
    # the next entry starts on page b+1, or on page b itself when it starts mid-page (then b also ends this reading)
    s2 = max(score(nxt["title"], t[r["b"]]) if r["b"] < len(t) else 0, score(nxt["title"], t[r["b"] - 1])) if nxt and r["b"] - 1 < len(t) else 1.0
    flag = "OK " if s1 >= 0.5 and s2 >= 0.5 else "MAL"
    if flag == "MAL" and (not legible(t[r["a"] - 1]) or (r["b"] < len(t) and not legible(t[r["b"]]) and not legible(t[r["b"] - 1]))):
        print(f"?? texto ilegible {k} {r['a']}-{r['b']} (codificación de fuentes: se verifica a mano)"); return
    if flag == "MAL": bad += 1
    if flag == "MAL" or "-v" in sys.argv:
        print(f"{flag} {where:22s} {k:12s} {r['a']}-{r['b']} «{title[:40]}» {s1:.2f} | sig «{(nxt or {}).get('title','')[:30]}» {s2:.2f}")

refs = 0  # places where an exam problem is proved (`ref`), checked like the readings at the side
def check_refs(where, built, spec):
    global refs
    for c, cs in zip(built.get("control") or [], spec.get("control") or []):
        x, xs = (c.get("ref"), cs.get("ref")) if isinstance(c, dict) and isinstance(cs, dict) else (None, None)
        if not x or "a" not in x or x.get("printed"): continue
        refs += 1
        check(f"{where} dónde se prueba", xs["book"], x, xs)
for lid, d in CATALOGO.items():
    built = B["lecturas"][lid]
    for kind in ("main", "comp", "optr", "alt"):
        for r, rs in zip(built.get(kind, []), d.get(kind, [])):
            if "a" not in r or r.get("printed"): continue
            check(f"{lid[:16]} {kind}", rs["book"], r, rs)
    check_refs(lid[:16], built, d)
for p in B["rutas"] + B.get("sin_ruta", []):
    nx = specs[p["id"]]
    for r, rs in zip(p["tramos"], nx.get("rows", [])):
        if r.get("a") is not None and not r.get("printed") and rs.get("first"):
            check(f"{(p.get('libro') or p['id'])[:4]} meta {r['num']}", rs.get("book", nx.get("book")), r, rs)
        for x, xs in zip(r.get("lado", []), rs.get("lado", [])):  # readings at the side
            if "a" not in x or x.get("printed"): continue
            check(f"{p['id'][:4]} {r['num']} al lado", xs["book"], x, xs)
        check_refs(f"{p['id'][:4]} {r['num']}", r, rs)
print("revisadas", len(seen), f"(con {refs} de «dónde se prueba»)", "con problemas", bad)
raise SystemExit(1 if bad else 0)
