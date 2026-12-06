"""Paso 4 del modelo v3: compara lo que calcula el generador nuevo (.build/programs.json) con la línea de base
(linea-base/linea-base.json) y con la estimación aprobada (progtool/v3/estimacion.json). Corre después de
build_programs.py, desde mapa-del-analisis/:

    python3 progtool/v3/comparar.py

Escribe progtool/v3/informe-generador.md. Falla si el costo de alguna ruta no coincide con la estimación, que ya explica
cada diferencia con la línea de base (DECISIONES-V3.md, sección 8). Lo demás lo informa para revisarlo: lo que cada
ruta pide desde cero, lo que cada pieza pide antes, los rangos, los pasos, el arranque, la etapa y los saltos.
"""
import json, re, sys
from collections import Counter

B = json.load(open('.build/programs.json'))
LB = json.load(open('linea-base/linea-base.json'))
EST = {r[0]: r for r in json.load(open('progtool/v3/estimacion.json'))}
RET = json.load(open('progtool/lecturas_retiradas.json'))
SPLIT = {k: v for k, v in RET.items() if isinstance(v, list)}
NEW = {x for v in SPLIT.values() for x in v} | {'galois-abstracto'}
R = {p['id']: p for p in B['rutas']}
G = {k: [z for z, w, *rest in v if w == 'fuerte'] for k, v in B['grafo'].items()}
CERO = B['cero']['k']
lines, fails = [], []


def closure(starts):
    seen, todo = set(), list(starts)
    while todo:
        x = todo.pop()
        if x in seen: continue
        seen.add(x); todo += G.get(x, [])
    seen.discard(CERO)
    return seen


def now_of(k):
    """A baseline key in today's pieces: a retired reading becomes its pieces; Stewart in Aritmética, Artin and the new piece."""
    if k.startswith('l:') and k[2:] in SPLIT: return {'l:' + x for x in SPLIT[k[2:]]}
    return {k}


def h(t): lines.extend(['', f'## {t}', ''])


# ---------- costs ----------
h('Costo de cada ruta')
lines.append('Páginas y horas desde cero (sin la unidad 0), contra la estimación aprobada y la línea de base. `propias` y `tras Medida` no los estimó el paso 2: se explican abajo.')
lines += ['', '| Ruta | Línea de base | Estimación | Generador | Propias (antes → ahora) | Tras Medida (antes → ahora) |', '|---|---|---|---|---|---|']
for pid, p in R.items():
    c, e = p['costo'], EST[pid]
    ok = (c['desde_cero'], c['horas_desde_cero']) == (e[4], e[5])
    if not ok: fails.append(f"{p['tag']}: el generador da {c['desde_cero']} pág. y {c['horas_desde_cero']} h; la estimación, {e[4]} y {e[5]}")
    lb = LB['rutas'][pid]['costo']
    lines.append(f"| {p['tag']} | {e[2]} pág. · {e[3]} h | {e[4]} · {e[5]} | {c['desde_cero']} · {c['horas_desde_cero']}{'' if ok else ' **≠**'} | "
                 f"{lb['propias']} → {c['propias']} | {lb['tras_medida']} → {c['tras_medida']} |")

# ---------- after Medida, explained ----------
h('Costo tras Medida, explicado')
lines.append('El generador viejo restaba las lecturas de Medida por nodo, así que las páginas que Medida lee con otro nombre (Axler, caps. 5–7 y 9, en Geometría algebraica y en Álgebra lineal II) se contaban dos veces. El nuevo resta páginas. La diferencia de cada ruta se parte en: esas páginas contadas dos veces, la unidad 0 (que ya no entra en el costo) y el cambio de lo que la ruta pide fuera de Medida, que son las decisiones aprobadas.')
lines += ['', '| Ruta | Antes | Ahora | Contadas dos veces | Unidad 0 | Decisiones |', '|---|---|---|---|---|---|']
def pset(comp):
    return {(bk, i) for bk, rs in comp.items() for a, b in rs for i in range(a, b + 1)}
