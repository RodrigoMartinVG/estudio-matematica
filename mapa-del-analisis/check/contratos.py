"""The entry contract of each goal book (model v4, stage D), in progtool/destinos.json: what the book itself says it assumes,
read in its preface, its introduction or its reading guide, with the page.
- every goal book (the `book` of the tramos of the routes, or of their `next`) has its entry, and every entry is of a goal book;
- an entry has only `supone`, `saltear`, `en_orden`, `conviene_antes` and `nota`;
- `supone` is null, with a `nota` that says where it was looked for, or has `texto`, `donde`, a `pdf` page inside the book
  (0-based, like the `toc`), an optional printed `pag` and a `cita` of at most 15 words;
- each item of `saltear` has `texto` and `donde`, and its `pdf`, if any, is inside the book;
- `en_orden` has a `valor` (true, false or "en parte") and a `nota`, with its `cita` (with `pdf`) or at least where it says it;
- each `conviene_antes` points to something that exists (another goal book, by its id, or a materia, «m:<id>»), with its
  `cita` and its page;
- the visible texts (`texto`, `nota`, `donde`) follow the style of check/estilo.py: no voseo or «el lector», «solo» without an
  accent, no PDF, Drive, OCR, copy or scan.
Locally, where the books' text is (check/text, alg/text, top/text, here or in the main checkout of a worktree), each `cita`
must also be on its `pdf` page or run on into the next one (ignoring case, spaces, hyphens and punctuation; «…» skips text).
In GitHub the text is not there and that part is skipped."""
import json, os, re, subprocess, sys, unicodedata
sys.path.insert(0, "progtool")
from books import BOOKS
from catalogo import load_routes, load_materias

D = json.load(open("progtool/destinos.json"))
LIBROS = D.get("libros", {})
R = load_routes()
MATERIAS = {m["id"] for m in load_materias()}
META = {}  # goal book -> routes
for pid, s in R.items():
    nx = s.get("next") or {}
    for r in nx.get("rows", []):
        b = r.get("book") or nx.get("book")
        if b: META.setdefault(b, set()).add(pid)
CLAVES = {"supone", "saltear", "en_orden", "conviene_antes", "nota"}
# the same rules as check/estilo.py, for the texts of this file
ADDRESS = re.compile(r"\b(tenés|podés|querés|sabés|hacés|leés|conocés|necesitás|empezás|seguís|venís|estás|tienes|puedes|quieres|sabes|conoces|"
                     r"necesitas|empiezas|sigues|vienes|eres|tu|tus|tú|contigo|vos|el lector|la lectora|los lectores)\b")
COPY = re.compile(r"\b(en|a|de) la copia\b(?! de\b)|\bla copia (le|tiene|está)\b|\bescane[oa]d?[oa]?s?\b|\bfotocopia", re.I)
bad, citas = [], []


def palabras(c):
    return len([w for w in re.split(r"\s+", c.replace("…", " ")) if re.search(r"\w", w)])


def texto_ok(where, t):
    if not (isinstance(t, str) and t.strip()): bad.append(f"{where}: falta el texto"); return
    for m in ADDRESS.finditer(t):
        if m.group(0) != "Tu": bad.append(f"{where}: le habla al lector («{t[max(0, m.start() - 40):m.end() + 30]}»)")
    if re.search(r"\bsólo\b", t): bad.append(f"{where}: «sólo» va sin tilde")
    if re.search(r"\bPDF\b|\bDrive\b|\bOCR\b", t): bad.append(f"{where}: nombra PDF, Drive u OCR")
    if COPY.search(t): bad.append(f"{where}: nombra la copia o el escaneo del libro")
    if "  " in t or re.search(r" ,", t): bad.append(f"{where}: doble espacio o espacio antes de coma")


def pdf_ok(where, b, o, required):
    if "pdf" not in o:
        if required: bad.append(f"{where}: falta `pdf`, la página del texto extraído")
        return
    n = BOOKS.get(b, {}).get("n")
    if not isinstance(o["pdf"], int) or isinstance(o["pdf"], bool) or not (n and 0 <= o["pdf"] < n):
        bad.append(f"{where}: `pdf` {o['pdf']!r} fuera del libro (0–{(n or 0) - 1})")


def cita_ok(where, b, o):
    c = o.get("cita")
    if not (isinstance(c, str) and c.strip()): bad.append(f"{where}: falta la cita"); return
    if palabras(c) > 15: bad.append(f"{where}: la cita tiene {palabras(c)} palabras (a lo sumo 15)")
    p, n = o.get("pdf"), BOOKS.get(b, {}).get("n") or 0
    if isinstance(p, int) and not isinstance(p, bool) and 0 <= p < n: citas.append((where, b, p, c))


def pag_ok(where, o):
    if "pag" in o and not (isinstance(o["pag"], str) and o["pag"].strip()): bad.append(f"{where}: `pag` es la página impresa, como texto («x», «12»)")


for b in sorted(META):
    if b not in LIBROS: bad.append(f"{b}: libro meta de {', '.join(sorted(META[b]))} sin contrato en progtool/destinos.json")
