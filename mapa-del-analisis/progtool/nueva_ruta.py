"""Assemble a NEW route spec (model v3) from what the readers wrote (see progtool/lectores/brief.md).

    python3 progtool/nueva_ruta.py <carpeta> [--reemplazar]

<carpeta> holds:
  config.json    id, order, short, tag, title, goal, goal_short, lede, note, phases, next_title, book (default book of
                 the tramos), after, and optionally carrera, footnote, kind ("profundizacion") and uses
                 ({reading id: what the goal uses of it}).
  rows.json      the tramos, in reading order; each may carry its own "book" (routes whose goal has two books) and its
                 `requiere` ([{"l"|"t": id, "w": "fuerte"|"puntual"|"opt", "por"?}]).
  units.json     the route's units (optional), in order. A unit names an existing reading with "lectura", or brings a new
                 one with its fields (t, temas, main, …, requiere and, if its home is a materia, casa). What the route says
                 of it (opt, nota, uses, obj, carrera, trata, primera_vuelta) stays in the route.
  examenes.json  exams and syllabi (optional).

The spec goes to progtool/programs/<id>.json, and each new reading to progtool/lecturas/<id>.json, with this route as
its home unless it says otherwise (an existing reading is reused, never overwritten). Once a route exists, that file is
the only source: edit it there. This script refuses to overwrite an existing route unless --reemplazar is given.
The tramos' "sections" and "mid" are the readers' notes for registering the book (progtool/libros/); they are dropped.
Nothing is filled in by default: a route says its own `carrera` and `footnote`, if it has them.
"""
import json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROG = os.path.join(ROOT, "progtool", "programs")
sys.path.insert(0, os.path.join(ROOT, "progtool"))
import catalogo  # noqa: E402


def load(folder, name, default=None):
    f = os.path.join(folder, name)
    return json.load(open(f)) if os.path.exists(f) else default


def slug(t, n=5):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    stop = {"y", "de", "del", "la", "las", "el", "los", "en", "con", "a", "al", "e", "o", "para", "por", "un", "una", "sus"}
    return "-".join([w for w in re.split(r"[^a-z0-9]+", t) if w and w not in stop][:n])


def to_catalog(u, route):
    """Write a new reading to progtool/lecturas/ (an existing one is kept as it is) and keep only the route's part."""
    lid = u.get("lectura") or slug(u["t"])
    if lid not in catalogo.CATALOGO:
        catalogo.save_reading({"id": lid, **{k: u[k] for k in catalogo.READING_FIELDS if k in u},
                               "casa": u.get("casa", "ruta:" + route), **({"requiere": u["requiere"]} if u.get("requiere") else {}),
                               "control": u.get("control", [])})
    return {"lectura": lid, **{k: u[k] for k in catalogo.UNIT_FIELDS if k in u and k != "lectura" and (k != "trata" or u.get("lectura"))}}


def build(folder):
    cfg = load(folder, "config.json")
    units = [to_catalog(u, cfg["id"]) for u in load(folder, "units.json", []) or []]
    for u in units:
        if cfg.get("uses", {}).get(u["lectura"]): u["uses"] = cfg["uses"][u["lectura"]]
    rows = []
    for r in load(folder, "rows.json"):
        book = r.get("book", cfg["book"])  # each tramo's stable id is the book and its number (check/ids.py)
        tid = re.sub(r"[^a-z0-9.\-]", "", r["num"].lower().replace("–", "-"))
        r = {"num": r["num"], "id": r.get("id") or f"{book}:{tid}", "book": book,
             **{k: v for k, v in r.items() if k not in ("sections", "mid", "book", "num", "id")}}
        if not r.get("requiere"): r.pop("requiere", None)
        rows.append(r)
    spec = {"id": cfg["id"], "order": cfg["order"], "short": cfg["short"], "tag": cfg["tag"], "title": cfg["title"],
            "goal": cfg["goal"], "goal_short": cfg["goal_short"], "lede": cfg["lede"], "note": cfg["note"],
            "phases": cfg["phases"], "units": units, "next": {"title": cfg["next_title"], "book": cfg["book"], "rows": rows},
            "after": cfg["after"], "examenes": load(folder, "examenes.json", [])}
    for k in ("carrera", "footnote", "kind"):
        if cfg.get(k): spec[k] = cfg[k]
    return spec


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1: sys.exit(__doc__)
    spec = build(args[0])
    out = os.path.join(PROG, spec["id"] + ".json")
    if os.path.exists(out) and "--reemplazar" not in sys.argv:
        sys.exit(f"{out} ya existe: es la fuente de esa ruta; editala ahí (o pasá --reemplazar si de verdad querés regenerarla)")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1); fh.write("\n")
    print(spec["id"], "unidades", len(spec["units"]), "tramos", len(spec["next"]["rows"]))
