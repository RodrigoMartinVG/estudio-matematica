"""The entry contract of each goal book (model v4, stage D), in progtool/destinos.json: what the book itself says it assumes,
read in its preface, its introduction or its reading guide, with the page.
- every goal book (the `book` of the tramos of the routes, or of their `next`, and every book without a route, with its
  tramos in progtool/tramos/<libro>.json) has its entry, and every entry is of a goal book
  or is a destination of its own, with its `objetivo`: the pieces the site reads of the book, in their order, each of them
  read in that book (Atiyah–Macdonald, Artin, Lee's Topological Manifolds, Folland, Humphreys);
- an entry has only `supone`, `saltear`, `en_orden`, `conviene_antes`, `nota` and, as a destination (stage D), `paradas`,
  `t`, `parte_de` and `objetivo`. `paradas` (required, empty for a book the site reads as a materia) are the stops inside
  the destination, in its order: each one a piece of it (`hasta`, «t:<tramo>» or «l:<lectura>», never the last one) and a
  short name (`t`). `parte_de` names the destination the book is part of (the second volume of Shafarevich, Bump), which
  has the stops; `t`, the name of the destination when it is not only the book's;
- `supone` is null, with a `nota` that says where it was looked for, or has `texto`, `donde`, a `pdf` page inside the book
  (0-based, like the `toc`), an optional printed `pag`, a `cita` of at most 15 words, `parcial: true` when the book says
  it only in single chapters and not in its preface (Brin–Stuck, Jech, Bump), and what its text names, in two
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
- `en_orden` has a `valor` (true, false or "en parte") and a `nota`, with its `cita` (with `pdf`) or, when the book does not
  speak of the order, `inferido: true` (the value is deduced from the structure of the book) and where it was looked for;
- a passage that is not in the registered edition and is read in another one (Munkres's preface, only in the Spanish
  translation) has `ed`, the name of that edition, and its printed `pag`, never `pdf`; its `cita` cannot be checked
  against the extracted text and is counted apart;
- each `conviene_antes` points to something that exists (another goal book, by its id, or a materia, «m:<id>»), with its
  `cita` and its page;
- the visible texts (`texto`, `nota`, `donde`) follow the style of check/estilo.py: no voseo or «el lector», «solo» without an
  accent, no PDF, Drive, OCR, copy or scan.
Locally, where the books' text is (check/text, alg/text, top/text, here or in the main checkout of a worktree), each `cita`
must also be on its `pdf` page or run on into the next one (ignoring case, spaces, hyphens and punctuation; «…» skips text).
A book whose extracted text is empty and that has another extraction (`TEXTO_ALT`: Lee's Topological Manifolds) may give
only the printed `pag`: its `cita` is looked for in the whole other extraction. In GitHub the text is not there and that
part is skipped.
It also warns, without failing, of a stop of a destination (or the whole destination) whose advised cost is more than
three times its minimum, or whose minimum is almost only its own pieces (at most 10 % more) when the contract names what
the book uses: the signs of a passage taken as a whole course, or of a missing edge (plan of stage E, §6)."""
import json, math, os, re, subprocess, sys, unicodedata
sys.path.insert(0, "progtool")
from books import BOOKS
from catalogo import CATALOGO, goal_rows, load_materias

D = json.load(open("progtool/destinos.json"))
LIBROS = D.get("libros", {})
FORMAS = {m["id"]: [m["camino"]] + [a["piezas"] for a in m.get("alternativas", [])] for m in load_materias()}
MATERIAS = set(FORMAS)
CERO = "l:lenguaje-y-demostracion"  # the reading of proofs: out of every cost, and taken as known
try:
    _B = json.load(open(".build/programs.json"))
    COSTOS, EQUIV = _B["libros_meta"], [[f["piezas"] for f in e["formas"]] for e in _B["equivalencias"]]
    PIEZAS = set(_B["grafo"])
except (OSError, KeyError):
    sys.exit("falta .build/programs.json con `libros_meta`: correr antes python3 progtool/build_programs.py")
