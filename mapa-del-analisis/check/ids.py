"""Stable identifiers (model v3): each reading is progtool/lecturas/<id>.json with that same id; each goal tramo has an id
«<book>:<range>», unique across routes; a route's unit names a reading of the catalog and holds only what the route
says of it (and, at most, its own `trata`); an identifier retired by the migration is never used again
(progtool/lecturas_retiradas.json, also the tramos of a goal moved to a new edition, «vakil:5»); a route to go deeper names in `covered_by` readings of the catalog; and nothing is
left of the version 2 format (unit numbers, `pre`, `ext`, `upto`)."""
import json, os, re, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, READING_FIELDS, UNIT_FIELDS, load_routes

bad = []
for lid, d in CATALOGO.items():
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", lid): bad.append(f"lectura {lid!r}: identificador mal formado")
    if not os.path.exists(f"progtool/lecturas/{lid}.json"): bad.append(f"lectura {lid}: el archivo no se llama como su identificador")
retired = json.load(open("progtool/lecturas_retiradas.json"))
for old in retired:
    if old.startswith("_"): continue
    if old in CATALOGO: bad.append(f"lectura {old}: su identificador se retiró y no se puede volver a usar")
tramos = {}
for pid, s in load_routes().items():
    for u in s.get("units", []):
        L = u.get("lectura")
        if L not in CATALOGO: bad.append(f"{pid}: la unidad {L!r} no está en el catálogo")
        copied = [k for k in READING_FIELDS if k in u and k != "trata"]
        if copied: bad.append(f"{pid}, {L}: copia campos de la lectura en la ruta: {copied}")
        extra = [k for k in u if k not in UNIT_FIELDS]
        if extra: bad.append(f"{pid}, {L}: campos que una unidad ya no tiene: {extra}")
        if L in retired: bad.append(f"{pid}: la unidad {L} usa un identificador retirado")
    for r in (s.get("next") or {}).get("rows", []):
        tid = r.get("id")
        if not tid or not re.fullmatch(r"[a-z0-9_]+:[a-z0-9.\-]+", tid): bad.append(f"{pid} {r.get('num')}: identificador de tramo ausente o mal formado: {tid!r}")
        elif tid in tramos: bad.append(f"tramo {tid}: está en {tramos[tid]} y en {pid}")
        elif tid in retired: bad.append(f"tramo {tid}: su identificador se retiró y no se puede volver a usar")
        tramos[tid] = pid
        old = [k for k in ("ext", "upto", "nu") if k in r]
        if old: bad.append(f"{pid} {r.get('num')}: campos de la versión 2: {old}")
    for k in s.get("covered_by", []):  # a route to go deeper: the readings of the others where what they use already is
        if not (isinstance(k, str) and k.startswith("l:") and k[2:] in CATALOGO): bad.append(f"{pid}: covered_by {k!r} no es una lectura del catálogo («l:<id>»)")
    nums = [r.get("num") for r in (s.get("next") or {}).get("rows", [])]
    if len(nums) != len(set(nums)): bad.append(f"{pid}: tramos con num repetido")
print("\n".join(bad) if bad else "sin problemas")
print(f"{len(CATALOGO)} lecturas, {len(tramos)} tramos, {sum(1 for k in retired if not k.startswith('_'))} identificadores retirados; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
