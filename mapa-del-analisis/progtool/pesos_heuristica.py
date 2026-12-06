"""Clause location and weight heuristic for cross-route references (used by progtool/pesos.py).

Come from the review of 4 December 2026. For each `ext` reference of a goal tramo it finds, in the tramo's `needs`
text, the clause that names the reference, and proposes a weight: fuerte (sustained use of a body of material),
puntual (one or two results, usable as a black box) or opt (only exercises, starred sections or comparisons).
Version 3 defaults to puntual and calls a reference fuerte only with evidence; checked by hand on 70 references,
it decides fuerte-or-not right 86 % of the time. Reads .build/programs.json; writes nothing.
"""
import json, os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_d = json.load(open(os.path.join(ROOT, ".build", "programs.json")))
PROGRAMS = _d["programs"] if isinstance(_d, dict) else _d
P = {p["id"]: p for p in PROGRAMS}
UNIT = {(p["id"], u["n"]): u for p in PROGRAMS for u in p["units"]}
ROW = {(p["id"], r["num"]): r for p in PROGRAMS for r in p["next"]["rows"]}
ROWIDX = {(p["id"], r["num"]): i for p in PROGRAMS for i, r in enumerate(p["next"]["rows"])}
TAG = {p["id"]: p["tag"] for p in PROGRAMS}
ID_OF_TAG = {v: k for k, v in TAG.items()}

def rows(pid):
    return P[pid]["next"]["rows"]

def target_key(e):
    return (e["p"], "meta", e["meta"]) if "meta" in e else (e["p"], "n", e["n"])

def target_label(e):
    return f"{TAG[e['p']]}, meta {e['meta']}" if "meta" in e else f"{TAG[e['p']]}, unidad {e['n']}"

# ---------------------------------------------------------------- names of each route's goal books
# Author strings by which a goal book (and so a goal tramo) is named in a needs text.
GOAL_ALIASES = {
    "mira": ["MIRA", "Axler"], "topologia-algebraica": ["Hatcher"], "geometria-algebraica": ["Shafarevich"],
    "aritmetica": ["Neukirch", "Silverman"], "riemann": ["Edwards", "Davenport", "Iwaniec", "Neukirch"],
    "geometria-diferencial": ["Lee"], "analisis-funcional": ["Brezis", "Evans"], "probabilidad": ["Durrett"],
    "superficies-riemann": ["Forster"], "representaciones": ["Fulton"], "logica": ["Tent", "Ziegler", "Kunen"],
    "topologia-general": ["Munkres"], "variable-compleja": ["Stein", "Shakarchi"], "algebra": ["Aluffi"],
    "combinatoria": ["Diestel", "Stanley"], "orden-categorias": ["Davey", "Priestley", "Leinster"],
    "analisis-armonico": ["Grafakos"], "dinamica": ["Brin", "Stuck", "Einsiedler", "Ward"],
    "lie": ["Hall", "Bump"], "geometria-compleja": ["Lee"], "analisis-estocastico": ["Pascucci"],
    "algebras-operadores": ["Davidson"], "descriptiva": ["Moschovakis"], "formas-modulares": ["Diamond", "Shurman"],
    "clases-caracteristicas": ["Milnor", "Stasheff"], "simplectica": ["Cannas", "McDuff", "Salamon"],
}

# ---------------------------------------------------------------- clause segmentation
ABBR = {"cap", "caps", "ej", "ejs", "p", "pp", "vol", "ed", "t", "prop", "cor", "teor", "ap", "ex", "lem", "def",
        "obs", "fig", "secc", "núm", "n", "cf", "sec", "thm", "ch", "vols", "art", "ec", "pág", "págs", "aprox",
        "resp", "sr", "dr", "vs", "ii", "iii", "iv"}

def depth_map(text):
    dep, out = 0, []
    for ch in text:
        if ch == "(":
            out.append(dep); dep += 1
        elif ch == ")":
            dep = max(dep - 1, 0); out.append(dep)
        else:
            out.append(dep)
    return out

def segments(text):
    """Depth-0 clause boundaries: ';' and sentence-ending '.' (not after an abbreviation or an initial)."""
    dep = depth_map(text)
    cuts = [0]
    for i, ch in enumerate(text):
        if dep[i] != 0:
            continue
        if ch == ";":
            cuts.append(i + 1)
        elif ch == "." and i + 2 < len(text) and text[i + 1] == " ":
            nxt = text[i + 2]
            if not (nxt.isupper() or nxt in "«*¿(§"):
                continue
            m = re.search(r"([\wÀ-ÿ]+)$", text[:i])
            w = m.group(1) if m else ""
            if w.lower() in ABBR or (len(w) == 1 and w.isupper()):
                continue
            cuts.append(i + 1)
    cuts.append(len(text))
    return [(cuts[k], cuts[k + 1]) for k in range(len(cuts) - 1) if cuts[k + 1] > cuts[k]]

