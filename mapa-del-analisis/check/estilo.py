"""Style of the texts (model v3, DISENO-MODELO-V3.md, section 6). In the texts of the routes, the readings, the materias, the
exams (progtool/examenes.json) and the reference table (progtool/referencia.json):
- they do not address the reader: no voseo or tuteo («tenés», «si es tu primer contacto», «para vos») and no «el lector»;
  the site's own interface is where voseo goes, and so are the intro and explanations of the base (progtool/base.json). «haces» (sheaves) and «Bott y Tu» (the book) are not address;
- «solo» without an accent, never «sólo»;
- no mentions of PDF, Drive or OCR, nor of the copy or the scan of a book: the texts talk about books, not about files;
- each route has its drawing (`ART`, in site/src/js/dibujos.js).
Limits on every reading and tramo: a tramo has at most 2 readings at the side (`lado`), and `aprender` has between 4 and
6 sentences that start with an infinitive. Until 7 December 2026 they applied only to the texts that the baseline
(linea-base/) does not have; the older ones were brought within the limits in two batches and the tolerance went away
(section 9 of the design). When a list of «aprender» is cut or completed, its sentences keep their position and their
meaning, because the page saves the ticks of that list by position (`data-lista`, site/src/js/progreso.js): a sentence is
only polished or widened on the same subject, the extra ones merge into the 6th or are dropped from the end, and new ones
go at the end."""
import json, re, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, load_routes, load_materias, goal_rows, load_tramos

R = load_routes(); M = load_materias()
ADDRESS = re.compile(r"\b(tenés|podés|querés|sabés|hacés|leés|conocés|necesitás|empezás|seguís|venís|estás|tienes|puedes|quieres|sabes|conoces|"
                     r"necesitas|empiezas|sigues|vienes|eres|tu|tus|tú|contigo|vos|el lector|la lectora|los lectores)\b")
SKIP = {"first", "last", "book", "book_name", "id", "scope", "url", "lectura", "l", "soluciones", "_como_se_usa", "libro", "materias", "_archivo", "orden", "fuente", "cita", "prefijo", "institucion"}
# the copy or the scan of a book («en la copia, …», «al escaneo le faltan…»); «la copia de slₙℂ» is mathematics, not a file
COPY = re.compile(r"\b(en|a|de) la copia\b(?! de\b)|\bla copia (le|tiene|está)\b|\bescane[oa]d?[oa]?s?\b|\bfotocopia", re.I)
bad = []


def texts(obj, where):
    if isinstance(obj, str): yield where, obj
    elif isinstance(obj, list):
        for i, x in enumerate(obj): yield from texts(x, f"{where}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k not in SKIP: yield from texts(v, f"{where}.{k}")


docs = [(f"ruta {pid}", s) for pid, s in R.items()] + [(f"tramos/{b}.json", s) for b, s in load_tramos().items()] + [(f"lectura {lid}", d) for lid, d in CATALOGO.items()] + [(f"materias/{m['id']}.json", m) for m in M] + [("examenes.json", json.load(open("progtool/examenes.json")))]  # the intro of the base (base.json) is the page's own voice
docs.append(("referencia.json", json.load(open("progtool/referencia.json"))["filas"]))  # the reference table of the README and «Acerca de»
for name, doc in docs:
    for where, t in texts(doc, name):
        for m in ADDRESS.finditer(t):
            if m.group(0) == "Tu" or t[max(0, m.start() - 7):m.start()] == "Bott y ": continue
            bad.append(f"{where}: le habla al lector («{t[max(0, m.start() - 40):m.end() + 30]}»)")
        if re.search(r"\bsólo\b", t): bad.append(f"{where}: «sólo» va sin tilde")
        if re.search(r"\bPDF\b|\bDrive\b|\bOCR\b", t): bad.append(f"{where}: nombra PDF, Drive u OCR")
        if COPY.search(t): bad.append(f"{where}: nombra la copia o el escaneo del libro")


def infinitive(s):
    w = re.match(r"[¿¡«]?([A-Za-zÁÉÍÓÚáéíóúñÑ]+)", s.strip())
    return bool(w) and re.search(r"(ar|er|ir|ár|ér|ír)(se|lo|la|los|las|le|les)?$", w.group(1).lower()) is not None


def limits(where, d, lado=None):
    ap = d.get("aprender") or []
    if ap and not 4 <= len(ap) <= 6: bad.append(f"{where}: «aprender» tiene {len(ap)} oraciones (entre 4 y 6)")
    bad.extend(f"{where}: «aprender» {i + 1} no empieza con un infinitivo («{x[:40]}»)" for i, x in enumerate(ap) if not infinitive(x))
    if lado is not None and len(lado) > 2: bad.append(f"{where}: {len(lado)} lecturas al lado (a lo sumo 2)")


rows = [(pid, r) for pid, _, r in goal_rows()]  # of the routes and of the books without a route
for lid, d in CATALOGO.items(): limits(f"lectura {lid}", d)
for pid, r in rows: limits(f"{pid} {r['num']}", r, r.get("lado") or [])
art = open("site/src/js/dibujos.js").read()
art = art[art.index("const ART={"):]
for pid in R:
    if not re.search(r'^\s*"?%s"?\s*:' % re.escape(pid), art, re.M): bad.append(f"ruta {pid}: no tiene dibujo en ART (site/src/js/dibujos.js)")
print("\n".join(bad) if bad else "sin problemas")
print(f"lecturas: {len(CATALOGO)}, tramos: {len(rows)}; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
