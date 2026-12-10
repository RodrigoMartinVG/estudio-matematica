"""The data of the v3 model (DISENO-MODELO-V3.md, section 2), loaded once for the generator, the checks and the tools.

- **Readings** live once, in progtool/lecturas/<id>.json: title (t), short name (corto), topics (temas, temas_lista),
  what it is about (trata), key results (clave), what one should be able to do (aprender), exercises (ej), the readings
  (main, comp, alt, optr), exam problems (control), its home (casa: "materia:<id>" or "ruta:<id>"), what it needs
  before (requiere: [{"l"|"t"|"m"|"e": id, "w": "fuerte"|"puntual"|"opt", "tipo"?: "madurez"|"consulta", "por"?}]:
  a piece, a materia in any of its ways or an equivalence in any of its forms; the type is `usa` when it is missing, and
  any other type says why in `por`) and, when it reads tramos of another route's goal, which ones
  (lee_tramos: {"tramos": [...], "cubre"?: false}).
- **Routes** live in progtool/programs/<id>.json. A unit holds only what the route says of a reading:
  {"lectura": id, "opt"?, "nota"?, "uses"?, "obj"?, "carrera"?, "trata"?, "primera_vuelta"?: {"lectura": id}}.
  A unit's `trata` is that route's own framing and replaces the reading's general text. Units have no number: the page
  numbers them by position. Goal tramos (next.rows) carry their own `requiere`.
- **Materias** live in progtool/materias.json: the home of the shared foundations.
- **Equivalences** live in progtool/equivalencias.json: two or more readings of one topic at one level, each with its
  forms (readings and tramos that exist) and its reason (model v4, stage A).
"""
import glob, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEC = os.path.join(ROOT, "progtool", "lecturas")
PROG = os.path.join(ROOT, "progtool", "programs")
READING_FIELDS = ("t", "corto", "temas", "main", "ej", "trata", "temas_lista", "clave", "aprender", "alt", "comp", "optr", "control")
UNIT_FIELDS = ("lectura", "opt", "nota", "uses", "obj", "carrera", "trata", "primera_vuelta")
CATALOGO = {}
for _f in sorted(glob.glob(os.path.join(LEC, "*.json"))):
    _d = json.load(open(_f)); CATALOGO[_d["id"]] = _d


def route_files():
    """The route specs (progtool/programs/*.json), without the template and drafts (names starting with «_»)."""
    return [f for f in sorted(glob.glob(os.path.join(PROG, "*.json"))) if not os.path.basename(f).startswith("_")]


def load_routes():
    """{route id: spec}, as written."""
    out = {}
    for f in route_files():
        s = json.load(open(f)); out[s["id"]] = s
    return out


def load_materias():
    return json.load(open(os.path.join(ROOT, "progtool", "materias.json")))


def load_equivalencias():
    return json.load(open(os.path.join(ROOT, "progtool", "equivalencias.json")))


def expand_unit(u):
    """A route unit with its reading's fields filled in from the catalog; the unit's own fields win."""
    lec = CATALOGO.get(u.get("lectura"))
    if lec is None:
        return dict(u)
    out = {"lectura": u["lectura"]}
    for k in READING_FIELDS:
        if k in lec: out[k] = lec[k]
    out.update({k: v for k, v in u.items() if k != "lectura"})
    return out


def load_spec(path):
    """A route spec with its units expanded from the catalog (for checks that read a unit's readings)."""
    s = json.load(open(path))
    if s.get("units"): s["units"] = [expand_unit(u) for u in s["units"]]
    return s


def save_reading(d):
    """Write progtool/lecturas/<id>.json."""
    with open(os.path.join(LEC, d["id"] + ".json"), "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1); fh.write("\n")
