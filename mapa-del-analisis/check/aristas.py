"""Check that a tramo that uses another goal book asks for it (run after build_programs.py). It reads the tramos of the
routes and those of the books without a route (progtool/tramos/<libro>.json, `sin_ruta` in .build/programs.json).

What the `needs` of a tramo names of another goal book, as a link ([[t:…]]) or by its author and a place in the book
(«Neukirch II.4–II.6», «Lee, *Smooth Manifolds* 21–22», «Hatcher, §2.A», «[LeeSM] Teorema 9.12»), has to be reached
from the tramo: every tramo of that book that the place falls in is in the tramo's `requiere`, with any weight, or in its
closure (its fuerte requirements, followed, and the rule of the book). A requirement to a reading that reads tramos of a
goal (`lee_tramos`), or to a materia or an equivalence, counts for those tramos. Mentions of the tramo's own book are the rule of the book.
The place is read as chapters, sections (also lettered, «2.A»), sections numbered through the book (Forster, Munkres),
lectures and appendices, from the location of each tramo in its book (`ubic.d`); sections after a chapter («Aluffi IX,
§§4.2, 5–6») are of that chapter. A result («Teorema 9.12») lies in one tramo of its chapter, and it is enough that the
tramo reaches one of them. In Baja dimensión, whose goals are Lickorish and Hatcher's notes on 3-manifolds, a bare
«Hatcher 1.1» is the notes, and «Hatcher 2.1 (Topología algebraica)» the book. A mention whose place no tramo covers still
counts if the tramo reaches some tramo of that book; if not, it is listed as not checked, never skipped in silence.

The exceptions go in EXCEPCIONES, each with its reason: (tramo, what it names) → reason, where what it names is a tramo
or a book (every mention of that book in that tramo). An exception that no longer matches anything is a problem too.
"""
import json, re, sys

B = json.load(open(".build/programs.json"))
ROW, BOOK_ROWS = {}, {}
OWNERS = B["rutas"] + B.get("sin_ruta", [])  # the routes, and the books without a route as «tramos/<libro>»
for p in OWNERS:
    for r in p["tramos"]:
        ROW[r["id"]] = r
        BOOK_ROWS.setdefault(r["book"], []).append(r["id"])

# How the `needs` name each goal book. By default, its author as the book registry writes it (progtool/libros/<clave>.json,
# `name` up to the title; two authors also with a dash: «Diamond y Shurman» and «Diamond–Shurman»), so that a new book,
# with a route or without one, needs nothing here. The place has to follow (LOC), so that a name alone («el teorema de
# Hall», «Lee adapta…») is not a mention. By hand, only where the author is not enough: a title (*MIRA*), two goal books
# by the same author (Hatcher, Shafarevich, Lee, Evans), an author who also wrote another book the texts cite
# (Silverman–Tate, Edwards, Munkres, Matsumura, Stein–Shakarchi, Hrbacek–Jech), a name that is also part of others
# (Hall), or a shorter form the texts use (Cannas).
sys.path.insert(0, "progtool")
from books import BOOKS
NAMES_A_MANO = {
    "mira": r"\*MIRA\*|(?<![\w*])MIRA(?![\w*])",
    "hatcher_3m": r"Hatcher, \*Notes on Basic 3-Manifold Topology\*|notas de Hatcher",
    "hatcher": r"Hatcher(?!, \*Notes)(?!, \*Vector)",
    "bag2": r"Shafarevich(?:, \*Basic Algebraic Geometry 2\*|(?:, \*Basic Algebraic Geometry\*)?,? (?:[tT]\.|tomo|vol\.) ?2,?)",
    "bag1": r"Shafarevich(?!(?:, \*Basic Algebraic Geometry\*)?,? (?:[tT]\.|tomo|vol\.) ?2\b|, \*Basic Algebraic Geometry 2\*)(?:, \*Basic Algebraic Geometry 1\*|,? (?:[tT]\.|tomo|vol\.) ?1,?)?",
    "aec": r"Silverman(?![–-]Tate)(?!, \*Advanced)",
    "edwards": r"Edwards(?!, \*Advanced)",
    "lee_sm": r"Lee, \*(?:Introduction to )?Smooth Manifolds\*|(?<!, )\*Smooth Manifolds\*|\[LeeSM\]?",
    "lee_rm2": r"Lee, \*(?:Introduction to )?Riemannian Manifolds\*|(?<!, )\*Riemannian Manifolds\*|\[LeeRM\]?",
    "lee_cm": r"Lee, \*(?:Introduction to )?Complex Manifolds\*",
    "evans_pde": r"Evans(?![–-]Gariepy| y Gariepy)",
    "munkres": r"Munkres(?!, \*Analysis on Manifolds\*)(?!, \*Elements)",
    "stein2": r"Stein[–-]Shakarchi(?: II\b|, \*Complex Analysis\*)?(?!, \*(?:Fourier|Real|Functional))(?! I\b| III\b| IV\b)",
    "hall_lie2": r"(?<![\w–])Hall(?![–\w])",
    "cannas": r"Cannas(?: da Silva)?",
    "matsumura_crt": r"Matsumura(?:, \*Commutative Ring Theory\*)?(?!, \*Commutative Algebra\*)",
    "jech": r"(?<!Hrbacek–)(?<!Hrbacek y )Jech",
}
def por_registro(b):
    """The default name of a goal book, from its registry: the author (or the two authors, with «y» or a dash)."""
    autor = (BOOKS.get(b, {}).get("name") or "").split(", *")[0]
    partes = re.split(r" y |–", autor)
    if len(partes) == 2:
        a, c = map(re.escape, partes)
        return rf"{a}[–-]{c}|{a} y {c}"
    return re.escape(autor) if autor else None
