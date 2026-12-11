"""Stable identifiers (model v3): each reading is progtool/lecturas/<id>.json with that same id; each goal tramo has an id
«<book>:<range>», unique across the routes and the books without a route (progtool/tramos/<libro>.json); a route's unit names a reading of the catalog and holds only what the route
says of it (and, at most, its own `trata`); an identifier retired by the migration is never used again
(progtool/lecturas_retiradas.json, also the tramos of a goal moved to a new edition, «vakil:5»); a route to go deeper names in `covered_by` readings of the catalog; and nothing is
left of the version 2 format (unit numbers, `pre`, `ext`, `upto`).
A book without a route lives in one file only (model v4, stage E): progtool/tramos/<libro>.json, named after a book of
progtool/libros/, has that `book`, only tramos of that book and at least one, and the book has no tramos in any route.
The goal book of a route keeps its tramos there (some goal books are shared by two or three routes)."""
import json, os, re, sys
sys.path.insert(0, "progtool")
from books import BOOKS
from catalogo import CATALOGO, READING_FIELDS, UNIT_FIELDS, load_routes, load_tramos, goal_specs

bad = []
for lid, d in CATALOGO.items():
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", lid): bad.append(f"lectura {lid!r}: identificador mal formado")
    if not os.path.exists(f"progtool/lecturas/{lid}.json"): bad.append(f"lectura {lid}: el archivo no se llama como su identificador")
retired = json.load(open("progtool/lecturas_retiradas.json"))
for old in retired:
    if old.startswith("_"): continue
    if old in CATALOGO: bad.append(f"lectura {old}: su identificador se retiró y no se puede volver a usar")
tramos, owners = {}, {}  # tramo id -> its route or «tramos/<libro>»; book -> where its tramos are
for pid, s in load_routes().items():
    for u in s.get("units", []):
        L = u.get("lectura")
        if L not in CATALOGO: bad.append(f"{pid}: la unidad {L!r} no está en el catálogo")
        copied = [k for k in READING_FIELDS if k in u and k != "trata"]
        if copied: bad.append(f"{pid}, {L}: copia campos de la lectura en la ruta: {copied}")
        extra = [k for k in u if k not in UNIT_FIELDS]
        if extra: bad.append(f"{pid}, {L}: campos que una unidad ya no tiene: {extra}")
        if L in retired: bad.append(f"{pid}: la unidad {L} usa un identificador retirado")
    for k in s.get("covered_by", []):  # a route to go deeper: the readings of the others where what they use already is
        if not (isinstance(k, str) and k.startswith("l:") and k[2:] in CATALOGO): bad.append(f"{pid}: covered_by {k!r} no es una lectura del catálogo («l:<id>»)")
for pid, nx in goal_specs():  # the goal tramos of the routes and of the books without a route
    for r in nx.get("rows", []):
        tid, bk = r.get("id"), r.get("book", nx.get("book"))
        if not tid or not re.fullmatch(r"[a-z0-9_]+:[a-z0-9.\-]+", tid): bad.append(f"{pid} {r.get('num')}: identificador de tramo ausente o mal formado: {tid!r}")
        elif tid in tramos: bad.append(f"tramo {tid}: está en {tramos[tid]} y en {pid}")
        elif tid in retired: bad.append(f"tramo {tid}: su identificador se retiró y no se puede volver a usar")
        elif tid.split(":")[0] != bk: bad.append(f"tramo {tid}: su identificador no empieza por su libro, {bk}")
        if tid: tramos[tid] = pid
        owners.setdefault(bk, set()).add(pid)
        old = [k for k in ("ext", "upto", "nu") if k in r]
        if old: bad.append(f"{pid} {r.get('num')}: campos de la versión 2: {old}")
    nums = [r.get("num") for r in nx.get("rows", [])]
    if len(nums) != len(set(nums)): bad.append(f"{pid}: tramos con num repetido")
libres = load_tramos()
for b, s in libres.items():
    w = f"tramos/{b}.json"
    if b not in BOOKS: bad.append(f"{w}: {b} no es un libro de progtool/libros/")
    if s.get("book") != b: bad.append(f"{w}: su `book` es {s.get('book')!r}, no el nombre del archivo")
    if set(s) - {"book", "title", "rows"}: bad.append(f"{w}: claves que no son de un archivo de tramos: {sorted(set(s) - {'book', 'title', 'rows'})}")
    if not s.get("rows"): bad.append(f"{w}: no tiene tramos")
    for r in s.get("rows", []):
        if r.get("book", b) != b: bad.append(f"{w} {r.get('num')}: el tramo es de {r['book']}; un archivo de tramos es de un solo libro")
    if owners.get(b, set()) - {"tramos/" + b}: bad.append(f"libro {b}: tiene tramos en {', '.join(sorted(owners[b] - {'tramos/' + b}))} y en {w}: un libro vive en un solo archivo")
print("\n".join(bad) if bad else "sin problemas")
print(f"{len(CATALOGO)} lecturas, {len(tramos)} tramos ({sum(len(s.get('rows', [])) for s in libres.values())} de {len(libres)} libros sin ruta), "
      f"{sum(1 for k in retired if not k.startswith('_'))} identificadores retirados; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
