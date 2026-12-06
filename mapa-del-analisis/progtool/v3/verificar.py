"""Verifica la migración del modelo v3 leyendo SOLO el formato nuevo (progtool/lecturas, progtool/programs,
progtool/materias.json): calcula el costo desde cero de cada ruta con las reglas del diseño y lo compara con la
estimación aprobada en el paso 2 (progtool/v3/estimacion.json, corregida en el paso 3).

Reglas: una pieza pide lo fuerte de su `requiere`; un tramo pide además los tramos anteriores de su libro; las páginas
cuentan una vez; «Lenguaje y demostración» no se cuenta (la regla única del diseño). Uso, desde mapa-del-analisis/:

    python3 progtool/v3/verificar.py
"""
import glob, json, math, os, re, sys
sys.path.insert(0, 'progtool')
import books

RATE = {"guiada": 2.5, "estandar": 1.5, "densa": 1.0}
UNIT0 = 'lenguaje-y-demostracion'
CAT = {f[:-5]: json.load(open('progtool/lecturas/' + f)) for f in os.listdir('progtool/lecturas') if f.endswith('.json')}
SPECS = {}
for f in glob.glob('progtool/programs/*.json'):
    if not os.path.basename(f).startswith('_'):
        s = json.load(open(f)); SPECS[s['id']] = s
problems = []

def rate(bk): return 1 / RATE.get(books.BOOKS[bk].get('exigencia') or 'estandar', 1.5)

pages, req = {}, {}
for L, d in CAT.items():
    m = {}
    for r in d.get('main', []):
        if r.get('book') in books.BOOKS:
            x = books.resolve(dict(r, label=r.get('label', '')))
            m.update({(r['book'], i): rate(r['book']) for i in range(x['a'], x['b'] + 1)})
    pages['l:' + L] = m
    req['l:' + L] = [('l:' + o['l']) if 'l' in o else ('t:' + o['t']) for o in d.get('requiere', []) if o['w'] == 'fuerte']
    for o in d.get('requiere', []):
        if 'l' in o and o['l'] not in CAT: problems.append(f'{L} pide la lectura {o["l"]}, que no existe')
rows_all = {}
for pid, s in SPECS.items():
    nx = s.get('next') or {}
    rows = [r for r in nx.get('rows', []) if isinstance(r, dict)]
    for j, r in enumerate(rows):
        bk = r.get('book', nx.get('book')); t = 't:' + r['id']; rows_all[t] = pid
        if bk in books.BOOKS and r.get('first'):
            x = books.resolve(dict(r, book=bk, label=r['num']))
            pages[t] = {(bk, i): rate(bk) for i in range(x['a'], x['b'] + 1)}
        req[t] = [('l:' + o['l']) if 'l' in o else ('t:' + o['t']) for o in r.get('requiere', []) if o['w'] == 'fuerte']
        req[t] += ['t:' + rows[k]['id'] for k in range(j) if rows[k].get('book', nx.get('book')) == bk]
for k, v in req.items():
    for x in v:
        if x not in pages and x[2:] not in CAT: problems.append(f'{k} pide {x}, que no existe')

def closure(start):
    seen, todo = set(), list(start)
    while todo:
        x = todo.pop()
        if x in seen: continue
        seen.add(x); todo += req.get(x, [])
    seen.discard('l:' + UNIT0)
    return seen

def cost(ids):
    m = {}
    for x in ids: m.update(pages.get(x, {}))
    return len(m), round(math.fsum(sorted(m.values())))

est = {r[0]: (r[4], r[5]) for r in json.load(open('progtool/v3/estimacion.json'))}
diff = 0
for pid, s in sorted(SPECS.items(), key=lambda kv: kv[1]['order']):
    own = ['l:' + u['lectura'] for u in s['units'] if not u.get('opt')] + ['t:' + r['id'] for r in (s.get('next') or {}).get('rows', []) if isinstance(r, dict)]
    got = cost(closure(own))
    if got != est[pid]:
        diff += 1
        print(f"{s['tag']}: la migración da {got[0]} pág. y {got[1]} h; la estimación decía {est[pid][0]} y {est[pid][1]}")
M = json.load(open('progtool/materias.json'))
for m in M['materias']:
    for L in m['camino']['lecturas'] + m.get('primera_vuelta', []) + m.get('opcionales', []) + [x for a in m.get('alternativas', []) for x in a.get('lecturas', [])]:
        if L not in CAT: problems.append(f'la materia {m["id"]} nombra {L}, que no existe')
    for t in m['camino']['tramos'] + [x for a in m.get('alternativas', []) for x in a.get('tramos', [])]:
        if 't:' + t not in rows_all: problems.append(f'la materia {m["id"]} nombra el tramo {t}, que no existe')
mids = {m['id'] for m in M['materias']}
for L, d in CAT.items():
    c = d.get('casa', '')
    if not c: problems.append(f'{L} no tiene casa')
    elif c.startswith('ruta:') and not any(u['lectura'] == L for u in SPECS[c[5:]]['units']): problems.append(f'{L} tiene casa en {c[5:]}, pero no está entre sus unidades')
    for t in (d.get('lee_tramos') or {}).get('tramos', []):
        if 't:' + t not in rows_all: problems.append(f'{L} dice leer el tramo {t}, que no existe')
# symbolic links in the texts
TOK = re.compile(r'\[\[([lmtr]):([^\]|]+)(?:\|[^\]]*)?\]\]')
ntok = 0
for f in glob.glob('progtool/programs/*.json') + glob.glob('progtool/lecturas/*.json'):
    for k, v in TOK.findall(open(f).read()):
        ntok += 1
        ok = (k == 'l' and v in CAT) or (k == 'm' and v in mids) or (k == 't' and 't:' + v in rows_all) or (k == 'r' and v in SPECS)
        if not ok: problems.append(f'{os.path.basename(f)}: el enlace [[{k}:{v}]] no apunta a nada')
for p in problems: print('problema:', p)
print(f'rutas que no coinciden con la estimación: {diff}; enlaces en los textos: {ntok}; problemas: {len(problems)}')
sys.exit(1 if diff or problems else 0)
