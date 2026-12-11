// El menú del sitio: a qué entrada pertenece cada vista (navDe), cuándo «Más» se ve activo (masActivo) y cuándo la barra
// se esconde al desplazarse (barraOculta), en menu-calculo.js; y el menú de pagina.html: lo que queda a la vista, lo que
// va en «Más», los botones que abren cada lista y el ancho en que la barra pasa a «Menú», igual en el CSS y en menu.js.
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, JS} = require("./cargar.js");

const HTML = fs.readFileSync(path.join(JS, "..", "pagina.html"), "utf8");
const CSS = fs.readFileSync(path.join(JS, "..", "estilos.css"), "utf8").replace(/\/\*[\s\S]*?\*\//g, "");
const NAV = HTML.slice(HTML.indexOf('<nav class="sitenav"'), HTML.indexOf("</nav>"));
const between = (s, a, b) => { const i = s.indexOf(a); assert.ok(i >= 0, "falta " + a); return s.slice(i, s.indexOf(b, i)) };
const links = s => [...s.matchAll(/<a href="([^"]+)" data-nav="([^"]+)">(.*?)<\/a>/g)].map(m => ({href: m[1], nav: m[2], text: m[3].replace(/<span class="sn-sm">.*?<\/span>/, "").replace(/<[^>]+>/g, "")}));

prueba("navDe: un libro es de «Destinos»; un plan, la tarjeta de un área y la vista vieja de una ruta, de «Planes»; las demás vistas, de sí mismas", () => {
  assert.equal(navDe("destino"), "destinos");
  for (const t of ["sugerido", "area", "programas"]) assert.equal(navDe(t), "planes", t);
  for (const t of ["inicio", "destinos", "planes", "empezar", "plan", "materias", "examen", "estudiar", "glosario", "acerca"]) assert.equal(navDe(t), t);
});

prueba("masActivo: «Más» se ve activo solo en las vistas que van dentro de él", () => {
  for (const t of ["empezar", "examen", "estudiar", "glosario", "acerca"]) assert.equal(masActivo(t), true, t);
  for (const t of ["inicio", "rutas", "programas", "area", "materias", "plan", "otra"]) assert.equal(masActivo(t), false, t);
});

prueba("barraOculta: se esconde al bajar y vuelve al subir, nunca arriba de todo ni con un menú abierto", () => {
  const alto = 49;
  assert.equal(barraOculta(false, 300, 340, alto, false), true);     // going down
  assert.equal(barraOculta(true, 340, 300, alto, false), false);     // going up
  assert.equal(barraOculta(true, 340, 337, alto, false), true);      // a few px: as it was
  assert.equal(barraOculta(false, 337, 340, alto, false), false);
  assert.equal(barraOculta(false, 0, 40, alto, false), false);       // still within its own height from the top
  assert.equal(barraOculta(true, 400, 20, alto, false), false);      // back at the top
  assert.equal(barraOculta(true, 400, 900, alto, true), false);      // a menu open, or the keyboard's focus in the bar
  assert.equal(barraOculta(false, 0, 2000, alto, false), true);      // a jump down (a link to a section)
});

prueba("el menú: a la vista «Destinos», «Planes», «Materias» y «Mi plan»; en «Más», lo de NAV_MAS, con los exámenes y «Acerca de»", () => {
  const nav = between(NAV, '<div class="sn-nav"', '<div class="sn-more">');
  assert.deepEqual(links(nav).map(l => [l.href, l.text]), [["#destinos", "Destinos"], ["#planes", "Planes"], ["#materias", "Materias"], ["#plan", "Mi plan"]]);
  const mas = between(NAV, '<div class="sn-pop"', "</div>");
  assert.deepEqual(links(mas).map(l => [l.href, l.text]), [["#empezar", "Por dónde empezar"], ["#examen", "Exámenes de calificación"], ["#estudiar", "Cómo estudiar"], ["#glosario", "Glosario"], ["#acerca", "Acerca de"]]);
  assert.deepEqual(links(mas).map(l => l.nav), NAV_MAS, "las opciones de «Más» son las de NAV_MAS, en el mismo orden");
  for (const l of links(NAV)) {
    assert.equal(l.href, "#" + l.nav, `${l.href}: su data-nav es su vista`);
    assert.ok(HTML.includes(`data-tab="${l.nav}" id="${l.nav}"`), `${l.href} no tiene vista`);
  }
  assert.match(between(NAV, '<div class="sn-nav"', "</nav>"), /<button type="button" class="sn-theme" data-theme-toggle/, "el botón del tema va dentro de la lista, para que el panel del celular lo tenga");
});

prueba("«Más» y «Menú» son botones con aria-expanded y aria-controls, cada uno a su lista", () => {
  const btns = [...NAV.matchAll(/<button\b[^>]*data-sn-open="([^"]+)"[^>]*>/g)];
  assert.deepEqual(btns.map(b => b[1]).sort(), ["mas", "menu"]);
  for (const [tag, k] of btns) {
    assert.match(tag, /type="button"/, k);
    assert.match(tag, /aria-expanded="false"/, k);
    const id = (tag.match(/aria-controls="([^"]+)"/) || [])[1];
    assert.ok(id && NAV.includes(`id="${id}"`), `${k}: aria-controls apunta a una lista del menú`);
  }
  assert.ok(NAV.indexOf('data-sn-open="menu"') < NAV.indexOf('id="snNav"'), "«Menú» va antes de su panel, para que Tab siga por las opciones");
  assert.ok(NAV.indexOf('data-sn-open="mas"') < NAV.indexOf('id="snMas"'));
});

prueba("el ancho del celular es el mismo en el CSS y en menu.js, y sin animación con movimiento reducido", () => {
  const m = fs.readFileSync(path.join(JS, "menu.js"), "utf8").match(/matchMedia\("\(max-width:(\d+)px\)"\)/);
  assert.ok(m, "menu.js no mira el ancho del celular");
  const at = CSS.indexOf(".sn-menu{display:inline-flex");
  assert.ok(at > 0);
  const open = CSS.lastIndexOf("@media", at);
  assert.equal(CSS.slice(open, CSS.indexOf("{", open)), `@media(max-width:${m[1]}px)`, "«Menú» aparece en otro ancho que el que mira menu.js");
  const block = i => { let d = 0, j = CSS.indexOf("{", i); for (let k = j; k < CSS.length; k++) { d += CSS[k] === "{" ? 1 : CSS[k] === "}" ? -1 : 0; if (!d) return CSS.slice(j + 1, k) } };
  const rm = [...CSS.matchAll(/@media\(prefers-reduced-motion:reduce\)\{/g)].map(x => block(x.index)).join(" ");
  assert.match(rm, /(^|[,}])\.sitenav[^{]*\{transition:none\}/, "con movimiento reducido, la barra se esconde sin animación");
});

prueba("hashNuevo: los enlaces viejos al catálogo (#base) llevan a #materias y a #materia/<id>, con su pieza; los del catálogo de rutas, a #planes", () => {
  assert.equal(hashNuevo("rutas"), "planes");
  assert.equal(hashNuevo("base"), "materias");
  assert.equal(hashNuevo("base/medida"), "materia/medida");
  assert.equal(hashNuevo("base/demostraciones/lenguaje-y-demostracion"), "materia/demostraciones/lenguaje-y-demostracion");
  for (const h of ["materias", "materia/medida", "examen/algebra", "planes", "ruta/mira", "", "baseball"]) assert.equal(hashNuevo(h), null, h);
});
