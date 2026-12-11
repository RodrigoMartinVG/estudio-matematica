"""The exams and the level of the materias (model v4, stage C; run after build_programs.py):
- progtool/examenes.json is well formed: each program has its exam, class (general or grado), official page (https),
  the date it was read and how it is taken; each mark is 1, 0.5, 0.25 or "supone", of a materia that exists, and has
  its source (`fuente`, https, and `cita`, the words of the syllabus) unless it is provisional (`provisorio`: it comes
  from the design's catalog), which this check only counts and warns about;
- the general exams are five, and every materia of the level calificacion is in exactly one block of the qualifying exam
  (a block can name other materias of its area, which do not count);
- every problem of «Comprobá» has a class of exam (by the longest prefix of its title, `examenes_comprueba`); a prefix
  that serves no problem yet only warns; a prefix that is one program's exam names it (`programa`, one of «programas»:
  the mock exams of the page go by it);
- the exams of one area are measured (those with problems of class A in a materia's path); the list by hand
  (`examenes_de_area`) has only materias whose path has none, each entry with its source (https) and its quote;
- every materia of the level calificacion has at least one problem of a general qualifying exam (class G) in its path,
  except those listed below as pending, which only warn (and warn too if they already have one, to take them out);
- what a program asks that the path of the materia does not teach (`fuera`, in a numeric mark) names a topic and a
  piece of the site that exists and is not of that path, or null (temas_fuera, at the end);
- the site's data (site/data/materias.json and site/data/examenes.json) are the generator's: a ficha per materia, the
  blocks and programs with their costs (the minimum never above the advised cost), and the mock exams with pieces that
  exist."""
import json, os, re, sys
sys.path.insert(0, "progtool")
from catalogo import CATALOGO, load_materias

B = json.load(open(".build/programs.json"))
X = json.load(open("progtool/examenes.json"))
MS = {m["id"]: m for m in load_materias()}
bad, avisos = [], []
# Materias of calificacion allowed, for a stated reason, to have no problem of a general exam in their path yet (id: reason).
# Empty since stage C: every one has at least one.
SIN_G = {}
MARCAS = (1, 0.5, 0.25, "supone")
https = lambda u: isinstance(u, str) and u.startswith("https://")

# ---- progtool/examenes.json
for k in ("_como_se_usa", "programas", "bloques", "clases", "examenes_comprueba"):
    if k not in X: bad.append(f"examenes.json: falta «{k}»")
prov = sin_fuente = 0
ids = [p.get("id") for p in X.get("programas", [])]
if len(set(ids)) != len(ids): bad.append("examenes.json: dos programas con el mismo id")
for p in X.get("programas", []):
    w = f"examenes.json, programa {p.get('id')}"
    if p.get("clase") not in ("general", "grado"): bad.append(f"{w}: clase {p.get('clase')!r}")
    for k in ("t", "examen", "leido", "como_se_rinde"):
        if not (isinstance(p.get(k), str) and p[k].strip()): bad.append(f"{w}: falta «{k}»")
    if not https(p.get("url")): bad.append(f"{w}: la página del temario («url») no es https")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(p.get("leido", ""))): bad.append(f"{w}: «leido» es una fecha AAAA-MM-DD")
    for mid, v in (p.get("materias") or {}).items():
        wm = f"{w}, {mid}"
        if mid not in MS: bad.append(f"{wm}: la materia no existe"); continue
        if not isinstance(v, dict): bad.append(f"{wm}: cada materia es {{marca, fuente, cita, temas}}"); continue
        if v.get("marca") not in MARCAS: bad.append(f"{wm}: la marca {v.get('marca')!r} no es 1, 0.5, 0.25 ni \"supone\"")
        if not isinstance(v.get("temas", []), list): bad.append(f"{wm}: «temas» es una lista")
        if v.get("provisorio"): prov += 1; continue
        if not https(v.get("fuente")) or not (isinstance(v.get("cita"), str) and v["cita"].strip()):
            bad.append(f"{wm}: una marca no provisoria tiene su fuente (https) y su cita"); sin_fuente += 1
if prov: avisos.append(f"{prov} marcas provisorias, sin su fuente en el temario todavía (salen del catálogo del diseño)")
gen = [p for p in X.get("programas", []) if p.get("clase") == "general"]
if len(gen) != 5: bad.append(f"examenes.json: hay {len(gen)} calificaciones generales, no 5 (la regla de nivel cuenta sobre 5)")
AREA_MANO = X.get("examenes_de_area", [])
for e in AREA_MANO:
    if not (isinstance(e.get("t"), str) and e["t"].strip()): bad.append("examenes.json: un examen de área sin nombre")
    if not https(e.get("fuente")) or not (isinstance(e.get("cita"), str) and e["cita"].strip()): bad.append(f"examenes.json, examen de área «{e.get('t')}»: le falta su fuente (https) o su cita")
    for mid in e.get("materias", []):
        if mid not in MS: bad.append(f"examenes.json, examen de área «{e.get('t')}»: la materia {mid} no existe")
