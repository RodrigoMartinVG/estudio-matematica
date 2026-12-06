"""Migración del modelo v3, textos: las menciones «Ruta, unidad N» y «unidad N» pasan a enlaces simbólicos
(`[[l:<lectura>]]`, o `[[m:<materia>]]` cuando un rango es una materia entera). Corre después de migrar.py, desde
mapa-del-analisis/, con el índice viejo en .build/programs-v2.json:

    python3 progtool/v3/textos.py

- Cada mención va a la lectura que nombraba. Si esa lectura se partió (o es Stewart, que pasó a ser la alternativa de
  la materia de Galois), va a las piezas que nombran las palabras de su
  frase, primero las que siguen («unidad 6: el lema de Nakayama») y si no las de antes («el lema de Nakayama (unidad
  6)»), o a todas sus piezas («A y B») si no queda claro.
- Un rango que es el camino de una materia, o la unión de varios, pasa a esas materias.
- El artículo que precedía a «unidad» («la unidad 4», «de la unidad 4») se lleva con la mención.
- En las celdas de las fases se convierte el texto (`m`, `s`); el título (`t`) no, porque la página lo escribe con las
  lecturas de la celda (`l`).
- Lo que no se puede resolver solo, o conviene revisar, va a progtool/v3/informe-textos.md.
"""
import glob, json, os, re
from collections import Counter, defaultdict

OLD = json.load(open('.build/programs-v2.json')); P = {p['id']: p for p in OLD['programs']}
D = json.load(open('progtool/v3/decisiones.json'))
SPLIT = dict(D['retiradas'])
# Stewart, chs. 8–15, is now the alternative of the Galois subject (as in the decisions, REDIRECT): a mention of it goes
# to Artin, or to the abstract piece where characteristic p or cyclotomic fields enter; to Stewart itself only if the
# words name Stewart's full version. Undecided, it goes to the subject's path, Artin.
SPLIT['galois-stewart'] = ['cuerpos-y-galois-artin', 'galois-abstracto']
ALSO = {'galois-stewart': ['galois-stewart']}
UNDECIDED = {'galois-stewart': ['cuerpos-y-galois-artin']}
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
        'control', 'orden', 'sol', 'primera_vuelta'}