NAMES = [(b, NAMES_A_MANO.get(b) or por_registro(b)) for b in sorted(BOOK_ROWS)]
missing = [b for b, rx in NAMES if not rx]
if missing: sys.exit(f"libros meta sin `name` en progtool/libros/: {', '.join(missing)}")
# each name has to find its own book in the registry and no other goal book: if it would, it goes by hand
_cruces = [(b, c) for b, rx in NAMES for c in BOOK_ROWS if c != b and re.search(rx, BOOKS.get(c, {}).get("name") or "")]
_ajenos = [b for b, rx in NAMES if not re.search(rx, BOOKS.get(b, {}).get("name") or "")]
if _cruces or _ajenos:
    sys.exit("check/aristas.py: " + "; ".join([f"el nombre de {b} también nombra a {c}: los dos van en NAMES_A_MANO" for b, c in _cruces]
                                              + [f"el nombre de {b} no encuentra su propio libro en el registro" for b in _ajenos]))

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
def roman(s):
    if not re.fullmatch(r"[IVXLC]+", s): return None
    v = 0
    for a, b in zip(s, s[1:] + " "): v += -ROMAN[a] if b != " " and ROMAN[a] < ROMAN.get(b, 0) else ROMAN[a]
    return v
def num(s):
    return int(s) if s.isdigit() else roman(s)
def sec(s):  # a section inside a chapter: a number, or a letter after all the numbered ones (Hatcher's §2.A)
    return int(s) if s.isdigit() else 1000 + ord(s) - 64 if re.fullmatch(r"[A-Z]", s) else None

def cover(r):
    """What a tramo covers, as keys: ('c', chapter), ('s', chapter, section), ('n', section numbered through the book),
    ('a', appendix)."""
    out = set()
    for kind, a, b in (r.get("ubic") or {}).get("d", []):
        if kind in ("cap", "lec"):
            x, y = num(a), num(b)
            if x and y: out |= {("c", c) for c in range(x, y + 1)}
        elif kind == "ap":
            out |= {("a", chr(c)) for c in range(ord(a), ord(b) + 1)}
        elif kind == "§" and "." in a and "." in b:
            (ca, sa), (cb, sb) = a.split(".", 1), b.split(".", 1)
            x, y, lo, hi = num(ca), num(cb), sec(sa), sec(sb)
            if not (x and y and lo and hi): continue
            for c in range(x, y + 1):
                for s in range(lo if c == x else 1, (hi if c == y else 1100) + 1): out.add(("s", c, s))
        elif kind == "§" and re.fullmatch(r"\d+[A-Z]", a) and re.fullmatch(r"\d+[A-Z]", b):  # Moschovakis, «1A–1D»
            x, y = int(a[:-1]), int(b[:-1])
            for c in range(x, y + 1):
                for s in range(sec(a[-1]) if c == x else 1001, (sec(b[-1]) if c == y else 1026) + 1): out.add(("s", c, s))
        elif kind == "§" and a.isdigit() and b.isdigit():
            out |= {("n", n) for n in range(int(a), int(b) + 1)}
    m = re.fullmatch(r"§§?(\d+)(?:–(\d+))?", r["num"])  # Munkres's «§§37–38», located as its chapter 5
    if m: out |= {("n", n) for n in range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1)}
    return out
