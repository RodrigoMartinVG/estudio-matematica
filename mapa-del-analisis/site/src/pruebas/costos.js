// Las horas de una ruta por partes (`hoursSplit`, `hoursLine`): con los datos reales, lo propio, el resto de la base y lo
// que trae de cada ruta que pide suman su costo desde cero, y la frase de la cabecera dice esas mismas cifras.
"use strict";
const assert = require("assert/strict");
const {prueba, modelo, indiceReal} = require("./cargar.js");

const plain = h => h.replace(/<[^>]+>/g, "").replace(/(\d)\.(?=\d{3})/g, "$1");  // «1.844» → «1844»

prueba("hoursSplit: lo propio, la base y cada ruta pedida suman el costo desde cero, en todas las rutas", () => {
  modelo(indiceReal());
  for (const p of PROGS) {
    const s = hoursSplit(p), sum = s.propias + s.base + s.rutas.reduce((a, x) => a + x.h - x.dentro, 0);
    assert.equal(sum, s.total, `${p.id}: ${s.propias} + ${s.base} + rutas = ${sum}, no ${s.total}`);
    for (const x of s.rutas) assert.ok(x.h > 0 && x.dentro >= 0 && x.dentro <= x.h, `${p.id}: ${x.q.id} trae ${x.h} h (${x.dentro} en sus unidades)`);
    assert.deepEqual(usedRoutes(p).map(q => q.id).sort(), s.rutas.map(x => x.q.id).sort(), `${p.id}: usedRoutes`);
  }
});

prueba("hoursSplit: los casos del veredicto (Simpléctica y Lie, 19 h de Representaciones; Formas modulares, 451 h de Aritmética)", () => {
  modelo(indiceReal());
  const of = (id, r) => hoursSplit(PROGS.find(p => p.id === id)).rutas.find(x => x.q.id === r) || {};
  assert.equal(of("simplectica", "representaciones").h, 19);
  assert.equal(of("lie", "representaciones").h, 19);
  assert.equal(of("lie", "representaciones").dentro, 19);  // Lie lee los grupos lineales como unidad propia
  // 451 h desde la etapa 2 (10 de diciembre): eran 357 hasta que Silverman VII pidió como fuerte Neukirch II.4–II.6
  // (cuerpos completos y lema de Hensel), y con él Neukirch I.10–II.6, 94 h que Formas modulares no contaba
  assert.equal(of("formas-modulares", "aritmetica").h, 451);
  // Desde la etapa A del modelo v4 (10 de diciembre), las horas son las del mínimo: Álgebras de operadores trae 86 h de
  // Funcional (eran 122: Brezis 1–2 es repaso, porque *MIRA* 6, que la ruta ya trae, es la otra forma de Baire y
  // Hahn–Banach), y Análisis estocástico ya no trae nada de Funcional (eran 225): Pascucci pide la probabilidad con medida
  // en cualquiera de sus formas (Durrett) y la ecuación del calor en cualquiera de las suyas, y Williams queda como
  // aconsejado de Durrett
  assert.equal(of("algebras-operadores", "analisis-funcional").h, 86);
  assert.equal(of("analisis-estocastico", "analisis-funcional").h, undefined);
  assert.equal(of("analisis-estocastico", "probabilidad").h, 135);
});