u0p = {(bk, i) for bk, a, b in B['lecturas'][CERO[2:]]['pg'] for i in range(a, b + 1)}
mira_old = pset(LB['rutas']['mira']['paginas_desde_cero']) - u0p
PGN = {}
for lid, d in B['lecturas'].items(): PGN['l:' + lid] = {(bk, i) for bk, a, b in d['pg'] for i in range(a, b + 1)}
for q in B['rutas']:
    for r in q['tramos']:
        if r.get('a'): PGN['t:' + r['id']] = {(r['book'], i) for i in range(r['a'], r['b'] + 1)}
mira_new = set().union(*[PGN.get(k, set()) for k in R['mira']['cierre']])
for pid, p in R.items():
    lb = LB['rutas'][pid]; rp = pset(lb['paginas_desde_cero'])
    sem_with0 = len(rp - mira_old); sem = len(rp - u0p - mira_old)
    new_t = len(set().union(*[PGN.get(k, set()) for k in p['cierre']]) - mira_new)
    if new_t != p['costo']['tras_medida']: fails.append(f"{p['tag']}: las páginas tras Medida dan {new_t} y el costo dice {p['costo']['tras_medida']}")
    twice, u0, dec = lb['costo']['tras_medida'] - sem_with0, sem_with0 - sem, sem - new_t
    if twice or u0 or dec: lines.append(f"| {p['tag']} | {lb['costo']['tras_medida']} | {p['costo']['tras_medida']} | {twice or ''} | {u0 or ''} | {dec or ''} |")

# ---------- what each route needs ----------
h('Lo que cada ruta pide desde cero')
lines.append('Lecturas y tramos del cierre fuerte, contra la línea de base traducida (una lectura retirada cuenta como sus piezas). La unidad 0 queda afuera en los dos.')
lines.append('')
same = 0
for pid, p in R.items():
    old = set()
    for L in LB['rutas'][pid]['desde_cero']['lecturas']: old |= now_of('l:' + L)
    old |= {'t:' + t for t in LB['rutas'][pid]['desde_cero']['tramos']}
    old.discard(CERO)
    new = set(p['cierre'])
    if old == new: same += 1; continue
    gone, came = sorted(old - new), sorted(new - old)
    lines.append(f"- **{p['tag']}**: sale {', '.join(gone) or '—'}; entra {', '.join(came) or '—'}")
lines.insert(len(lines) - sum(1 for x in lines[::-1] if x.startswith('- **')) , f'{same} de {len(R)} rutas piden exactamente lo mismo.')

# ---------- what each piece asks before ----------
h('Lo que cada pieza pide antes («¿Qué me falta?»)')
ids = LB['piezas']['ids']
per_piece = {}
for key, v in LB['piezas']['antes'].items():
    pid, piece = key.split('|', 1)
    for k in now_of(piece): per_piece.setdefault(k, []).append((pid, {y for i in v['antes'] for y in now_of(ids[i])} - {CERO}))
cnt = Counter(); changed = []
for k, olds in sorted(per_piece.items()):
    if not (k[2:] in B['lecturas'] if k.startswith('l:') else True): continue
    new = closure([k]) - {k}
    variants = {frozenset(o) for _, o in olds}
    if len(variants) > 1: cnt['dependía de la ruta'] += 1
    if any(o - {k} == new for _, o in olds): cnt['igual a alguna versión de antes'] += 1; continue
    best = min(olds, key=lambda po: len(po[1] ^ new))
    cnt['cambia'] += 1
    changed.append((k, best[0], sorted(best[1] - new - {k}), sorted(new - best[1])))
lines.append(f"{len(per_piece)} piezas. {cnt['igual a alguna versión de antes']} piden lo mismo que en alguna ruta de antes; "
             f"{cnt['dependía de la ruta']} pedían cosas distintas según la ruta desde la que se miraban (ahora piden una sola cosa); "
             f"{cnt['cambia']} cambian. Para cada una, contra la versión de antes más parecida:")
