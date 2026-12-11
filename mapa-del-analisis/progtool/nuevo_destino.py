"""Assemble the tramos of a book that is the goal of no route (model v4, stage E) from what the readers wrote (see
progtool/lectores/brief.md): a destination of its own, whose tramos live in progtool/tramos/<libro>.json.

    python3 progtool/nuevo_destino.py <carpeta> [--reemplazar] [--sin-ubicar]

<carpeta> holds:
  config.json  book (its key in progtool/libros/, where it is registered first), optionally title, the default materia
               of the tramos (materia) and their role there (rol: camino by default, or alternativa, primera_vuelta,
               opcionales, repaso), and the book's entry contract (contrato: what goes under its key in
               progtool/destinos.json, with supone, saltear, en_orden, conviene_antes and paradas; see its `_como_se_usa`).
  rows.json    the tramos, in the order of the book, like those of a route (progtool/nueva_ruta.py): each with its
               `requiere`, its `etapa` and, if it is not the default, its own "materia" and "rol". All of them are of
               the book: a file of tramos is of one book.

The tramos go to progtool/tramos/<libro>.json, {"book", "title"?, "rows"}, the shape of a route's goal; each one goes to
the end of the list of its role in its materia (those that go to a materia as «alternativa» form one new alternative, worth
the same as its path), and the script names the ones that say no materia: the generator fails until each is placed by
hand. With --sin-ubicar no materia is written: the script lists where each tramo goes, for whoever owns those materias
(in the parallel jobs of stage E, the integrator places them in the materias that exist). The contract is added to progtool/destinos.json if the book has no entry there; an entry that exists is never
overwritten. A book lives in one file only: the script refuses a book that is the goal of a route (its tramos stay in
that route) and, unless --reemplazar is given, a book that already has its file. Once the file exists, it is the only
source: edit it there.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "progtool"))
import catalogo  # noqa: E402
import nueva_ruta  # noqa: E402
from books import BOOKS  # noqa: E402

DEST = os.path.join(ROOT, "progtool", "destinos.json")


def build(folder):
    cfg = nueva_ruta.load(folder, "config.json")
    b = cfg["book"]
    if b not in BOOKS: sys.exit(f"{b} no está registrado en progtool/libros/: registralo antes (progtool/books.py, save_book)")
    rutas = sorted({o for o, bk, _ in catalogo.goal_rows() if bk == b and not o.startswith("tramos/")})
    if rutas: sys.exit(f"{b} es libro meta de {', '.join(rutas)}: sus tramos van en esa ruta, no en progtool/tramos/")
    rows = []
    for r in nueva_ruta.load(folder, "rows.json"):
        if r.get("book", b) != b: sys.exit(f"el tramo {r.get('num')} es de {r['book']}: un archivo de tramos es de un solo libro")
        t = nueva_ruta.tramo(r, b, cfg); t.pop("book")  # the book is the file's
        rows.append(t)
    return {"book": b, **({"title": cfg["title"]} if cfg.get("title") else {}), "rows": rows}, cfg.get("contrato")


def contrato(b, c):
    """Add the book's entry to progtool/destinos.json if it has none (an entry that exists is kept as it is)."""
    d = json.load(open(DEST))
    if b in d["libros"]: print(f"destinos.json ya tiene la entrada de {b}: no se toca"); return
    if not c: print(f"falta el contrato de {b} en progtool/destinos.json: escribilo antes de correr check/contratos.py"); return
    d["libros"][b] = c
    with open(DEST, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1); fh.write("\n")
    print(f"destinos.json: la entrada de {b}, agregada")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1: sys.exit(__doc__)
    spec, c = build(args[0])
    out = os.path.join(catalogo.TRAM, spec["book"] + ".json")
    if os.path.exists(out) and "--reemplazar" not in sys.argv:
        sys.exit(f"{out} ya existe: es la fuente de esos tramos; editalos ahí (o pasá --reemplazar si de verdad querés regenerarlos)")
    os.makedirs(catalogo.TRAM, exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1); fh.write("\n")
    print(f"tramos/{spec['book']}.json: {len(spec['rows'])} tramos")
    contrato(spec["book"], c)
    if "--sin-ubicar" in sys.argv:
        for k, mid, role in nueva_ruta.PLACE: print(f"{k} → {mid or 'sin materia'} ({role})")
        print("sin ubicar: el generador falla hasta que cada tramo esté en su materia")
    else:
        there = nueva_ruta.place()
        sin = [k for k, _, _ in nueva_ruta.PLACE if k not in there]
        if sin: print("sin materia (ubicalos en progtool/materias/ antes de correr el generador):", ", ".join(sin))