def seg_of(text, i):
    for a, b in segments(text):
        if a <= i < b:
            return a, b
    return 0, len(text)

def enclosing_paren(text, i):
    """Outermost '(' ... ')' around position i, or None."""
    dep = depth_map(text)
    if dep[i] == 0 or (text[i] == "(" and dep[i] == 0):
        return None
    j = i
    while j > 0 and not (text[j] == "(" and dep[j] == 0):
        j -= 1
    k = i
    while k < len(text) and not (text[k] == ")" and dep[k] == 0):
        k += 1
    return j, min(k, len(text) - 1)

# ---------------------------------------------------------------- locating a reference in a needs text
def _nums(s):
    out = []
    for part in re.split(r",|\by\b|\be\b", s):
        part = part.strip()
        if re.fullmatch(r"\d+\s*[–-]\s*\d+", part):
            a, z = map(int, re.split(r"\s*[–-]\s*", part)); out += [str(i) for i in range(a, z + 1)]
        elif part.isdigit():
            out.append(part)
    return out

_TAGS_RE = "|".join(sorted((re.escape(t) for t in ID_OF_TAG), key=len, reverse=True))
UNIT_RE = re.compile(r"\b(%s),?\s+(?:la\s+)?unidad(?:es)?\s+([0-9](?:[0-9–\-, ye]*[0-9])?)" % _TAGS_RE)
# also «unidad 13 de Medida» / «unidades 8 y 9 (Medida)»
UNIT_RE2 = re.compile(r"\bunidad(?:es)?\s+([0-9](?:[0-9–\-, ye]*[0-9])?)\s+(?:de\s+|\()(%s)\b" % _TAGS_RE)

def unit_mentions(text):
    """[(start, end, route_id, [unit numbers])] for 'Tag, unidad(es) N...' mentions."""
    out = []
    for m in UNIT_RE.finditer(text):
        out.append((m.start(), m.end(), ID_OF_TAG[m.group(1)], _nums(m.group(2))))
    for m in UNIT_RE2.finditer(text):
        out.append((m.start(), m.end(), ID_OF_TAG[m.group(2)], _nums(m.group(1))))
    return out

def meta_candidates(pid, num):
    """Strings by which tramo `num` of route pid's goal may be named in a needs text."""
    c = [num]
    s = num.replace("§§", "").replace("§", "").strip()
    c.append(s)
    m = re.match(r"^(?:MS\s|T\.\s2,\s)?([A-Z]{1,2})?\s?(\d.*)$", s)
    if m and m.group(1) and m.group(1) not in ("I", "II", "V", "X"):
        c.append(m.group(2))
    if s.startswith("MS "):
        c.append(s[3:])
    if s.startswith("T. 2, cap. "):
        c.append(s.replace("T. 2, cap. ", ""))
    # first chapter of a range ('14–16' -> '14')
    for x in list(c):
        if "–" in x:
            c.append(x.split("–")[0])
    seen, out = set(), []
    for x in c:
        if x and x not in seen:
            seen.add(x); out.append(x)
    return out

def _find_token(text, tok):
    """Occurrences of tok not glued to other digits/dotted numbers."""
    out = []
    for m in re.finditer(re.escape(tok), text):
        a, b = m.start(), m.end()
        before = text[a - 1] if a > 0 else " "
        after = text[b] if b < len(text) else " "
        after2 = text[b:b + 2]
        if before.isalnum() or before == ".":
            continue
        if after.isdigit() or re.match(r"\.\d", after2) or (after == "–" and tok[-1].isdigit() and b + 1 < len(text) and text[b + 1].isdigit() and "–" not in tok):
            continue
        out.append((a, b))
    return out

def locate(text, e):
    """Position(s) (start, end, how) where reference e is named in a needs text."""
    hits = []
    if "n" in e:
        for a, b, pid, ns in unit_mentions(text):
            if pid == e["p"] and e["n"] in ns:
                hits.append((a, b, "unidad"))
        if not hits:  # the route named without unit number, e.g. '(Geometría)'
            for m in re.finditer(r"\b%s\b" % re.escape(TAG[e["p"]]), text):
                hits.append((m.start(), m.end(), "tag"))
        return hits
    aliases = GOAL_ALIASES[e["p"]] + [TAG[e["p"]]]
    cands = meta_candidates(e["p"], e["meta"])
    for k, tok in enumerate(cands):
        occ = _find_token(text, tok)
        good = []
        for a, b in occ:
            s0, s1 = seg_of(text, a)
            win = text[max(s0, a - 160):a + 60]
            if any(al in win for al in aliases):
                good.append((a, b, "meta" if k == 0 else "meta~"))
        if good:
            return good
    for al in aliases:  # fallback: the book or the route named
        for m in re.finditer(r"\b%s\b" % re.escape(al), text):
            hits.append((m.start(), m.end(), "alias"))
    return hits

