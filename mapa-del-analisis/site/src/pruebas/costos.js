// Las horas de una ruta por partes (`hoursSplit`, `hoursLine`): con los datos reales, lo propio y la base (desde la etapa C,
// todo lo que no es de la ruta es de una materia) suman su costo desde cero, y la frase de la cabecera dice esas cifras.
"use strict";
const assert = require("assert/strict");
const {prueba, modelo, indiceReal} = require("./cargar.js");

const plain = h => h.replace(/<[^>]+>/g, "").replace(/(\d)\.(?=\d{3})/g, "$1");  // «1.844» → «1844»

prueba("hoursSplit: lo propio y la base suman el costo desde cero, en todas las rutas", () => {
  modelo(indiceReal());
  for (const p of PROGS) {
    const s = hoursSplit(p);
    assert.equal(s.propias + s.base, s.total, `${p.id}: ${s.propias} + ${s.base}, no ${s.total}`);
    // the routes it asks for are the ones whose goal tramos its minimum has (since stage C, «se apoya en»)
    const want = new Set((p.cierre || []).filter(k => k[0] === "t").map(k => tramoOf(k)).filter(x => x && x.p !== p).map(x => x.p.id));
    assert.deepEqual(usedRoutes(p).map(q => q.id).sort(), [...want].sort(), `${p.id}: usedRoutes`);
  }
});

prueba("hoursSplit: desde la etapa C, lo que una ruta trae de otra es de la base, en su materia", () => {
  modelo(indiceReal());
  const p = id => PROGS.find(q => q.id === id), mats = id => baseNeeds(p(id)).map(m => m.id);
  // Formas modulares pide tramos de cuatro rutas; sus horas (eran 451 de Aritmética y 260 de Superficies) cuentan en la
  // base, en las materias de esos tramos
  assert.deepEqual(usedRoutes(p("formas-modulares")).map(q => q.id).sort(), ["aritmetica", "geometria-algebraica", "superficies-riemann", "variable-compleja"]);
  for (const m of ["numeros-algebraicos", "curvas-elipticas", "superficies-riemann", "compleja-ii"]) assert.ok(mats("formas-modulares").includes(m), m);
  // Lie lee los grupos lineales como unidad propia: es una lectura de Representaciones de grupos finitos, y Lie no se apoya
  // en ninguna ruta
  assert.deepEqual(usedRoutes(p("lie")), []);
  assert.ok(mats("lie").includes("representaciones"));
  // Análisis estocástico se apoya en las rutas cuyas metas lee: Medida (*MIRA* 1–9), Funcional (Evans 2, la ecuación del
  // calor) y Probabilidad (Durrett); antes, *MIRA* y Evans contaban como base, por estar en el camino de una materia
  assert.deepEqual(usedRoutes(p("analisis-estocastico")).map(q => q.id), ["mira", "analisis-funcional", "probabilidad"]);
});

prueba("hoursLine: la frase de la cabecera dice las cifras de hoursSplit, y suman el total", () => {
  modelo(indiceReal());
  for (const p of PROGS) {
    const s = hoursSplit(p), t = plain(hoursLine(p));
    if (s.total <= s.propias) { assert.equal(t, "", p.id); continue }
    // desde la etapa A del modelo v4 la frase da las partes del mínimo; su total va en la línea de arriba (costHead)
    assert.equal(t, `El mínimo por partes, en horas: ${s.propias} propias y ${s.base} de la base.`, p.id);
    assert.match(plain(costHead(p)), new RegExp(s.aconsejado > s.total ? `^Mínimo, unas ${s.total} h desde cero · aconsejado, unas ${s.aconsejado} h` : `^Unas ${s.total} h desde cero: el mínimo y el aconsejado coinciden`), p.id);
  }
  assert.equal(plain(hoursLine(PROGS.find(p => p.id === "lie"))), "El mínimo por partes, en horas: 204 propias y 697 de la base.");
});

