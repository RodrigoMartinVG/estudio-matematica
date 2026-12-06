"""Migración del modelo v3 (paso 3 de DISENO-MODELO-V3.md): aplica las decisiones aprobadas (progtool/v3/decisiones.json)
a los datos. Corre una sola vez, en la rama modelo-v3, desde mapa-del-analisis/:

    python3 progtool/v3/migrar.py

Lee el índice que armaba el generador viejo (.build/programs-v2.json, guardado antes de migrar) y escribe:
- progtool/lecturas/: cada lectura con su casa (`casa`), lo que necesita antes (`requiere`) y, si lee tramos de otra
  meta, cuáles (`lee_tramos`); las piezas nuevas, con el contenido repartido (progtool/v3/reparto.json: lo que cada
  lectura retirada lleva a sus piezas, y lo que se descartó y por qué); las retiradas se borran y quedan en
  progtool/lecturas_retiradas.json, porque un identificador no se reutiliza;
- progtool/programs/: unidades sin número ni requisitos propios (`{"lectura": …}` y lo que la ruta dice de ella), tramos
  con `requiere` en lugar de `ext`, celdas de las fases con sus lecturas (`l`) y el orden didáctico (`orden`);
- progtool/materias.json, que reemplaza a progtool/base.json;
- progtool/v3/informe-migracion.md: lo que no se pudo convertir solo.
Los textos (las menciones «unidad N») los convierte después progtool/v3/textos.py, y progtool/v3/reescrituras.py
corrige a mano lo que no se puede convertir solo. La migración entera, desde los datos de main:

    python3 progtool/v3/migrar.py && python3 progtool/v3/textos.py && python3 progtool/v3/reescrituras.py
    python3 progtool/v3/verificar.py
"""
import glob, json, os, re, sys
from collections import OrderedDict, defaultdict

D = json.load(open('progtool/v3/decisiones.json'))
OLD = json.load(open('.build/programs-v2.json'))
P = {p['id']: p for p in OLD['programs']}
REPARTO = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'progtool/v3/reparto.json'))
SPLIT, NEW = D['retiradas'], D['nuevas']
REF_SPLIT = D.get('referencias_por_defecto', {})
REDIRECT = {'galois-stewart': ['cuerpos-y-galois-artin', 'galois-abstracto']}
ul = {(p['id'], u['n']): u['lectura'] for p in P.values() for u in p['units']}
row_id = {(p['id'], r['num']): r['id'] for p in P.values() for r in (p.get('next') or {}).get('rows', [])}
report = defaultdict(list)
W = {'fuerte': 3, 'puntual': 2, 'opt': 1}