for b, e in LIBROS.items():
    w = f"destinos.json {b}"
    if b not in META: bad.append(f"{w}: no es un libro meta de ninguna ruta"); continue
    if not isinstance(e, dict): bad.append(f"{w}: la entrada no es un objeto"); continue
    for k in set(e) - CLAVES: bad.append(f"{w}: clave desconocida «{k}»")
    for k in CLAVES - {"nota"} - set(e): bad.append(f"{w}: falta «{k}»")
    if "nota" in e: texto_ok(f"{w}.nota", e["nota"])
    s = e.get("supone")
    if s is None:
        if "supone" in e and not e.get("nota"): bad.append(f"{w}: `supone` es null y falta la nota que dice dónde se buscó")
    elif not isinstance(s, dict): bad.append(f"{w}.supone: tiene que ser un objeto o null")
    else:
        texto_ok(f"{w}.supone.texto", s.get("texto"))
        texto_ok(f"{w}.supone.donde", s.get("donde"))
        pdf_ok(f"{w}.supone", b, s, True); pag_ok(f"{w}.supone", s); cita_ok(f"{w}.supone", b, s)
    sal = e.get("saltear", [])
    if not isinstance(sal, list): bad.append(f"{w}.saltear: tiene que ser una lista"); sal = []
    for i, x in enumerate(sal):
        texto_ok(f"{w}.saltear[{i}].texto", x.get("texto")); texto_ok(f"{w}.saltear[{i}].donde", x.get("donde"))
        pdf_ok(f"{w}.saltear[{i}]", b, x, False); pag_ok(f"{w}.saltear[{i}]", x)
    o = e.get("en_orden")
    if not isinstance(o, dict): bad.append(f"{w}.en_orden: tiene que ser un objeto con `valor` y `nota`")
    else:
        v = o.get("valor")
        if "valor" not in o or not (isinstance(v, bool) or v == "en parte"):  # 1 == True in Python: the type is what counts
            bad.append(f"{w}.en_orden: `valor` {v!r} no es true, false ni \"en parte\"")
        texto_ok(f"{w}.en_orden.nota", o.get("nota"))
        if "donde" in o: texto_ok(f"{w}.en_orden.donde", o["donde"])
        if "cita" in o: pdf_ok(f"{w}.en_orden", b, o, True); cita_ok(f"{w}.en_orden", b, o)
        else: pdf_ok(f"{w}.en_orden", b, o, False)
        if not ({"cita", "pag", "pdf", "donde"} & set(o)): bad.append(f"{w}.en_orden: falta la cita o dónde lo dice")
        pag_ok(f"{w}.en_orden", o)
    ca = e.get("conviene_antes", [])
    if not isinstance(ca, list): bad.append(f"{w}.conviene_antes: tiene que ser una lista"); ca = []
    for i, x in enumerate(ca):
        z, wi = x.get("destino"), f"{w}.conviene_antes[{i}]"
        if not (z in META or (isinstance(z, str) and z.startswith("m:") and z[2:] in MATERIAS)):
            bad.append(f"{wi}: «{z}» no es un libro meta ni una materia («m:<id>»)")
        if z == b: bad.append(f"{wi}: el libro se recomienda a sí mismo")
        if "nota" in x: texto_ok(f"{wi}.nota", x["nota"])
        pdf_ok(wi, b, x, False); pag_ok(wi, x); cita_ok(wi, b, x)
        if not ({"pag", "pdf"} & set(x)): bad.append(f"{wi}: falta la página")


# The citations against the text of the books, where it is (never in GitHub).
def raices():
    yield "."
    try:
        common = subprocess.run(["git", "rev-parse", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
        top = subprocess.run(["git", "rev-parse", "--show-prefix"], capture_output=True, text=True).stdout.strip()
        if common: yield os.path.join(os.path.dirname(os.path.abspath(common)), top)
    except OSError: pass


def texto_de(b):
    for root in raices():
        for d in ("check/text", "alg/text", "top/text"):
            f = os.path.join(root, d, b + ".json")
            if os.path.exists(f): return json.load(open(f))
    return None


def norm(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).lower())


verificadas, sin_texto = 0, set()
for where, b, p, c in citas:
    t = texto_de(b)
    if t is None: sin_texto.add(b); continue
    if p >= len(t): bad.append(f"{where}: la página {p} no está en el texto del libro ({len(t)} páginas)"); continue
    pag, pos = norm((t[p] or "") + " " + (t[p + 1] if p + 1 < len(t) else "")), 0
    for frag in re.split(r"…|\.\.\.", c):
        f = norm(frag)
        if not f: continue
        j = pag.find(f, pos)
        if j < 0: bad.append(f"{where}: la cita no está en la página {p} del texto («{frag.strip()[:60]}»)"); break
        pos = j + len(f)
    verificadas += 1

con = sum(1 for e in LIBROS.values() if isinstance(e, dict) and e.get("supone"))
print("\n".join(bad) if bad else "sin problemas")
print(f"libros meta: {len(META)}, con contrato: {con}, sin contrato: {len(LIBROS) - con}, citas: {len(citas)} "
      f"({verificadas} verificadas en el texto{', sin texto: ' + str(len(sin_texto)) + ' libros' if sin_texto else ''}); problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
