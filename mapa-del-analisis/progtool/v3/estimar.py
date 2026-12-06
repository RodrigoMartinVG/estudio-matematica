"""Estimate of each route's from-scratch cost with the proposed decisions (progtool/v3/decisiones.json), against the
baseline (linea-base/linea-base.json). Same rules as the generator: fuerte references are followed; a goal tramo brings
the earlier tramos of its book; pages count once. «Lenguaje y demostración» is left out of both (the single rule of
the design: it counts only if the person says they do not write proofs yet). Run from mapa-del-analisis/."""
import json, re, sys, math
sys.path.insert(0, 'progtool')
import books

RATE = {"guiada": 2.5, "estandar": 1.5, "densa": 1.0}
D = json.load(open('progtool/v3/decisiones.json'))
LB = json.load(open('linea-base/linea-base.json'))
B = json.load(open('.build/programs.json')); P = {p['id']: p for p in B['programs']}
SPLIT, NEW = D['retiradas'], D['nuevas']
REDIRECT = {'galois-stewart': ['cuerpos-y-galois-artin', 'galois-abstracto']}
UNIT0 = 'lenguaje-y-demostracion'

def rate(bk): return 1 / RATE.get(books.BOOKS[bk].get('exigencia') or 'estandar', 1.5)

# pages of every piece, as {(book, page): hours}
pages = {}
for k, (bk, a, b) in LB['rangos'].items():
    m = re.match(r'l:([^|]+)\|main\|', k)
    if m and a: pages.setdefault('l:' + m.group(1), {}).update({(bk, i): rate(bk) for i in range(a, b + 1)})
    elif k.startswith('t:') and '|' not in k and a: pages['t:' + k[2:]] = {(bk, i): rate(bk) for i in range(a, b + 1)}
for nid, n in NEW.items():
    d = {}
    for r in n['main']:
        x = books.resolve(dict(r, label=r['label'])); d.update({(r['book'], i): rate(r['book']) for i in range(x['a'], x['b'] + 1)})
    pages['l:' + nid] = d
f54 = books.resolve({'book': 'folland', 'first': r'^5\.4\s', 'label': '5.4'})
for i in range(f54['a'], f54['b'] + 1): pages['l:distribuciones-y-fourier'].pop(('folland', i), None)

req = {('l:' + L): [x['a'] for x in v if x['w'] == 'fuerte'] for L, v in D['requiere'].items()}

def lect_targets(L):
    out = []
    for x in D['referencias_por_defecto'].get(L, SPLIT.get(L, [L])): out += REDIRECT.get(x, [x])
    return ['l:' + x for x in out]

# tramos: their own route's units they name (nu), fuerte ext, and the earlier tramos of the book
treq, rows_of = {}, {}
ul = {(p['id'], u['n']): u['lectura'] for p in P.values() for u in p['units']}
for p in P.values():
    rows = (p.get('next') or {}).get('rows', [])
    for j, r in enumerate(rows):
        t = 't:' + r['id']; rq = []
        for n in r.get('nu', []): rq += lect_targets(ul[(p['id'], n)])
        for e in r.get('ext', []):
            if e['w'] != 'fuerte': continue
            if e.get('n') is not None:
                L = ul[(e['p'], e['n'])]
                over = D['referencias_de_tramos'].get(p['id'], {}).get(L)
                rq += ['l:' + x for x in over] if over else lect_targets(L)
            else:
                rq.append('t:' + next(x['id'] for x in P[e['p']]['next']['rows'] if x['num'] == e['meta']))
        rq += ['t:' + rows[k]['id'] for k in range(j) if rows[k]['book'] == r['book']]
        treq[t] = rq

def closure(start):
    seen, todo = set(), list(start)
    while todo:
        x = todo.pop()
        if x in seen: continue
        seen.add(x)
        todo += req.get(x, []) if x.startswith('l:') else treq.get(x, [])
    seen.discard('l:' + UNIT0)
    return seen

def cost(ids):
    m = {}
    for x in ids: m.update(pages.get(x, {}))
    return len(m), round(math.fsum(sorted(m.values())))

rows = []
for pid, p in sorted(P.items(), key=lambda kv: kv[1]['order']):
    own = []
    for u in p['units']:
        if u.get('opt'): continue
        # Aritmética reads the main version of Galois and the new piece; Stewart stays as «vale igual» of the subject
        pieces = ['cuerpos-y-galois-artin', 'galois-abstracto'] if (pid, u['lectura']) == ('aritmetica', 'galois-stewart') else SPLIT.get(u['lectura'], [u['lectura']])
        own += ['l:' + x for x in pieces]
    own += ['t:' + r['id'] for r in (p.get('next') or {}).get('rows', [])]
    new = closure(own)
    old_ids = {'l:' + x for x in LB['rutas'][pid]['desde_cero']['lecturas']} | {'t:' + x for x in LB['rutas'][pid]['desde_cero']['tramos']}
    old_ids.discard('l:' + UNIT0)
    po, ho = cost(old_ids); pn, hn = cost(new)
    def pg(ids):
        m = set()
        for x in ids: m |= set(pages.get(x, {}))
        return m
    po_set, pn_set = pg(old_ids), pg(new)
    gone = sorted(x[2:] for x in old_ids if x.startswith('l:') and pages.get(x) and not (set(pages[x]) & pn_set))
    came = sorted(x[2:] for x in new if x.startswith('l:') and pages.get(x) and not (set(pages[x]) & po_set))
    rows.append((pid, p['tag'], po, ho, pn, hn, gone, came))
json.dump(rows, open(sys.argv[1] if len(sys.argv) > 1 else '/dev/null', 'w'), ensure_ascii=False)
for pid, tg, po, ho, pn, hn, gone, came in rows:
    if (po, ho) != (pn, hn) or gone or came:
        print(f"{tg:28s} {po:5d} pág. {ho:5d} h → {pn:5d} pág. {hn:5d} h  ({pn - po:+d} pág., {hn - ho:+d} h)  sale: {', '.join(gone) or '—'}  entra: {', '.join(came) or '—'}")
print('rutas sin cambios:', sum(1 for r in rows if (r[2], r[3]) == (r[4], r[5]) and not r[6] and not r[7]))