COVER = {t: cover(ROW[t]) for t in ROW}

NUM = r"(?:[IVX]+(?:\.(?:\d+|[A-Z]))?|\d+(?:\.(?:\d+|[A-Z]))?|\d+[A-Z]|[A-Z](?:\.\d+)?)"
KIND = r"(?:§§?\s?|caps?\.\s|lecci(?:ón|ones)\s|apéndices?\s|Ap\.\s|(?P<res>Teoremas?|Props?\.|Proposici(?:ón|ones)|Corolarios?|Lemas?|Ejemplos?|Ejercicios?)\s)?"
TOKEN = KIND + r"(?:[A-Z](?=\d)|MS\s)?(?P<a>" + NUM + r")(?:–(?:[A-Z](?=\d))?(?P<b>" + NUM + r"))?(?![\w])"
SEP = r"(?:\s\([^()]*\))?(?:,\s|\sy\s|\se\s)"  # «II.1–II.3 (valuaciones) y II.4–II.6»: a parenthesis between two places
LOC = re.compile(r"(?:,\s\*[^*]{1,80}\*)?,?\]?\s?(?=" + KIND + r"(?:[A-Z](?=\d)|MS\s)?" + NUM + r")")
PAT = [(b, re.compile("(?:" + rx + ")")) for b, rx in NAMES]

def places(txt, i):
    """The places named right after position i: a list of token matches, separated by «, », « y » or « e », maybe after
    a parenthesis."""
    out = []
    m = LOC.match(txt, i)
    if not m: return out
    i = m.end()
    while True:
        t = re.compile(TOKEN).match(txt, i)
        if not t: break
        out.append(t); i = t.end()
        s = re.compile(SEP + r"(?=" + KIND + r"(?:[A-Z](?=\d)|MS\s)?" + NUM + r")").match(txt, i)
        if not s: break
        i = s.end()
    return out

def keys_of(t, book, chapter=None):
    """Candidate keys of a token: what it may name in the book. `chapter`: the chapter named just before a «§N» (as in
    «Kunen II, §6»), which makes it a section of that chapter."""
    a, b, res = t.group("a"), t.group("b") or t.group("a"), t.group("res")
    if chapter:  # sections of that chapter: «§§4.2, 5–6» after «IX» are IX.4 and IX.5–IX.6
        x, y = a.split(".")[0], b.split(".")[0]
        if x.isdigit() and y.isdigit(): return [{("s", chapter, n) for n in range(int(x), int(y) + 1)}]
        return []
    def one(x):
        if re.fullmatch(r"[A-HJ-UWYZ](?:\.\d+)?", x): return ("app", x[0])  # an appendix: a letter that is not a Roman numeral
        if re.fullmatch(r"\d+[A-Z]", x): return ("sec", int(x[:-1]), sec(x[-1]))
        if "." in x:
            c, s = x.split(".", 1); return ("sec", num(c), sec(s))
        return ("one", num(x))
    x, y = one(a), one(b)
    if x[0] == "app": return [{("a", x[1])}]
    if res or (x[0] == "sec" and x[0] != y[0]):  # a result: somewhere in its chapter (see `result`)
        return [{("c", x[1])}, {("chap", x[1])}]
    if x[0] == "sec" and y[0] == "sec" and x[1] == y[1] and x[2] and y[2]:
        return [{("s", x[1], s) for s in range(x[2], y[2] + 1)}]
    if x[0] == "sec" and y[0] == "sec":
        return [{("s", c, s) for c in range(x[1], y[1] + 1) for s in range(x[2] if c == x[1] else 1, (y[2] if c == y[1] else 1100) + 1)}]
    if x[0] == "one" and y[0] == "one" and x[1] and y[1]:
        ks = set()
        for n in range(x[1], y[1] + 1): ks |= {("c", n), ("n", n)}
        return [ks]
    return []

