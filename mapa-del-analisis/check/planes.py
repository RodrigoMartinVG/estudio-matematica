"""The suggested plans and the destinations (model v4, stage D): progtool/planes.json, progtool/rutas_destino.json and what
progtool/planes.py computed from them (`planes` and `destinos` in .build/programs.json, run after build_programs.py).
- the plans: unique ids, a known `grupo` and `familia`, and only the keys of the format (see `_como_se_usa`);
- `extiende` has no cycle, and each `hasta` names a step of the plan it extends;
- every reference exists: a book step names a destination of progtool/destinos.json that is not part of another, with
  `desde`/`hasta` pieces of it in order; a materia, one of progtool/materias/, and its `forma` a book one of its forms is
  read in; an exam block, one of progtool/examenes.json, up to «comun» or «todo»; a step of stage E, a book of
  progtool/libros/ that is not a destination yet. Step ids are unique inside a plan; `paradas` and the keys of `incluye`
  name own steps; what `incluye` declares is a materia or a piece; `en_paralelo` and `uno_de` have two parts or more, and
  the chosen option can be computed. Each plan has at least one own step that is computed;
- coherence: no own step brings more than 15 h (in the minimum, each option of a «uno de» on its own) from outside its
  own pieces, what it declares in `incluye` and what the chain before it already has; and everything it declares, it
  brings (in the step or in one of its options);
- a step that completes a materia without reading any piece of it (in the form it completes) declares it in `incluye`
  (proposal, C5), and no part of an «en paralelo» is (85 % of its hours or more) inside another. Warnings, which do not
  fail: a chain of more than three plans, a step that brings 15 h or more of the own pieces of a later step, and, since
  stage E (A5), a step that brings from 4 h up of a materia or a piece (`trae_por`) that it does not declare in
  `incluye` and that «Tené en cuenta…» (`tene_en_cuenta`) does not name (by the title or the short name of the materia
  or the piece, without minding accents or capitals);
- coverage: every goal book of a route (or the destination it is part of) is read in some plan, its chain leaving at most
  15 h of its own pieces unread; each destination of its own (`objetivo`) and each book read as a materia is a step or a
  continuation of some plan; each route leads (`lleva_a`) to exactly one plan, or to a materia, and the `rutas` of the
  plans say the same; every visible field of every route has its place in rutas_destino.json (each unit and each item of
  `after` too), with a target that exists, and the generator copied each text once;
- the texts (`t`, `motivo`, `te_conviene_si`, `tene_en_cuenta`, the names of the steps and of the sources) follow
  check/estilo.py (no address, «solo» without an accent, no PDF, Drive, OCR, copy or scan), use italics only for book
  titles (what is in asterisks is part of the name of a book of progtool/libros/), give no hours (the generator computes
  them) and quote no more than 15 words; every source has a name and an https address, once per plan;
- the exam plan: its default programs exist and its order takes each block once; since stage E (A6) its «todo» carries
  apart the materias alone and what the pieces asked outside them add (`materias` and `fuera`), and both add up to it."""
import json, os, re, sys, unicodedata
sys.path.insert(0, "progtool")
from books import BOOKS
from catalogo import CATALOGO, load_routes, load_materias, goal_rows

P = json.load(open("progtool/planes.json"))
RD = json.load(open("progtool/rutas_destino.json"))
DEST = json.load(open("progtool/destinos.json"))["libros"]
EX = json.load(open("progtool/examenes.json"))
R = load_routes()
ROWS = goal_rows()  # the goal tramos of the routes and of the books without a route (progtool/tramos/)
TRAMO_NAME = {r.get("id"): r.get("name") for _, _, r in ROWS}
MATS = {m["id"]: m for m in load_materias()}
FORMAS = {m: [x["camino"]] + [a["piezas"] for a in x.get("alternativas", [])] for m, x in MATS.items()}
try:
    _B = json.load(open(".build/programs.json"))
    OUT, DOUT, LM = _B["planes"], _B["destinos"], _B["libros_meta"]
    ROWBOOK = {r["id"]: r["book"] for p in _B["rutas"] + _B.get("sin_ruta", []) for r in p["tramos"]}
except (OSError, KeyError):
    sys.exit("falta .build/programs.json con `planes` y `destinos`: correr antes python3 progtool/build_programs.py")