calif = [mid for mid, m in MS.items() if m.get("nivel") == "calificacion"]
en = [mid for b in X.get("bloques", []) for mid in b.get("materias", [])]
for b in X.get("bloques", []):
    for mid in b.get("materias", []):
        if mid not in MS: bad.append(f"examenes.json, bloque {b.get('id')}: la materia {mid} no existe")
for mid in calif:
    if en.count(mid) != 1: bad.append(f"examenes.json: la materia de calificación {mid} está en {en.count(mid)} bloques, no en uno")

# ---- the class of every problem of «Comprobá»
CL = X.get("clases", {})  # the name of each class: a text, or {t}
for c, v in CL.items():
    if not (isinstance(v, str) and v.strip()) and not (isinstance(v, dict) and isinstance(v.get("t"), str)): bad.append(f"examenes.json: la clase {c} no tiene nombre")
PREF = sorted(X.get("examenes_comprueba", []), key=lambda e: -len(e.get("prefijo", "")))
for e in PREF:
    if e.get("clase") not in CL: bad.append(f"examenes.json: el prefijo «{e.get('prefijo')}» tiene la clase {e.get('clase')!r}")
    if not e.get("institucion") or not e.get("prefijo", "").startswith(e["institucion"]): bad.append(f"examenes.json: el prefijo «{e.get('prefijo')}» no empieza por su institución")
    if "programa" in e and e["programa"] not in {q.get("id") for q in X.get("programas", [])}: bad.append(f"examenes.json: el prefijo «{e.get('prefijo')}» nombra el programa {e['programa']!r}, que no está en «programas»")
clase = lambda t: next((e for e in PREF if t.startswith(e["prefijo"])), None)
used, probs, n = set(), {}, 0
for lid, d in B["lecturas"].items():
    probs["l:" + lid] = [c for c in d.get("control") or [] if isinstance(c, dict)]
for p in B["rutas"] + B.get("sin_ruta", []):
    for r in p["tramos"]: probs["t:" + r["id"]] = [c for c in r.get("control") or [] if isinstance(c, dict)]
by_class, distinct = {}, set()
for k, cs in probs.items():
    for c in cs:
        n += 1; e = clase(c.get("t", ""))
        if not e: bad.append(f"{k}: el problema «{c.get('t')}» no tiene clase de examen (examenes_comprueba)"); continue
        used.add(e["prefijo"])
        if (c.get("t"), c.get("url")) not in distinct: distinct.add((c.get("t"), c.get("url"))); by_class[e["clase"]] = by_class.get(e["clase"], 0) + 1
for e in PREF:
    if e["prefijo"] not in used: avisos.append(f"el prefijo «{e['prefijo']}» de examenes.json no sirve todavía a ningún problema")
# the list by hand of the exams of one area: only for a materia whose path has no problem of class A (the rest is measured)
for e in AREA_MANO:
    for mid in e.get("materias", []):
        cam = (MS.get(mid) or {}).get("camino", [])
        if any((clase(c.get("t", "")) or {}).get("clase") == "A" for k in cam for c in probs.get(k, [])):
            bad.append(f"examenes.json, examen de área «{e.get('t')}»: {mid} ya tiene problemas de un examen de área en su camino; sobra en la lista a mano")

# ---- each materia of calificacion has a problem of a general exam in its path
F = B.get("fichas", {})
for mid in calif:
    g = len((F.get(mid, {}).get("problemas") or {}).get("G", []))
    if not g and mid in SIN_G: avisos.append(f"{mid}: ningún problema de una calificación general en su camino ({SIN_G[mid]})")
    elif not g: bad.append(f"{mid}: es de calificación y no tiene ningún problema de una calificación general en su camino")
    elif mid in SIN_G: avisos.append(f"{mid}: ya tiene {g} problemas de calificación general: sacarla de SIN_G")

# ---- the site's data
D = {f: json.load(open(os.path.join("site", "data", f))) for f in ("materias.json", "examenes.json")}
if D["materias.json"] != F: bad.append("site/data/materias.json no es lo que escribió el generador: correr progtool/build_programs.py")
if D["examenes.json"] != B.get("examenes"): bad.append("site/data/examenes.json no es lo que escribió el generador: correr progtool/build_programs.py")
for mid in MS:
    if mid not in F: bad.append(f"{mid}: no tiene ficha en site/data/materias.json")