SKIP_CELL = {'t', 'k', 'l'}  # in a phase cell, the title is a label that the page writes from its readings (`l`)
stats, report = Counter(), defaultdict(list)
# When a mention of a split unit says what it uses, the words right after it choose the piece.
PIECE_WORDS = {
    'modulos-sobre-un-anillo': r'módulos? sobre|Artin|presentaci|estructura|dominio principal|\bDIP\b|libres?\b|canónica|Smith|matrices sobre|abelian|finitamente generad|noether|diagonalización de matrices enteras',
    'exactas-nakayama-tensor': r'Nakayama|tensor|⊗|exact|plano|Atiyah|extensión de escalares|serpiente',
    'autovalores-y-producto-interno': r'producto (?:interno|escalar|hermitiano)|espectral|autoadjunt|normal(?:es)?\b|Gram|singular|unitari|ortogonal|ortonormal|autovalor|autovector|autoespacio|diagonaliz|triangul|positiv|semidefinid|Riesz|adjuntos?\b|Cauchy–Schwarz|LADR\*?,? [5-7][A-D]\b|LADR\*?,? caps?\. [5-7]\b|Done Right\*?,? caps?\. [5-7]\b',
    'operadores-espacios-complejos': r'Jordan|generalizad|nilpotente|Cayley|traza|LADR\*?,? 8[A-D]\b|cap\. 8 de \*?LADR|LADR\*?,? cap\. 8\b|Done Right\*?,? cap\. 8\b',
    'multilineal-y-determinantes': r'determinante|alternad|Cauchy–Binet|LADR\*?,? 9[A-D]\b|cap\. 9 de \*?LADR|LADR\*?,? cap\. 9\b|Done Right\*?,? cap\. 9\b',
    'formas-bilineales-y-tensores': r'Roman|métric|bilineal|cuadrátic|simplécti|Sylvester|signatura|isotróp|Witt|exterior|Λ|\bSym|⊗|tensor',
    'cuerpos-y-galois-artin': r'Galois|separab|perfect|simétric|cuerpos? finitos?|descomposición|extensi|normal|norma\b|conjugad|primitivo|cuadrátic|clausura algebraica',
    'galois-abstracto': r'insepar|separab|característica p|característica positiva|Frobenius|ciclotómic|ζ|cuerpos? (?:abstract|arbitrari|cualquiera)|clausura normal|derivada formal|Stewart,? (?:cap\. |§§?)(?:17|21)',
    'galois-stewart': r'con Stewart|versión completa|Stewart,? caps?\. (?:[89]|1[0-5])\b',
    'trascendencia': r'trascend|algebraicamente independ|funciones racionales',
    'anillos-factorizacion-polinomios': r'factoriz|ideal|polinom|anillos? de|euclíde|\bDFU\b|ideales? principal|anillos? principal',
    'categorias-primera-vuelta': r'categor|universal|objetos? (?:inicial|final)|coproduct|Aluffi,? (?:cap\. )?I\b|Aluffi,? I\.\d|cap\. I de Aluffi|Chapter 0\*?,? I\.\d',
    'anillos-modulos-tensor-aluffi': r'\bHom\b|Aluffi,? (?:cap\. |§§?)?(?:III|VIII)|álgebra lineal|tensor|⊗|\bSym|∧|exterior|módulo|R-mod|proyectiv|inyectiv|Chapter 0\*?,? VI|\bVI\.\d|\bTor\b|\bExt\b|Ext¹|complejos|serpiente|exact|functor|funtor|adjunc|límites|colímites|Yoneda|representable|transformaciones naturales',
    'distribuciones-y-fourier': r'distribuc|Fourier|Sobolev|Schwartz|S′|convoluci|Folland',
    'espectral-acotados': r'espectral|espectro|autoadjunt|Kreyszig|no acotados',
}
# Against the other pieces of Axler, the tensors, the exterior algebra and the bilinear forms (LADR, 9A) are «multilineal
# y determinantes»; against Roman, they are Roman's.
PIECE_WORDS_IF_ALONE = {'multilineal-y-determinantes': r'tensor|⊗|exterior|Λ|cuña|Sylvester|signatura|inercia|congruencia|cuadrátic|bilineal'}
ABBR = r'(?<!\bcap)(?<!\bcaps)(?<!\bCor)(?<!\bProp)(?<!\bTeor)(?<!\bLem)(?<!\bObs)(?<!\bDef)(?<!\bEj)(?<!\bvol)(?<!\bT)(?<!\bp)(?<!\bpp)'
SENTENCE = re.compile(ABBR + r'\.\s+(?=[A-ZÁÉÍÓÚÑ«*¿§])|\n')  # «cap. I de Aluffi» does not end a sentence
BOUND = re.compile(r';|' + ABBR + r'\.\s+(?=[A-ZÁÉÍÓÚÑ«*¿§])|\n')
ONLY_GLUE = re.compile(r'[\s,;:]*(?:(?:y|o|e|en|de|la|las)\s+)*$')
MENTION_END = re.compile(r'unidad(?:es)?\s+[0-9]+(?:\s*(?:–|-|,|\by\b)\s*[0-9]+)*')


