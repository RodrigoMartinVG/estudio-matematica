"""Assemble a NEW route spec (model v3) from what the readers wrote (see progtool/lectores/brief.md). The tramos of a
book that is the goal of no route go to progtool/tramos/<libro>.json, with progtool/nuevo_destino.py.

    python3 progtool/nueva_ruta.py <carpeta> [--reemplazar]

<carpeta> holds:
  config.json    id, order, short, tag, title, goal, goal_short, lede, note, phases, next_title, book (default book of
                 the tramos), after, and optionally carrera, footnote, kind ("profundizacion"), uses ({reading id: what
                 the goal uses of it}) and materia (the materia whose path the tramos go to, by default).
  rows.json      the tramos, in reading order; each may carry its own "book" (routes whose goal has two books), its
                 `requiere` ([{"l"|"t"|"m"|"e": id, "w": "fuerte"|"puntual"|"opt", "tipo"?, "por"?}]), its own "materia"
                 and its role there ("rol": camino by default, or alternativa, primera_vuelta, opcionales, repaso).
  units.json     the route's units (optional), in order. A unit names an existing reading with "lectura", or brings a new
                 one with its fields (t, temas, main, …, requiere) and the materia it goes to («materia»: its id, and
                 «rol»: camino, primera_vuelta, opcionales or repaso; camino by default). What the route says of it (opt,
                 nota, uses, obj, carrera, trata, primera_vuelta) stays in the route.
  examenes.json  exams and syllabi (optional).

The spec goes to progtool/programs/<id>.json, and each new reading to progtool/lecturas/<id>.json (an existing reading is
reused, never overwritten). Every piece is in exactly one materia (progtool/materias/<id>.json, model v4, stage C): a new
reading or tramo that says its materia goes to the end of the list of its role (the tramos of one run that go to a
materia as «alternativa» form one new alternative); the script names the ones that do not, and the generator fails
until each is placed by hand. Once a route exists, that file is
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


PLACE = []  # (piece, materia, role) for the new pieces that say their materia; place() writes them
ROLES = ("camino", "alternativa", "primera_vuelta", "opcionales", "repaso")


def place():
    """Add each new piece to the materia it says, at the end of the role's list, and name the ones with no materia. The
    pieces of one run that go to a materia as «alternativa» (worth the same as its path) form one new alternative, at
    the end of its `alternativas`. Returns every piece that is in a materia."""
    ms = {m["id"]: m for m in catalogo.load_materias()}
    there = {k for m in ms.values() for k, _ in catalogo.materia_pieces(m)}
    forms, changed = {}, set()
    for k, mid, role in PLACE:
        if k in there or not mid: continue
        if mid not in ms: print(f"{k}: la materia {mid} no existe; ubicala a mano"); continue
        if role not in ROLES: print(f"{k}: «{role}» no es un papel en una materia ({', '.join(ROLES)}); ubicala a mano"); continue
        m = ms[mid]
        if role == "alternativa":
            if mid not in forms: forms[mid] = {"piezas": []}; m.setdefault("alternativas", []).append(forms[mid])
            forms[mid]["piezas"].append(k)
        else: m.setdefault(role, []).append(k)
        there.add(k); changed.add(mid)
    for mid in sorted(changed):
        with open(os.path.join(ROOT, "progtool", "materias", mid + ".json"), "w", encoding="utf-8") as fh:
            json.dump({x: v for x, v in ms[mid].items() if not x.startswith("_")}, fh, ensure_ascii=False, indent=1); fh.write("\n")
    return there


def to_catalog(u, route):
    """Write a new reading to progtool/lecturas/ (an existing one is kept as it is) and keep only the route's part."""
    lid = u.get("lectura") or slug(u["t"])
    if lid not in catalogo.CATALOGO:
        catalogo.save_reading({"id": lid, **{k: u[k] for k in catalogo.READING_FIELDS if k in u},
                               **({"requiere": u["requiere"]} if u.get("requiere") else {}), "control": u.get("control", [])})
        PLACE.append(("l:" + lid, u.get("materia"), u.get("rol", "camino")))
    return {"lectura": lid, **{k: u[k] for k in catalogo.UNIT_FIELDS if k in u and k != "lectura" and (k != "trata" or u.get("lectura"))}}


def tramo(r, book, cfg):
    """A tramo as the readers wrote it, with its stable id (its book and its number, check/ids.py) and without their
    notes for registering the book ("sections", "mid"); it goes to its materia (its own, or the default of config.json),
    with its role (`rol`, camino by default)."""
    tid = re.sub(r"[^a-z0-9.\-]", "", r["num"].lower().replace("–", "-"))
    out = {"num": r["num"], "id": r.get("id") or f"{book}:{tid}", "book": book,
           **{k: v for k, v in r.items() if k not in ("sections", "mid", "book", "num", "id", "materia", "rol")}}
    if not out.get("requiere"): out.pop("requiere", None)
    PLACE.append(("t:" + out["id"], r.get("materia") or cfg.get("materia"), r.get("rol") or cfg.get("rol") or "camino"))
    return out


def build(folder):
    cfg = load(folder, "config.json")
    units = [to_catalog(u, cfg["id"]) for u in load(folder, "units.json", []) or []]
    for u in units:
        if cfg.get("uses", {}).get(u["lectura"]): u["uses"] = cfg["uses"][u["lectura"]]
    rows = [tramo(r, r.get("book", cfg["book"]), cfg) for r in load(folder, "rows.json")]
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
    there = place()
    sin = [k for k, _, _ in PLACE if k not in there]
    if sin: print("sin materia (ubicalas en progtool/materias/ antes de correr el generador):", ", ".join(sin))