def clause(text, hit):
    """Local clause for a reference found at hit=(start, end, how)."""
    a, b, _ = hit
    s0, s1 = seg_of(text, a)
    par = enclosing_paren(text, a)
    if par:
        po, pc = par
        # back from '(' to the previous depth-0 ',', ':' or ')' inside the segment
        dep = depth_map(text)
        j = po - 1
        while j > s0:
            if dep[j] == 0 and text[j] == ":":
                break
            if dep[j] == 0 and text[j] == ")":
                # stop only at a previous annotation that names a unit or a route (not at 'O(1)' or '(Erdős–Kac)')
                k = j
                while k > s0 and not (text[k] == "(" and dep[k] == 0):
                    k -= 1
                grp = text[k:j + 1]
                if unit_mentions(grp) or re.search(r"\bunidad(?:es)?\s+\d", grp) or any(t in grp for t in ID_OF_TAG):
                    break
                j = k
            j -= 1
        start = j + 1 if j > s0 else s0
        end = pc + 1
        rest = text[end:s1].lstrip()
        if rest.startswith(":"):
            end = s1
        else:  # a short tail like ', en 8.3' still belongs to this reference
            m = re.match(r"\s*,\s*(?:en|para|que|con|usad[oa]|y en)\b[^();:]{0,60}", text[end:s1])
            if m:
                end += m.end()
        return text[start:end].strip(" ;.,")
    # depth 0: cut between neighbouring depth-0 references inside the segment
    dep = depth_map(text)
    refs = sorted({m[0] for m in unit_mentions(text[s0:s1])})
    refs = [s0 + r for r in refs if dep[s0 + r] == 0]
    prev_ends = [r for r in refs if r < a]
    nexts = [r for r in refs if r > a]
    start = s0
    if prev_ends:
        # start after the previous reference mention (its own text)
        m = UNIT_RE.match(text, prev_ends[-1]) or UNIT_RE2.match(text, prev_ends[-1])
        start = m.end() if m else prev_ends[-1]
    end = nexts[0] if nexts else s1
    return text[start:end].strip(" ;.,")

# ---------------------------------------------------------------- weight heuristic
RESULT_WORDS = (r"Teoremas?|Theorems?|Lemas?|Lemmas?|Proposici(?:ón|ones)|Propositions?|Corolarios?|Corollary|"
                r"Observaci(?:ón|ones)|Definici(?:ón|ones)|Ejemplos?|F[óo]rmula|Ecuaci[óo]n|Prop\.|Teor\.|Cor\.|Lema")
NUMTOK = r"[A-Z]?\d+[A-Z]?(?:\.\d+)*[a-z]?"
RES_RE = re.compile(r"\b(?:%s)\s+(%s(?:\s*[–-]\s*%s)?)" % (RESULT_WORDS, NUMTOK, NUMTOK), re.I)
PARNUM_RE = re.compile(r"\((\d+[A-Z]?(?:\.\d+)+(?:\s*[–-]\s*\d+(?:\.\d+)*)?)\s*[;,)]")
STAR_RE = re.compile(r"(?:§\s?)?\d+(?:\.\d+)*\*|\bcon asterisco\b|\bestrella\b")
OPT_WORDS = re.compile(r"\bopcional(?:es)?\b|\boptativ[oa]s?\b|\bsaltea|\bomitir\b|\bpuede[n]? esperar\b|\bsalvo para quien\b", re.I)
EX_RE = re.compile(r"\bej(?:ercicios?|s?\.)\s|\bproblemas?\s+\d|\bhomework\b", re.I)
PUNT_WORDS = re.compile(r"\bse cita[n]?\b|\bsolo\b|\bsólo\b|\bun resultado\b|\bun único\b|\buna sola\b|\bcaja negra\b", re.I)

def _strip_refs(cl):
    cl = UNIT_RE.sub(" ", cl)
    cl = UNIT_RE2.sub(" ", cl)
    cl = re.sub(r"\bcaps?\.\s*[0-9IVX]+(?:\s*[–-]\s*[0-9IVX]+)?", " ", cl)
    return cl

def numbered_results(cl):
    s = _strip_refs(cl)
    toks = []
    for m in RES_RE.finditer(s):
        t = m.group(1)
        toks += [t] if not re.search(r"[–-]", t) else [t, t]  # a range counts as two results
    for m in PARNUM_RE.finditer(s):
        t = m.group(1)
        toks += [t] if not re.search(r"[–-]", t) else [t, t]
    return toks