def windows(text, a, b):
    """The words that can say what the mention text[a:b] is about, in the order they are read. The clause is cut at
    «;» and at the end of a sentence, but not inside the parentheses that hold the mention. A mention in parentheses
    names what comes before it: first what the parentheses say before it, then what they say after it, then the
    clause before them, then what follows them; but if a colon follows them («(unidad 7): el tema»), that comes second. Otherwise first what follows («unidad 6: el lema de Nakayama»), then what comes before, from the previous
    mention on, or from the start of the clause if only «y», «,» lie between them («Para el teorema espectral,
    Representaciones, unidad 4, y Funcional, unidad 6»)."""
    sent = max([m.end() for m in SENTENCE.finditer(text, 0, a)] + [0])
    depth, opened = 0, None
    for i in range(sent, a):
        if text[i] == '(': depth += 1; opened = i if depth == 1 else opened
        elif text[i] == ')' and depth: depth -= 1
    def start(lo, hi):
        mentions = [m.end() for m in MENTION_END.finditer(text, lo, hi)]
        s0 = max([m.end() for m in BOUND.finditer(text, lo, hi)] + [lo])
        s1 = max(mentions + [s0])
        return s0 if ONLY_GLUE.fullmatch(text[s1:hi]) else s1
    if depth:
        inner = text[start(opened + 1, a):a]
        outer = text[start(sent, opened):opened]
        close = text.find(')', b)
        close = close if close >= 0 else len(text)
        m = BOUND.search(text, close)
        past = text[close + 1:m.start() if m else len(text)]  # what follows the parentheses: «(unidad 7): el tema»
        ws = [inner, text[b:close], outer, past]
        return [ws[0], ws[3], ws[1], ws[2]] if past.lstrip().startswith(':') else ws
    m = BOUND.search(text, b)
    return [text[b:m.start() if m else len(text)], text[start(sent, a):a]]


def choose(pieces, text, a, b):
    """The pieces that the first window that names any (see windows) names; all the pieces if none does."""
    def hits(window):
        h = [x for x in pieces if x in PIECE_WORDS and re.search(PIECE_WORDS[x], window, re.I)]
        if not h: h = [x for x in pieces if x in PIECE_WORDS_IF_ALONE and re.search(PIECE_WORDS_IF_ALONE[x], window, re.I)]
        return h
    for window in windows(text, a, b):
        h = hits(window)
        if h: return h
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
            cands = pieces + ALSO.get(L, [])
            chosen = choose(cands, text, *span) if len(nums) == 1 else cands  # a range is read whole
            decided = chosen != cands
            if not decided: chosen = UNDECIDED.get(L, pieces)
            report['unidades partidas, elegidas por el texto' if decided else 'unidades partidas, sin elección del texto'].append(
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
        if text[max(0, m.start() - 3):m.start()] == 'su ':  # «su unidad 2»: the unit of a route named before, by hand
            report['de otra ruta, a mano'].append(f'{where}: «{text[max(0, m.start() - 120):m.end() + 20]}»')
            continue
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


TOK = r'\[\[[lmtr]:[^\]]+\]\]'
TOK_GROUP = re.compile(TOK + r'(?:(?:,\s*y\s+|,\s+|\s+y\s+)' + TOK + r')+')


def dedupe(text):
    """Two mentions that are now the same reading («Topología algebraica, unidad 6, y Geometría algebraica, unidad 12»)
    leave the same link twice in one list: it stays once. A list of links ending in «y» is written «A, B y C»."""
    def one(m):
        toks = list(dict.fromkeys(re.findall(TOK, m.group(0))))
        if len(toks) < len(re.findall(TOK, m.group(0))): stats['repetidos'] += 1
        elif not re.search(r'\sy\s', m.group(0)): return m.group(0)  # a list without «y» is left as it is
        return toks[0] if len(toks) == 1 else ', '.join(toks[:-1]) + ' y ' + toks[-1]  # «A, y B» → «A y B»
    return TOK_GROUP.sub(one, text)


def walk(obj, pid, where):
    if isinstance(obj, str):
        return dedupe(convert(obj, pid, where))
    if isinstance(obj, list):
        return [walk(x, pid, where) for x in obj]
    if isinstance(obj, dict):
        cell = '.phases' in where and 'l' in obj or ('.phases' in where and {'k', 't'} <= set(obj))
        return {k: (v if k in SKIP or (cell and k in SKIP_CELL) else walk(v, pid, f'{where}.{k}')) for k, v in obj.items()}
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
         f'{stats["materia"]} de ellas a materias enteras. Textos que todavía nombran «unidad N»: {stats["quedan"]} (los títulos de las celdas de las fases no se tocan).', '']
for k, v in report.items():
    lines += [f'## {k[:1].upper() + k[1:]} ({len(v)})', ''] + [f'- {x}' for x in v] + ['']
open('progtool/v3/informe-textos.md', 'w').write('\n'.join(lines))
print(dict(stats), {k: len(v) for k, v in report.items()})