def chapter_of(t):
    """The chapter a token names alone («IX», «cap. 3», «II»), or None."""
    if t.group("b") or t.group("res") or t.group(0).startswith("§"): return None
    return num(t.group("a")) if re.fullmatch(r"[IVX]+|\d+", t.group("a")) else None

def in_context(ts):
    """The tokens of one mention, each with the chapter its sections are relative to: after «Aluffi IX, §§4.2, 5–6» or
    «cap. 3, §§1–4», the chapter is only the context of the sections that follow. A «cap. N» right after a section of
    chapter N only says where that section is («§3.10, cap. 3»)."""
    out, prev = [], None
    for i, t in enumerate(ts):
        c = chapter_of(t)
        if c and i + 1 < len(ts) and ts[i + 1].group(0).startswith("§"):
            return out + [(u, c) for u in ts[i + 1:]]
        if c and t.group(0).startswith("cap") and prev and "." in prev.group("a") and num(prev.group("a").split(".")[0]) == c:
            continue
        out.append((t, None)); prev = t
    return out

def result(t):
    """A result («Teorema 9.12», «Prop. 5.16») lies in one tramo of its chapter, which one is not known: it is enough that
    the tramo reaches one of them."""
    return bool(t.group("res")) or ("." in t.group("a") and t.group("b") and "." not in t.group("b"))

def resolve(t, book, chapter=None):
    """The tramos of `book` a place falls in."""
    out = set()
    for ks in keys_of(t, book, chapter):
        for tid in BOOK_ROWS[book]:
            cv = COVER[tid]
            for k in ks:
                if k in cv or (k[0] == "s" and ("c", k[1]) in cv) or (k[0] in ("c", "chap") and any(z[0] == "s" and z[1] == k[1] for z in cv)):
                    out.add(tid)
    return out

# What a requirement brings, as tramos: a tramo; a reading (and the tramos it reads); a materia or an equivalence (all its
# ways).
WAYS = {"m:" + m["id"]: list(m["camino"]) + [y for a in m.get("alternativas", []) for y in a["piezas"]] for m in B["materias"]}
WAYS.update({"e:" + e["id"]: [y for f in e["formas"] for y in f["piezas"]] for e in B["equivalencias"]})
WAYS.update({k: [y for f in fs for y in f] for k, fs in B.get("hasta", {}).items()})  # the beginning of a materia's path
def tramos_of(k):
    if k.startswith("t:"): return {k[2:]}
    if k.startswith("l:"): return set((B["lecturas"].get(k[2:], {}).get("lee_tramos") or {}).get("tramos", []))
    return set().union(*(tramos_of(z) for z in WAYS.get(k, [])))
STRONG = {k: [y for z, w, *rest in v if w == "fuerte" for y in WAYS.get(z, [z])] for k, v in B["grafo"].items()}
def closure(k):
    seen, todo = set(), list(STRONG.get(k, []))
    while todo:
        x = todo.pop()
        if x not in seen: seen.add(x); todo += STRONG.get(x, [])
    return seen

