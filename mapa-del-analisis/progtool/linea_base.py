"""Línea de base del modelo v3 (paso 1 de DISENO-MODELO-V3.md): lo que el sitio calcula hoy, guardado en un
vocabulario que no depende del modelo, para explicar después cada diferencia que traiga el refactor.

Guarda, con lecturas y tramos por su identificador y páginas como (libro, página):
- los rangos de páginas de todo lo que se lee: lecturas (principal, complementos, opcionales y alternativas), tramos
  y lecturas al lado (`lado`, que progtool/rangos.py no guarda);
- por ruta: su costo, lo que pide desde cero (con sus páginas, comprobadas contra el costo), sus pasos en orden, su
  arranque, su etapa, sus referencias a otras rutas tal como están escritas y las rutas en las que se apoya;
- por pieza: lo que «¿Qué me falta?» le pide antes, con la misma regla que la página;
- la base: materias y recorridos sugeridos;
- con --plan, los totales y los bloques de «Mi plan» para planes de ejemplo, leídos de la página en Chrome sin ventana;
- los índices de libros con defectos, y si alguno cambia un rango en uso.

Uso, desde mapa-del-analisis/:  python3 progtool/linea_base.py [--plan]
Escribe linea-base/linea-base.json; el resumen legible es linea-base/README.md, que se escribe a mano a partir de esto.
"""
import copy
import datetime
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "progtool"))
import books  # noqa: E402
from catalogo import load_spec  # noqa: E402

OUT = os.path.join(ROOT, "linea-base", "linea-base.json")


def compress(pages):
    """{book: set of pages} -> {book: [[a, b], ...]}, sorted."""
    out = {}
    for bk in sorted(pages):
        rs, ps = [], sorted(pages[bk])
        for p in ps:
            if rs and p == rs[-1][1] + 1: rs[-1][1] = p
            else: rs.append([p, p])
        out[bk] = rs
    return out


def page_set(ranges):
    s = {}
    for bk, a, b in ranges:
        if a and b: s.setdefault(bk, set()).update(range(a, b + 1))
    return s


def merge(into, other):
    for bk, ps in other.items(): into.setdefault(bk, set()).update(ps)


def count(pages):
    return sum(len(v) for v in pages.values())


# ---------- Everything that is read, with its range ----------

def load():
    subprocess.run([sys.executable, os.path.join(ROOT, "progtool", "build_programs.py")], check=True, stdout=subprocess.DEVNULL)
    specs = {s["id"]: s for s in (load_spec(f) for f in sorted(glob.glob(os.path.join(ROOT, "progtool", "programs", "*.json")))
                                  if not os.path.basename(f).startswith("_"))}
    built = json.load(open(os.path.join(ROOT, ".build", "programs.json"), encoding="utf-8"))
    return specs, built


def reading_specs(specs, built):
    """Every range spec in use, under a stable key: l:<lectura>|<kind>|<i>, t:<tramo>, t:<tramo>|lado|<i>."""
    out = {}
    progs = {p["id"]: p for p in built["programs"]}
    for pid, s in specs.items():
        for u in s.get("units", []):
            for kind in ("main", "comp", "optr", "alt"):
                for i, r in enumerate(u.get(kind) or []):
                    if r.get("book") in books.BOOKS:
                        out.setdefault(f"l:{u['lectura']}|{kind}|{i}", r)
        nx = s.get("next") or {}
        rows = [r for r in nx.get("rows", []) if isinstance(r, dict)]
        brows = (progs[pid].get("next") or {}).get("rows", [])
        assert len(rows) == len(brows), pid
        for r, br in zip(rows, brows):
            bk = r.get("book", nx.get("book"))
            if bk in books.BOOKS and r.get("first"):
                out[f"t:{br['id']}"] = dict(r, book=bk, label=r["num"])
            for i, x in enumerate(r.get("lado") or []):
                if x.get("book") in books.BOOKS:
                    out[f"t:{br['id']}|lado|{i}"] = x
    return out


def resolve_all(rspecs):
    out = {}
    for k, r in rspecs.items():
        x = books.resolve(r)
        out[k] = [r["book"], x.get("a"), x.get("b")]
    return out


# ---------- Defective tables of contents: does any range in use depend on them? ----------