GRUPOS = ("fundamentos", "tronco", "area", "entre_areas", "examen")
FAMILIAS = ("analisis", "geometria-topologia", "algebra", "numeros", "logica", "combinatoria")
CLAVES = {"id", "t", "grupo", "familia", "extiende", "pasos", "incluye", "paradas", "vueltas", "regla", "motivo", "te_conviene_si",
          "tene_en_cuenta", "continuaciones", "rutas"}
PASO = {"id", "t", "d", "desde", "hasta", "forma", "en_paralelo", "uno_de", "elegido", "etapa_e"}
NULOS = {"id", "order", "short", "tag", "entrada", "kind", "covered_by", "orden"}  # route fields that go away with the routes
UMBRAL = 15
NOMBRAR = 4  # since stage E (A5): from these hours up, what a step brings is named in «Tené en cuenta…»
ADDRESS = re.compile(r"\b(tenés|podés|querés|sabés|hacés|leés|conocés|necesitás|empezás|seguís|venís|estás|tienes|puedes|quieres|sabes|conoces|"
                     r"necesitas|empiezas|sigues|vienes|eres|tu|tus|tú|contigo|vos|el lector|la lectora|los lectores)\b")
COPY = re.compile(r"\b(en|a|de) la copia\b(?! de\b)|\bla copia (le|tiene|está)\b|\bescane[oa]d?[oa]?s?\b|\bfotocopia", re.I)
norm = lambda s: re.sub(r"\s+", " ", s.lower()).strip()
TITULOS = [norm(x) for b in BOOKS.values() for x in re.findall(r"\*([^*]+)\*", b.get("name") or "")] + [norm(b.get("name") or "") for b in BOOKS.values()]
bad, avisos = [], []  # warnings do not fail: the depth of a chain and a step that brings pieces of a later one
PLANES = {p.get("id"): p for p in P.get("planes", [])}
OUTP = {p["id"]: p for p in OUT["planes"]}


def texto_ok(where, t):
    if not (isinstance(t, str) and t.strip()): bad.append(f"{where}: falta el texto"); return
    for m in ADDRESS.finditer(t):
        if m.group(0) != "Tu" and t[max(0, m.start() - 7):m.start()] != "Bott y ": bad.append(f"{where}: le habla al lector («{t[max(0, m.start() - 40):m.end() + 30]}»)")
    if re.search(r"\bsólo\b", t): bad.append(f"{where}: «sólo» va sin tilde")
    if re.search(r"\bPDF\b|\bDrive\b|\bOCR\b", t): bad.append(f"{where}: nombra PDF, Drive u OCR")
    if COPY.search(t): bad.append(f"{where}: nombra la copia o el escaneo del libro")
    if "  " in t or " ," in t: bad.append(f"{where}: doble espacio o espacio antes de coma")
    for x in re.findall(r"\*([^*]+)\*", t):
        # «C∗-Algebras»: an asterisk that is not markup
        if not any(norm(x).replace("∗", "*") in y for y in TITULOS): bad.append(f"{where}: la cursiva es solo para títulos de libros («{x}»)")
    if re.search(r"\b\d[\d.]*\s*h\b|\bhoras\b", t): bad.append(f"{where}: no da horas (las calcula el generador)")
    for q in re.findall(r"[“\"]([^”\"]+)[”\"]", t):
        if len(q.split()) > 15: bad.append(f"{where}: una cita de más de 15 palabras")


def es_pieza(k):
    return isinstance(k, str) and ((k.startswith("l:") and k[2:] in CATALOGO) or (k.startswith("t:") and k[2:] in ROWBOOK))


def libro_de(k):
    if k.startswith("t:"): return ROWBOOK.get(k[2:])
    return next((r.get("book") for r in CATALOGO.get(k[2:], {}).get("main", [])), None)


def destino_ok(where, b):
    if b not in DEST or DEST[b].get("parte_de") or b not in LM: bad.append(f"{where}: «{b}» no es un destino de progtool/destinos.json"); return False
    return True