def classify(cl):
    """'opt' | 'puntual' | 'fuerte', with the reason."""
    s = _strip_refs(cl)
    res = numbered_results(cl)
    if STAR_RE.search(s) or OPT_WORDS.search(s):
        return "opt", "asterisco/opcional"
    if EX_RE.search(s) and not res:
        return "opt", "solo ejercicios"
    if len(res) == 1:
        return "puntual", f"un resultado numerado ({res[0]})"
    if PUNT_WORDS.search(s):
        return "puntual", "«" + PUNT_WORDS.search(s).group(0) + "»"
    return "fuerte", (f"{len(res)} resultados" if res else "sin marcas")

def all_ext():
    """Every ext reference of every goal row, with its located clause and class."""
    out = []
    for p in PROGRAMS:
        for r in p["next"]["rows"]:
            for e in r.get("ext", []):
                hits = locate(r["needs"], e)
                if not hits:
                    out.append(dict(route=p["id"], row=r["num"], e=e, how="no localizado", clause="", w="fuerte", why="no localizado"))
                    continue
                # several mentions: keep the weakest-justified strongest class (fuerte wins over puntual over opt)
                cls = []
                for h in hits:
                    cl = clause(r["needs"], h)
                    w, why = classify(cl)
                    cls.append((w, why, cl, h[2]))
                rank = {"fuerte": 0, "puntual": 1, "opt": 2}
                cls.sort(key=lambda x: rank[x[0]])
                w, why, cl, how = cls[0]
                out.append(dict(route=p["id"], row=r["num"], e=e, how=how, clause=cl, w=w, why=why, nhits=len(hits)))
    return out

# ---------------------------------------------------------------- book + chapter mentions (for goal tramos)
BOOK_ALIASES = {  # by the start of a goal row's bname
    "Axler, *MIRA*": ["*MIRA*", "MIRA"], "Hatcher": ["Hatcher"], "Shafarevich": ["Shafarevich"],
    "Neukirch": ["Neukirch"], "Silverman": ["Silverman"], "Edwards": ["Edwards"], "Davenport": ["Davenport"],
    "Iwaniec": ["Iwaniec–Kowalski", "Iwaniec y Kowalski", "Iwaniec"],
    "Lee, *Introduction to Smooth": ["Lee, *Introduction to Smooth Manifolds*", "Lee, *Smooth Manifolds*", "*Smooth Manifolds*", "Lee"],
    "Lee, *Riemannian": ["Lee, *Riemannian Manifolds*", "*Riemannian Manifolds*", "Lee, *Riemannian*"],
    "Lee, *Introduction to Complex": ["Lee, *Complex Manifolds*", "*Complex Manifolds*", "Lee"],
    "Brezis": ["Brezis"], "Evans": ["Evans"], "Durrett": ["Durrett"], "Forster": ["Forster"],
    "Fulton y Harris": ["Fulton–Harris", "Fulton y Harris"], "Tent y Ziegler": ["Tent–Ziegler", "Tent y Ziegler"],
    "Kunen": ["Kunen"], "Munkres": ["Munkres"], "Stein–Shakarchi": ["Stein–Shakarchi", "Stein y Shakarchi"],
    "Aluffi": ["Aluffi"], "Diestel": ["Diestel"], "Stanley": ["Stanley"], "Davey": ["Davey–Priestley", "Davey y Priestley"],
    "Leinster": ["Leinster"], "Grafakos": ["Grafakos"], "Brin": ["Brin–Stuck", "Brin y Stuck"],
    "Einsiedler": ["Einsiedler–Ward", "Einsiedler y Ward"], "Hall": ["Hall"], "Bump": ["Bump"], "Pascucci": ["Pascucci"],
    "Davidson": ["Davidson"], "Moschovakis": ["Moschovakis"], "Diamond": ["Diamond–Shurman", "Diamond y Shurman"],
    "Milnor": ["Milnor–Stasheff", "Milnor y Stasheff"], "Cannas": ["Cannas da Silva"], "McDuff": ["McDuff–Salamon", "McDuff y Salamon"],
}
def book_aliases(bname):
    for k, v in BOOK_ALIASES.items():
        if bname.startswith(k):
            return v
    return [bname.split(",")[0]]

def _title(bname):
    m = re.search(r"\*([^*]+)\*", bname)
    return m.group(1) if m else ""

ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10, "XI": 11, "XII": 12}
def _part(s):
    s = s.strip()
    m = re.fullmatch(r"([IVX]+|\d+)(?:\.(\d+|[A-Z]))?([A-Z])?(?:\.(\d+))?", s)
    if not m:
        return None
    ch = ROMAN.get(m.group(1)) if m.group(1)[0] in "IVX" else int(m.group(1))
    if ch is None:
        return None
    sub = m.group(2) or m.group(3)
    if sub is None:
        return (ch,)
    return (ch, int(sub) if sub.isdigit() else ord(sub) - 64)