prueba("hoursLine: la frase de la cabecera dice las cifras de hoursSplit, y suman el total", () => {
  modelo(indiceReal());
  for (const p of PROGS) {
    const s = hoursSplit(p), t = plain(hoursLine(p));
    if (s.total <= s.propias) { assert.equal(t, "", p.id); continue }
    // desde la etapa A del modelo v4 la frase da las partes del mínimo; su total va en la línea de arriba (costHead)
    const m = /^El mínimo por partes, en horas: (.*)\.$/.exec(t);
    assert.ok(m, `${p.id}: ${t}`);
    assert.match(plain(costHead(p)), new RegExp(s.aconsejado > s.total ? `^Mínimo, unas ${s.total} h desde cero · aconsejado, unas ${s.aconsejado} h` : `^Unas ${s.total} h desde cero: el mínimo y el aconsejado coinciden`), p.id);
    // the numbers outside parentheses add up to the total (inside them, the part of its own hours from another route)
    const outside = m[1].replace(/\([^)]*\)/g, ""), nums = (outside.match(/\b\d+\b/g) || []).map(Number);
    assert.equal(nums.reduce((a, b) => a + b, 0), s.total, `${p.id}: ${t}`);
    for (const x of s.rutas) assert.ok(t.includes(x.q.tag), `${p.id}: no nombra ${x.q.tag}`);
  }
  const lie = plain(hoursLine(PROGS.find(p => p.id === "lie")));
  assert.match(lie, /propias \(de ellas, 19 de Representaciones\)/);
  const fm = plain(hoursLine(PROGS.find(p => p.id === "formas-modulares")));
  assert.match(fm, /\(de ellas, 89 de Superficies\)/);
  // 171 desde que Shafarevich 1.2–1.3 cierra en su p. 58 (mid_force, 10 de diciembre); las 15 de Variable compleja, desde
  // la etapa B del modelo v4: Stein–Shakarchi 6 (la función Γ) es un tramo de esa ruta que Formas modulares pide, y ya no
  // viene dentro de las series de Dirichlet
  assert.match(fm, /171 más de Superficies y 15 de Variable compleja\./);
});

prueba("hoursLine: una ruta de juguete, con lo que trae de otra y sin base", () => {
  modelo({rutas: [
    {id: "a", tag: "A", units: [], tramos: [], costo: {horas_propias: 10, horas_desde_cero: 10}, resumen: {base: {fuerte: [], puntual: [], horas: 0}, rutas: {fuerte: [], puntual: []}}},
    {id: "b", tag: "B", units: [], tramos: [], costo: {horas_propias: 5, horas_desde_cero: 12}, resumen: {base: {fuerte: [], puntual: [], horas: 0}, rutas: {fuerte: [{r: "a", piezas: 1, horas: 7}], puntual: []}}},
  ], lecturas: {}, materias: [], grafo: {}});
  assert.equal(hoursLine(PROGS[0]), "");
  assert.equal(plain(hoursLine(PROGS[1])), "El mínimo por partes, en horas: 5 propias y 7 de A.");
  // the header: one figure when the minimum and the advised cost coincide (as when the costs carry no `aconsejado`)
  assert.equal(plain(costHead(PROGS[1])), "Unas 12 h desde cero: el mínimo y el aconsejado coinciden");
  assert.deepEqual(usedRoutes(PROGS[1]).map(q => q.id), ["a"]);
});

// El costo real de cada materia de la base (`fuera`, `costo_real`) y lo que falta del núcleo con lo que piden antes
// (`coreLeft`, que usan la base y «Mi plan»).
prueba("fuera: lo que pide el camino de cada materia fuera de los caminos de la base, igual en la página que en el generador", () => {
  modelo(indiceReal());
  const inPath = new Set(MATS.flatMap(m => m.camino || []));
  // `fuera` follows the requirements of type `usa` (the minimum, model v4); `fuera_aconsejado`, what `madurez` adds. The
  // closure is of the whole path at once, as in the generator: a requirement to an equivalence takes the form the path
  // already gathers (the distributions of Folland ask for the weak topologies, and Brezis 3 is already there).
  for (const m of MATS) {
    const want = new Set(), wantA = new Set(), keys = m.camino || [];
    for (const z of closureSet(keys, new Set(), null, true, false)) if (!inPath.has(z)) want.add(z);
    for (const z of closureSet(keys, new Set(), null, false, false)) if (!inPath.has(z) && !want.has(z)) wantA.add(z);
    assert.deepEqual([...want].sort(), [...(m.fuera || [])].sort(), m.id);
    assert.deepEqual([...wantA].sort(), [...(m.fuera_aconsejado || [])].sort(), m.id);
    assert.ok(m.costo_real.horas >= m.costo.horas && (m.fuera ? m.costo_real.horas > m.costo.horas : m.costo_real.horas === m.costo.horas), m.id);
    assert.ok(m.costo_real_aconsejado.horas >= m.costo_real.horas, m.id);
  }
  const of = id => MATS.find(m => m.id === id);
  // do Carmo ya no: desde el 10 de diciembre Lee, *Smooth Manifolds* 14–16, lo pide como puntual (etapa 2), y Variedades
  // pide fuera de la base solo las formas bilineales y Hatcher 0 (595 → 404 h)
  assert.deepEqual([...of("variedades").fuera].sort(), ["l:formas-bilineales-y-tensores", "t:hatcher:0"]);
  assert.equal(of("variedades").costo_real.horas, 404);
  // Ahlfors 3.2–3.4 (desde la etapa B, la parte obligatoria de Ahlfors 1–3; Ahlfors 1–3.1 es opcional): eran 100 h, son 34
  assert.deepEqual(of("compleja").fuera, ["l:aplicaciones-conformes-elementales"]);
  assert.ok(of("representaciones").fuera.includes("l:grupos-lineales"));
  assert.ok(of("banach-hilbert").fuera.includes("t:brezis:b1-b2"));
  assert.ok(of("homologia").fuera.includes("t:hatcher:0"));
  assert.equal(of("compleja").costo_real.horas, of("compleja").costo.horas + 34);
});