def paso_ok(where, s, top=True):
    """A step (or a part or an option, without `id`). Whether it can be computed."""
    if not isinstance(s, dict): bad.append(f"{where}: el paso no es un objeto"); return False
    for k in set(s) - PASO: bad.append(f"{where}: clave desconocida «{k}»")
    if top and not (isinstance(s.get("id"), str) and re.fullmatch(r"[a-z0-9-]+", s["id"])): bad.append(f"{where}: falta el `id` del paso (minúsculas, cifras y guiones)")
    if not top and "id" in s: bad.append(f"{where}: una parte o una opción no lleva `id`")
    if "t" in s: texto_ok(f"{where}.t", s["t"])
    kinds = [k for k in ("d", "en_paralelo", "uno_de", "etapa_e") if k in s]
    if len(kinds) != 1: bad.append(f"{where}: un paso es uno de `d`, `en_paralelo`, `uno_de` o `etapa_e`"); return False
    k = kinds[0]
    if k == "etapa_e":
        b = s["etapa_e"]
        if b not in BOOKS: bad.append(f"{where}: «{b}» no es un libro de progtool/libros/")
        elif b in LM: bad.append(f"{where}: {b} ya es un destino: va con `d`")
        return False
    if k in ("en_paralelo", "uno_de"):
        xs = s[k]
        if not (isinstance(xs, list) and len(xs) >= 2): bad.append(f"{where}: `{k}` tiene menos de dos partes"); return False
        vivas = [paso_ok(f"{where}.{k}[{i}]", x, False) for i, x in enumerate(xs)]
        if k == "uno_de" and "elegido" in s and not (isinstance(s["elegido"], int) and 0 <= s["elegido"] < len(xs) and vivas[s["elegido"]]):
            bad.append(f"{where}: `elegido` no es una opción que se pueda calcular")
        return any(vivas)
    d = s["d"]
    if not isinstance(d, str): bad.append(f"{where}: `d` no es un texto"); return False
    if d.startswith("materia:"):
        m = d[8:]
        if m not in MATS: bad.append(f"{where}: la materia «{m}» no existe"); return False
        if "forma" in s and not any(libro_de(x) == s["forma"] for f in FORMAS[m] for x in f): bad.append(f"{where}: ninguna forma de {m} se lee en «{s['forma']}»")
        for x in ("desde", "hasta"):
            if x in s: bad.append(f"{where}: una materia no lleva `{x}`")
        return True
    if d.startswith("examen:"):
        if d[7:] not in {b["id"] for b in EX.get("bloques", [])}: bad.append(f"{where}: el bloque «{d[7:]}» no existe")
        if s.get("hasta") not in ("comun", "todo"): bad.append(f"{where}: un bloque va hasta «comun» o «todo»")
        return True
    if not destino_ok(where, d): return False
    ps = LM[d]["piezas"]
    for x in ("desde", "hasta"):
        if x in s and s[x] not in ps: bad.append(f"{where}: «{s[x]}» no es una pieza de {d}")
    if "desde" in s and "hasta" in s and s["desde"] in ps and s["hasta"] in ps and ps.index(s["desde"]) > ps.index(s["hasta"]): bad.append(f"{where}: `desde` va después de `hasta`")
    if "forma" in s: bad.append(f"{where}: `forma` es solo para materias")
    return True


# ---------- the plans ----------
if len(PLANES) != len(P.get("planes", [])): bad.append("planes.json: hay dos planes con el mismo id")
for k in set(P) - {"_como_se_usa", "libros_como_materia", "planes"}: bad.append(f"planes.json: clave desconocida «{k}»")
for b, m in P.get("libros_como_materia", {}).items():
    if b not in DEST or not (isinstance(m, str) and m.startswith("materia:") and m[8:] in MATS): bad.append(f"planes.json libros_como_materia: «{b}» → «{m}» no es un libro de destinos.json y una materia")