def toc_defects():
    """Books whose table of contents has entries without a page, titles with NUL bytes, or backward page jumps."""
    found = {}
    for bk, B in books.BOOKS.items():
        es = B.get("es") or []
        none = [e["title"] for e in es if e.get("page") is None]
        nul = [e["title"].replace("\x00", "") for e in es if "\x00" in e.get("title", "")]
        back, top = [], -1
        for e in es:
            if e.get("page") is None: continue
            if e["page"] < top: back.append(f"{e['title']} (p. {e['page'] + 1})")
            top = max(top, e["page"])
        if none or nul or back:
            found[bk] = {"sin_pagina": none, "con_nul": nul, "saltos_atras": back}
    return found


def toc_impact(defects, rspecs, now):
    """Resolve again every range of those books with the defective entries removed or cleaned; list what changes."""
    saved = {bk: books.BOOKS[bk]["es"] for bk in defects}
    try:
        for bk in defects:
            clean, top = [], -1
            for e in saved[bk]:
                if e.get("page") is None: continue
                if e["page"] < top: continue
                top = max(top, e["page"])
                clean.append(dict(e, title=e["title"].replace("\x00", "")))
            books.BOOKS[bk]["es"] = clean
        changed, used = {}, {}
        for k, r in rspecs.items():
            if r["book"] not in defects: continue
            used[r["book"]] = used.get(r["book"], 0) + 1
            try:
                x = books.resolve(r); new = [r["book"], x.get("a"), x.get("b")]
            except ValueError as err:
                new = [r["book"], None, str(err)]
            if new != now[k]: changed[k] = {"hoy": now[k], "sin_defectos": new}
        return used, changed
    finally:
        for bk, es in saved.items(): books.BOOKS[bk]["es"] = es


# ---------- Routes and pieces ----------

def unit_lectura(built):
    return {(p["id"], u["n"]): u["lectura"] for p in built["programs"] for u in p["units"]}


def node_lectura(built, ul):
    return {n["id"]: ul[(m["p"], m["n"])] for n in built["graph"]["nodes"] for m in n.get("members", []) if "n" in m}


def ref_id(e, built_by_id, ul):
    q = built_by_id[e["p"]]
    if e.get("n") is not None:
        return "l:" + ul[(e["p"], e["n"])]
    row = next(r for r in q["next"]["rows"] if r["num"] == e["meta"])
    return "t:" + row["id"]


def page_closure(target, by_id):
    """What «¿Qué me falta?» asks before a unit ({p, n}) or a goal tramo ({p, i}): the page's needItems, kept as is.
    A unit brings its own non-optional `pre` and its fuerte `pre_ext`; a tramo brings the earlier tramos of its book,
    with their `upto` units and fuerte `ext`. A reading shared by several routes is followed in the first route met."""
    U, T, todo = {}, {}, [(target, False)]
    while todo:
        x, own = todo.pop()
        q = by_id.get(x["p"])
        if q is None: continue
        if x.get("n") is not None:
            u = next((v for v in q["units"] if v["n"] == x["n"]), None)
            if u is None or (own and u.get("opt")) or u["lectura"] in U: continue
            U[u["lectura"]] = q["id"]
            todo += [({"p": q["id"], "n": m}, True) for m in u.get("pre", [])]
            todo += [(e, False) for e in u.get("pre_ext", []) if e.get("w") == "fuerte"]
        else:
            rows = (q.get("next") or {}).get("rows", [])
            i = x["i"] if x.get("i") is not None else next((k for k, r in enumerate(rows) if r["num"] == x["meta"]), -1)
            if i < 0: continue
            for j in range(i + 1):
                r = rows[j]
                if r["book"] != rows[i]["book"] or r["id"] in T: continue
                T[r["id"]] = q["id"]
                todo += [({"p": q["id"], "n": n}, True) for n in r.get("upto", [])]
                todo += [(e, False) for e in r.get("ext", []) if e.get("w") == "fuerte"]
    return U, T


