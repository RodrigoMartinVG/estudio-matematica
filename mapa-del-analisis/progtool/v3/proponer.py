"""Draft of progtool/v3/decisiones.json (paso 2 del diseño v3), from today's data plus the hand decisions below.
Run from mapa-del-analisis/. Writes progtool/v3/decisiones.json and prints the tables for DECISIONES-V3.md."""
import json, os, sys, copy
from collections import defaultdict, OrderedDict

B = json.load(open('.build/programs.json')); P = {p['id']: p for p in B['programs']}
CAT = {f[:-5]: json.load(open('progtool/lecturas/' + f)) for f in os.listdir('progtool/lecturas') if f.endswith('.json')}
BASE = json.load(open('progtool/base.json'))
ul = {(p['id'], u['n']): u['lectura'] for p in P.values() for u in p['units']}
tag = {p['id']: p['tag'] for p in P.values()}

def spec(L, i): return copy.deepcopy(CAT[L]['main'][i])

# ---------- 5.1: overlaps. Old reading -> the pieces that replace it (a reference to the old one goes to all of them,
# which keeps the same pages, unless REF_MAP says otherwise) ----------
SPLIT = OrderedDict([
    ('algebra-lineal-ii', ['autovalores-y-producto-interno', 'operadores-espacios-complejos', 'multilineal-y-determinantes']),
    ('algebra-multilineal', ['multilineal-y-determinantes', 'formas-bilineales-y-tensores']),
    ('cuerpos-trascendencia-galois', ['cuerpos-y-galois-artin', 'trascendencia']),
    ('anillos-modulos-grupos-abelianos', ['anillos-factorizacion-polinomios', 'modulos-sobre-un-anillo']),
    ('modulos', ['modulos-sobre-un-anillo', 'exactas-nakayama-tensor']),
    ('categorias-y-tensores', ['categorias-primera-vuelta', 'anillos-modulos-tensor-aluffi']),
    ('distribuciones-y-espectral', ['distribuciones-y-fourier', 'espectral-acotados']),
    ('fourier-primera-vuelta', ['fourier-basico']),
])
NEW = OrderedDict([
    ('operadores-espacios-complejos', {'t': 'Operadores en espacios vectoriales complejos', 'de': ['algebra-lineal-ii'],
        'main': [{'book': 'ladr', 'first': '^Operators on Complex Vector Spaces$',
                  'label': 'Cap. 8 Operators on Complex Vector Spaces: autovectores generalizados, operadores nilpotentes y forma de Jordan'}]}),
    ('multilineal-y-determinantes', {'t': 'Álgebra multilineal y determinantes', 'de': ['algebra-lineal-ii', 'algebra-multilineal'],
        'main': [spec('algebra-multilineal', 0)]}),
    ('formas-bilineales-y-tensores', {'t': 'Formas bilineales, métricas y producto tensorial', 'de': ['algebra-multilineal'],
        'main': [spec('algebra-multilineal', 1), spec('algebra-multilineal', 2)]}),
    ('trascendencia', {'t': 'Independencia algebraica y grado de trascendencia', 'de': ['cuerpos-trascendencia-galois'],
        'main': [spec('cuerpos-trascendencia-galois', 1)]}),
    ('modulos-sobre-un-anillo', {'t': 'Módulos sobre un anillo', 'de': ['modulos', 'anillos-modulos-grupos-abelianos'],
        'main': [spec('modulos', 0)]}),
    ('exactas-nakayama-tensor', {'t': 'Sucesiones exactas, lema de Nakayama y producto tensorial', 'de': ['modulos'],
        'main': [spec('modulos', 1)]}),
    ('anillos-modulos-tensor-aluffi', {'t': 'Anillos, módulos y álgebra lineal con Aluffi', 'de': ['categorias-y-tensores'],
        'main': [spec('categorias-y-tensores', 1), spec('categorias-y-tensores', 2)]}),
    ('galois-abstracto', {'t': 'Teoría de Galois para cuerpos abstractos y cuerpos ciclotómicos', 'de': [],
        'main': [{'book': 'stewart_galois', 'first': '^17\\.4 Normality', 'last': '^17\\.6 Galois Theory for Abstract',
                  'label': '§§17.4–17.6: normalidad, separabilidad y el morfismo de Frobenius, y la teoría de Galois para cuerpos abstractos'},
                 {'book': 'stewart_galois', 'first': '^21\\.5 Cyclotomic', 'last': '^21\\.6 Galois Group',
                  'label': '§§21.5–21.6: polinomios ciclotómicos y el grupo de Galois de ℚ(ζₙ)'}]}),
    ('espectral-acotados', {'t': 'Teoría espectral de operadores autoadjuntos acotados', 'de': ['distribuciones-y-espectral'],
        'main': [spec('distribuciones-y-espectral', 3)]}),
])
# What an old reading asked for goes to the piece that needs it (the later pieces get it through INTRA).
SOURCE_TO = {'algebra-lineal-ii': ['autovalores-y-producto-interno'],
             'algebra-multilineal': ['multilineal-y-determinantes'],
             'cuerpos-trascendencia-galois': ['cuerpos-y-galois-artin'],
             'anillos-modulos-grupos-abelianos': ['anillos-factorizacion-polinomios'],
             'modulos': ['modulos-sobre-un-anillo'],
             'categorias-y-tensores': ['anillos-modulos-tensor-aluffi'],
             'distribuciones-y-espectral': ['distribuciones-y-fourier'],
             'fourier-primera-vuelta': ['fourier-basico']}
