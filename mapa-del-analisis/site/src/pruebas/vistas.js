// Las páginas de los destinos y de los planes (destinos.js, sugeridos.js) y «Mi plan» (plan.js), dibujadas con un
// documento mínimo: cada destino en sus dos modos y cada plan se dibujan sin errores, sin «undefined» ni «NaN», con todas
// sus piezas y su botón para «Mi plan»; un enlace a una pieza la abre; «Mi plan», vacío y con el plan del usuario, da sus
// cifras, sus pasos y sus bloques, y la portada sigue donde quedó; y ningún texto de las rutas se pierde: cada texto que
// la página de una ruta mostraba (el índice y data/rutas/<id>.json) está en la página adonde progtool/rutas_destino.json
// lo manda (un destino, un plan o una materia).
// Va último: carga los archivos que tocan el DOM, con un documento de mentira, recién al correr.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const {prueba, modelo, indiceReal, SITE, JS, ORDEN} = require("./cargar.js");

const D = f => JSON.parse(fs.readFileSync(path.join(SITE, "data", f), "utf8"));
const RD = JSON.parse(fs.readFileSync(path.join(SITE, "..", "progtool", "rutas_destino.json"), "utf8")).rutas;
const ELS = {};
let cargado = false;
// A document with just what the DOM files touch when they load and when they draw into a view (its innerHTML).
function documento() {
  if (cargado) return;
  const el = sel => ELS[sel] || (ELS[sel] = {innerHTML: "", hidden: false, dataset: {}, style: {}, querySelector: () => null, querySelectorAll: () => [],
    classList: {toggle() {}, add() {}, remove() {}, contains: () => false}, addEventListener() {}, setAttribute() {}, removeAttribute() {}, getAttribute: () => null,
    focus() {}, scrollIntoView() {}, before() {}, contains: () => false, getClientRects: () => []});
  Object.assign(global, {
    document: {addEventListener() {}, querySelector: el, querySelectorAll: () => [], getElementById: () => null, createElement: () => el("_nuevo"),
      body: Object.assign(el("body"), {dataset: {cur: "destino"}}), documentElement: el("html"), activeElement: null},
    localStorage: {getItem: () => null, setItem() {}, removeItem() {}}, matchMedia: () => ({matches: false, addEventListener() {}}),
    location: {hash: "", replace(h) { global.REPLACED = h }}, history: {replaceState() {}, pushState() {}, length: 1}, CSS: {escape: s => s},
    fetch: () => Promise.reject(new Error("sin red en las pruebas")), addEventListener() {}, scrollTo() {}, scrollBy() {}, innerHeight: 900, innerWidth: 1280,
    scrollY: 0, scrollX: 0, requestAnimationFrame: f => 0, cancelAnimationFrame() {}, sessionStorage: {getItem: () => null, setItem() {}, removeItem() {}},
    IntersectionObserver: class { observe() {} unobserve() {} disconnect() {} }, ResizeObserver: class { observe() {} disconnect() {} },
    MutationObserver: class { observe() {} disconnect() {} }, getComputedStyle: () => ({getPropertyValue: () => ""})});
  if (!global.navigator) global.navigator = {};
  global.window = global;
  for (const f of ORDEN.dom.filter(f => f !== "arranque.js"))  // all but the boot, which reads the address and loads
    vm.runInThisContext(fs.readFileSync(path.join(JS, f), "utf8"), {filename: path.join(JS, f)});
  cargado = true;
}
function preparar() {
  documento(); modelo(indiceReal());
  PLANS = D("planes.json"); DESTS = D("destinos.json");
  for (const b of Object.keys(DESTS.libros)) DEST_FULL[b] = D(`destinos/${b}.json`);
  for (const p of PLANS.planes) PLAN_FULL[p.id] = D(`planes/${p.id}.json`);
  FICHAS = D("materias.json"); EXAMS = D("examenes.json"); LECD = D("lecturas.json"); DMAT = D("destinos/materias.json");
}
// what a page must never show: a missing value, or the separator the data uses for the parts in parallel of a step
const mal = h => (h.match(/undefined|NaN|\[object Object\]|∥/g) || []);
const dibujarDestino = (b, modo, sub) => { document.body.dataset.cur = "destino"; DEST_ON = b; DMODO = modo; DEST_SUB = sub || null; renderDestino(); return ELS["#destinoView"].innerHTML };
const dibujarMateria = id => { document.body.dataset.cur = "materias"; BASE_ON = id; renderMateria(MAT[id]); return ELS["#baseView"].innerHTML };
const dibujarPlan = (id, sub) => { document.body.dataset.cur = "sugerido"; PLAN_ON = id; PLAN_SUB = sub || null; renderPlanSug(); return ELS["#sugeridoView"].innerHTML };

