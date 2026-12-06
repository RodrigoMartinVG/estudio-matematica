// La ubicación de una lectura junto a su etiqueta: `locCanon` la lleva a una forma canónica, `locSays` dice si la
// etiqueta ya la nombra y `rloc` la muestra solo si no. check/ubicaciones.py tiene una copia en Python (`loc_canon` y
// `loc_says`) para listar los casos que la página mostraría dos veces: las dos tienen que dar lo mismo. Estas pruebas
// corren las funciones de Python de verdad (sin correr el chequeo) sobre los casos de abajo y sobre cada etiqueta y cada
// número de tramo de site/data/ que tiene ubicación.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const os = require("os");
const path = require("path");
const {spawnSync} = require("child_process");
const {prueba, SITE} = require("./cargar.js");

const CHECK = path.join(SITE, "..", "check", "ubicaciones.py");

prueba("locCanon: capítulos romanos y arábigos, secciones con guion y rangos escritos de varias formas", () => {
  assert.equal(locCanon("cap. VII"), locCanon("cap. 7"));
  assert.equal(locCanon("Caps. II–IV"), "2–4");
  assert.equal(locCanon("Cap. 4, §6"), "4.6");
  assert.equal(locCanon("Cap. II (Cassels), §§4–11"), "2.4–2.11");
  assert.equal(locCanon("de §1.1 a §3.2"), "1.1–3.2");
  assert.equal(locCanon("§§4-1 a 4-5"), "4.1–4.5");
  assert.equal(locCanon("§5.2 y §5.3.1"), "5.2–5.3.1");
  assert.equal(locCanon("Lecciones 1–3: el resto no cuenta"), "1–3");
  assert.equal(locCanon(""), "");
  assert.equal(locCanon(null), "");
});

prueba("locSays: la etiqueta nombra la ubicación al empezar, después del libro o después de una coma, entera", () => {
  assert.ok(locSays("Lang, cap. VII", "cap. 7"));
  assert.ok(locSays("Shafarevich 1.6", "§1.6"));
  assert.ok(locSays("Caps. 4–6: medida e integración", "caps. 4–6"));
  assert.ok(locSays("Ejercicios, §2.3", "§2.3"));
  assert.ok(!locSays("Cap. 11", "cap. 1"));
  assert.ok(!locSays("Apéndices B–C", "apéndice C"));
  assert.ok(!locSays("Teorema 9.3 y su prueba", "§9.3"));
  assert.ok(!locSays("Caps. 4–6", "caps. 4–5"));
  assert.ok(locSays("cualquier cosa", ""));  // sin ubicación no hay nada que mostrar
});

prueba("rloc: muestra la ubicación antes de las páginas solo si la etiqueta no la dice", () => {
  assert.equal(rloc({ubic: {t: "caps. 4–5"}}, "Integración"), "caps. 4–5 · ");
  assert.equal(rloc({ubic: {t: "caps. 4–5"}}, "Caps. IV–V: integración"), "");
  assert.equal(rloc({ubic: {t: "§§1–3"}}, "§§1–3"), "");
  assert.equal(rloc({ubic: {t: "cap. 1"}}, "Capítulo 11"), "cap. 1 · ");
  assert.equal(rloc({}, "Cap. 1"), "");
});

// Every (text, location) pair in the published data: a reading's label or a goal tramo's number, and its `ubic`.
function pairs() {
  const out = [], seen = new Set();
  const walk = x => {
    if (Array.isArray(x)) { x.forEach(walk); return }
    if (!x || typeof x !== "object") return;
    const u = x.ubic && x.ubic.t, txt = x.label != null ? x.label : x.num;
    if (u && txt != null && !seen.has(txt + "\u0000" + u)) { seen.add(txt + "\u0000" + u); out.push([String(txt), u]) }
    Object.values(x).forEach(walk);
  };
  const data = path.join(SITE, "data");
  for (const f of fs.readdirSync(data).filter(f => f.endsWith(".json"))) walk(JSON.parse(fs.readFileSync(path.join(data, f), "utf8")));
  for (const f of fs.readdirSync(path.join(data, "rutas"))) walk(JSON.parse(fs.readFileSync(path.join(data, "rutas", f), "utf8")));
  return out;
}