def interval(tok):
    parts = re.split(r"\s*[–-]\s*", tok.strip())
    if len(parts) > 2:
        return None
    lo = _part(parts[0]); hi = _part(parts[-1])
    if lo is None or hi is None:
        return None
    if len(parts) == 2 and len(hi) == 1 and len(lo) == 2 and hi[0] < lo[0]:  # '5.9–14' style
        hi = (lo[0], hi[0])
    return lo, hi

def _lt(a, b):
    n = min(len(a), len(b))
    return a[:n] < b[:n]

def intersects(i1, i2):
    (a, b), (c, d) = i1, i2
    return not (_lt(b, c) or _lt(d, a))

def meta_interval(num):
    s = num.replace("§§", "").replace("§", "").strip()
    s = re.sub(r"^(?:MS\s|T\.\s2,\scap\.\s)", "", s)
    s = re.sub(r"\s+y\s+apéndice.*$", "", s)
    s = s.split(",")[0]
    s = re.sub(r"(?<![A-Za-z])[BEDRL](?=\d)", "", s)
    return interval(s)

_TOK = r"(?:[IVX]+|\d+)(?:\.(?:\d+|[A-Z]))?[A-Z]?(?:\s*[–-]\s*(?:[IVX]+|\d+)(?:\.(?:\d+|[A-Z]))?[A-Z]?)?"
_MARK = r"(?:caps?\.|capítulos?|§§?|secs?\.|secciones|sección)"
LIST_RE = re.compile(r"\s*(?:%s\s*)?(%s(?:\s*(?:,|\by\b|\be\b)\s*(?:%s\s*)?%s)*)" % (_MARK, _TOK, _MARK, _TOK))

def book_mentions(text, aliases, own_aliases=()):
    """[(start, end, [tokens])]: places where a book (by its aliases) is cited with chapter/section numbers,
    including chained ';'-segments that continue with 'caps. …' right after."""
    out = []
    als = [a for a in aliases if a not in own_aliases]
    if not als:
        return out
    pat = re.compile(r"(?<![\w*])(?:%s)(?![\w])" % "|".join(re.escape(a) for a in sorted(als, key=len, reverse=True)))
    for m in pat.finditer(text):
        p = m.end()
        t = re.match(r",?\s*\*([^*]+)\*", text[p:])
        if t:
            p += t.end()
        p0 = p
        p += len(re.match(r"[,:]?\s*\(?", text[p:]).group(0))
        lm = LIST_RE.match(text, p)
        if not lm or not re.match(r"\s*(?:%s\s*)?[IVX\d]" % _MARK, text[p:]):
            continue
        toks = re.split(r"\s*(?:,|\by\b|\be\b)\s*(?:%s\s*)?" % _MARK, lm.group(1))
        out.append((m.start(), lm.end(), toks))
        # chained segments: '; caps. 14–16: …' right after, in the same sentence
        q = lm.end()
        s0, s1 = seg_of(text, m.start())
        sent_end = next((b for a, b in segments(text) if a <= m.start() < b), len(text))
        while True:
            nxt = text.find(";", q)
            if nxt < 0:
                break
            cm = re.match(r";\s*(?:y\s+)?(%s)\s*" % _MARK, text[nxt:])
            if not cm:
                # a sentence boundary ends the chain
                break
            lm2 = LIST_RE.match(text, nxt + 1)
            if not lm2:
                break
            toks2 = re.split(r"\s*(?:,|\by\b|\be\b)\s*(?:%s\s*)?" % _MARK, lm2.group(1))
            out.append((nxt + 1, lm2.end(), toks2))
            q = lm2.end()
            # stop if a sentence ended between (period followed by capital)
    return out

OWN_ALIASES = {pid: sorted({a for r in rows(pid) for a in book_aliases(r["bname"])}) for pid in P}

def locate_meta(text, e, src_pid):
    row = ROW[(e["p"], e["meta"])]
    als = book_aliases(row["bname"])
    own = [a for a in OWN_ALIASES[src_pid] if a in als] if src_pid != e["p"] else []
    mi = meta_interval(e["meta"])
    hits = []
    if mi:
        for a, b, toks in book_mentions(text, als, own):
            for t in toks:
                ti = interval(t)
                if ti and intersects(mi, ti):
                    hits.append((a, b, "meta")); break
    return hits

_locate_old = locate
def locate(text, e, src_pid=None):
    if "meta" in e and src_pid:
        h = locate_meta(text, e, src_pid)
        if h:
            return h
        h = _locate_old(text, e)
        return [(a, b, "meta~" if how.startswith("meta") else how) for a, b, how in h]
    return _locate_old(text, e)

