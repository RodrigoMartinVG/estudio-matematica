"""Migración del modelo v3, textos: las menciones «Ruta, unidad N» y «unidad N» pasan a enlaces simbólicos
(`[[l:<lectura>]]`, o `[[m:<materia>]]` cuando un rango es una materia entera). Corre después de migrar.py, desde
mapa-del-analisis/, con el índice viejo en .build/programs-v2.json:

    python3 progtool/v3/textos.py

- Cada mención va a la lectura que nombraba. Si esa lectura se partió, va a la pieza que nombran las palabras que
  siguen («el lema de Nakayama»), o a todas sus piezas («A y B») si no queda claro.
- Un rango que es el camino de una materia, o la unión de varios, pasa a esas materias.
- El artículo que precedía a «unidad» («la unidad 4», «de la unidad 4») se lleva con la mención.
- Las celdas de las fases no se tocan: la página las rotula con sus lecturas (`l`).
- Lo que no se puede resolver solo, o conviene revisar, va a progtool/v3/informe-textos.md.
"""
import glob, json, os, re
from collections import Counter, defaultdict

OLD = json.load(open('.build/programs-v2.json')); P = {p['id']: p for p in OLD['programs']}
D = json.load(open('progtool/v3/decisiones.json'))
SPLIT = D['retiradas']
MATS = json.load(open('progtool/materias.json'))['materias']
CAMINO = {frozenset(m['camino']['lecturas']): m['id'] for m in MATS if m['camino']['lecturas'] and not m['camino']['tramos']}
TAG = {p['tag']: p['id'] for p in P.values()}
TAGS = "|".join(sorted(map(re.escape, TAG), key=len, reverse=True))
NUMS = r"([0-9]+(?:\s*(?:–|-|,|\by\b)\s*[0-9]+)*)"
CROSS = re.compile(r"\b(?:(?:la|las|La|Las)\s+)?(" + TAGS + r"),\s*unidad(?:es)?\s+" + NUMS)
OWN = re.compile(r"\b(?:(?:la|las|La|Las)\s+)?[Uu]nidad(?:es)?\s+" + NUMS)
NOT_OWN = re.compile(r"\s+(de|del)\s+(la ruta|las rutas|esa ruta|cualquier|otra|\*?Camino|la carrera|MIRA|\*MIRA|geometr|topolog|" + TAGS + r")\b")
ul = {(p['id'], u['n']): u['lectura'] for p in P.values() for u in p['units']}
hosts = defaultdict(set)
for p in P.values():
    for u in p['units']: hosts[u['lectura']].add(p['id'])
SKIP = {'first', 'last', 'book', 'book_name', 'id', 'scope', 'url', 'lectura', 'l', 'requiere', 'lee_tramos', 'casa', 'main',
        'control', 'phases', 'orden', 'sol', 'primera_vuelta'}
stats, report = Counter(), defaultdict(list)
# When a mention of a split unit says what it uses, the words right after it choose the piece.
PIECE_WORDS = {
    'modulos-sobre-un-anillo': r'Artin|presentaci|estructura|dominio principal|libres?\b|canónica|Smith|matrices sobre|grupos abelianos',
    'exactas-nakayama-tensor': r'Nakayama|tensor|exact|plano|Atiyah|extensión de escalares',
    'autovalores-y-producto-interno': r'producto interno|espectral|autoadjunt|normal(?:es)?\b|Gram|singular|unitari|ortogonal|ortonormal|autovalor|diagonaliz|Riesz|adjunt',
    'operadores-espacios-complejos': r'Jordan|generalizad|nilpotente|Cayley',
    'multilineal-y-determinantes': r'determinante|multilineal|alternad|exterior|cuña',
    'formas-bilineales-y-tensores': r'Roman|métric|bilineal|cuadrátic|simplécti|Sylvester|signatura',
    'cuerpos-y-galois-artin': r'Galois|separab|ciclotómic|cuerpos? finitos?|descomposición|extensi',
    'trascendencia': r'trascend|algebraicamente independ',
    'anillos-factorizacion-polinomios': r'factoriz|ideal|polinom|anillos? de|euclíde|DFU|principal',
    'categorias-primera-vuelta': r'categor|functor|funtor|Yoneda|adjunt|universal|Aluffi,? (?:cap\. )?I\b',
    'anillos-modulos-tensor-aluffi': r'Hom\b|Aluffi,? (?:cap\. )?(?:III|VIII)|álgebra lineal',
    'distribuciones-y-fourier': r'distribuc|Fourier|Sobolev|Schwartz|S′|convoluci|Folland',
    'espectral-acotados': r'espectral|autoadjunt|Kreyszig',
}


def choose(pieces, after, before=''):
    """The one piece the words right after the mention name; if they name none or several, the words right before."""
    for window in (after, before):
        hit = [x for x in pieces if x in PIECE_WORDS and re.search(PIECE_WORDS[x], window)]
        if len(hit) == 1: return hit
    return pieces


def cover(ls):
    """The readings as whole subjects, if they are exactly a union of subjects' paths."""
    rest, out = set(ls), []
    for cam, mid in sorted(CAMINO.items(), key=lambda kv: -len(kv[0])):
        if cam <= rest: out.append(mid); rest -= cam
    return out if not rest and len(out) > 1 else None