META = {}  # goal book -> where its tramos are: its routes, or «tramos/<libro>» for a book without a route
for owner, b, r in goal_rows():
    if b: META.setdefault(b, set()).add(owner)
PROPIOS = {b for b, e in LIBROS.items() if isinstance(e, dict) and "objetivo" in e and b not in META}  # destinations of their own
CLAVES = {"supone", "saltear", "en_orden", "conviene_antes", "nota", "paradas", "t", "parte_de", "objetivo"}
OPCIONALES = {"nota", "t", "parte_de", "objetivo"}
SUPONE = {"texto", "parcial", "donde", "ed", "pag", "pdf", "cita", "usa", "conviene"}
TEXTO_ALT = {"lee_tm": "lee_tm_b"}  # the extraction of the book is empty: the citations are looked for in this other one
# the same rules as check/estilo.py, for the texts of this file
ADDRESS = re.compile(r"\b(tenés|podés|querés|sabés|hacés|leés|conocés|necesitás|empezás|seguís|venís|estás|tienes|puedes|quieres|sabes|conoces|"
                     r"necesitas|empiezas|sigues|vienes|eres|tu|tus|tú|contigo|vos|el lector|la lectora|los lectores)\b")
COPY = re.compile(r"\b(en|a|de) la copia\b(?! de\b)|\bla copia (le|tiene|está)\b|\bescane[oa]d?[oa]?s?\b|\bfotocopia", re.I)
bad, citas, otra_ed, avisos = [], [], [], []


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


def ed_ok(where, o):
    """`ed`: the passage is read in another edition of the book (Munkres's preface, only in the Spanish translation): it
    names that edition and has the printed `pag`, but no `pdf`, which is a page of the registered one."""
    if "ed" not in o: return False
    texto_ok(f"{where}.ed", o["ed"])
    if "pdf" in o: bad.append(f"{where}: lleva `ed`, otra edición: sin `pdf`, que es una página de la registrada")
    if not o.get("pag"): bad.append(f"{where}: lleva `ed`, otra edición: falta `pag`, la página impresa en ella")
    return True


def pdf_ok(where, b, o, required):
    if ed_ok(where, o): return
    if "pdf" not in o:
        if required and not (b in TEXTO_ALT and o.get("pag")): bad.append(f"{where}: falta `pdf`, la página del texto extraído")
        return
    n = BOOKS.get(b, {}).get("n")
    if not isinstance(o["pdf"], int) or isinstance(o["pdf"], bool) or not (n and 0 <= o["pdf"] < n):
        bad.append(f"{where}: `pdf` {o['pdf']!r} fuera del libro (0–{(n or 0) - 1})")


def cita_ok(where, b, o):
    c = o.get("cita")
    if not (isinstance(c, str) and c.strip()): bad.append(f"{where}: falta la cita"); return
    if palabras(c) > 15: bad.append(f"{where}: la cita tiene {palabras(c)} palabras (a lo sumo 15)")
    p, n = o.get("pdf"), BOOKS.get(b, {}).get("n") or 0
    if "ed" in o: otra_ed.append(where)  # read in another edition, whose text is not extracted: checked by hand
    elif isinstance(p, int) and not isinstance(p, bool) and 0 <= p < n: citas.append((where, b, p, c))
    elif "pdf" not in o and b in TEXTO_ALT: citas.append((where, b, None, c))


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


