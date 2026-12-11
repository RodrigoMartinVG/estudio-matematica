"""Shared pages (model v3, DISENO-MODELO-V3.md, sections 2.1 and 6; run after build_programs.py). It replaces «no reading
copied»:
- two readings of the catalog never share pages of their main reading, save a boundary page (below);
- a reading that shares pages with goal tramos (of a route or of a book without a route) says so in `lee_tramos`, naming each of them, so that the overlap is on
  purpose; and every tramo it names does share pages with it (a declaration that no longer holds is flagged too).
A reading that reads only the statements of a tramo says so with `cubre: false`: it does not count that tramo as done.
One shared page where a range ends and the other starts (a section that begins mid-page) is a boundary, not a reading
of the tramo or of the other reading: it needs no declaration, and the boundaries are listed."""
import json, sys
from collections import defaultdict

B = json.load(open(".build/programs.json"))
pages = {}
for lid, d in B["lecturas"].items():
    pages["l:" + lid] = {(bk, i) for bk, a, b in d.get("pg", []) for i in range(a, b + 1)}
tramo_pages = {}
for p in B["rutas"] + B.get("sin_ruta", []):  # the routes and the books without a route (progtool/tramos/)
    for r in p["tramos"]:
        if r.get("a"): tramo_pages[r["id"]] = {(r["book"], i) for i in range(r["a"], r["b"] + 1)}
owner = defaultdict(list)
for k, ps in pages.items():
    for x in ps: owner[x].append(k)
bad, pairs = [], set()
for x, ks in owner.items():
    for i, a in enumerate(ks):
        for b in ks[i + 1:]: pairs.add(tuple(sorted((a, b))))
ends = lambda k, bk: {y for b2, x, y in B["lecturas"][k[2:]].get("pg", []) if b2 == bk}
starts = lambda k, bk: {x for b2, x, y in B["lecturas"][k[2:]].get("pg", []) if b2 == bk}
boundary = []
for a, b in sorted(pairs):
    both = pages[a] & pages[b]; n = len(both); bk, pg = next(iter(both))
    if n == 1 and ((pg in ends(a, bk) and pg in starts(b, bk)) or (pg in ends(b, bk) and pg in starts(a, bk))):  # one ends where the other starts
        boundary.append(f"{a[2:]} y {b[2:]}, p. {pg} de {bk}"); continue
    bad.append(f"{a} y {b} comparten {n} páginas de {bk}")
declared = 0
for lid, d in B["lecturas"].items():
    mine = pages["l:" + lid]
    real = sorted(t for t, ps in tramo_pages.items() if mine & ps)
    lt = d.get("lee_tramos") or {}
    said = lt.get("tramos", [])
    declared += bool(said)
    for t in real:
        both = mine & tramo_pages[t]
        if len(both) == 1 and t not in said:
            (bk, pg), = both
            t_first, t_last = min(i for k, i in tramo_pages[t]), max(i for k, i in tramo_pages[t])
            l_ends = {b for b2, a, b in d.get("pg", []) if b2 == bk}; l_starts = {a for b2, a, b in d.get("pg", []) if b2 == bk}
            if (pg in l_ends and pg == t_first) or (pg in l_starts and pg == t_last):  # one ends where the other starts
                boundary.append(f"{lid} y {t}, p. {pg} de {bk}"); continue
        if t not in said: bad.append(f"{lid} comparte {len(both)} páginas con el tramo {t} y no lo declara en lee_tramos")
    for t in said:
        if t not in real: bad.append(f"{lid}: lee_tramos nombra {t}, pero no comparten páginas")
    if "cubre" in lt and not isinstance(lt["cubre"], bool): bad.append(f"{lid}: «cubre» es true o false")
print("\n".join(bad) if bad else "sin problemas")
if boundary: print(f"páginas de frontera ({len(boundary)}): " + "; ".join(boundary))
print(f"{len(pages)} lecturas, {len(tramo_pages)} tramos con páginas; {declared} lecturas leen tramos de otra meta, declarados; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