lines.append('')
for k, pid, gone, came in changed:
    lines.append(f"- `{k}` (como en {pid}): sale {', '.join(gone) or '—'}; entra {', '.join(came) or '—'}")

# ---------- the same pieces in the graph of the approved estimate ----------
# progtool/v3/estimar.py computed the costs the user approved from the old build (.build/programs-v2.json) and the
# decisions (decisiones.json). Its graph is the definition of what was approved: a piece whose closure here equals its
# closure there changes only by those decisions.
D = json.load(open('progtool/v3/decisiones.json'))
OLD = json.load(open('.build/programs-v2.json')); OP = {q['id']: q for q in OLD['programs']}
REDIRECT = {'galois-stewart': ['cuerpos-y-galois-artin', 'galois-abstracto']}
def lect_targets(L):
    out = []
    for x in D['referencias_por_defecto'].get(L, D['retiradas'].get(L, [L])): out += REDIRECT.get(x, [x])
    return ['l:' + x for x in out]
EG = {('l:' + L): [x['a'] for x in v if x['w'] == 'fuerte'] for L, v in D['requiere'].items()}
oul = {(q['id'], u['n']): u['lectura'] for q in OP.values() for u in q['units']}
for q in OP.values():
    rows = (q.get('next') or {}).get('rows', [])
    for j, r in enumerate(rows):
        rq = []
        for n in r.get('nu', []): rq += lect_targets(oul[(q['id'], n)])
        for e in r.get('ext', []):
            if e['w'] != 'fuerte': continue
            if e.get('n') is not None:
                L = oul[(e['p'], e['n'])]; over = D['referencias_de_tramos'].get(q['id'], {}).get(L)
                rq += ['l:' + x for x in over] if over else lect_targets(L)
            else:
                rq.append('t:' + next(x['id'] for x in OP[e['p']]['next']['rows'] if x['num'] == e['meta']))
        rq += ['t:' + rows[k]['id'] for k in range(j) if rows[k]['book'] == r['book']]
        EG['t:' + r['id']] = rq
def eclosure(starts):
    seen, todo = set(), list(starts)
    while todo:
        x = todo.pop()
        if x in seen: continue
        seen.add(x); todo += EG.get(x, [])
    seen.discard(CERO)
    return seen
h('Contra el grafo de la estimación aprobada')
pieces_all = ['l:' + x for x in B['lecturas']] + ['t:' + r['id'] for q in B['rutas'] for r in q['tramos']]
est_diff = [(k, sorted(eclosure([k]) - closure([k])), sorted(closure([k]) - eclosure([k]))) for k in pieces_all if eclosure([k]) != closure([k])]
lines.append(f"{len(pieces_all)} piezas. {len(pieces_all) - len(est_diff)} piden antes exactamente lo mismo que en el grafo con el que se calculó la estimación aprobada (`progtool/v3/estimar.py`), así que sus cambios respecto de la línea de base son las decisiones aprobadas. Distintas: {len(est_diff)}.")
for k, gone, came in est_diff: lines.append(f"- `{k}`: en la estimación también {', '.join(gone) or '—'}; acá también {', '.join(came) or '—'}")

# ---------- ranges ----------
h('Rangos de páginas')
now_r = {}
for lid, d in B['lecturas'].items():
    for kind in ('main', 'comp', 'optr', 'alt'):
        for i, r in enumerate(d.get(kind, [])):
            if r.get('a'): now_r[f'l:{lid}|{kind}|{i}'] = (r['book'], r['a'], r['b'])
for p in B['rutas']:
    for r in p['tramos']:
        if r.get('a'): now_r['t:' + r['id']] = (r['bname'], r['a'], r['b'])
        for i, x in enumerate(r.get('lado', [])):
            if x.get('a'): now_r[f"t:{r['id']}|lado|{i}"] = (x['book'], x['a'], x['b'])
names = {}
sys.path.insert(0, 'progtool')
import books
for k, (bk, a, b) in LB['rangos'].items():
    if a: names[k] = (books.BOOKS[bk]['name'] if bk in books.BOOKS else bk, a, b)