examenes = [p for p in PLANES.values() if p.get("grupo") == "examen"]
if len(examenes) != 1: bad.append(f"planes.json: hay {len(examenes)} planes del examen (uno)")
for pid, p in PLANES.items():
    w = f"planes.json {pid}"
    for k in set(p) - CLAVES: bad.append(f"{w}: clave desconocida «{k}»")
    if p.get("grupo") not in GRUPOS: bad.append(f"{w}: `grupo` «{p.get('grupo')}» no es uno de {', '.join(GRUPOS)}")
    texto_ok(f"{w}.t", p.get("t"))
    for k in ("te_conviene_si", "tene_en_cuenta"): texto_ok(f"{w}.{k}", p.get(k))
    mo = p.get("motivo")
    if not (isinstance(mo, dict) and set(mo) == {"t", "fuentes"}): bad.append(f"{w}.motivo: tiene `t` y `fuentes`"); mo = {"t": "", "fuentes": []}
    texto_ok(f"{w}.motivo.t", mo["t"])
    urls = set()
    for i, f in enumerate(mo["fuentes"] or []):
        if not (isinstance(f, dict) and set(f) == {"t", "url"}): bad.append(f"{w}.motivo.fuentes[{i}]: tiene `t` y `url`"); continue
        texto_ok(f"{w}.motivo.fuentes[{i}].t", f["t"])
        if not re.fullmatch(r"https://[^\s]+", f["url"] or ""): bad.append(f"{w}.motivo.fuentes[{i}]: la dirección no es https («{f['url']}»)")
        if f["url"] in urls: bad.append(f"{w}.motivo.fuentes[{i}]: la misma dirección dos veces")
        urls.add(f["url"])
    for r in p.get("rutas", []):
        if r not in R: bad.append(f"{w}.rutas: «{r}» no es una ruta")
    if p.get("grupo") == "examen":
        reg = p.get("regla") or {}
        progs = {x["id"] for x in EX.get("programas", [])}
        if not reg.get("programas") or any(x not in progs for x in reg["programas"]): bad.append(f"{w}.regla: un programa elegido por defecto no existe")
        orden = [b for g in reg.get("orden", []) for b in g]
        if sorted(orden) != sorted(b["id"] for b in EX.get("bloques", [])): bad.append(f"{w}.regla: el orden no toma cada bloque una vez")
        t = (OUTP.get(pid) or {}).get("todo") or {}
        for c in ("minimo", "aconsejado"):
            if not ("materias" in t and "fuera" in t and t["materias"][c] + t["fuera"][c] == t.get(c) and t["fuera"][c] >= 0):
                bad.append(f"{w}: «todo» no lleva aparte las materias y lo de fuera, o no suman «todo» ({c})")
        for k in ("pasos", "extiende", "familia"):
            if k in p: bad.append(f"{w}: el plan del examen no lleva `{k}`: sus pasos salen de la regla")
        continue
    if p.get("familia") not in FAMILIAS: bad.append(f"{w}: `familia` «{p.get('familia')}» no es una de {', '.join(FAMILIAS)}")
    pasos = p.get("pasos") or []
    ids = [s.get("id") for s in pasos if isinstance(s, dict)]
    if len(set(ids)) != len(ids): bad.append(f"{w}: dos pasos con el mismo id")
    vivos = [paso_ok(f"{w}.pasos[{i}]", s) for i, s in enumerate(pasos)]
    if not any(vivos): bad.append(f"{w}: no tiene ningún paso propio que se calcule")
    for e in p.get("extiende", []):
        if not (isinstance(e, dict) and set(e) <= {"plan", "hasta"} and e.get("plan") in PLANES and PLANES[e["plan"]].get("grupo") != "examen"):
            bad.append(f"{w}.extiende: {e} no es {{plan, hasta?}} de un plan"); continue
        if "hasta" in e and e["hasta"] not in [s.get("id") for s in PLANES[e["plan"]].get("pasos", [])]: bad.append(f"{w}.extiende: «{e['hasta']}» no es un paso de {e['plan']}")
    for x in p.get("paradas", []):
        if x not in ids: bad.append(f"{w}.paradas: «{x}» no es un paso del plan")
    for k, xs in (p.get("incluye") or {}).items():
        if k not in ids: bad.append(f"{w}.incluye: «{k}» no es un paso del plan")
        for x in xs:
            if not ((isinstance(x, str) and x.startswith("materia:") and x[8:] in MATS) or es_pieza(x)): bad.append(f"{w}.incluye.{k}: «{x}» no es una materia ni una pieza")
    for i, c in enumerate(p.get("continuaciones", [])):
        if not paso_ok(f"{w}.continuaciones[{i}]", c, False): bad.append(f"{w}.continuaciones[{i}]: no se puede calcular")
    for i, v in enumerate(p.get("vueltas", [])):
        texto_ok(f"{w}.vueltas[{i}].t", v.get("t"))
        if not (v.get("piezas") and all(es_pieza(k) for k in v["piezas"])): bad.append(f"{w}.vueltas[{i}]: `piezas` no son piezas")


def ciclo(pid, pila=()):
    if pid in pila: return pila + (pid,)
    for e in PLANES.get(pid, {}).get("extiende", []):
        c = ciclo(e.get("plan"), pila + (pid,)) if isinstance(e, dict) else None
        if c: return c
    return None