for mid, f in F.items():
    for c, ps in (f.get("problemas") or {}).items():
        if c not in CL: bad.append(f"{mid}: problemas de una clase {c!r} que no está en «clases»")
        for k, i in ps:
            if k not in (MS.get(mid) or {}).get("camino", []) or i >= len(probs.get(k, [])): bad.append(f"{mid}: el problema [{k}, {i}] no está en su camino")
    h = f.get("desde_cero", {})
    if h and h["minimo"]["horas"] > h["aconsejado"]["horas"]: bad.append(f"{mid}: desde cero, el mínimo supera al aconsejado")
E = B.get("examenes", {})
for d in E.get("bloques", []) + [E.get("calificacion", {})] + E.get("programas", []):
    for k, h in (d.get("horas") or {}).items():
        if h["minimo"]["horas"] > h["aconsejado"]["horas"]: bad.append(f"examenes: {d.get('id', 'calificación')}, {k}: el mínimo supera al aconsejado")
for s in E.get("simulacro", []):
    if s.get("clase") not in CL: bad.append(f"simulacro «{s.get('t')}»: sin clase de examen")
    if len(s.get("p", [])) < 2: bad.append(f"simulacro «{s.get('t')}»: menos de dos problemas")
    for q in s.get("p", []):
        for k in q[1]:
            if k not in probs: bad.append(f"simulacro «{s.get('t')}»: la pieza {k} no existe")

def temas_fuera():
    """What a program asks that the path of the materia does not teach (`fuera`, model v4, stage C): a list in a numeric
    mark (1, 0.5 or 0.25), never in one of «supone»; each entry has its topic (`t`, not empty), the smallest piece of the
    site that teaches it (`en`: «l:<lectura>» or «t:<tramo>», of any role and materia but never of the path of the same
    materia) or null when no piece does, and optionally a short `nota`, shown on the page, whose links ([[l:…]], [[t:…]],
    [[m:…]], [[r:…]]) point to something that exists. Returns the count of topics with and without a piece."""
    tok = re.compile(r"\[\[([lmtr]):([^\]|]+)(?:\|[^\]]*)?\]\]")
    rutas = {p["id"] for p in B["rutas"]}
    existe = lambda kind, v: (kind in "lt" and f"{kind}:{v}" in probs) or (kind == "m" and v in MS) or (kind == "r" and v in rutas)
    con = sin = 0
    for p in X.get("programas", []):
        for mid, v in (p.get("materias") or {}).items():
            if not isinstance(v, dict) or "fuera" not in v: continue
            w = f"examenes.json, programa {p.get('id')}, {mid}"
            if v.get("marca") not in (1, 0.5, 0.25): bad.append(f"{w}: «fuera» va solo en una marca numérica, no en {v.get('marca')!r}"); continue
            fs = v["fuera"]
            if not isinstance(fs, list) or not fs: bad.append(f"{w}: «fuera» es una lista no vacía"); continue
            camino = set((MS.get(mid) or {}).get("camino", []))
            vistos = set()
            for e in fs:
                if not isinstance(e, dict) or set(e) - {"t", "en", "nota"} or "en" not in e: bad.append(f"{w}: cada entrada de «fuera» es {{t, en, nota}} ({e!r})"); continue
                t = e.get("t")
                if not (isinstance(t, str) and t.strip()): bad.append(f"{w}: una entrada de «fuera» sin tema («t»)"); continue
                if t in vistos: bad.append(f"{w}: el tema «{t}» está dos veces en «fuera»")
                vistos.add(t)
                en = e["en"]
                if en is None: sin += 1
                elif not isinstance(en, str) or en not in probs: bad.append(f"{w}, «{t}»: «en» {en!r} no es una lectura (l:…) ni un tramo (t:…) que exista")
                elif en in camino: bad.append(f"{w}, «{t}»: «en» {en} es del camino de la misma materia; entonces el camino lo enseña")
                else: con += 1
                if "nota" in e:
                    if not (isinstance(e["nota"], str) and e["nota"].strip()): bad.append(f"{w}, «{t}»: «nota» vacía"); continue
                    for kind, x in tok.findall(e["nota"]):
                        if not existe(kind, x): bad.append(f"{w}, «{t}»: el enlace [[{kind}:{x}]] de la nota no apunta a nada")
    return con, sin


fuera_con, fuera_sin = temas_fuera()

print("\n".join(bad) if bad else "sin problemas")
for a in avisos: print("aviso:", a)
print(f"programas: {len(X.get('programas', []))} ({len(gen)} generales), marcas: {sum(len(p.get('materias') or {}) for p in X.get('programas', []))} "
      f"({prov} provisorias); problemas: {len(distinct)} distintos en {n} lugares ({', '.join(f'{c}: {by_class[c]}' for c in CL if c in by_class)}); "
      f"simulacros: {len(E.get('simulacro', []))}; avisos {len(avisos)}; problemas {len(bad)}")
print(f"fuera de los caminos: {fuera_con + fuera_sin} temas, {fuera_con} con una pieza del sitio que los enseña y {fuera_sin} sin pieza")
raise SystemExit(1 if bad else 0)