def parse(g):
    out = []
    for part in re.split(r",|\by\b", g):
        part = part.strip()
        if re.fullmatch(r"\d+\s*[–-]\s*\d+", part):
            a, z = map(int, re.split(r"\s*[–-]\s*", part)); out += [str(i) for i in range(a, z + 1)]
        elif part.isdigit(): out.append(part)
    return out


def tokens(pid, nums, where, text, span):
    ls = []
    for n in nums:
        L = ul.get((pid, n))
        if L is None:
            report['sin resolver'].append(f'{where}: «{text[span[0]:span[1]]}»: {P[pid]["tag"]} no tiene unidad {n}')
            return None
        pieces = SPLIT.get(L, [L])
        if len(pieces) > 1:
            chosen = choose(pieces, text[span[1]:span[1] + 140], text[max(0, span[0] - 100):span[0]]) if len(nums) == 1 else pieces  # a range is read whole
            report['unidades partidas, elegida por el texto' if len(chosen) == 1 else 'unidades partidas, con todas sus piezas'].append(
                f'{where}: «{text[max(0, span[0] - 40):span[1] + 60]}» → {" y ".join(chosen)}')
            pieces = chosen
        for x in pieces:
            if x not in ls: ls.append(x)
    if len(ls) > 1 and frozenset(ls) in CAMINO:
        stats['materia'] += 1
        return f'[[m:{CAMINO[frozenset(ls)]}]]'
    if len(ls) > 3 and cover(ls):
        stats['materia'] += 1
        ms = [f'[[m:{x}]]' for x in cover(ls)]
        return ', '.join(ms[:-1]) + ' y ' + ms[-1]
    if len(ls) > 3:
        report['listas largas'].append(f'{where}: «{text[span[0]:span[1]]}» → {len(ls)} lecturas')
    toks = [f'[[l:{x}]]' for x in ls]
    return toks[0] if len(toks) == 1 else ', '.join(toks[:-1]) + ' y ' + toks[-1]


def convert(text, pid, where):
    """pid: the route that «unidad N» refers to (None in a reading used by several routes)."""
    def cross(m):
        r = tokens(TAG[m.group(1)], parse(m.group(2)), where, m.string, m.span())
        if r is None: return m.group(0)
        stats['ajena'] += 1
        return r
    text = CROSS.sub(cross, text)
    out, last = [], 0
    for m in OWN.finditer(text):
        if NOT_OWN.match(text, m.end()): continue
        if pid is None:
            report['sin ruta'].append(f'{where}: «{text[max(0, m.start() - 40):m.end() + 40]}»')
            continue
        r = tokens(pid, parse(m.group(1)), where, text, m.span())
        if r is None: continue
        out.append(text[last:m.start()] + r); last = m.end(); stats['propia'] += 1
    text = ''.join(out) + text[last:]
    if re.search(r'\b[Uu]nidad(?:es)?\s+\d', text):
        stats['quedan'] += 1
        report['quedan'].append(f'{where}: «{text[:160]}»')
    return text


def walk(obj, pid, where):
    if isinstance(obj, str):
        return convert(obj, pid, where)
    if isinstance(obj, list):
        return [walk(x, pid, where) for x in obj]
    if isinstance(obj, dict):
        return {k: (v if k in SKIP else walk(v, pid, f'{where}.{k}')) for k, v in obj.items()}
    return obj


for f in sorted(glob.glob('progtool/programs/*.json')):
    if os.path.basename(f).startswith('_'): continue
    s = json.load(open(f))
    s2 = walk(s, s['id'], s['id'])
    if s2 != s:
        with open(f, 'w', encoding='utf-8') as fh:
            json.dump(s2, fh, ensure_ascii=False, indent=1); fh.write('\n')
for f in sorted(glob.glob('progtool/lecturas/*.json')):
    d = json.load(open(f))
    c = d.get('casa', '')
    hs = hosts.get(d['id'], set())
    pid = c[5:] if c.startswith('ruta:') else (next(iter(hs)) if len(hs) == 1 else None)
    d2 = walk(d, pid, 'lectura ' + d['id'])
    if d2 != d:
        with open(f, 'w', encoding='utf-8') as fh:
            json.dump(d2, fh, ensure_ascii=False, indent=1); fh.write('\n')

lines = ['# Informe de la migración de textos del modelo v3', '',
         f'Lo escribe `progtool/v3/textos.py`. Menciones convertidas: {stats["ajena"]} de otras rutas y {stats["propia"]} de la misma ruta, '
         f'{stats["materia"]} de ellas a materias enteras. Textos que todavía nombran «unidad N»: {stats["quedan"]} (las celdas de las fases no se tocan).', '']
for k, v in report.items():
    lines += [f'## {k[:1].upper() + k[1:]} ({len(v)})', ''] + [f'- {x}' for x in v] + ['']
open('progtool/v3/informe-textos.md', 'w').write('\n'.join(lines))
print(dict(stats), {k: len(v) for k, v in report.items()})