# (tramo, what it names: a tramo or a book) → why it does not need a requirement.
EXCEPCIONES = {
    # Otro libro con el mismo autor
    ("lee_sm:11", "munkres"): "es Munkres, *Analysis on Manifolds* ([[l:formas-y-stokes]], que pide como puntual), no la meta de Topología general",
    ("lee_sm:14-15", "munkres"): "es Munkres, *Analysis on Manifolds* ([[l:formas-y-stokes]], que pide como puntual)",
    ("lee_sm:16", "munkres"): "es Munkres, *Analysis on Manifolds* ([[l:formas-y-stokes]], que pide como puntual)",
    ("lee_sm:17-18", "munkres"): "es Munkres, *Analysis on Manifolds* ([[l:formas-y-stokes]], que pide como puntual)",
    ("vakil2025:21", "matsumura_crt"): "es Matsumura, *Commutative Algebra*, §§25–27, la de [[l:conmutativa-ii]] (que pide), no la meta de Álgebra conmutativa",
    # Otra referencia de lo que ya da una lectura que el tramo pide
    ("brezis:b4", "munkres"): "es la referencia que cita Brezis; el resultado lo da [[l:espacios-metricos]]",
    ("brezis:b6", "munkres"): "es la referencia que cita Brezis; el resultado lo da [[l:espacios-metricos]]",
    ("fh:11", "bag1"): "otra referencia de [[l:geometria-proyectiva]], que pide",
    ("fh:12-13", "bag1"): "otra referencia de [[l:geometria-proyectiva]], que pide",
    ("fh:14-15", "bag1"): "otra referencia de [[l:geometria-proyectiva]], que pide",
    ("fh:18-19", "bag1"): "otra referencia de [[l:geometria-proyectiva]], que pide",
    ("fh:23-24", "bag1"): "otra referencia de [[l:geometria-proyectiva]], que pide como opcional para §23.3",
    ("tent_ziegler:7", "bag1"): "otra referencia de [[l:curvas-y-variedades-afines]], que pide",
    # Comparaciones, problemas y comentarios
    ("lee_sm:17-18", "hatcher"): "solo en problemas: el 18-2 cita §2.A y el 18-7 es la contraparte suave de §3.3, no necesaria",
    ("stanley1:3.6-3.9", "hatcher"): "la topología del complejo de orden se cita y puede leerse como comentario",
    ("grafakos1:1.3", "stein2"): "comparación: Grafakos da explícita la aplicación conforme del disco en la banda, como Stein–Shakarchi 8.1",
    ("kunen80:ii", "tent_ziegler"): "solo compara la reducción de MA(κ) con el teorema de Löwenheim–Skolem–Tarski descendente",
    ("kunen80:iii-iv", "tent_ziegler:1-2"): "Kunen prueba el test de Tarski–Vaught y Löwenheim–Skolem descendente (IV 7.3 y 7.8); Tent–Ziegler los trae igual",
    ("kunen80:v-vi", "tent_ziegler"): "Kunen define en V 1.9–1.13 el submodelo elemental, la equivalencia elemental y las funciones de Skolem: son los de Tent–Ziegler",
    ("ik:11.8-11.12", "bag1"): "§11.11 resume sin pruebas la cohomología ℓ-ádica y pide como vocabulario las variedades de Shafarevich, caps. 1–2, que ninguna unidad cubre",
    # Solapamiento: Einsiedler–Ward no usa a Brin–Stuck, pero se lee rápido después de él
    ("ew_ergodic:e1-e2.3", "brin_stuck"): "solapamiento: Brin–Stuck 1 y 4.1–4.4 cubren casi todo lo mismo",
    ("ew_ergodic:e2.4-e2.8", "brin_stuck"): "solapamiento: Brin–Stuck 4 cubre buena parte; el Lema 2.41 es su Lema 4.10.4",
    ("ew_ergodic:e3", "brin_stuck"): "solapamiento: Brin–Stuck 1.6 y 4.8 cubren buena parte",
    ("ew_ergodic:e4", "brin_stuck"): "solapamiento: Brin–Stuck 4.6–4.7 cubren 4.1, 4.3 y parte de 4.4",
    ("ew_ergodic:e6-e7.3", "brin_stuck"): "solapamiento: Brin–Stuck 2.8, 4.9 y 4.11 adelantan parte",
    ("ew_ergodic:e7.7-e7.13", "brin_stuck"): "Brin–Stuck 4.10–4.11 son el antecedente, sin pruebas que se usen",
    ("ew_ergodic:e9.4-e9.7", "brin_stuck:6"): "comparación: es el argumento de Hopf que Brin–Stuck 6.3 aplica a los difeomorfismos de Anosov",
    ("ew_ergodic:e9.4-e9.7", "brin_stuck:5.1-5.7"): "comparación: el lema de sombreado queda como ejercicio, como en Brin–Stuck 5.3",
    # Hacia adelante: dónde se prueba más tarde lo que el tramo cita o esquiva
    ("brezis:b1-b2", "munkres"): "dice que Munkres 4–5 ([[t:munkres:30-32]] a [[t:munkres:37-38]]) puede leerse en paralelo, porque recién el B3 usa Tychonoff",
    ("brezis:b9", "evans_pde"): "la teoría de trazas, que Brezis esquiva, la prueba Evans 5, más adelante en la ruta",
    ("brezis:b10", "evans_pde"): "lo que los comentarios enuncian sin prueba lo trata Evans 2 y 7, más adelante en la ruta",
    ("bump_lie:b13-b14", "hall_lie2"): "la sucesión exacta de la fibración G → G/H vuelve en Hall 13.2, más adelante; esa parte es salteable",
    ("cannas:1-5", "mcduff_salamon"): "un punto fijo de Poincaré–Birkhoff se prueba en McDuff–Salamon 8.2, más adelante en la ruta",
}