for pid in PLANES:
    c = ciclo(pid)
    if c: bad.append(f"planes.json: `extiende` tiene un ciclo: {' → '.join(c)}"); break

# ---------- coherence (what the generator computed) ----------
sin_tildes = lambda t: "".join(c for c in unicodedata.normalize("NFD", norm(t)) if unicodedata.category(c) != "Mn")
def nombres(o):
    """The names a text can use for what a step brings: the title and the short name of the materia or the lectura, or
    the name of the tramo."""
    if o.startswith("materia:"): x = MATS.get(o[8:], {}); ns = [x.get("t"), x.get("corto")]
    elif o.startswith("l:"): x = CATALOGO.get(o[2:], {}); ns = [x.get("corto"), x.get("t")]
    else: ns = [TRAMO_NAME.get(o[2:])]
    return [sin_tildes(n) for n in ns if n]
for pid, p in OUTP.items():
    if p["grupo"] == "examen": continue
    for r in p["pasos"]:
        if r.get("etapa_e"): continue
        w = f"plan {pid}, paso {r['id']}"
        if r["resto"] > UMBRAL:
            bad.append(f"{w}: trae {r['resto']} h de fuera de sus piezas, de su `incluye` y de la cadena ({r['trae_por']}"
                       f"{'; opciones: ' + str([x.get('trae_por') for x in r.get('opciones', [])]) if r.get('opciones') else ''})")
        traido = set(r["trae_por"]) | {k for x in r.get("opciones", []) for k in x.get("trae_por", {})}
        for x in r.get("incluye", []):
            if x not in traido: bad.append(f"{w}: `incluye` declara «{x}» y el paso no lo trae")
        for m in r.get("completa_fuera", []):  # proposal C5: a materia completed without reading any of it is a step, or declared
            if "materia:" + m not in r.get("incluye", []): bad.append(f"{w}: completa la materia «{m}» sin leer ninguna pieza suya: va como paso o en `incluye`")
        for i, j in r.get("solapa", []):
            bad.append(f"{w}: la parte {i + 1} del «en paralelo» está, en un 85 % o más de sus horas, en la parte {j + 1}")
        for q, h in r.get("usa_de_despues", {}).items():
            if h >= UMBRAL: avisos.append(f"{w}: trae {h} h de las piezas de su paso posterior «{q}»")
        # since stage E (A5): what it brings from 4 h up, undeclared, is named in «Tené en cuenta…»
        dicho = sin_tildes(PLANES.get(pid, {}).get("tene_en_cuenta") or "")
        sin_nombre = {}
        for x in [r] + [x for x in r.get("opciones", []) if "trae_por" in x]:
            for o, h in x["trae_por"].items():
                if h >= NOMBRAR and o not in r.get("incluye", []) and not any(n in dicho for n in nombres(o)): sin_nombre[o] = max(h, sin_nombre.get(o, 0))
        for o, h in sin_nombre.items(): avisos.append(f"{w}: trae {h} h de «{(nombres(o) or [o])[0]}» ({o}) y «Tené en cuenta…» no lo nombra")

def hondo(pid, pila=()):
    p = PLANES.get(pid) or {}
    return 1 + max((hondo(e["plan"], pila + (pid,)) for e in p.get("extiende", []) if e.get("plan") in PLANES and e["plan"] not in pila), default=0)
for pid in PLANES:
    if hondo(pid) > 3: avisos.append(f"plan {pid}: profundidad {hondo(pid)} (más de 3 planes encadenados)")
etapa_e = sum(1 for p in OUTP.values() for r in p.get("pasos", []) if r.get("etapa_e"))

# ---------- coverage ----------
META = {}  # each goal book, with the routes (or the file of progtool/tramos/) where its tramos live
for owner, b, row in ROWS:
    META.setdefault(DEST.get(b, {}).get("parte_de") or b, set()).add(owner)
COMO_MATERIA = P.get("libros_como_materia", {})
for b in sorted(META):
    if b in COMO_MATERIA: continue
    x = DOUT["libros"].get(b)
    if x is None: bad.append(f"{b}: libro meta de {', '.join(sorted(META[b]))} sin destino en site/data/destinos.json"); continue
    if not x["en_planes"] and x["sin_plan"] > UMBRAL: bad.append(f"{b}: ningún plan lo lee entero, y {x['sin_plan']} h de sus piezas no las lee ningún plan")