// Two materias that need the same piece outside the base; the second also needs a piece of the first.
const lecT = (t, book, a, b, horas, casa) => ({t, casa, main: [{book, label: "", a, b, n: b - a + 1}], horas});
const TOY = {
  lecturas: {a1: lecT("A1", "A", 1, 10, 4, "materia:ma"), b1: lecT("B1", "B", 1, 10, 4, "materia:mb"),
             x: lecT("X", "X", 1, 25, 10, "ruta:r"), y: lecT("Y", "Y", 1, 5, 2, "ruta:r"), z: lecT("Z", "A", 6, 15, 4, "ruta:r")},
  materias: [{id: "ma", t: "MA", camino: ["l:a1"]}, {id: "mb", t: "MB", camino: ["l:b1"]}],
  grafo: {"l:a1": [["l:x", "fuerte"]], "l:b1": [["l:x", "fuerte"], ["l:a1", "fuerte"], ["l:y", "fuerte"], ["l:z", "fuerte"]], "l:y": [["l:x", "puntual"]]},
  rutas: [],
};

prueba("coreLeft: cada materia trae lo que pide antes una sola vez, en la primera que lo pide, sin lo que ya está", () => {
  modelo(TOY);
  const r = coreLeft(MATS, () => false, []);
  assert.deepEqual(r.map(x => x.left), [["l:a1"], ["l:b1"]]);
  assert.deepEqual(r[0].pre, ["l:x"]);
  assert.deepEqual(r[1].pre.sort(), ["l:y", "l:z"]);  // x ya vino con ma, y a1 es de ma
  assert.equal(Math.round(r[0].h), 4); assert.equal(Math.round(r[0].hp), 10);
  // z lee las páginas A 6–15, y A 6–10 ya están en a1: solo cuentan las cinco nuevas
  assert.equal(Math.round(r[1].hp * 10) / 10, 2 + 4 * 5 / 10);
  const s = coreLeft(MATS, k => k === "l:x" || k === "l:a1", ["l:x", "l:a1"]);
  assert.deepEqual(s.map(x => x.left), [[], ["l:b1"]]);
  assert.deepEqual(s[1].pre.sort(), ["l:y", "l:z"]);
  assert.equal(Math.round(s[1].hp * 10) / 10, 2 + 4 * 5 / 10);  // las páginas de a1 están: z suma solo lo suyo
});

