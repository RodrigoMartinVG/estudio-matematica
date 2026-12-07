"""Style of the texts (model v3, DISENO-MODELO-V3.md, section 6). In the texts of the routes, the readings, the materias and
the reference table (progtool/referencia.json):
- they do not address the reader: no voseo or tuteo («tenés», «si es tu primer contacto», «para vos») and no «el lector»;
  the site's own interface is where voseo goes, and so are the intro and explanations of the base (materias.json). «haces» (sheaves) and «Bott y Tu» (the book) are not address;
- «solo» without an accent, never «sólo»;
- no mentions of PDF, Drive or OCR, nor of the copy or the scan of a book: the texts talk about books, not about files;
- each route has its drawing (`ART`, in site/src/js/dibujos.js) and its short name (`PAB`, in site/src/js/mapa.js).
Limits on what is written new: a tramo has at most 2 readings at the side (`lado`), and `aprender` has between 4 and 6
sentences that start with an infinitive. «New» is every reading and tramo that the baseline (linea-base/) does not have;
the older texts outside those limits are listed, not counted, because correcting them is planned for after the refactor
(section 9 of the design)."""
import json, re, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, load_routes, load_materias

R = load_routes(); M = load_materias()
LB = json.load(open("linea-base/linea-base.json"))
old_l = {k.split("|")[0][2:] for k in LB["rangos"] if k.startswith("l:")}
old_t = {k[2:] for k in LB["rangos"] if k.startswith("t:") and "|" not in k}
ADDRESS = re.compile(r"\b(tenés|podés|querés|sabés|hacés|leés|conocés|necesitás|empezás|seguís|venís|estás|tienes|puedes|quieres|sabes|conoces|"
                     r"necesitas|empiezas|sigues|vienes|eres|tu|tus|tú|contigo|vos|el lector|la lectora|los lectores)\b")
SKIP = {"first", "last", "book", "book_name", "id", "scope", "url", "lectura", "l", "casa", "soluciones", "_como_se_usa"}
# the copy or the scan of a book («en la copia, …», «al escaneo le faltan…»); «la copia de slₙℂ» is mathematics, not a file
COPY = re.compile(r"\b(en|a|de) la copia\b(?! de\b)|\bla copia (le|tiene|está)\b|\bescane[oa]d?[oa]?s?\b|\bfotocopia", re.I)
bad, old_over = [], []


def texts(obj, where):
    if isinstance(obj, str): yield where, obj
    elif isinstance(obj, list):
        for i, x in enumerate(obj): yield from texts(x, f"{where}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k not in SKIP: yield from texts(v, f"{where}.{k}")


docs = [(f"ruta {pid}", s) for pid, s in R.items()] + [(f"lectura {lid}", d) for lid, d in CATALOGO.items()] + [("materias.json", M["materias"])]  # the intro of the base is the page's own voice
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


def limits(where, d, is_new, lado=None):
    out = []
    ap = d.get("aprender") or []
    if ap and not 4 <= len(ap) <= 6: out.append(f"{where}: «aprender» tiene {len(ap)} oraciones (entre 4 y 6)")
    if is_new: out += [f"{where}: «aprender» {i + 1} no empieza con un infinitivo («{x[:40]}»)" for i, x in enumerate(ap) if not infinitive(x)]
    if lado is not None and len(lado) > 2: out.append(f"{where}: {len(lado)} lecturas al lado (a lo sumo 2)")
    (bad if is_new else old_over).extend(out)


for lid, d in CATALOGO.items(): limits(f"lectura {lid}", d, lid not in old_l)
for pid, s in R.items():
    for r in (s.get("next") or {}).get("rows", []): limits(f"{pid} {r['num']}", r, r["id"] not in old_t, r.get("lado") or [])
art = open("site/src/js/dibujos.js").read()
art = art[art.index("const ART={"):]
pab = json.loads(re.search(r"const PAB=(\{.*?\});", open("site/src/js/mapa.js").read()).group(1))
for pid in R:
    if not re.search(r'^\s*"?%s"?\s*:' % re.escape(pid), art, re.M): bad.append(f"ruta {pid}: no tiene dibujo en ART (site/src/js/dibujos.js)")
    if not pab.get(pid): bad.append(f"ruta {pid}: no tiene nombre corto en PAB (site/src/js/mapa.js)")
print("\n".join(bad) if bad else "sin problemas")
if old_over: print(f"textos anteriores fuera de los límites, para después del refactor (DISENO-MODELO-V3.md, sección 9): {len(old_over)}\n  " + "\n  ".join(old_over))
new_l = sum(1 for x in CATALOGO if x not in old_l); new_t = sum(1 for s in R.values() for r in (s.get("next") or {}).get("rows", []) if r["id"] not in old_t)
print(f"lecturas nuevas: {new_l}, tramos nuevos: {new_t}; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