def destino_ok(w, b, e):
    """The keys of the entry as a destination: its pieces (`objetivo`), the destination it is part of and its stops."""
    if "objetivo" in e:
        if b in META: bad.append(f"{w}: tiene tramos ({', '.join(sorted(META[b]))}): sus piezas son sus tramos, sin `objetivo`")
        ob = e["objetivo"]
        if not (isinstance(ob, list) and ob): bad.append(f"{w}.objetivo: tiene que ser una lista de piezas"); ob = []
        for k in ob:
            if not (isinstance(k, str) and k.startswith("l:") and k[2:] in CATALOGO): bad.append(f"{w}.objetivo: «{k}» no es una lectura"); continue
            if b not in [r.get("book") for r in CATALOGO[k[2:]].get("main", [])]: bad.append(f"{w}.objetivo: «{k}» no se lee en el libro")
        if len(set(ob)) != len(ob): bad.append(f"{w}.objetivo: una pieza está dos veces")
    if "t" in e: texto_ok(f"{w}.t", e["t"])
    if "parte_de" in e:
        z = e["parte_de"]
        if z not in META or z == b or not isinstance(LIBROS.get(z), dict) or "parte_de" in LIBROS[z]: bad.append(f"{w}.parte_de: «{z}» no es otro libro meta con su destino")
        if e.get("paradas"): bad.append(f"{w}: es parte de {z}: las paradas van en {z}")
        if "paradas" in e and not isinstance(e["paradas"], list): bad.append(f"{w}.paradas: tiene que ser una lista")
        return
    ps = e.get("paradas")
    if not isinstance(ps, list):
        if "paradas" in e: bad.append(f"{w}.paradas: tiene que ser una lista")
        return
    piezas = (COSTOS.get(b) or {}).get("piezas") or []
    last = -1
    for i, x in enumerate(ps):
        wi = f"{w}.paradas[{i}]"
        if not (isinstance(x, dict) and set(x) == {"hasta", "t"}): bad.append(f"{wi}: tiene `hasta` y `t`"); continue
        texto_ok(f"{wi}.t", x["t"])
        if isinstance(x["t"], str) and len(x["t"]) > 40: bad.append(f"{wi}.t: el nombre de una parada es corto (40 caracteres a lo sumo)")
        if x["hasta"] not in piezas: bad.append(f"{wi}: «{x['hasta']}» no es una pieza del destino"); continue
        j = piezas.index(x["hasta"])
        if j <= last: bad.append(f"{wi}: las paradas van en el orden del libro")
        if j == len(piezas) - 1: bad.append(f"{wi}: «{x['hasta']}» es la última pieza: el destino entero no es una parada")
        last = j


for b in sorted(META):
    if b not in LIBROS: bad.append(f"{b}: libro meta de {', '.join(sorted(META[b]))} sin contrato en progtool/destinos.json")
for b, e in LIBROS.items():
    w = f"destinos.json {b}"
    if b not in META and b not in PROPIOS: bad.append(f"{w}: no es un libro meta de ninguna ruta ni un destino con su `objetivo`"); continue
    if not isinstance(e, dict): bad.append(f"{w}: la entrada no es un objeto"); continue
    for k in set(e) - CLAVES: bad.append(f"{w}: clave desconocida «{k}»")
    for k in CLAVES - OPCIONALES - set(e):
        if not (k == "paradas" and "parte_de" in e): bad.append(f"{w}: falta «{k}»")
    if "nota" in e: texto_ok(f"{w}.nota", e["nota"])
    destino_ok(w, b, e)
    s = e.get("supone")
    if s is None:
        if "supone" in e and not e.get("nota"): bad.append(f"{w}: `supone` es null y falta la nota que dice dónde se buscó")
    elif not isinstance(s, dict): bad.append(f"{w}.supone: tiene que ser un objeto o null")
    else:
        for k in set(s) - SUPONE: bad.append(f"{w}.supone: clave desconocida «{k}»")
        if "parcial" in s and s["parcial"] is not True: bad.append(f"{w}.supone.parcial: si va, es true")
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
        if "cita" in o:
            pdf_ok(f"{w}.en_orden", b, o, True); cita_ok(f"{w}.en_orden", b, o)
            if "inferido" in o: bad.append(f"{w}.en_orden: tiene cita: el valor lo dice el libro, sin `inferido`")
        else:
            pdf_ok(f"{w}.en_orden", b, o, False)
            if o.get("inferido") is not True: bad.append(f"{w}.en_orden: sin cita, el valor se deduce de la estructura del libro: `inferido: true`")
        if not ({"cita", "pag", "pdf", "donde"} & set(o)): bad.append(f"{w}.en_orden: falta la cita o dónde se buscó")
        pag_ok(f"{w}.en_orden", o)
    ca = e.get("conviene_antes", [])
    if not isinstance(ca, list): bad.append(f"{w}.conviene_antes: tiene que ser una lista"); ca = []
    for i, x in enumerate(ca):
        z, wi = x.get("destino"), f"{w}.conviene_antes[{i}]"
        if not (z in META or z in PROPIOS or (isinstance(z, str) and z.startswith("m:") and z[2:] in MATERIAS)):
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
    b = TEXTO_ALT.get(b, b)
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
    if p is None: pag = norm(" ".join(x or "" for x in t))  # only the printed page: the whole other extraction
    elif p >= len(t): bad.append(f"{where}: la página {p} no está en el texto del libro ({len(t)} páginas)"); continue
    else: pag = norm((t[p] or "") + " " + (t[p + 1] if p + 1 < len(t) else ""))
    pos = 0
    for frag in re.split(r"…|\.\.\.", c):
        f = norm(frag)
        if not f: continue
        j = pag.find(f, pos)
        if j < 0: bad.append(f"{where}: la cita no está en la página {p} del texto («{frag.strip()[:60]}»)"); break
        pos = j + len(f)
    verificadas += 1

