"""The entry contract of each goal book (model v4, stage D), in progtool/destinos.json: what the book itself says it assumes,
read in its preface, its introduction or its reading guide, with the page.
- every goal book (the `book` of the tramos of the routes, or of their `next`) has its entry, and every entry is of a goal book;
- an entry has only `supone`, `saltear`, `en_orden`, `conviene_antes` and `nota`;
- `supone` is null, with a `nota` that says where it was looked for, or has `texto`, `donde`, a `pdf` page inside the book
  (0-based, like the `toc`), an optional printed `pag`, a `cita` of at most 15 words and what its text names, in two
  lists: `usa`, what the book uses without proof, and `conviene`, what it advises, reviews or develops again. An item is a
  whole materia, «m:<id>» (ids of progtool/materias/), only when the text asks for the whole subject; a piece, «l:<id>» or
  «t:<id>», when it names a precise topic; or the beginning of a materia's path, {"m": <id>, "hasta": <piece>}, its pieces
  up to that one included, when it names the basics of a subject (if the materia has alternatives, the piece is in one of
  its forms, and that form's beginning counts, as does any whole form). No item twice; a whole materia goes in one list,
  with no other item of it; a `hasta` that would take a whole form is written «m:<id>»;
- what `supone` says is held against the costs: each item of `usa` is in the book's minimum from scratch, and each one of
  `conviene`, in its advised cost (a piece whose equivalent form is there counts as there, as in the review of the
  generator). Those are the costs of the generator (`desde_cero`) for all the goal tramos of the book, in every route,
  read from `libros_meta` in .build/programs.json (run after build_programs.py). The reading of proofs (the materia
  Lenguaje y demostración), which every cost leaves out, counts as there. An item that fails is fixed in the
  requirements of the tramo that really uses it (a fuerte edge, with what is used and the page) or, for `conviene`, with
  a requirement of type `madurez` to those same pieces, never by taking it out of the list;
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
FORMAS = {m["id"]: [m["camino"]] + [a["piezas"] for a in m.get("alternativas", [])] for m in load_materias()}
MATERIAS = set(FORMAS)
CERO = "l:lenguaje-y-demostracion"  # the reading of proofs: out of every cost, and taken as known
try:
    _B = json.load(open(".build/programs.json"))
    COSTOS, EQUIV = _B["libros_meta"], [[f["piezas"] for f in e["formas"]] for e in _B["equivalencias"]]
    PIEZAS = set(_B["grafo"])
except (OSError, KeyError):
    sys.exit("falta .build/programs.json con `libros_meta`: correr antes python3 progtool/build_programs.py")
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


def presente(z, S):
    """Whether piece z is in S, or counts as there: a piece of a form of an equivalence whose other form is all in S, which
    the generator leaves out as review (Folland 5.3–5.4 when Brezis 3 is in the minimum)."""
    return z in S or any(any(z in f for f in fs) and any(g and z not in g and set(g) <= S for g in fs) for fs in EQUIV)


def entrada(where, x):
    """An item of `usa` or `conviene` as (materia or None, piece or None): ("m", None) a whole materia, (None, "l:…") a
    piece, ("m", "t:…") the beginning of a materia's path up to that piece. None, after saying what is wrong."""
    if isinstance(x, str):
        if x.startswith("m:") and x[2:] in MATERIAS: return (x[2:], None)
        if x[:2] in ("l:", "t:") and x in PIEZAS:
            una = [m for m, fs in FORMAS.items() if fs[0] == [x] and len(fs) == 1]
            if una: bad.append(f"{where}: «{x}» es toda la materia {una[0]}: va «m:{una[0]}»"); return None
            return (None, x)
        bad.append(f"{where}: «{x}» no es «m:<materia>», «l:<lectura>» ni «t:<tramo>» que existan"); return None
    if isinstance(x, dict) and set(x) == {"m", "hasta"}:
        m, z = x["m"], x["hasta"]
        if m not in MATERIAS: bad.append(f"{where}: «{m}» no es una materia de progtool/materias/"); return None
        fs = [f for f in FORMAS[m] if z in f]
        if not fs: bad.append(f"{where}: «{z}» no está en ninguna forma de la materia {m}"); return None
        if all(f[-1] == z for f in fs): bad.append(f"{where}: {m} hasta «{z}» es una forma entera: va «m:{m}»"); return None
        return (m, z)
    bad.append(f"{where}: {json.dumps(x, ensure_ascii=False)} no es «m:<materia>», una pieza ni {{\"m\": …, \"hasta\": …}}")
    return None


def nombre(e):
    m, z = e
    return f"m:{m}" if z is None else z if m is None else f"{m} hasta {z}"


def faltan(e, S):
    """What of item e is not in S (nothing if it is there). A whole materia: the pieces its closest form lacks, unless one
    form is all there. The beginning of a path: met by a whole form too, else what the closest beginning lacks."""
    m, z = e
    if m is None: return [] if presente(z, S) else [z]
    falta = lambda f: [y for y in f if not presente(y, S)]
    enteras = [falta(f) for f in FORMAS[m] if f]
    if z is None or any(not x for x in enteras): return min(enteras, key=len)
    return min((falta(f[:f.index(z) + 1]) for f in FORMAS[m] if z in f), key=len)


entradas_vistas = 0


def listas_ok(where, b, s):
    """The items that `supone` names, as lists, and each one in the cost it asks for."""
    global entradas_vistas
    vistos, leidas = {}, []
    for k in ("usa", "conviene"):
        xs = s.get(k)
        if not isinstance(xs, list): bad.append(f"{where}: falta `{k}`, la lista de lo que nombra (vacía si no nombra nada)"); continue
        for x in xs:
            e = entrada(f"{where}.{k}", x)
            if e is None: continue
            if e in vistos: bad.append(f"{where}.{k}: «{nombre(e)}» ya está en `{vistos[e]}`"); continue
            otra = [d for d in vistos if d[0] == e[0] and e[0] and (d[1] is None or e[1] is None)]
            if otra: bad.append(f"{where}.{k}: «{nombre(e)}» repite la materia de «{nombre(otra[0])}», en `{vistos[otra[0]]}`"); continue
            vistos[e] = k; leidas.append((k, e))
    c = COSTOS.get(b)
    if c is None: bad.append(f"{where}: el generador no calculó el costo del libro (`libros_meta` de .build/programs.json)"); return
    for k, e in leidas:
        costo = "mínimo" if k == "usa" else "aconsejado"
        falta = faltan(e, set(c["minimo" if k == "usa" else "aconsejado"]) | {CERO})
        entradas_vistas += 1
        if falta: bad.append(f"{where}.{k}: «{nombre(e)}» no está en el {costo} desde cero del libro; faltan {', '.join(falta)}")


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
        listas_ok(f"{w}.supone", b, s)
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
print(f"libros meta: {len(META)}, con contrato: {con}, sin contrato: {len(LIBROS) - con}, lo que nombran los contratos, contra los costos: "
      f"{entradas_vistas}, citas: {len(citas)} ({verificadas} verificadas en el texto"
      f"{', sin texto: ' + str(len(sin_texto)) + ' libros' if sin_texto else ''}); problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