def all_ext():
    out = []
    rank = {"fuerte": 0, "puntual": 1, "opt": 2}
    for p in PROGRAMS:
        for r in p["next"]["rows"]:
            for e in r.get("ext", []):
                hits = locate(r["needs"], e, p["id"])
                if not hits:
                    out.append(dict(route=p["id"], row=r["num"], e=e, how="no localizado", clause="", w="fuerte", why="no localizado", nhits=0))
                    continue
                cls = []
                for h in hits:
                    cl = clause(r["needs"], h)
                    w, why = classify(cl)
                    cls.append((w, why, cl, h[2]))
                cls.sort(key=lambda x: rank[x[0]])
                w, why, cl, how = cls[0]
                out.append(dict(route=p["id"], row=r["num"], e=e, how=how, clause=cl, w=w, why=why, nhits=len(hits)))
    return out

# ---------------------------------------------------------------- heuristic v1 (the feedback's rules, with parsing fixes)
NUMTOK2 = r"(?:[A-Z]{1,4}\.)?[A-Z]?\d+[A-Z]?(?:\.\d+)*[a-z]?"
RES_RE2 = re.compile(r"\b(?:%s)\s+(%s(?:\s*[–-]\s*%s)?)" % (RESULT_WORDS, NUMTOK2, NUMTOK2), re.I)
DOTTED = re.compile(r"(?<![\w.])(?:[IVX]+\.|[A-Z]\.)?\d+(?:\.\d+)+[a-z]?(?:\s*[–-]\s*(?:[IVX]+\.|[A-Z]\.)?\d+(?:\.\d+)*)?(?![\w])")
STAR2 = re.compile(r"(?:§\s?)?(?:[A-Z]\.)?\d+(?:\.\d+)+\*|§\s?\d+\*|\bcon asterisco\b|\bsecci[óo]n(?:es)?\s+(?:optativas?|opcional(?:es)?)\b|§[\d.]+,\s*optativa")
OPTW = re.compile(r"opcional(?:es)?|optativ[oa]s?", re.I)

def _opt_word(s):
    for m in OPTW.finditer(s):
        before = s[max(0, m.start() - 30):m.start()]
        if re.search(r"unidad(?:es)?\s+\d+[\s,(;]*$|muestreo\s+$|lecturas?\s+$|\(\s*$", before):
            continue
        return True
    return False

def numbered_results2(s):
    toks = []
    for m in RES_RE2.finditer(s):
        t = m.group(1); toks += [t, t] if re.search(r"[–-]", t) else [t]
    s2 = RES_RE2.sub(" ", s)
    # dotted numbers inside parentheses (lists like '(13.2, 13.5, 14.1–14.2)') and roman-dotted anywhere
    for m in re.finditer(r"\(([^()]*)\)", s2):
        for d in DOTTED.finditer(m.group(1)):
            t = d.group(0); toks += [t, t] if re.search(r"[–-]", t) else [t]
    rest = re.sub(r"\([^()]*\)", " ", s2)
    for d in re.finditer(r"(?<![\w.])(?:[IVX]+\.)\d+(?:\.\d+)+", rest):
        toks.append(d.group(0))
    return toks

def strip_hit(cl, hit_text):
    s = cl.replace(hit_text, " ") if hit_text else cl
    return _strip_refs(s)

def classify_v1(cl, hit_text=""):
    s = strip_hit(cl, hit_text)
    res = numbered_results2(s)
    if STAR2.search(s) or _opt_word(s):
        return "opt", "asterisco/opcional"
    if EX_RE.search(s) and not res:
        return "opt", "solo ejercicios"
    if len(res) == 1:
        return "puntual", f"un resultado numerado ({res[0]})"
    m = PUNT_WORDS.search(s)
    if m:
        return "puntual", "«" + m.group(0).lower() + "»"
    return "fuerte", (f"{len(res)} resultados" if res else "sin marcas")

# ---------------------------------------------------------------- heuristic v2 (refinements after the hand check)
STRONG_WORDS = re.compile(r"en todo el (?:libro|cap[ií]tulo|tramo)|todo el cap[ií]tulo|a lo largo|constantemente|sistem[áa]tic|"
                          r"el modelo de|la base de|base de todo|se usa[n]? (?:en todo|siempre|a cada paso)|todo lo que|"
                          r"se apoya en|imprescindible|de punta a punta|el lenguaje de", re.I)
PUNT2 = re.compile(r"\bse cita[n]?\b|\bcitad[oa]s?\b|\bsolo (?:se usa|usa|para|en|lo|la|el|recuerda|se cita|se menciona|como)|"
                   r"\bun (?:resultado|lema|teorema|hecho|dato)\b|\bun único\b|\buna sola\b|\bcaja negra\b|\bsin prueba\b|"
                   r"\bse menciona\b|\bpara comparar\b|\bcomo referencia\b|\bse enuncia\b", re.I)