prueba("hoursLine: una ruta de juguete, con lo que trae de la base", () => {
  modelo({rutas: [
    {id: "a", tag: "A", units: [], tramos: [], costo: {horas_propias: 10, horas_desde_cero: 10}, resumen: {base: {fuerte: [], puntual: [], horas: 0}, rutas: {fuerte: [], puntual: []}}},
    {id: "b", tag: "B", units: [], tramos: [], costo: {horas_propias: 5, horas_desde_cero: 12}, resumen: {base: {fuerte: [], puntual: [], horas: 7}, rutas: {fuerte: ["a"], puntual: []}}},
  ], lecturas: {}, materias: [], grafo: {}});
  assert.equal(hoursLine(PROGS[0]), "");
  assert.equal(plain(hoursLine(PROGS[1])), "El mínimo por partes, en horas: 5 propias y 7 de la base.");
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
  // Desde la etapa C, con las materias del catálogo: Variedades es Lee 1–9 y no pide nada fuera de los caminos (las formas
  // bilineales son el camino de Álgebra lineal); Representaciones lee los grupos lineales en su camino, y Banach–Hilbert, la
  // topología de Folland, cap. 4, antes de sus §§5.3–5.4
  for (const id of ["variedades", "representaciones", "banach-hilbert"]) assert.equal(of(id).fuera, undefined, id);
  // Variable compleja empieza en Stein–Shakarchi 2.5: los caps. 1 y 2.1–2.4, que pide por la regla del libro, son la
  // alternativa de Variable compleja básica
  assert.deepEqual(of("compleja").fuera, ["t:stein2:1", "t:stein2:2.1-2.4"]);
  assert.ok(of("homologia").fuera.includes("t:hatcher:0"));
  // y lo que Hatcher 2.3 y 3.2 aconsejan de Aluffi (categorías y producto tensorial) es la alternativa de Módulos; el
  // repaso de Álgebra homológica básica (tom Dieck, cap. 11) no se aconseja por madurez
  assert.deepEqual(of("homologia").fuera_aconsejado, ["t:aluffi0:iii.1-iii.4", "t:aluffi0:iii.5-iii.7", "l:producto-tensorial-aluffi"]);
});

// Two materias that need the same piece outside their paths (an optional of a third); the second also needs a piece of
// the first.
const lecT = (t, book, a, b, horas) => ({t, main: [{book, label: "", a, b, n: b - a + 1}], horas});
const TOY = {
  lecturas: {a1: lecT("A1", "A", 1, 10, 4), b1: lecT("B1", "B", 1, 10, 4),
             x: lecT("X", "X", 1, 25, 10), y: lecT("Y", "Y", 1, 5, 2), z: lecT("Z", "A", 6, 15, 4)},
  materias: [{id: "ma", t: "MA", camino: ["l:a1"]}, {id: "mb", t: "MB", camino: ["l:b1"]}, {id: "mc", t: "MC", camino: [], opcionales: ["l:x", "l:y", "l:z"]}],
  grafo: {"l:a1": [["l:x", "fuerte"]], "l:b1": [["l:x", "fuerte"], ["l:a1", "fuerte"], ["l:y", "fuerte"], ["l:z", "fuerte"]], "l:y": [["l:x", "puntual"]]},
  rutas: [],
};

prueba("coreLeft: cada materia trae lo que pide antes una sola vez, en la primera que lo pide, sin lo que ya está", () => {
  modelo(TOY);
  const two = MATS.slice(0, 2), r = coreLeft(two, () => false, []);
  assert.deepEqual(r.map(x => x.left), [["l:a1"], ["l:b1"]]);
  assert.deepEqual(r[0].pre, ["l:x"]);
  assert.deepEqual(r[1].pre.sort(), ["l:y", "l:z"]);  // x ya vino con ma, y a1 es de ma
  assert.equal(Math.round(r[0].h), 4); assert.equal(Math.round(r[0].hp), 10);
  // z lee las páginas A 6–15, y A 6–10 ya están en a1: solo cuentan las cinco nuevas
  assert.equal(Math.round(r[1].hp * 10) / 10, 2 + 4 * 5 / 10);
  const s = coreLeft(two, k => k === "l:x" || k === "l:a1", ["l:x", "l:a1"]);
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
  // Diferencial completa Variedades a las 240 h y Fibrados, formas y cohomología de de Rham a las 401 h: desde la etapa C
  // son dos materias, Lee 1–9 y Lee 10–18 (Variedades era Lee 1–18, completa a las 401 h; eran 727 h hasta que do Carmo y
  // Munkres pasaron a unidades opcionales, en la etapa 2); Representaciones, su materia a las 70 h
  const at = (id, m) => [...compMarks(PROGS.find(q => q.id === id), "pasos").values()].flat().find(x => x.m.id === m);
  assert.equal(at("geometria-diferencial", "variedades").h, 240);
  assert.equal(at("geometria-diferencial", "formas-de-rham").h, 401);
  assert.equal(at("geometria-diferencial", "formas-rn"), undefined);
  assert.equal(at("representaciones", "representaciones").h, 70);
  // Probabilidad, a las 140 h en el mínimo y a las 254 en el aconsejado: desde la etapa A, Williams (Martingalas) es
  // madurez de Durrett, que trae su propia teoría de la medida
  assert.equal(at("probabilidad", "probabilidad").h, 140);
  assert.equal(at("probabilidad", "probabilidad").ha, 254);
});