def dump(obj, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write('\n')


def ref_targets(L):
    """Where a reference to reading L goes now (as 'l:<id>')."""
    out = []
    for x in REF_SPLIT.get(L, SPLIT.get(L, [L])):
        for y in REDIRECT.get(x, [x]):
            if 'l:' + y not in out: out.append('l:' + y)
    return out


def ref_obj(key, w, por=None):
    o = OrderedDict([(key[0], key[2:]), ('w', w)])
    if por: o['por'] = por
    return o


# ---------- 1. the catalog ----------
CAT = {f[:-5]: json.load(open(os.path.join('progtool/lecturas', f)), object_pairs_hook=OrderedDict)
       for f in sorted(os.listdir('progtool/lecturas')) if f.endswith('.json')}
FIELDS = ['t', 'corto', 'casa', 'temas', 'temas_lista', 'trata', 'clave', 'aprender', 'ej', 'main', 'comp', 'alt', 'optr', 'control', 'requiere', 'lee_tramos']

for nid, n in NEW.items():
    body = REPARTO.get('nuevas', {}).get(nid)
    if body is None:
        report['contenido'].append(f'`{nid}`: sin contenido repartido todavía (falta en reparto.json)')
        body = {}
    CAT[nid] = OrderedDict([('id', nid), ('t', n['t'])] + [(k, v) for k, v in body.items() if k not in ('id', 't', 'main')] + [('main', n['main'])])
# What the retired readings brought to the pieces that stay. «quitar» lists current values; «agregar» what comes in.
# In a list, the new items take the place of the removed ones (or go at the end). In a text field, a removed value
# empties the field and each added item is a sentence that goes at the end; in «temas», which is one list of topics,
# an item in lowercase is one more topic of that list.
for eid in sorted(set(REPARTO.get('agregar', {})) | set(REPARTO.get('quitar', {}))):
    add, rem = REPARTO.get('agregar', {}).get(eid, {}), REPARTO.get('quitar', {}).get(eid, {})
    for k in list(add) + [k for k in rem if k not in add]:
        cur, new, gone = CAT[eid].get(k), add.get(k, []), rem.get(k, [])
        if isinstance(cur, str) or (cur is None and k in ('temas', 'trata', 'ej')):
            if cur in gone: cur = None
            for x in new:
                if not cur: cur = x
                elif k == 'temas' and x[:1].islower(): cur = cur.rstrip('.') + ', ' + x.rstrip('.') + '.'
                else: cur = cur + ' ' + x
            if cur: CAT[eid][k] = cur
            else: CAT[eid].pop(k, None)
            continue
        cur = list(cur or [])
        missing = [x for x in gone if x not in cur]
        if missing: report['contenido'].append(f'`{eid}.{k}`: «quitar» nombra {len(missing)} valor(es) que la lectura no tiene')
        at = min([cur.index(x) for x in gone if x in cur], default=len(cur))
        keep = [x for x in cur if x not in gone]
        at -= sum(1 for x in cur[:at] if x in gone)
        CAT[eid][k] = keep[:at] + [x for x in new if x not in keep] + keep[at:]

# Folland §5.4 stays in «Después de MIRA»
CAT['distribuciones-y-fourier']['main'] = [r for r in CAT['distribuciones-y-fourier']['main'] if not r.get('first', '').startswith('^5\\.4')]

for L, items in D['requiere'].items():
    out = []
    for it in items:
        why = None
        for src in it['por']:
            m = re.search(r' → (.+)$', src) or re.search(r' \((.+)\)$', src)
            if m and not m.group(1).startswith('unidad'): why = m.group(1)
        out.append(ref_obj(it['a'], it['w'], why))
    CAT[L]['requiere'] = out
for L, c in D['casas'].items():
    CAT[L]['casa'] = c
for L, lt in D['lee_tramos'].items():
    CAT[L]['lee_tramos'] = lt

retired = {}
for old, pieces in SPLIT.items():
    retired[old] = pieces
    CAT.pop(old, None)
    p = os.path.join('progtool/lecturas', old + '.json')
    if os.path.exists(p): os.remove(p)
prev = json.load(open('progtool/lecturas_retiradas.json')) if os.path.exists('progtool/lecturas_retiradas.json') else {}
prev.update(retired)
dump(OrderedDict(sorted(prev.items())), 'progtool/lecturas_retiradas.json')

for L, d in CAT.items():
    if 'casa' not in d: report['casas'].append(f'`{L}` no tiene casa')
    ordered = OrderedDict([('id', L)] + [(k, d[k]) for k in FIELDS if k in d] + [(k, v) for k, v in d.items() if k not in FIELDS and k != 'id'])
    dump(ordered, os.path.join('progtool/lecturas', L + '.json'))

# ---------- 2. the routes ----------
UNIT_KEEP = ['opt', 'nota', 'uses', 'obj', 'carrera', 'trata', 'primera_vuelta']


def cell_units(t, pid):
    """The readings a phase cell names: «Unidades 3–5», «Unidad 1 (y 0, opcional)»."""
    nums = []
    m = re.search(r'Unidad(?:es)?\s+([^()]*)', t or '')
    if m:
        for a, b in re.findall(r'(\d+)(?:\s*–\s*(\d+))?', m.group(1)):
            nums += [str(k) for k in range(int(a), int(b or a) + 1)]
    par = re.search(r'\((.*)\)', t or '')
    if par:
        for a, b in re.findall(r'(\d+)(?:\s*–\s*(\d+))?', par.group(1)):
            nums += [str(k) for k in range(int(a), int(b or a) + 1)]
    out = []
    for n in nums:
        if (pid, n) in ul:
            L = ul[(pid, n)]
            pieces = ['cuerpos-y-galois-artin', 'galois-abstracto'] if (pid, L) == ('aritmetica', 'galois-stewart') else SPLIT.get(L, [L])
            for x in pieces:
                if x not in out: out.append(x)
    return out


for f in sorted(glob.glob('progtool/programs/*.json')):
    if os.path.basename(f).startswith('_'): continue
    s = json.load(open(f), object_pairs_hook=OrderedDict)
    pid = s['id']; old = P[pid]
    units = []
    for u in sorted(s['units'], key=lambda u: int(u['n'])):
        L = u['lectura']
        pieces = SPLIT.get(L, [L])
        if pid == 'aritmetica' and L == 'galois-stewart':
            pieces = ['cuerpos-y-galois-artin', 'galois-abstracto']
            report['notas'].append('Aritmética, unidad 2 (Stewart): queda como «Cuerpos y teoría de Galois» (la versión principal, con la nota y el uso de la unidad vieja, que hablan de Stewart y hay que reescribir) y «Teoría de Galois para cuerpos abstractos»; Stewart pasa a «vale igual» de la materia')
        for i, x in enumerate(pieces):
            nu = OrderedDict([('lectura', x)])
            for k in UNIT_KEEP:
                if k not in u: continue
                if k == 'opt':
                    if u['opt']: nu['opt'] = True
                    continue
                if i > 0 and k in ('nota', 'uses', 'obj', 'carrera', 'trata', 'primera_vuelta'): continue  # the unit's own words and its first pass stay with the first piece
                if k == 'primera_vuelta':
                    pv = u['primera_vuelta']
                    nu['primera_vuelta'] = {'lectura': ul[(pv['p'], pv['n'])]} if 'n' in pv else pv
                    continue
                nu[k] = u[k]
            units.append(nu)
        if len(pieces) > 1:
            report['unidades partidas'].append(f'{s["tag"]}, unidad {u["n"]} ({L}) → {", ".join(pieces)}: la nota, el uso y la primera vuelta quedan en la primera pieza')
    s['units'] = units
    nx = s.get('next') or {}
    for r, orow in zip([r for r in nx.get('rows', []) if isinstance(r, dict)], old.get('next', {}).get('rows', [])):
        req, seen = [], {}
        def add(key, w):
            if key in seen:
                o = seen[key]
                if W[w] > W[o['w']]: o['w'] = w
                return
            o = ref_obj(key, w); seen[key] = o; req.append(o)
        for n in orow.get('nu', []):
            for k in ref_targets(ul[(pid, n)]): add(k, 'fuerte')
        for e in r.get('ext', []):
            if e.get('n') is not None:
                L = ul[(e['p'], e['n'])]
                over = D['referencias_de_tramos'].get(pid, {}).get(L)
                for k in (['l:' + x for x in over] if over else ref_targets(L)): add(k, e['w'])
            else:
                add('t:' + row_id[(e['p'], e['meta'])], e['w'])
        r.pop('ext', None)
        if req: r['requiere'] = req
    for lane in (s.get('phases') or {}).get('lanes', []):
        for c in lane.get('cells', []):
            if c:
                ls = cell_units(c.get('t'), pid)
                if ls: c['l'] = ls
                elif re.search(r'Unidad', c.get('t', '')): report['fases'].append(f'{s["tag"]}: la celda «{c["t"]}» no se pudo leer')
    if D['orden'].get(pid):
        s['orden'] = D['orden'][pid]
    dump(s, f)

# ---------- 3. the subjects ----------
base = json.load(open('progtool/base.json'), object_pairs_hook=OrderedDict)
notes = {m['id']: m.get('nota', '') for m in base['materias']}
notes.update({  # the six new subjects (shared readings of the degree that had no home)
    'fourier': 'Series de Fourier en el círculo y transformada de Fourier en ℝ con funciones Riemann integrables: núcleos de Fejér y Poisson, convergencia en media cuadrática y fórmula de Plancherel.',
    'formas-rn': 'Variedades con borde en ℝⁿ, formas diferenciales, integración y el teorema de Stokes generalizado: el puente entre el cálculo en ℝⁿ y las variedades diferenciables.',
    'edo': 'Ecuaciones diferenciales ordinarias como sistemas dinámicos: sistemas lineales con la exponencial de una matriz, existencia y unicidad, linealización y estabilidad.',
    'teoria-conjuntos': 'Los axiomas de Zermelo–Fraenkel, ordinales y cardinales con inducción y recursión transfinitas, el axioma de elección y la aritmética cardinal, y filtros y ultrafiltros.',
    'logica-primer-orden': 'La lógica de primer orden como objeto matemático: lenguajes, estructuras y un cálculo de demostraciones, con los teoremas de completitud, compacidad y Löwenheim–Skolem.',
    'probabilidad-elemental': 'La probabilidad sin teoría de la medida: conteo, probabilidad condicional, variables aleatorias y sus distribuciones, esperanza y distribuciones conjuntas.'})
mats = []
for m in D['materias']:
    o = OrderedDict([('id', m['id']), ('t', m['t']), ('area', m['area']), ('nivel', m['nivel']), ('etapa', m['etapa']), ('varia', m['varia'])])
    if notes.get(m['id']): o['nota'] = notes[m['id']]
    else: report['materias'].append(f'`{m["id"]}`: materia nueva, sin nota todavía')
    o['camino'] = m['camino']
    old = next((b for b in base['materias'] if b['id'] == m['id']), {})
    if old.get('primero'): o['primero'] = old['primero']  # «tramos»: the goal's tramos come before the readings that build on them
    for k in ('primera_vuelta', 'opcionales', 'alternativas'):
        if m[k]: o[k] = m[k]
    mats.append(o)
out = OrderedDict((k, v) for k, v in base.items() if k != 'materias')
out['materias'] = mats
dump(out, 'progtool/materias.json')
os.remove('progtool/base.json')

# ---------- 4. the report ----------
lines = ['# Informe de la migración del modelo v3', '',
         'Lo escribe `progtool/v3/migrar.py`: lo que la migración no pudo resolver sola, para revisar a mano.', '']
for k, v in report.items():
    lines += [f'## {k[:1].upper() + k[1:]}', ''] + [f'- {x}' for x in v] + ['']
open('progtool/v3/informe-migracion.md', 'w').write('\n'.join(lines))
print('lecturas:', len(CAT), '| retiradas:', len(retired), '| informe:', {k: len(v) for k, v in report.items()})