def topics(s):
    """Rough count of listed items after the colon (or in the whole clause): depth-0 commas and ' y '."""
    part = s.split(":", 1)[1] if ":" in s else s
    dep = depth_map(part)
    flat = "".join(ch if dep[i] == 0 and ch not in "()" else " " for i, ch in enumerate(part))
    return 1 + len(re.findall(r",|\by\b|;", flat))

def classify_v2(cl, hit_text=""):
    s = strip_hit(cl, hit_text)
    res = numbered_results2(s)
    nt = topics(s)
    if STAR2.search(s) or re.search(r"pueden? esperar|no (?:es )?necesari[oa]", s, re.I):
        return "opt", "asterisco/no necesario"
    if EX_RE.search(s) and not res and nt <= 2:
        return "opt", "solo ejercicios"
    if STRONG_WORDS.search(s):
        return "fuerte", "«" + STRONG_WORDS.search(s).group(0).lower() + "»"
    if nt >= 4:
        return "fuerte", f"{nt} temas"
    if PUNT2.search(s) and nt <= 3:
        return "puntual", "«" + PUNT2.search(s).group(0).lower() + "»"
    if 1 <= len(res) <= 2 and nt <= 3:
        return "puntual", f"{len(res)} resultado(s) numerado(s)"
    return "fuerte", (f"{len(res)} resultados, {nt} temas")

def all_ext2():
    """Every ext reference with clause, v1 and v2 classes."""
    out = []
    rank = {"fuerte": 0, "puntual": 1, "opt": 2}
    for p in PROGRAMS:
        for r in p["next"]["rows"]:
            t = r["needs"]
            for e in r.get("ext", []):
                hits = locate(t, e, p["id"])
                if not hits:
                    out.append(dict(route=p["id"], row=r["num"], e=e, how="no localizado", clause="", w1="fuerte", why1="no localizado",
                                    w2="fuerte", why2="no localizado", nhits=0))
                    continue
                c1, c2 = [], []
                for h in hits:
                    cl = clause(t, h); ht = t[h[0]:h[1]]
                    w, why = classify_v1(cl, ht); c1.append((rank[w], w, why, cl, h[2]))
                    w, why = classify_v2(cl, ht); c2.append((rank[w], w, why, cl, h[2]))
                c1.sort(key=lambda x: x[0]); c2.sort(key=lambda x: x[0])
                out.append(dict(route=p["id"], row=r["num"], e=e, how=c1[0][4], clause=c1[0][3], w1=c1[0][1], why1=c1[0][2],
                                clause2=c2[0][3], w2=c2[0][1], why2=c2[0][2], nhits=len(hits)))
    return out

# ---------------------------------------------------------------- heuristic v3 (refined default: puntual unless there is evidence of sustained use)
EXNUM = re.compile(r"\b(?:ejercicios?|ej\.|problemas?|homework)\s+(?:[A-Z]\.)?\d+(?:[.\-–]\d+)*(?:\s*(?:,|y|–)\s*\d+(?:[.\-–]\d+)*)*", re.I)
LEFT_EX = re.compile(r"(?:queda|quedan|se deja[n]?|deja)\s+como\s+ejercicio|como ejercicio", re.I)
STRONG3 = re.compile(r"en todo el (?:libro|cap[ií]tulo|tramo)|todo el cap[ií]tulo|constantemente|sistem[áa]tic|"
                     r"el modelo de|la base de|base de todo|se usa[n]? (?:en todo|siempre|a cada paso)|todo lo que|"
                     r"imprescindible|de punta a punta|el lenguaje de|primera vuelta|versi[óo]n cl[áa]sica|rehace|"
                     r"da por (?:conocid|sabid)|supone conocid|presupone|todo el", re.I)
AREA = re.compile(r"^\s*(?:Variable compleja|An[áa]lisis complejo|[ÁA]lgebra lineal|[ÁA]lgebra|An[áa]lisis|Topolog[íi]a(?: general)?|"
                  r"Grupos|Ecuaciones diferenciales(?: ordinarias)?|Teor[íi]a de la medida|Medida|An[áa]lisis funcional|"
                  r"Geometr[íi]a diferencial|Probabilidad|Teor[íi]a de n[úu]meros|C[áa]lculo)\b\s*[:(]?", re.I)

