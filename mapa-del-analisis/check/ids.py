"""Check the stable identifiers: one id per reading and per goal tramo, never shared by different content;
readings kept only in the catalog (progtool/lecturas/), not copied into routes; and a v1 → v2 progress migration
table whose targets all exist (or have an equivalence)."""
import collections, json, re

P = json.load(open(".build/programs.json"))["programs"]
bad = []
reading_of = {}   # lectura id -> main readings
for p in P:
    for u in p["units"]:
        lid = u.get("lectura")
        if not lid or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", lid):
            bad.append(f"{p['id']} U{u['n']}: identificador de lectura ausente o mal formado: {lid!r}"); continue
        main = json.dumps(sorted((m.get("book"), m.get("a"), m.get("b")) for m in u.get("main", [])))
        if reading_of.setdefault(lid, main) != main:
            bad.append(f"{p['id']} U{u['n']}: «{lid}» ya nombra otra lectura")
by_main = collections.defaultdict(set)
for lid, main in reading_of.items(): by_main[main].add(lid)
for main, ids in by_main.items():
    if len(ids) > 1: bad.append(f"la misma lectura principal tiene varios identificadores: {sorted(ids)}")
tramos = collections.Counter()
for p in P:
    for r in (p.get("next") or {}).get("rows", []):
        tid = r.get("id")
        if not tid or not re.fullmatch(r"[a-z0-9_]+:[a-z0-9.\-]+", tid): bad.append(f"{p['id']} {r['num']}: identificador de tramo ausente o mal formado: {tid!r}")
        tramos[tid] += 1
bad += [f"identificador de tramo repetido: {t}" for t, c in tramos.items() if c > 1]
# Readings live once, in progtool/lecturas/: a route's unit carries only its own part (and, at most, its own «trata»).
import glob, os, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, READING_FIELDS
for f in sorted(glob.glob("progtool/programs/*.json")):
    if os.path.basename(f).startswith("_"): continue
    spec = json.load(open(f))
    for u in spec.get("units", []):
        if u.get("lectura") not in CATALOGO: bad.append(f"{spec['id']} U{u['n']}: la lectura {u.get('lectura')!r} no está en el catálogo")
        copied = [k for k in READING_FIELDS if k in u and k != "trata"]
        if copied: bad.append(f"{spec['id']} U{u['n']}: copia campos de la lectura en la ruta: {copied}")
mig = json.load(open("site/migracion-v1.json"))
eq = mig.get("equivalencias", {})
valid = {"l:" + l for l in reading_of} | {"t:" + t for t in tramos}
# a tramo split in two (progtool/partidos.json) still takes its old progress: the page passes it to both halves
partidos = json.load(open("progtool/partidos.json"))
valid |= {"t:" + old for old, news in partidos.items() if not old.startswith("_") and all(n in tramos for n in news)}
for old, targets in mig["v1"].items():
    for t in targets:
        if t not in valid and eq.get(t) not in valid:
            bad.append(f"migración: {old} → {t}, que ya no existe y no tiene equivalencia")
print("\n".join(bad) if bad else "sin problemas")
print(f"{len(reading_of)} lecturas, {len(tramos)} tramos, {len(mig['v1'])} claves de la versión 1; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