// Las marcas «hasta acá queda completa la materia X» (`completa`, `compMarks`, `compHTML`).
// The generator's rule, again with the page's closure: along the steps, what is there is each step with everything it
// needs (except the route's own pieces that come later); a materia gets its mark at the first step where one of its ways
// is all there, if that way has a piece of the route's own.
function marcasJS(p, keys) {
  const own = new Set([...p.units.filter(u => !u.opt).map(u => "l:" + u.lectura), ...p.next.rows.map(r => "t:" + r.id)]);
  const there = new Set(), done = new Set(), out = [];
  keys.forEach((k, i) => {
    const upto = new Set(keys.slice(0, i + 1));
    for (const x of [k, ...closureOf(k, {have: z => there.has(z), prefer: own})]) if (!own.has(x) || upto.has(x)) there.add(x);
    for (const m of MATS) {
      if (done.has(m.id)) continue;
      const ways = mOpts("m:" + m.id).filter(w => w.length && w.every(x => there.has(x)));
      if (!ways.length) continue;
      done.add(m.id);
      if (ways.some(w => w.some(x => own.has(x)))) out.push(m.id + "@" + k);
    }
  });
  return out;
}

prueba("completa: las marcas del generador son las que da el cierre de la página, en las tres listas de cada ruta", () => {
  modelo(indiceReal());
  for (const p of PROGS) {
    if (!p.next) continue;
    const req = (p.pasos || []).filter(s => !s.opt).map(s => s.k);
    const lists = {pasos: req, unidades: [...req.filter(k => k[0] === "l"), ...req.filter(k => k[0] === "t")],
                   camino: (p.camino || []).filter(s => !s.opt).map(s => s.k)};
    for (const [l, keys] of Object.entries(lists)) {
      const gen = ((p.completa || {})[l] || []);
      assert.deepEqual(gen.map(x => x.m + "@" + x.k), marcasJS(p, keys), `${p.id}, ${l}`);
      for (let i = 1; i < gen.length; i++) assert.ok(gen[i].h >= gen[i - 1].h, `${p.id}, ${l}: las horas no crecen`);
      if (gen.length) assert.ok(gen[gen.length - 1].h <= p.costo[l === "camino" ? "horas_desde_cero" : "horas_propias"], `${p.id}, ${l}`);
    }
  }
});

// 118 h desde la etapa B del modelo v4: eran 154 h con la unidad de Munkres 4–5, que salió de la ruta cuando la lectura se
// fundió en los tramos de Topología general (Brezis 3 los pide como requisito; no son pasos de la ruta)
prueba("completa: Funcional completa Banach–Hilbert a las 118 h, después de Brezis 6, y la marca lo dice", () => {
  modelo(indiceReal());
  const p = PROGS.find(q => q.id === "analisis-funcional"), M = compMarks(p, "pasos");
  const bh = M.get("t:brezis:b6");
  assert.ok(bh && bh.some(x => x.m.id === "banach-hilbert" && x.h === 118), JSON.stringify([...M]));
  assert.equal(plain(compHTML(bh)), `Hasta acá: queda completa la materia ${MAT["banach-hilbert"].t} (118 h)`);
  assert.equal(compHTML(M.get("t:brezis:b5")), "");
  assert.match(plain(compHTML([{m: {id: "a", t: "A"}, h: 1234}, {m: {id: "b", t: "B"}, h: 1234}], true)), /^Hasta acá: quedan completas las materias A y B \(1234 h desde cero\)$/);
  // Diferencial completa Variedades a las 401 h: eran 727 h hasta que do Carmo y Munkres pasaron a unidades opcionales
  // (etapa 2, 10 de diciembre), y con ellas sale la marca de Formas en ℝⁿ; Representaciones, su materia a las 70 h;
  // Probabilidad, a las 254 h
  const at = (id, m) => [...compMarks(PROGS.find(q => q.id === id), "pasos").values()].flat().find(x => x.m.id === m);
  assert.equal(at("geometria-diferencial", "variedades").h, 401);
  assert.equal(at("geometria-diferencial", "formas-rn"), undefined);
  assert.equal(at("representaciones", "representaciones").h, 70);
  // Probabilidad, a las 140 h en el mínimo y a las 254 en el aconsejado: desde la etapa A, Williams (Martingalas) es
  // madurez de Durrett, que trae su propia teoría de la medida
  assert.equal(at("probabilidad", "probabilidad").h, 140);
  assert.equal(at("probabilidad", "probabilidad").ha, 254);
});