def classify_v3(cl, hit_text=""):
    s = strip_hit(cl, hit_text)
    s_noex = EXNUM.sub(" ejercicio ", s)
    res = numbered_results2(s_noex)
    nt = topics(s)
    if STAR2.search(s) or re.search(r"pueden? esperar|no (?:es )?necesari[oa]|para comparar|para quien", s, re.I):
        return "opt", "asterisco / no necesario"
    if EX_RE.search(s) and not res and nt <= 2 and not LEFT_EX.search(s):
        return "opt", "solo ejercicios"
    m = STRONG3.search(s)
    if m:
        return "fuerte", "«" + m.group(0).lower() + "»"
    body = AREA.sub("", s)
    words = re.findall(r"[A-Za-zÀ-ÿ]{3,}", body)
    if AREA.match(s) and len(words) <= 2:
        return "fuerte", "área general sin detalle"
    if nt >= 4:
        return "fuerte", f"{nt} temas"
    if nt == 3 and not res:
        return "fuerte", "3 temas sin resultado numerado"
    return "puntual", f"{nt} tema(s), {len(res)} resultado(s)"

def all_ext3():
    """Every ext reference with its clause and classes v1 (feedback rules), v2, v3 (refined)."""
    out = []
    rank = {"fuerte": 0, "puntual": 1, "opt": 2}
    for p in PROGRAMS:
        for r in p["next"]["rows"]:
            t = r["needs"]
            for e in r.get("ext", []):
                hits = locate(t, e, p["id"])
                rec = dict(route=p["id"], row=r["num"], e=e, nhits=len(hits))
                if not hits:
                    rec.update(how="no localizado", clause="")
                    for v in ("1", "2", "3"):
                        rec["w" + v], rec["why" + v], rec["clause" + v] = "fuerte", "no localizado", ""
                    out.append(rec); continue
                rec["how"] = hits[0][2]
                for v, fn in (("1", classify_v1), ("2", classify_v2), ("3", classify_v3)):
                    c = []
                    for h in hits:
                        cl = clause(t, h); w, why = fn(cl, t[h[0]:h[1]])
                        c.append((rank[w], w, why, cl, h[2]))
                    c.sort(key=lambda x: x[0])
                    rec["w" + v], rec["why" + v], rec["clause" + v] = c[0][1], c[0][2], c[0][3]
                    if v == "1":
                        rec["clause"], rec["how"] = c[0][3], c[0][4]
                out.append(rec)
    return out

# v3 refinements: list-aware topic count and locators (dotted numbers anywhere)
SUBORD = r"(?:para|que|con|en|donde|como|usad[oa]s?|cuy[oa]s?|seg[úu]n|porque|pues|sin|aunque|el modelo|la base)\b"
def topics3(s):
    dep = depth_map(s)
    colon = next((i for i, ch in enumerate(s) if ch == ":" and dep[i] == 0), None)
    part = s[colon + 1:] if colon is not None else s
    dep = depth_map(part)
    flat = "".join(ch if dep[i] == 0 and ch not in "()" else " " for i, ch in enumerate(part))
    flat = re.sub(r"^\s*(?:y|e)\s+", "", flat)
    commas = [m for m in re.finditer(r",\s*", flat) if not re.match(SUBORD, flat[m.end():], re.I)]
    # cut at the first subordinate comma: what follows is a purpose/relative clause, not a list item
    sub = next((m for m in re.finditer(r",\s*", flat) if re.match(SUBORD, flat[m.end():], re.I)), None)
    head = flat[:sub.start()] if sub else flat
    commas = len(re.findall(r",", head))
    ys = 1 if re.search(r"\s(?:y|e)\s", head) else 0
    return 1 + commas + ys

def locators(s):
    s2 = EXNUM.sub(" ", s)
    toks = numbered_results2(s2)
    rest = re.sub(r"\([^()]*\)", " ", RES_RE2.sub(" ", s2))
    toks += [m.group(0) for m in re.finditer(r"(?<![\w.§])\d+(?:\.\d+)+(?![\w])", rest)]
    return toks

def classify_v3(cl, hit_text=""):
    s = strip_hit(cl, hit_text)
    res = locators(s)
    nt = topics3(s)
    if STAR2.search(s) or re.search(r"pueden? esperar|no (?:es )?necesari[oa]|para comparar|para quien", s, re.I):
        return "opt", "asterisco / no necesario"
    if EX_RE.search(s) and not res and nt <= 3 and not LEFT_EX.search(s):
        return "opt", "solo ejercicios"
    m = STRONG3.search(s)
    if m:
        return "fuerte", "«" + m.group(0).lower() + "»"
    body = AREA.sub("", s)
    words = re.findall(r"[A-Za-zÀ-ÿ]{3,}", body)
    if AREA.match(s) and len(words) <= 2:
        return "fuerte", "área general sin detalle"
    if nt >= 4:
        return "fuerte", f"{nt} temas"
    if nt == 3 and not res:
        return "fuerte", "3 temas sin resultado numerado"
    return "puntual", f"{nt} tema(s), {len(res)} localizador(es)"