// loc_canon and loc_says from check/ubicaciones.py, without running the check: only their definitions are executed.
const PY = String.raw`
import ast, json, sys
src = open(sys.argv[1], encoding="utf-8").read()
want = {"ROMAN", "STRUCT", "_romn", "loc_canon", "loc_says"}
keep = [n for n in ast.parse(src).body if (isinstance(n, ast.FunctionDef) and n.name in want)
        or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in want for t in n.targets))]
env = {"re": __import__("re")}
exec(compile(ast.Module(body=keep, type_ignores=[]), sys.argv[1], "exec"), env)
missing = want - set(env)
if missing: sys.exit("check/ubicaciones.py ya no define " + ", ".join(sorted(missing)))
cases = json.load(open(sys.argv[2], encoding="utf-8"))
json.dump({"canon": [env["loc_canon"](t) for t in cases["textos"]],
           "says": [env["loc_says"](a, b) for a, b in cases["pares"]]}, sys.stdout, ensure_ascii=False)
`;

prueba("locCanon y locSays dan lo mismo que loc_canon y loc_says de check/ubicaciones.py", () => {
  const extra = [["Lang, cap. VII", "cap. 7"], ["Cap. 11", "cap. 1"], ["Apéndices B–C", "apéndice C"], ["Teorema 9.3", "§9.3"],
                 ["Cap. II (Cassels), §§4–11", "§§2.4–2.11"], ["§§4-1 a 4-5", "§§4.1–4.5"], ["de §1.1 a §3.2", "§§1.1–3.2"],
                 ["§5.2 y §5.3.1", "§§5.2–5.3.1"], ["Shafarevich 1.6", "§1.6"], ["Cap. 4, §6", "§4.6"], ["Partes I–II", "partes 1–2"]];
  const ps = extra.concat(pairs());
  assert.ok(ps.length > 800, `solo ${ps.length} pares de etiqueta y ubicación en site/data/`);
  const textos = [...new Set(ps.flat())];
  // the cases go in a file: a large input through a pipe sometimes stalls the child on macOS
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "ubicaciones-")), casos = path.join(tmp, "casos.json");
  fs.writeFileSync(casos, JSON.stringify({textos, pares: ps}));
  const r = spawnSync("python3", ["-c", PY, CHECK, casos], {encoding: "utf8", maxBuffer: 1 << 26, timeout: 60000, stdio: ["ignore", "pipe", "pipe"]});
  fs.rmSync(tmp, {recursive: true, force: true});
  assert.equal(r.status, 0, r.stderr || String(r.error));
  const py = JSON.parse(r.stdout), off = [];
  textos.forEach((t, i) => { if (locCanon(t) !== py.canon[i]) off.push(`locCanon(${JSON.stringify(t)}): página ${JSON.stringify(locCanon(t))}, Python ${JSON.stringify(py.canon[i])}`) });
  ps.forEach(([a, b], i) => { if (locSays(a, b) !== py.says[i]) off.push(`locSays(${JSON.stringify(a)}, ${JSON.stringify(b)}): página ${locSays(a, b)}, Python ${py.says[i]}`) });
  assert.deepEqual(off.slice(0, 20), [], `${off.length} diferencias`);
});

prueba("rloc: con los datos reales, coincide con lo que check/ubicaciones.py cuenta como mostrado dos veces", () => {
  // the check lists a pair when nloc(u) is not in nloc(label) and not loc_says(label, u): exactly when rloc shows u
  for (const [txt, u] of pairs()) {
    const shows = rloc({ubic: {t: u}}, txt) !== "";
    assert.equal(shows, !nloc(txt).includes(nloc(u)) && !locSays(txt, u), `${txt} / ${u}`);
    assert.equal(rloc({ubic: {t: u}}, txt), shows ? u + " · " : "");
  }
});
