"""Catalog of readings: each reading lives once, in progtool/lecturas/<id>.json, and routes reference it.

A reading file holds what belongs to the reading itself: title (t), a short name for when another route asks for it
(corto, optional: «grupos», «cálculo en ℝⁿ»), topics (temas, temas_lista), what it is about
(trata), key results (clave), what one should be able to do (aprender), exercises (ej), the readings (main, comp,
alt, optr) and its control problems (control). A route's unit holds only its own part:

    {"n": "4", "lectura": "topologia-con-cocientes", "opt": false, "pre": ["2"], "pre_ext": [...],
     "nota": "...", "uses": "...", "obj": "...", "carrera": "...", "trata": "..."}

`trata` in a unit, when present, is that route's own framing and replaces the reading's general text.
load_spec() returns a route spec with its units expanded, which is what the generator and the checks work on.
"""
import glob, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEC = os.path.join(ROOT, "progtool", "lecturas")
READING_FIELDS = ("t", "corto", "temas", "main", "ej", "trata", "temas_lista", "clave", "aprender", "alt", "comp", "optr")
ROUTE_FIELDS = ("n", "lectura", "opt", "pre", "pre_ext", "nota", "uses", "obj", "carrera")
CATALOGO = {}
for _f in sorted(glob.glob(os.path.join(LEC, "*.json"))):
    _d = json.load(open(_f)); CATALOGO[_d["id"]] = _d


def expand_unit(u):
    """A route unit with its reading's fields filled in from the catalog (the unit's own fields win)."""
    lec = CATALOGO.get(u.get("lectura"))
    if lec is None:
        return u  # a unit written inline (old format, or a route being drafted)
    out = {"n": u["n"], "lectura": u["lectura"]}
    for k in READING_FIELDS:
        if k in lec: out[k] = lec[k]
    if lec.get("control"): out["control"] = lec["control"]
    for k, v in u.items():
        if k not in ("n", "lectura"): out[k] = v
    return out


def load_spec(path):
    s = json.load(open(path))
    if s.get("units"): s["units"] = [expand_unit(u) for u in s["units"]]
    return s


def save_reading(d):
    """Write progtool/lecturas/<id>.json."""
    json.dump(d, open(os.path.join(LEC, d["id"] + ".json"), "w"), ensure_ascii=False, indent=1)