def routes_and_pieces(specs, built, ranges):
    by_id = {p["id"]: p for p in built["programs"]}
    ul = unit_lectura(built); nl = node_lectura(built, ul)
    lect_pages = {}
    for k, (bk, a, b) in ranges.items():
        m = re.match(r"l:([^|]+)\|main\|", k)
        if m and a: lect_pages.setdefault(m.group(1), {}).setdefault(bk, set()).update(range(a, b + 1))
    tramo_pages = {k[2:]: {bk: set(range(a, b + 1))} for k, (bk, a, b) in ranges.items() if "|" not in k and a}
    routes, pieces, problems = {}, {}, []
    for p in built["programs"]:
        pid = p["id"]
        steps = []
        for st in p.get("route", []):
            if st["t"] == "unit":
                steps.append({"l": ul[(pid, st["n"])], "opt": bool(st.get("opt"))})
            else:
                steps.append({"t": p["next"]["rows"][st["i"]]["id"]})
        refs, usa = [], {"fuerte": set(), "puntual": set(), "opt": set()}
        for u in p["units"]:
            for e in u.get("pre_ext", []):
                refs.append({"de": "l:" + u["lectura"], "a": ref_id(e, by_id, ul), "ruta": e["p"], "w": e["w"]})
                usa[e["w"]].add(e["p"])
        for r in (p.get("next") or {}).get("rows", []):
            for e in r.get("ext", []):
                refs.append({"de": "t:" + r["id"], "a": ref_id(e, by_id, ul), "ruta": e["p"], "w": e["w"]})
                usa[e["w"]].add(e["p"])
        req_l = sorted({nl[n] for n in p.get("req", {}).get("u", [])})
        req_t = sorted(p.get("req", {}).get("t", []))
        own_l = sorted({u["lectura"] for u in p["units"] if not u.get("opt")})
        own_t = [r["id"] for r in (p.get("next") or {}).get("rows", [])]
        pages, own_pages = {}, {}
        for L in req_l: merge(pages, lect_pages.get(L, {}))
        for t in req_t: merge(pages, tramo_pages.get(t, {}))
        for L in own_l: merge(own_pages, lect_pages.get(L, {}))
        for t in own_t: merge(own_pages, tramo_pages.get(t, {}))
        c = p.get("costo", {})
        if c and count(pages) != c.get("desde_cero"):
            problems.append(f"{pid}: las páginas desde cero dan {count(pages)} y el costo dice {c.get('desde_cero')}")
        if c and count(own_pages) != c.get("propias"):
            problems.append(f"{pid}: las páginas propias dan {count(own_pages)} y el costo dice {c.get('propias')}")
        routes[pid] = {"tag": p.get("tag"), "costo": c, "etapa": p.get("etapa"), "arranque": p.get("arranque"),
                       "pasos": steps, "desde_cero": {"lecturas": req_l, "tramos": req_t},
                       "paginas_desde_cero": compress(pages), "referencias": refs,
                       "se_apoya_en": {w: sorted(v) for w, v in usa.items()}}
        for u in p["units"]:
            U, T = page_closure({"p": pid, "n": u["n"]}, by_id)
            U.pop(u["lectura"], None)
            pieces[f"{pid}|l:{u['lectura']}"] = {"pre": [ul[(pid, m)] for m in u.get("pre", [])], "opt": bool(u.get("opt")),
                                                  "antes": sorted(["l:" + x for x in U] + ["t:" + x for x in T])}
        for i, r in enumerate((p.get("next") or {}).get("rows", [])):
            U, T = page_closure({"p": pid, "i": i}, by_id)
            T.pop(r["id"], None)
            pieces[f"{pid}|t:{r['id']}"] = {"upto": r.get("upto", []), "antes": sorted(["l:" + x for x in U] + ["t:" + x for x in T])}
    return routes, pieces, problems


# ---------- «Mi plan», read from the page ----------

PLANS = {"medida": ["mira"], "aritmetica": ["aritmetica"], "logica-cardinales": ["logica", "cardinales-grandes"],
         "medida-topologia-geometria": ["mira", "topologia-algebraica", "geometria-algebraica"],
         "cinco-rutas": ["mira", "algebra", "topologia-general", "variable-compleja", "topologia-algebraica"]}

READ_PLAN = r"""
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  location.hash = '#plan';
  for (let i = 0; i < 100; i++) { await sleep(50); const v = document.querySelector('#planView');
    if (v && v.innerText.length > 100 && !v.innerText.includes('Cargando')) break }
  const all = document.querySelector('#planView [data-blkall]');
  if (all && /^Ver los/.test(all.innerText)) { all.click(); await sleep(400) }  // every block, not only the ones near
  const v = document.querySelector('#planView');
  const blocks = [...v.querySelectorAll('details[data-key^="blk:"] > summary')].map(s => s.innerText.replace(/\s+/g, ' ').trim());
  const text = v.innerText.replace(/\s+/g, ' ');
  const cut = text.indexOf('Horas por semana');  // the totals come right before the hours selector
  const head = (cut > 0 ? text.slice(Math.max(0, cut - 450), cut) : text.slice(0, 450)).trim();
  return {blocks, head};
})()
"""