nombrados = set()
for p in PLANES.values():
    for s in (p.get("pasos") or []) + (p.get("continuaciones") or []):
        for x in [s] + s.get("en_paralelo", []) + s.get("uno_de", []):
            if isinstance(x.get("d"), str): nombrados.add(x["d"])
            if x.get("forma"): nombrados.add(x["forma"])
for b, e in DEST.items():
    if "objetivo" in e and b not in nombrados: bad.append(f"{b}: destino propio que no es paso ni continuación de ningún plan")
for b, m in COMO_MATERIA.items():
    if m not in nombrados: bad.append(f"{b}: su materia ({m}) no es paso ni continuación de ningún plan")
absorbe = {}
for p in PLANES.values():
    for r in p.get("rutas", []): absorbe.setdefault(r, []).append("plan:" + p["id"])


def destino_existe(t):
    if not isinstance(t, str): return False
    if t.startswith("destino:"): return t[8:] in DOUT["libros"]
    if t.startswith("plan:"): return t[5:] in PLANES
    if t.startswith("materia:"): return t[8:] in MATS
    return False


copiados = {}
for x in list(DOUT["libros"].values()) + list(DOUT["materias"].values()) + OUT["planes"]:
    for t in x.get("textos", []):
        key = (t["ruta"], t["campo"], t.get("lectura"), t.get("i"))
        copiados[key] = copiados.get(key, 0) + 1
RR = RD.get("rutas", {})
for rid, s in R.items():
    w = f"rutas_destino.json {rid}"
    x = RR.get(rid)
    if x is None: bad.append(f"{w}: la ruta no tiene lugar"); continue
    la = x.get("lleva_a")
    if not destino_existe(la) or la.startswith("destino:"): bad.append(f"{w}: `lleva_a` «{la}» no es un plan ni una materia")
    if la and la.startswith("plan:") and absorbe.get(rid) != [la]: bad.append(f"{w}: lleva a {la}, y las `rutas` de los planes dicen {absorbe.get(rid, [])}")
    if la and la.startswith("materia:") and absorbe.get(rid): bad.append(f"{w}: lleva a {la}, y está en las `rutas` de {absorbe[rid]}")
    c = x.get("campos", {})
    for k, v in s.items():
        if k not in c: bad.append(f"{w}: el campo «{k}» no tiene lugar"); continue
        t = c[k]
        if t is None:
            if k not in NULOS: bad.append(f"{w}: el campo visible «{k}» no puede desaparecer")
            continue
        if k == "units":
            for u in v:
                tu = t.get(u["lectura"]) if isinstance(t, dict) else None
                if not destino_existe(tu): bad.append(f"{w}: la unidad {u['lectura']} no tiene lugar («{tu}»)")
                elif copiados.get((rid, "units", u["lectura"], None)) != 1: bad.append(f"{w}: la unidad {u['lectura']} no se copió una vez")
            continue
        if isinstance(t, list):
            if not (isinstance(v, list) and len(t) == len(v)): bad.append(f"{w}: `{k}` va ítem por ítem ({len(v) if isinstance(v, list) else '?'} ítems)"); continue
            for i, ti in enumerate(t):
                if not destino_existe(ti): bad.append(f"{w}: {k}[{i}] va a «{ti}», que no existe")
                elif copiados.get((rid, k, None, i)) != 1: bad.append(f"{w}: {k}[{i}] no se copió una vez")
            continue
        if not destino_existe(t): bad.append(f"{w}: «{k}» va a «{t}», que no existe")
        elif copiados.get((rid, k, None, None)) != 1: bad.append(f"{w}: «{k}» no se copió una vez")
    for k in set(c) - set(s): bad.append(f"{w}: «{k}» no es un campo de la ruta")
for rid in set(RR) - set(R): bad.append(f"rutas_destino.json: «{rid}» no es una ruta")

g = {x: sum(1 for p in PLANES.values() if p.get("grupo") == x) for x in GRUPOS}
print("\n".join(bad) if bad else "sin problemas")
if avisos: print("avisos (no fallan):\n  " + "\n  ".join(avisos))
print(f"planes: {len(PLANES)} ({', '.join(f'{k}: {v}' for k, v in g.items())}), destinos libro: {len(DOUT['libros'])}, libros como materia: {len(COMO_MATERIA)}, "
      f"rutas: {len(RR)}, textos copiados: {sum(copiados.values())}, pasos de la etapa E: {etapa_e}, avisos: {len(avisos)}; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
