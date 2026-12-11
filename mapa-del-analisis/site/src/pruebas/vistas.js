// Las páginas de los destinos y de los planes (destinos.js, sugeridos.js), dibujadas con un documento mínimo: cada destino
// en sus dos modos y cada plan se dibujan sin errores, sin «undefined» ni «NaN», con todas sus piezas; un enlace a una
// pieza la abre; y ningún texto de las rutas se pierde: cada texto que la página de una ruta mostraba (el índice y
// data/rutas/<id>.json) está en la página adonde progtool/rutas_destino.json lo manda (un destino, un plan o una materia).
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
  }
});

prueba("cada plan sugerido se dibuja sin errores, con sus pasos, «uno de», «en paralelo», lo de la etapa E y «Copiar a Mi plan»", () => {
  preparar();
  for (const p of PLANS.planes) {
    const h = dibujarPlan(p.id), x = PLAN_FULL[p.id];
    assert.deepEqual(mal(h), [], p.id);
    assert.match(h, new RegExp(`data-copiar-plan="${p.id}" disabled`), `${p.id}: el gancho para «Mi plan»`);
    if (p.grupo === "examen") { assert.ok(h.includes(`unas ${nf(x.lo_comun.minimo)} h`), "examen: lo común"); continue }
    assert.equal((h.match(/<li class="pp[ "]/g) || []).length, x.cadena.length, `${p.id}: un paso por paso de la cadena`);
    const off = x.cadena.length - x.pasos.length;
    x.pasos.forEach((r, i) => {  // what each step adds, and the hours so far from scratch (the chain's, with what it continues)
      if (r.etapa_e) return;
      const a = x.cadena[off + i].acumulado, rep = r.repaso && (r.repaso.minimo || r.repaso.aconsejado);
      assert.ok(h.includes(`Suma ${dosCifras(r.minimo, r.aconsejado)}${rep ? ", y unas " : ". "}`), `${p.id}, ${r.id}: lo que suma`);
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
      if (c === "next") {  // the tramos are pieces: each on its destination's list, or in a step of the plan
        const nx = q.next; n++; assert.ok(h.includes(md(nx.title)), `${rid}: el título de la meta, en ${t}`);
        for (const r of nx.rows) { n++; const d = destinoDeLibro(libroDe("t:" + r.id)); assert.ok(d && (d.m || DEST_FULL[d.d].piezas.includes("t:" + r.id)), `${rid}: ${r.id}`) }
        continue }
      for (const s of partes(val(c))) { n++; assert.ok(h.includes(s), `${rid}, ${c}, en ${t}: «${s.slice(0, 60)}»`) }
    }
  }
  assert.ok(n > 1000, `${n} textos`);
});