def read_plans():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import tempfile, shutil, time  # noqa: E401
    import armar_sitio, prueba_navegador as pn  # noqa: E401
    work = tempfile.mkdtemp(prefix="linea-base-")
    site = os.path.join(work, "sitio"); armar_sitio.build(site)
    server = pn.serve(site); base = f"http://127.0.0.1:{server.server_address[1]}/"
    proc, ws_url = pn.start_chrome(os.path.join(work, "perfil"))
    out = {}
    try:
        cdp = pn.DevTools(pn.WebSocket(ws_url))
        target = cdp.call("Target.createTarget", {"url": "about:blank"}, browser=True)["targetId"]
        cdp.session = cdp.call("Target.attachToTarget", {"targetId": target, "flatten": True}, browser=True)["sessionId"]
        cdp.call("Page.enable"); cdp.call("Runtime.enable")
        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        for name, plan in PLANS.items():
            data = {"v": 2, "marcas": {}, "practicada": {}, "comprobada": {}, "cubiertas": {}, "notas": {}, "lista": {},
                    "parcial": {}, "desfase": {}, "huerfanos": {}, "perfil": {"plan": plan, "horas": "10"}}
            seed = json.dumps(json.dumps(data))
            cdp.call("Page.navigate", {"url": base + "index.html#inicio"})
            time.sleep(0.5)
            cdp.evaluate(f"localStorage.setItem('progreso-v2',{seed})")
            cdp.call("Page.reload")
            for _ in range(200):
                time.sleep(0.1)
                try:
                    if cdp.evaluate("document.readyState==='complete' && !document.querySelector('#homeView').innerText.includes('Cargando')"): break
                except RuntimeError:
                    pass
            out[name] = dict(cdp.evaluate(READ_PLAN), rutas=plan, horas_por_semana=10)
    finally:
        proc.kill(); server.shutdown(); shutil.rmtree(work, ignore_errors=True)
    return out


def main():
    specs, built = load()
    rspecs = reading_specs(specs, built)
    ranges = resolve_all(rspecs)
    defects = toc_defects()
    used, changed = toc_impact(defects, rspecs, ranges)
    routes, pieces, problems = routes_and_pieces(specs, built, ranges)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    ids = sorted({x for v in pieces.values() for x in v["antes"]} | {k.split("|", 1)[1] for k in pieces})
    out = {"meta": {"fecha": datetime.date.today().isoformat(), "commit": commit,
                    "rutas": len(routes), "lecturas": len({k.split("|")[0] for k in ranges if k.startswith("l:")}),
                    "tramos": sum(1 for k in ranges if k.startswith("t:") and "|" not in k),
                    "lado": sum(1 for k in ranges if "|lado|" in k), "rangos": len(ranges)},
           "rangos": ranges, "rutas": routes,
           "piezas": {"ids": ids, "antes": {k: {**{kk: vv for kk, vv in v.items() if kk != "antes"},
                                                "antes": [ids.index(x) for x in v["antes"]]} for k, v in pieces.items()}},
           "base": {"materias": built["base"]["materias"], "recorridos": built["base"].get("recorridos", [])},
           "indices": {"defectos": defects, "rangos_en_uso_de_esos_libros": used, "cambian_sin_defectos": changed},
           "problemas": problems}
    if "--plan" in sys.argv:
        out["mi_plan"] = read_plans()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
    m = out["meta"]
    print(f"línea de base en {os.path.relpath(OUT, ROOT)}: {m['rutas']} rutas, {m['lecturas']} lecturas, {m['tramos']} tramos, "
          f"{m['lado']} lecturas al lado, {m['rangos']} rangos; {len(pieces)} piezas con lo que piden antes")
    print(f"índices con defectos: {len(defects)} libros, {sum(used.values())} rangos en uso de esos libros, "
          f"{len(changed)} cambian si se corrigen los defectos")
    for k, v in changed.items(): print(f"  {k}: hoy {v['hoy']} → sin defectos {v['sin_defectos']}")
    for p in problems: print("problema:", p)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