# Pieces that come from one old reading keep the book's order: the later one needs the earlier one.
INTRA = [('operadores-espacios-complejos', 'autovalores-y-producto-interno'),
         ('multilineal-y-determinantes', 'operadores-espacios-complejos'),
         ('formas-bilineales-y-tensores', 'multilineal-y-determinantes'),
         ('trascendencia', 'cuerpos-y-galois-artin'),
         ('modulos-sobre-un-anillo', 'anillos-factorizacion-polinomios'),
         ('exactas-nakayama-tensor', 'modulos-sobre-un-anillo'),
         ('anillos-modulos-tensor-aluffi', 'categorias-primera-vuelta')]

def mapped(L):
    return SPLIT.get(L, [L])

# A reference to an old reading goes to all its pieces (same pages), except where only one piece is what is used.
REF_SPLIT = {'distribuciones-y-espectral': ['distribuciones-y-fourier']}  # Evans and the others use the distributions; Álgebras de operadores, see referencias_de_tramos

def targets(target, owner):
    if not target.startswith('l:'): return [target]
    out = []
    for t in REF_SPLIT.get(target[2:], mapped(target[2:])):
        out += ['l:' + x for x in (REDIRECT.get(t, [t]) if t != owner else [t])]
    return out

# ---------- 5.4: the 81 internal `pre`, keyed (route, unit, pre). Default: the piece uses it (fuerte). ----------
VERDICT = {}   # (route, n, m) -> ('fuerte'|'puntual'|'opt'|'orden', reason)
# ---------- pre_ext overrides, keyed (route, unit, target lectura or tramo) ----------
EXT = {}       # -> None (drop) or list of (target, weight, reason)
EXTRA_REQ = defaultdict(list)  # lectura -> [(target, weight, reason)]
DROP_REQ = {}
REDIRECT = {}  # lectura -> [lecturas]: a reference to it goes to these instead  # (lectura, target) -> reason: a requirement that a shared reading's union must not keep

def load_verdicts(path):
    if os.path.exists(path):
        exec(open(path).read(), globals())

load_verdicts(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'veredictos.py'))

# ---------- requirements of every piece ----------
req = defaultdict(dict)  # lectura -> {target: (weight, [sources])}
order = defaultdict(list)  # route -> [(before, after, reason)]
log = []
W = {'fuerte': 3, 'puntual': 2, 'opt': 1}

def add(L, target, w, src):
    for Lx in SOURCE_TO.get(L, [L]):
        for key in targets(target, Lx):
            if key == 'l:' + Lx: continue
            if (Lx, key) in DROP_REQ: continue
            old = req[Lx].get(key)
            if old is None or W[w] > W[old[0]]:
                req[Lx][key] = (w, (old[1] if old else []) + [src])
            else:
                old[1].append(src)

for p in P.values():
    for u in p['units']:
        L = u['lectura']
        for m in u.get('pre', []):
            tgt = ul[(p['id'], m)]
            v = VERDICT.get((p['id'], u['n'], m), ('fuerte', ''))
            src = f"{tag[p['id']]}: unidad {u['n']} pide la {m}"
            if isinstance(v, list):
                for t2, w2, why in v: add(L, t2, w2, src + f" → {why}")
            elif v[0] == 'orden':
                for Lx in SOURCE_TO.get(L, [L]):
                    for t in SOURCE_TO.get(tgt, [tgt]): order[p['id']].append((t, Lx, v[1]))
            else:
                add(L, 'l:' + tgt, v[0], src + (f" ({v[1]})" if v[1] else ''))
        for e in u.get('pre_ext', []):
            if e.get('n') is not None: tgt = 'l:' + ul[(e['p'], e['n'])]
            else: tgt = 't:' + next(r['id'] for r in P[e['p']]['next']['rows'] if r['num'] == e['meta'])
            src = f"{tag[p['id']]}: unidad {u['n']} pide {tag[e['p']]} {e.get('n') or e.get('meta')}"
            key = (p['id'], u['n'], tgt)
            if key in EXT:
                for t2, w2, why in (EXT[key] or []):
                    add(L, t2, w2, src + f" → {why}")
                if EXT[key] is None: log.append(f"se quita: {src} ({tgt})")
                continue
            add(L, tgt, e['w'], src)
for (a, b) in INTRA:
    add(a, 'l:' + b, 'fuerte', 'orden del libro: la pieza sigue a la anterior')
for L, items in EXTRA_REQ.items():
    for t, w, why in items:
        add(L, t, w, why)

for old in SPLIT:  # an old reading never keeps requirements of its own
    req.pop(old, None)

out = {'version': 1, 'nota': 'Propuesta del paso 2 del diseño v3 (DISENO-MODELO-V3.md); la revisa el usuario antes de migrar.',
       'retiradas': SPLIT, 'nuevas': NEW, 'referencias_por_defecto': REF_SPLIT,
       'requiere': {L: [{'a': k, 'w': w, 'por': srcs} for k, (w, srcs) in sorted(v.items())] for L, v in sorted(req.items())},
       'orden': {r: [{'antes': a, 'despues': b, 'por': why} for a, b, why in v] for r, v in order.items()}}
os.makedirs('progtool/v3', exist_ok=True)
json.dump(out, open('progtool/v3/decisiones.json', 'w'), ensure_ascii=False, indent=1)
print('lecturas con requisitos:', len(out['requiere']), '| orden:', sum(len(v) for v in out['orden'].values()))
for l in log: print(l)
