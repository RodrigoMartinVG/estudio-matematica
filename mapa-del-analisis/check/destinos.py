"""Every reference points to something that exists (model v3, DISENO-MODELO-V3.md, section 6), read from the specs:
- each `requiere` names a reading of the catalog («l»), a goal tramo («t»), a materia of the base («m») or an
  equivalence of progtool/equivalencias.json («e»); each
  `lee_tramos` and `primera_vuelta` names a reading or a tramo;
- each symbolic link in a text ([[l:…]], [[t:…]], [[m:…]], [[r:…]]) names a reading, a tramo, a materia or a route;
- no text writes «Ruta, unidad N» or «unidad N» any more. The one place where it may stay is the title of a phase
  cell that names its readings (`l`): the page writes that title from them;
- no words are left from routes that no longer exist or are no longer pending, and nothing is pending
  (progtool/pendientes.json);
- the «Usa:» texts of the goal tramos (`needs`) end with a period, because the page shows them as they are."""
import json, re, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, load_routes, load_materias, load_base, load_equivalencias

R = load_routes(); M = load_materias(); BASE = load_base()
EQUIV_IDS = {e["id"] for e in load_equivalencias()["equivalencias"]}
MATERIAS_IDS = {m["id"] for m in M}
TRAMOS = {r["id"] for s in R.values() for r in (s.get("next") or {}).get("rows", [])}
MATS = {m["id"] for m in M}
TOK = re.compile(r"\[\[([lmtr]):([^\]|]+)(?:\|[^\]]*)?\]\]")
UNIDAD = re.compile(r"\b[Uu]nidad(?:es)?\s+\d")
STALE = [r"Complementos(?! ortogonales| de circunferencias| y una colección)", r"ruta pendiente", r"rutas pendientes", r"tres rutas",
         r"\bpendiente de\b", r"programa algebraico", r"todavía no se armó", r"a confirmar", r"las tres metas"]
SKIP = {"first", "last", "book", "book_name", "id", "scope", "url", "lectura", "l", "soluciones", "_archivo", "orden"}
bad, links = [], 0


def exists(kind, v):
    return (kind == "l" and v in CATALOGO) or (kind == "t" and v in TRAMOS) or (kind == "m" and v in MATS) or (kind == "r" and v in R)


def texts(obj, where, cell=False):
    """(where, text) for every text, telling whether it is the title of a phase cell that names its readings."""
    if isinstance(obj, str): yield where, obj, False
    elif isinstance(obj, list):
        for i, x in enumerate(obj): yield from texts(x, f"{where}[{i}]")
    elif isinstance(obj, dict):
        is_cell = ".phases" in where and "l" in obj
        for k, v in obj.items():
            if k in SKIP: continue
            if is_cell and k == "t" and isinstance(v, str): yield f"{where}.t", v, True
            else: yield from texts(v, f"{where}.{k}")


def ref_ok(where, o):
    if "l" in o and o["l"] not in CATALOGO: bad.append(f"{where}: pide la lectura {o['l']}, que no existe")
    if "t" in o and o["t"] not in TRAMOS: bad.append(f"{where}: pide el tramo {o['t']}, que no existe")
    if "m" in o and o["m"] not in MATERIAS_IDS: bad.append(f"{where}: pide la materia {o['m']}, que no existe")
    if "e" in o and o["e"] not in EQUIV_IDS: bad.append(f"{where}: pide la equivalencia {o['e']}, que no existe")


for lid, d in CATALOGO.items():
    for o in d.get("requiere", []): ref_ok(f"lectura {lid}", o)
    for t in (d.get("lee_tramos") or {}).get("tramos", []):
        if t not in TRAMOS: bad.append(f"lectura {lid}: lee_tramos nombra {t}, que no existe")
for pid, s in R.items():
    for r in (s.get("next") or {}).get("rows", []):
        for o in r.get("requiere", []): ref_ok(f"{pid} {r['num']}", o)
        if r.get("needs") and not r["needs"].rstrip().endswith((".", "»", "…")): bad.append(f"{pid} {r['num']}: el texto de «needs» no termina con punto")
    for u in s.get("units", []):
        v = u.get("primera_vuelta")
        if v and v.get("lectura") not in CATALOGO: bad.append(f"{pid}, {u['lectura']}: primera_vuelta nombra {v}, que no existe")
docs = [(f"ruta {pid}", s) for pid, s in R.items()] + [(f"lectura {lid}", d) for lid, d in CATALOGO.items()] + [(f"materias/{m['id']}.json", m) for m in M] + [("base.json", BASE)]
for name, doc in docs:
    for where, t, cell_title in texts(doc, name):
        for kind, v in TOK.findall(t):
            links += 1
            if not exists(kind, v): bad.append(f"{where}: el enlace [[{kind}:{v}]] no apunta a nada")
        if UNIDAD.search(t) and not cell_title:
            m = UNIDAD.search(t); bad.append(f"{where}: todavía dice «{t[max(0, m.start() - 40):m.end() + 20]}»")
        for w in STALE:
            if re.search(w, t): bad.append(f"{where}: palabra desactualizada /{w}/")
for r in json.load(open("progtool/pendientes.json")).get("rutas", []): bad.append(f"pendientes: queda «{r['t']}»")
print("\n".join(bad) if bad else "sin problemas")
print(f"enlaces simbólicos: {links}; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