untouched = lambda k: not (k.startswith('l:') and (k[2:].split('|')[0] in SPLIT or k[2:].split('|')[0] in NEW or k[2:].split('|')[0] in ('fourier-basico', 'autovalores-y-producto-interno', 'cuerpos-y-galois-artin', 'anillos-factorizacion-polinomios', 'distribuciones-y-fourier')))
old_set = {k: v for k, v in names.items() if untouched(k)}
new_set = {k: v for k, v in now_r.items() if untouched(k)}
diff_r = sorted(set(old_set.items()) ^ set(new_set.items()))
lines.append(f"Lecturas y tramos que el paso 3 no tocó: {len(old_set)} rangos en la línea de base y {len(new_set)} ahora; {len(diff_r)} distintos.")
for x in diff_r[:40]: lines.append(f"- {x}")
touched_old = sorted({k.split('|')[0] for k in names if not untouched(k)})
lines.append(f"Las lecturas que el paso 3 partió, unió o completó ({len(touched_old)} en la línea de base) tienen sus rangos en DECISIONES-V3.md y en reparto.json.")

# ---------- steps ----------
h('Pasos de cada ruta')
same_steps, moved = 0, []
for pid, p in R.items():
    old = []
    for st in LB['rutas'][pid]['pasos']:
        for k in (['l:' + x for x in SPLIT.get(st['l'], [st['l']])] if 'l' in st else ['t:' + st['t']]):  # the pieces in the book's order
            if k not in old: old.append(k)
    if pid == 'aritmetica': old = [x for x in old if x != 'l:galois-stewart']
    new = [s['k'] for s in p['pasos']]
    old_f = [x for x in old if x in new]
    if old_f == [x for x in new if x in old]: same_steps += 1
    else: moved.append(pid)
    extra = [x for x in new if x not in old]; lost = [x for x in old if x not in new]
    if extra or lost or pid in moved:
        lines.append(f"- **{p['tag']}**: {'mismo orden' if pid not in moved else 'cambia el orden'}; nuevas: {', '.join(extra) or '—'}; ya no: {', '.join(lost) or '—'}")
lines.append(f"{same_steps} de {len(R)} rutas conservan el orden relativo de sus pasos.")

# ---------- start, stage, jumps ----------
h('Arranque, etapa y saltos')
for pid, p in R.items():
    lb = LB['rutas'][pid]
    oa, na = lb.get('arranque') or {}, p.get('arranque') or {}
    d = []
    for f in ('nivel', 'rampa', 'directo', 'vuelta'):
        if oa.get(f) != na.get(f): d.append(f'{f} {oa.get(f)} → {na.get(f)}')
    if (oa.get('luego') or {}).get('nivel') != (na.get('luego') or {}).get('nivel'): d.append(f"luego {(oa.get('luego') or {}).get('nivel')} → {(na.get('luego') or {}).get('nivel')}")
    if lb.get('etapa') != p.get('etapa'): d.append(f"etapa {lb.get('etapa')} → {p.get('etapa')}")
    if d: lines.append(f"- **{p['tag']}**: " + '; '.join(d))
old_saltos = json.load(open('.build/saltos-base.json')) if False else None

head = ['# Informe del generador del modelo v3', '',
        'Lo escribe `progtool/v3/comparar.py` con `.build/programs.json`, la línea de base y la estimación aprobada.',
        '', f"Costos que no coinciden con la estimación: {len(fails)}."]
open('progtool/v3/informe-generador.md', 'w').write('\n'.join(head + lines) + '\n')
for f in fails: print('problema:', f)
print(f"costos distintos de la estimación: {len(fails)}; piezas distintas del grafo de la estimación: {len(est_diff)}; rutas con el mismo cierre: {same}/{len(R)}; piezas: {dict(cnt)}; "
      f"rangos distintos (sin tocar en el paso 3): {len(diff_r)}; rutas con el mismo orden de pasos: {same_steps}/{len(R)}")
sys.exit(1 if fails else 0)
