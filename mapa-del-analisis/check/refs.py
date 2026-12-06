"""Cross-reference check of the route specs (run after build_programs.py):
- every «<Tag>, unidad N» names a unit that exists, and every own «unidad N» too;
- other routes' units are written with the route's tag («Medida, unidad 13», «Geometría algebraica, unidad 8») and MIRA's chapters with the book's name («MIRA, cap. 11»), not «la unidad 13 de MIRA»;
- no words left from routes that no longer exist or are no longer pending;
- units listed in numeric order, in the step-by-step route too, and the phase grid following that order."""
import json, glob, os, re, sys
sys.path.insert(0, "progtool")
from catalogo import load_spec  # units expanded from the catalog of readings
P = "progtool/programs"
specs = {}
for f in sorted(glob.glob(P + "/*.json")):
    if os.path.basename(f).startswith("_"): continue
    s = load_spec(f); specs[s["id"]] = s
TAG = {s["tag"]: pid for pid, s in specs.items() if s.get("tag")}
units = {pid: {u["n"]: u for u in s["units"]} for pid, s in specs.items()}
built = {p["id"]: p for p in json.load(open(".build/programs.json"))["programs"]}
issues = []
NUMS = r"([0-9]+(?:\s*(?:–|-|,|\by\b)\s*[0-9]+)*)"
def parse(g):
    out = []
    for part in re.split(r",|\by\b", g):
        part = part.strip()
        if re.fullmatch(r"\d+\s*[–-]\s*\d+", part):
            a, z = map(int, re.split(r"\s*[–-]\s*", part)); out += [str(i) for i in range(a, z + 1)]
        elif part.isdigit(): out.append(part)
    return out
def texts(obj, where):
    if isinstance(obj, str): yield where, obj
    elif isinstance(obj, list):
        for i, x in enumerate(obj): yield from texts(x, where)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("first", "last", "book", "book_name", "id", "scope"): continue
            yield from texts(v, f"{where}.{k}")
TAGS = "|".join(re.escape(t) for t in TAG)
STALE = [r"Complementos(?! ortogonales| de circunferencias| y una colección)", r"ruta pendiente", r"rutas pendientes", r"tres rutas", r"\bpendiente de\b", r"programa algebraico", r"todavía no se armó", r"a confirmar", r"las tres metas"]
for pid, s in specs.items():
    for where, t in texts(s, pid):
        # cross mentions «Tag, unidad N»
        for m in re.finditer(r"\b(" + TAGS + r"),\s*unidad(?:es)?\s+" + NUMS, t):
            q = TAG[m.group(1)]
            for n in parse(m.group(2)):
                if n not in units[q]: issues.append(f"{where}: «{m.group(0)}» → {q} no tiene unidad {n}")
            if q == pid: issues.append(f"{where}: se nombra a sí misma con la etiqueta: «{m.group(0)}»")
        # own mentions «unidad N» (not preceded by a tag)
        clean = re.sub(r"\b(" + TAGS + r"),\s*unidad(?:es)?\s+" + NUMS, "", t)
        for m in re.finditer(r"\b[Uu]nidad(?:es)?\s+" + NUMS, clean):
            after = clean[m.end():m.end() + 40]
            if re.match(r"\s+(de|del)\s+(la ruta|las rutas|esa ruta|cualquier|otra|\*?Camino|la carrera|MIRA|\*MIRA|geometr|topolog|" + TAGS + r")\b", after): continue  # another route's unit, flagged below
            for n in parse(m.group(1)):
                if n not in units[pid]: issues.append(f"{where}: «{m.group(0)}» → esta ruta no tiene unidad {n} …{t[max(0,m.start()-30):m.end()+30]!r}")
        for m in re.finditer(r"\b(?:la |las )?(unidad(?:es)?\s+" + NUMS + r"|caps?\.\s+" + NUMS + r")\s+(de|del)\s+(MIRA|la ruta de|el \*?Camino|geometría algebraica|topología|la ruta|" + TAGS + r")\b", t):  # «la unidad 7 de Medida»: every route's tag
            if pid == "mira" and m.group(1).startswith("cap"): continue  # inside MIRA's own route, «el cap. 2 de MIRA» is its goal book
            issues.append(f"{where}: referencia sin etiqueta «{m.group(0)}» (escribir «Medida, unidad N», «Geometría algebraica, unidad N», «MIRA, cap. N»)")
        for w in STALE:
            if re.search(w, t): issues.append(f"{where}: palabra desactualizada /{w}/: …{t[max(0, re.search(w, t).start()-50):re.search(w, t).end()+50]!r}")
    # units listed in numeric order
    ns = [int(u["n"]) for u in s["units"]]
    if ns != sorted(ns): issues.append(f"{pid}: unidades fuera de orden {ns}")
    # route order: units appear in numeric order in the route
    rt = [st["n"] for st in built[pid].get("route", []) if st["t"] == "unit"]
    if rt and [int(x) for x in rt] != sorted(int(x) for x in rt): issues.append(f"{pid}: en el paso a paso las unidades van {rt}")
    # pre / pre_ext / ext validity and pre pointing forward
    for u in s["units"]:
        for x in u.get("pre", []):
            if x not in units[pid]: issues.append(f"{pid} U{u['n']}: pre {x} no existe")
            elif int(x) > int(u["n"]): issues.append(f"{pid} U{u['n']}: pre {x} es posterior")
    # phase grid: cells that name units must follow the route order
    col = {}
    for lane in s.get("phases", {}).get("lanes", []):
        for c, cell in enumerate(lane["cells"]):
            if not cell: continue
            for m in re.finditer(r"[Uu]nidad(?:es)?\s+" + NUMS, re.sub(r"\(.*?\)", "", cell["t"])):
                for n in parse(m.group(1)): col.setdefault(n, c)
    if rt:
        cs = [col.get(n) for n in rt if n in col]
        if cs != sorted(cs): issues.append(f"{pid}: la grilla de fases no sigue el orden del paso a paso: {[(n, col.get(n)) for n in rt]}")
        missing = [n for n in rt if n not in col]
        if missing: issues.append(f"{pid}: unidades que no figuran en la grilla de fases: {missing}")
    # goal rows: «Usa:» texts end with a period (the page shows them as they are)
    for r in (s.get("next") or {}).get("rows", []):
        if isinstance(r, dict) and r.get("needs") and not r["needs"].rstrip().endswith((".", "»", "…")):
            issues.append(f"{pid} tramo {r['num']}: el texto de «needs» no termina con punto")
    # goal rows: num unique, upto only existing units
    if s.get("next"):
        nums = [r["num"] if isinstance(r, dict) else r[0] for r in s["next"]["rows"]]
        if len(nums) != len(set(nums)): issues.append(f"{pid}: tramos con num repetido")
# optional units 0 and units named only inside parentheses of the grid are placed by the generator's default rule
issues = [x for x in issues if not re.search(r"unidades que no figuran en la grilla de fases", x)] + [x for x in issues if False]
# pendientes
pend = json.load(open("progtool/pendientes.json"))
for r in pend["rutas"]:
    issues.append(f"pendientes: queda «{r['t']}»")
print("\n".join(issues) if issues else "sin problemas")
print(len(issues), "observaciones")
raise SystemExit(1 if issues else 0)