# The warnings, which do not fail (plan of stage E, §6): a stop, or the whole destination, whose advised cost is more than
# three times its minimum (Milnor–Stasheff §§1–16 before stage E: the madurez of a passage taken as a whole course), or
# whose minimum is almost only its own pieces when the contract names what the book uses (the edges to it are missing,
# or not fuerte, before that stop). The reading of proofs, out of every cost, does not count as named.
VECES, CASI = 3, 1.1
CERO_M = {m for m, fs in FORMAS.items() if fs == [[CERO]]}
HORAS = {"l:" + k: x.get("horas") or 0 for k, x in _B["lecturas"].items()}
HORAS.update({"t:" + r["id"]: r.get("horas") or 0 for p in _B["rutas"] + _B.get("sin_ruta", []) for r in p["tramos"]})
for b, x in sorted(_B.get("destinos", {}).get("libros", {}).items()):
    usa = [z for c in [b] + [y for y, e in LIBROS.items() if isinstance(e, dict) and e.get("parte_de") == b]
           for z in (((LIBROS.get(c) or {}).get("supone") or {}).get("usa") or []) if not (isinstance(z, str) and (z == CERO or z[2:] in CERO_M))]
    ps = x.get("piezas") or []
    for p in (x.get("paradas") or []) + [{"t": "el destino entero", "hasta": ps[-1] if ps else None, "minimo": x["minimo"]["horas"], "aconsejado": x["aconsejado"]["horas"]}]:
        if p["hasta"] not in ps: continue
        mn, ac, own = p["minimo"], p["aconsejado"], math.fsum(HORAS.get(k, 0) for k in ps[:ps.index(p["hasta"]) + 1])
        if mn and ac > VECES * mn: avisos.append(f"{b}, {p['t']}: el aconsejado ({ac} h) es más de {VECES} veces el mínimo ({mn} h)")
        if usa and mn <= CASI * own: avisos.append(f"{b}, {p['t']}: el contrato nombra lo que usa, pero el mínimo ({mn} h) es casi solo el destino ({round(own)} h)")

con = sum(1 for e in LIBROS.values() if isinstance(e, dict) and e.get("supone"))
print("\n".join(bad) if bad else "sin problemas")
if avisos: print("avisos (no fallan):\n  " + "\n  ".join(avisos))
print(f"libros meta: {len(META)}, destinos propios: {len(PROPIOS)}, con contrato: {con}, sin contrato: {len(LIBROS) - con}, lo que nombran los contratos, contra los costos: "
      f"{entradas_vistas}, citas: {len(citas) + len(otra_ed)} ({verificadas} verificadas en el texto"
      f"{', sin texto: ' + str(len(sin_texto)) + ' libros' if sin_texto else ''}{', ' + str(len(otra_ed)) + ' en otra edición' if otra_ed else ''}); "
      f"avisos {len(avisos)}, problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