GOALS = {p["id"]: {r["book"] for r in p["tramos"]} for p in OWNERS}
problems, unchecked, used = [], [], set()
for p in OWNERS:
    for r in p["tramos"]:
        k, N = "t:" + r["id"], r.get("needs") or ""
        reach = set()
        for o in r.get("requiere", []):
            # {"m", "hasta"}: the materia's path up to that piece, named as the generator names it (m:<id>@<pieza>)
            reach |= tramos_of(f"m:{o['m']}@{o['hasta']}" if "m" in o and "hasta" in o else next(x + ":" + o[x] for x in ("t", "l", "m", "e") if x in o))
        for z in closure(k): reach |= tramos_of(z)
        books_reached = {ROW[t]["book"] for t in reach if t in ROW}
        def exempt(x, bk):
            for key in ((r["id"], x), (r["id"], bk)):
                if key in EXCEPCIONES: used.add(key); return True
            return False
        for x in re.findall(r"\[\[t:([^\]|]+)", N):
            if x == r["id"] or x not in ROW or x in reach: continue
            if not exempt(x, ROW[x]["book"]):
                problems.append(f"{p['id']}: {r['id']} enlaza [[t:{x}]] en «needs» y no lo pide")
        txt = re.sub(r"\[\[[^\]]*\]\]", "[[]]", N)
        for bk, rx in PAT:
            if bk == r["book"]: continue
            for m in rx.finditer(txt):
                ts = places(txt, m.end())
                if not ts: continue
                where = txt[m.start(): ts[-1].end()]
                b = bk
                if bk == "hatcher" and "hatcher_3m" in GOALS[p["id"]] and "*Algebraic Topology*" not in txt[m.start(): ts[0].start()] \
                        and not re.match(r"\s?\((?:Topología algebraica|Homotopía)", txt[ts[-1].end():]):
                    b = "hatcher_3m"  # in Baja dimensión, a bare «Hatcher 1.1» is the notes on 3-manifolds, one of its goals
                    if b == r["book"]: continue
                named, some = set(), []
                for t, chap in in_context(ts):
                    (some.append(resolve(t, b, chap)) if result(t) else named.update(resolve(t, b, chap)))
                some = [c for c in some if c]
                if not named and not some:
                    if b not in books_reached and not exempt(b, b): unchecked.append(f"{r['id']}: «{where}»")
                    continue
                for x in sorted(named - reach):
                    if not exempt(x, b):
                        problems.append(f"{p['id']}: {r['id']} nombra «{where}» ({x}) y no lo pide")
                for c in some:
                    if not c & reach and not any(exempt(x, b) for x in sorted(c)):
                        problems.append(f"{p['id']}: {r['id']} nombra «{where}» (uno de {', '.join(sorted(c))}) y no lo pide")
for key in sorted(set(EXCEPCIONES) - used):
    problems.append(f"excepción que ya no corresponde: {key}")
for x in problems: print(x)
if unchecked: print(f"sin comprobar ({len(unchecked)}: ningún tramo cubre ese lugar, y el tramo no pide ese libro): " + "; ".join(unchecked))
print(f"tramos: {len(ROW)}, excepciones: {len(EXCEPCIONES)}; problemas {len(problems)}")
raise SystemExit(1 if problems else 0)