prueba("cada destino se dibuja en sus dos modos, sin errores, con todas sus piezas, sus paradas y su repaso aparte", () => {
  preparar();
  for (const b of Object.keys(DESTS.libros)) for (const m of ["minimo", "aconsejado"]) {
    const h = dibujarDestino(b, m), L = destinoLista(DEST_FULL[b], m);
    assert.deepEqual(mal(h), [], `${b}, ${m}`);
    const cards = [...h.matchAll(/data-key="d:[^:]+:([^"]+)"/g)].map(x => x[1]).filter(k => !k.startsWith("dcomp"));
    assert.deepEqual(cards, L.lista, `${b}, ${m}: las piezas de la lista, en orden`);
    assert.equal((h.match(/class="mcomp dparada"/g) || []).length, DEST_FULL[b].paradas.length, `${b}: las paradas`);
    assert.equal((h.match(/data-key="dr:/g) || []).length, L.repaso.length, `${b}, ${m}: el repaso`);
    const c = DEST_FULL[b].contrato;  // what the book takes as known, or the note that says it does not say
    if (c) assert.equal(h.split(md(c.supone ? c.supone.texto : c.nota)).length - 1, 1, `${b}: lo que supone, una vez`);
    assert.ok(h.includes(`mínimo, unas ${nf(DEST_FULL[b].minimo.horas)} h`) || h.includes(`<b>unas ${nf(DEST_FULL[b].minimo.horas)} h</b>`), `${b}: la cifra desde cero`);
    assert.ok(h.includes(`data-mp-add="libro:${b}"`), `${b}: «+ a mi plan»`);
    for (const s of DEST_FULL[b].sigue_de || []) assert.ok(h.includes(`<a href="#plan/${s.plan}">`), `${b}: lo propone para seguir ${s.plan}`);
  }
  assert.ok(dibujarDestino("humphreys", "minimo").includes("Para seguir después de:"), "Humphreys: los planes que lo proponen para seguir");
});

prueba("cada plan sugerido se dibuja sin errores, con sus pasos, «uno de», «en paralelo», lo de la etapa E y «Copiar a Mi plan»", () => {
  preparar();
  for (const p of PLANS.planes) {
    const h = dibujarPlan(p.id), x = PLAN_FULL[p.id];
    assert.deepEqual(mal(h), [], p.id);
    assert.ok(h.includes(`data-copiar-plan="${p.id}">Copiar a Mi plan</button>`), `${p.id}: «Copiar a Mi plan»`);
    if (p.grupo === "examen") {
      assert.ok(h.includes(`unas ${nf(x.lo_comun.minimo)} h`), "examen: lo común");
      // «todo» apart: its materias and what the programs ask for outside them (A6), in the card and in «Sigue con»
      assert.ok(planCifras(p).endsWith(`todo, ${dosCifras(p.todo.materias.minimo, p.todo.materias.aconsejado)} en sus materias y ${dosCifras(p.todo.fuera.minimo, p.todo.fuera.aconsejado)} fuera de ellas`), "examen: la tarjeta separa lo de fuera");
      assert.match(h, /Sus materias suman [^;<]+ h; el resto, [^<]+ h, es lo que piden fuera de ellas\./, "examen: «Sigue con» separa lo de fuera");
      continue;
    }
    assert.equal((h.match(/<li class="pp[ "]/g) || []).length, x.cadena.length, `${p.id}: un paso por paso de la cadena`);
    const off = x.cadena.length - x.pasos.length;
    x.pasos.forEach((r, i) => {  // what each step adds, and the hours so far from scratch (the chain's, with what it continues)
      if (r.etapa_e) return;
      const a = x.cadena[off + i].acumulado, rep = r.repaso && (r.repaso.minimo || r.repaso.aconsejado);
      assert.ok(h.includes(`Suma ${sumaCifras(r.minimo, r.aconsejado)}${rep ? ", y unas " : ". "}`), `${p.id}, ${r.id}: lo que suma`);
      assert.ok(h.includes(`Hasta acá, desde cero: ${dosCifras(a.minimo, a.aconsejado)}.`), `${p.id}, ${r.id}: hasta acá, desde cero`);
    });
    for (const r of x.pasos) {
      if (r.etapa_e) assert.ok(h.includes(`${md(r.t)} <span class="tag">próximamente</span>`), `${p.id}, ${r.id}: próximamente`);
      if (r.tipo === "uno_de") for (const o of r.opciones.filter(o => !o.etapa_e)) assert.ok(h.includes(`${md(o.t)}</a>: ${dosCifras(o.minimo, o.aconsejado)}`), `${p.id}: la opción ${o.t}`);
      if (r.tipo === "en_paralelo") assert.ok(h.includes('<span class="tag">en paralelo</span>'), `${p.id}, ${r.id}`);
      if (!r.etapa_e && r.aconsejado < r.minimo) assert.ok(h.includes("En el aconsejado suma menos que en el mínimo"), `${p.id}, ${r.id}`);
    }
    assert.ok(h.includes(`desde cero: ${dosCifras(x.desde_cero.minimo, x.desde_cero.aconsejado)}`), `${p.id}: el total`);
  }
});

prueba("los cuatro libros leídos como una materia: su página dice lo que supone el libro y los textos de sus rutas", () => {
  preparar();
  for (const m of Object.keys(DESTS.materias)) {
    const h = dibujarMateria(m);
    assert.deepEqual(mal(h), [], m);
    const c = DMAT[m].contrato;
    assert.ok(h.includes("Qué supone el libro") && h.includes(md(c.supone ? c.supone.texto : c.nota)), `${m}: lo que supone`);
  }
});

prueba("el contrato de cada libro dice el orden en palabras, lo que vale para una parte, lo leído en otra edición y lo deducido, y nombra cada cosa de sus listas", () => {
  preparar();
  const contratos = [...Object.values(DEST_FULL).flatMap(x => [x.contrato, ...Object.values(x.contratos_partes || {})]), ...Object.values(DMAT).map(x => x.contrato)].filter(Boolean);
  const vistos = {parcial: 0, ed: 0, inferido: 0};
  for (const c of contratos) {
    const h = contratoHTML(c), s = c.supone, o = c.en_orden;
    assert.deepEqual(mal(h), [], s ? s.texto : c.nota);
    assert.ok(!/<b>(true|false)<\/b>/.test(h), "el orden se dice en palabras, no true ni false");
    if (o) assert.ok(h.includes(`<b>${o.valor === true ? "sí" : o.valor === false ? "no" : o.valor}</b>`), `el orden: ${o.valor}`);
    assert.equal(h.includes("Lo dice para una parte del libro, no para todo."), !!(s && s.parcial), "lo que vale solo para una parte");
    assert.equal(h.includes("(deducido de cómo está armado el libro, que no lo dice)"), !!(o && o.inferido), "el orden deducido");
    for (const x of [s, o, ...(c.saltear || [])].filter(x => x && x.ed)) { assert.ok(h.includes(`; en otra edición: ${md(x.ed)})`), "la otra edición"); vistos.ed++ }
    if (s && s.parcial) vistos.parcial++;
    if (o && o.inferido) vistos.inferido++;
    for (const [rotulo, xs] of [["Lo usa", s && s.usa], ["Conviene tener", s && s.conviene]]) {  // every item has its name, also a piece or a materia written as text
      if (!(xs || []).length) continue;
      const p = h.split(`${rotulo}: `)[1].split("</p>")[0];
      assert.ok((p.match(/<a /g) || []).length >= xs.length && !/^[ ,.]|, ,| y \.$|, y /.test(p.replace(/<[^>]+>[^<]*<\/a>/g, "X")), `${rotulo}: ${p}`);
    }
  }
  assert.ok(vistos.parcial >= 3 && vistos.ed >= 3 && vistos.inferido >= 12, JSON.stringify(vistos));
  const munkres = contratoHTML(DMAT["topologia-general"].contrato);
  assert.ok(munkres.includes(`p. XI; en otra edición: ${md("*Topología*")}, 2ª ed., traducción castellana`), "Munkres: la página y la edición");
  assert.ok(contratoHTML(DEST_FULL.brin_stuck.contrato).includes('Lo usa: <a href="#materia/compleja-basica">'), "Brin–Stuck: una materia escrita como texto, con su nombre");
});

prueba("un enlace a una pieza la abre: en la lista de su destino, en el paso del plan que la suma, o en su página", () => {
  preparar();
  let h = dibujarDestino("hatcher", "minimo", "t:hatcher:1.3");
  assert.match(h, /<details class="unit bpc[^"]*" data-key="d:hatcher:t:hatcher:1\.3"[^>]* open>/);
  // an advised piece, asked from the minimum's list, switches to the advised one
  const ac = [...destinoLista(DEST_FULL.hatcher, "aconsejado").lista].find(k => !destinoLista(DEST_FULL.hatcher, "minimo").lista.includes(k));
  h = dibujarDestino("hatcher", "minimo", ac);
  assert.equal(DMODO, "aconsejado");
  assert.ok(h.includes(`data-key="d:hatcher:${ac}"`));
  h = dibujarPlan("fundamentos-topologia", "l:lenguaje-y-demostracion");
  assert.equal(global.REPLACED, "#materia/demostraciones/lenguaje-y-demostracion", "lo que el plan no suma va a su página");
  const k = [...cadenaDe(PLAN_FULL["fundamentos-topologia"].cadena).pasos[1].nuevos.minimo][0];
  h = dibujarPlan("fundamentos-topologia", k);
  assert.ok(h.includes(`data-key="p:fundamentos-topologia:1:${k}"`) && OPEN["ps:fundamentos-topologia:1"], "abre el paso y la pieza");
});

prueba("«La leen» de una lectura nombra los planes cuyos pasos la leen, con lo aconsejado y las primeras vueltas marcados", () => {
  preparar();
  const L = PLANS.lecturas, T = new Map(PLANS.planes.map(p => [p.id, p.t]));
  assert.ok(Object.keys(L).length > 70, "casi todas las lecturas están en algún plan");
  for (const [id, ps] of Object.entries(L)) {
    assert.ok(LEC[id], `${id}: es una lectura`);
    const h = whereRead("l:" + id).join(" · ");
    assert.deepEqual(mal(h), [], id);
    for (const [p, c] of ps) {
      assert.ok(T.has(p), `${id}: el plan ${p} existe`);
      assert.ok(h.includes(`<a href="#plan/${p}">${esc(T.get(p))}</a>${c === 0 ? " (aconsejada)" : c === 2 ? " (primera vuelta)" : ""}`), `${id}: ${p}`);
    }
  }
  assert.deepEqual(L["grupos-primera-vuelta"], [["fundamentos-algebra", 2]], "Pinter, primera vuelta de Fundamentos de álgebra");
  assert.ok(L["numeros-reales"].some(([p, c]) => p === "fundamentos-analisis" && c === undefined), "los reales, en el mínimo de Fundamentos de análisis");
});

prueba("«Antes de empezar» y «¿Qué me falta para llegar acá?» se dibujan sin errores en cada lectura y cada tramo", () => {
  preparar();
  const ks = [...Object.keys(LEC).map(id => "l:" + id), ...TRAMO_OF.keys()], cov = coverage();
  let otras = 0;
  for (const k of ks) {
    const h = reqAny(k, cov) + faltaHTML(k);
    assert.deepEqual(mal(h), [], `${k}: ${mal(h)}`);
    if (h.includes("que vale igual")) otras++;
  }
  assert.ok(ks.length > 500 && otras > 0, `${ks.length} piezas, ${otras} con un requisito que vale igual por otro camino`);
});

// «Mi plan», with the user's plan of appendix A of the second proposal, as miplan.js builds it.
const {planDelUsuario} = require("./miplan.js");
const dibujarMiPlan = planes => { document.body.dataset.cur = "mi-plan"; PROG.mode = "local"; PROG.data = {v: 2, marcas: {}, perfil: {demostraciones: "si", horas: "15", planes}}; PROG.done = {}; MPK = null; MP_UI = {}; renderPlan(); return ELS["#planView"].innerHTML };

prueba("«Mi plan» vacío ofrece las tres maneras de empezar; con el plan del usuario da sus cifras, sus pasos, sus bloques y el perfil", () => {
  preparar();
  let h = dibujarMiPlan(undefined);
  assert.deepEqual(mal(h), []);
  assert.ok(h.includes('data-mp="crear"') || h.includes("Empezar un plan vacío"), "un plan vacío");
  assert.ok(h.includes('href="#planes"') && h.includes('href="#destinos"'), "los planes y los destinos");
  const plan = planDelUsuario(), P = {activo: "p1", guardados: [plan]};
  h = dibujarMiPlan(P);
  assert.deepEqual(mal(h), [], "sin «undefined», «NaN» ni el separador de los pasos en paralelo");
  for (const x of ["2.366", "2.652", "132"]) assert.ok(h.includes(x), `la cifra ${x}`);
  for (const s of plan.pasos) assert.ok(h.includes(`data-uid="${s.uid}"`), `el paso ${s.t}`);
  assert.ok(h.includes("Exportar el perfil") && h.includes("Del plan a cada libro"), "el perfil y la tabla por libro");
  assert.ok(/data-mp-blk="\d+"/.test(h), "los bloques del recorrido");
  assert.ok(!/[Nn]úcleo de la base/.test(h.replace(/<[^>]+>/g, "")), "sin turno del núcleo de la base");
  // next to a title that names its chapters, neither the stop again nor «entero» (Hatcher 0–3 is not the whole book)
  const txt = h.replace(/<[^>]+>/g, "");
  for (const x of ["caps. 0–3 hasta", "caps. 0–3 entero", "caps. 1–21 uno de 2 hasta", "caps. 22–29 entero"]) assert.ok(!txt.includes(x), `sin «${x}»`);
  assert.ok(txt.includes("Folland, Real Analysis (2ª ed.) entero"), "Folland, entero");
  // every suggested plan, copied, draws too (steps of stage E, «uno de», in parallel, stops), with its figures
  for (const p of PLANS.planes) {
    const pasos = p.id === "examen" ? null : mpPasosDe(p.id, PLAN_FULL);
    if (!pasos) continue;
    const q = mpCopiar(mpVacio("p1"), p.id, pasos, mpParadasDe(p.id, PLAN_FULL), "agregar"), hp = dibujarMiPlan({activo: "p1", guardados: [q]});
    assert.deepEqual(mal(hp), [], p.id);
    assert.ok(hp.includes(`<b>En total:</b> ${dosCifras(PLAN_FULL[p.id].desde_cero.minimo, PLAN_FULL[p.id].desde_cero.aconsejado)}`), `${p.id}: el total`);
    if (q.pasos.some(s => s.tipo === "etapa_e")) assert.ok(hp.includes("próximamente"), `${p.id}: la etapa E`);
  }
  // the first passes offered before a step: Pinter before point-set topology ∥ Artin 2, 6–7 while it is not in the plan;
  // never what the step itself reads, nor pieces all already before it or in a first pass of the plan
  const sinV = {...plan, vueltas: []}, it = sinV.pasos.findIndex(s => s.id === "topologia-general");
  assert.ok(mpVueltasPara(sinV, mpCalculo(sinV), it).some(v => v.de === "fundamentos-algebra"), "Pinter se ofrece antes de la topología general");
  const KU = mpCalculo(plan), enV = new Set(plan.vueltas.flatMap(v => v.piezas));
  KU.pasos.forEach((x, i) => {
    const propias = new Set([...x.z.nuevos.minimo, ...x.z.nuevos.aconsejado]);
    for (const v of mpVueltasPara(plan, KU, i)) assert.ok(!v.piezas.some(k => propias.has(k)) && !v.piezas.every(k => x.Ub.has(k) || enV.has(k)), `${x.s.id}: ${v.t}`);
  });
  // the other costs and ways through draw too
  for (const [k, v] of [["costo", "aconsejado"], ["recorrido", "libros-enteros"], ["modo", "turnos"]]) {
    h = dibujarMiPlan({activo: "p1", guardados: [mpConfig(plan, k, v)]});
    assert.deepEqual(mal(h), [], `${k}: ${v}`);
  }
  // the home page continues where you left off
  document.body.dataset.cur = "inicio"; renderHome();
  const home = ELS["#homeView"].innerHTML;
  assert.ok(home.includes("Para empezar") && home.includes('href="#mi-plan"'), "«Seguí donde quedaste», desde Mi plan");
  assert.deepEqual(mal(home), []);
  // the buttons that add to it: a materia, a block of the exam, the exam's plan
  assert.ok(dibujarMateria("medida").includes('data-mp-add="materia:medida"'));
  document.body.dataset.cur = "examen"; EXAMEN_ON = "analisis-real"; renderExamen();
  assert.ok(ELS["#examenView"].innerHTML.includes('data-mp-add="examen:analisis-real:comun"'), "un bloque del examen");
  EXAMEN_ON = null; renderExamen();
  assert.ok(ELS["#examenView"].innerHTML.includes('data-copiar-plan="examen"'), "el plan del examen");
});

// What a text of a route looks like on a page: md of each string in it (a list, an object), so «está» means it is shown.
const partes = (v, out = []) => { if (typeof v === "string") { if (v.trim()) out.push(md(v)) } else if (Array.isArray(v)) v.forEach(x => partes(x, out)); else if (v && typeof v === "object") for (const [k, x] of Object.entries(v)) if (!["url", "k", "l", "opt", "primera_vuelta"].includes(k)) partes(x, out); return out };
prueba("ningún texto de las rutas se pierde: cada uno está en la página adonde lo manda progtool/rutas_destino.json", () => {
  preparar();
  const paginas = {};
  const pagina = t => { if (paginas[t]) return paginas[t]; const [k, id] = t.split(/:(.*)/);
    return paginas[t] = k === "destino" ? dibujarDestino(id, "minimo") : k === "plan" ? dibujarPlan(id) : dibujarMateria(id) };
  let n = 0;
  for (const [rid, x] of Object.entries(RD)) {
    const q = PROGS.find(p => p.id === rid), det = JSON.parse(fs.readFileSync(path.join(SITE, "data", "rutas", rid + ".json"), "utf8"));
    const val = c => c in (det.ruta || {}) ? det.ruta[c] : q[c];
    for (const [c, t] of Object.entries(x.campos)) {
      if (t == null) continue;
      if (c === "units") { for (const u of det.units) { const tt = t[u.lectura]; if (!tt) continue; const h = pagina(tt);
          for (const s of partes(Object.fromEntries(Object.entries(u).filter(([k]) => k !== "lectura")))) { n++; assert.ok(h.includes(s), `${rid}, la unidad ${u.lectura}, en ${tt}: «${s.slice(0, 60)}»`) } }
        continue }
      if (Array.isArray(t)) { val(c).forEach((it, i) => { const h = pagina(t[i]); for (const s of partes(it)) { n++; assert.ok(h.includes(s), `${rid}, ${c}[${i}], en ${t[i]}: «${s.slice(0, 60)}»`) } }); continue }
      const h = pagina(t);
      if (c === "next") {  // the tramos are pieces: each on its destination's list or among its optional tramos (stage E,
        // drawn on its page), or in a step of the plan
        const nx = q.next; n++; assert.ok(h.includes(md(nx.title)), `${rid}: el título de la meta, en ${t}`);
        for (const r of nx.rows) { n++; const d = destinoDeLibro(libroDe("t:" + r.id)), x = d && d.d && DEST_FULL[d.d];
          const opc = x && (x.opcionales || []).includes("t:" + r.id);
          assert.ok(d && (d.m || x.piezas.includes("t:" + r.id) || opc), `${rid}: ${r.id}`);
          if (opc) { n++; assert.ok(pagina("destino:" + d.d).includes(`data-key="do:${d.d}:t:${r.id}"`), `${rid}: ${r.id}, entre los opcionales de ${d.d}`) } }
        continue }
      for (const s of partes(val(c))) { n++; assert.ok(h.includes(s), `${rid}, ${c}, en ${t}: «${s.slice(0, 60)}»`) }
    }
  }
  assert.ok(n > 1000, `${n} textos`);
});
