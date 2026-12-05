"""Assemble a NEW route spec from what the readers wrote (see progtool/lectores/brief.md).

    python3 progtool/nueva_ruta.py <carpeta> [--reemplazar]

<carpeta> holds:
  config.json    id, order, short, tag, title, goal, goal_short, lede, note, phases, next_title, book (default book of
                 the tramos), after, and optionally footnote, kind ("profundizacion"), uses ({unit number: text}).
  rows.json      the tramos, in reading order; each may carry its own "book" (routes whose goal has two books).
  units.json     the route's units (optional).
  examenes.json  exams and syllabi (optional).

The spec goes to progtool/programs/<id>.json, and each unit's reading to progtool/lecturas/<id>.json (an existing
reading is reused, not overwritten: pass its id as "lectura" in units.json). Once a route exists, that file is the only source: edit it there.
This script refuses to overwrite an existing route unless --reemplazar is given.
The tramos' "sections" and "mid" are the readers' notes for registering the book (progtool/libros/); they are dropped.
"""
import json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROG = os.path.join(ROOT, "progtool", "programs")
CARRERA = "Licenciatura en Matemática a distancia de la UAI, plan T10-23"


def load(folder, name, default=None):
    f = os.path.join(folder, name)
    return json.load(open(f)) if os.path.exists(f) else default


def slug(t, n=5):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    stop = {"y", "de", "del", "la", "las", "el", "los", "en", "con", "a", "al", "e", "o", "para", "por", "un", "una", "sus"}
    return "-".join([w for w in re.split(r"[^a-z0-9]+", t) if w and w not in stop][:n])


def to_catalog(u):
    """Write the unit's reading to progtool/lecturas/ (unless that reading already exists) and keep only the route's part."""
    sys.path.insert(0, os.path.join(ROOT, "progtool"))
    import catalogo
    lid = u.get("lectura") or slug(u["t"])
    if lid not in catalogo.CATALOGO:
        catalogo.save_reading({"id": lid, **{k: u[k] for k in catalogo.READING_FIELDS if k in u}, "control": u.get("control", [])})
    return {"n": u["n"], "lectura": lid, **{k: u[k] for k in catalogo.ROUTE_FIELDS if k in u and k not in ("n", "lectura")}}


def build(folder):
    cfg = load(folder, "config.json")
    units = load(folder, "units.json", []) or []
    for u in units:
        if cfg.get("uses", {}).get(u["n"]): u["uses"] = cfg["uses"][u["n"]]
    units = [to_catalog(u) for u in units]
    rows = []
    for r in load(folder, "rows.json"):
        book = r.get("book", cfg["book"])  # each tramo's stable id is the book and its number (check/ids.py)
        tid = re.sub(r"[^a-z0-9.\-]", "", r["num"].lower().replace("–", "-"))
        r = {"num": r["num"], "id": r.get("id") or f"{book}:{tid}", "book": book,
             **{k: v for k, v in r.items() if k not in ("sections", "mid", "book", "num", "id")}}
        if not r.get("ext"): r.pop("ext", None)
        rows.append(r)
    spec = {"id": cfg["id"], "order": cfg["order"], "short": cfg["short"], "tag": cfg["tag"], "title": cfg["title"],
            "goal": cfg["goal"], "goal_short": cfg["goal_short"], "goal_steps": "rows",
            "lede": cfg["lede"], "note": cfg["note"], "carrera": cfg.get("carrera", CARRERA), "phases": cfg["phases"], "units": units,
            "next": {"title": cfg["next_title"], "book": cfg["book"], "rows": rows},
            "after": cfg["after"], "footnote": cfg.get("footnote", "Las páginas son del PDF."),
            "examenes": load(folder, "examenes.json", [])}
    if cfg.get("kind"): spec["kind"] = cfg["kind"]
    return spec


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1: sys.exit(__doc__)
    spec = build(args[0])
    out = os.path.join(PROG, spec["id"] + ".json")
    if os.path.exists(out) and "--reemplazar" not in sys.argv:
        sys.exit(f"{out} ya existe: es la fuente de esa ruta; editala ahí (o pasá --reemplazar si de verdad querés regenerarla)")
    json.dump(spec, open(out, "w"), ensure_ascii=False, indent=1)
    print(spec["id"], "unidades", len(spec["units"]), "tramos", len(spec["next"]["rows"]))
