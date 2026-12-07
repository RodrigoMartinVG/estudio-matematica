// El tema claro u oscuro y el esqueleto de la página: themeOf y themeToggle (utilidades.js), el respaldo de light-dark()
// para navegadores viejos (estilos.css) y las piezas comunes a todas las vistas (<main>, «Saltar al contenido» y el pie,
// de dos renglones).
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, JS} = require("./cargar.js");

prueba("themeOf: lo elegido, si no lo que fijó quien muestra la página, si no el sistema", () => {
  assert.equal(themeOf(null, null, false), "light");
  assert.equal(themeOf(null, null, true), "dark");
  assert.equal(themeOf(null, "dark", false), "dark");
  assert.equal(themeOf(null, "light", true), "light");
  assert.equal(themeOf("dark", "light", false), "dark");
  assert.equal(themeOf("light", null, true), "light");
  assert.equal(themeOf("otro", "nada", true), "dark");  // a value it does not know counts as nothing
});

prueba("themeToggle: el otro tema, y nada guardado si es el que la página tiene sola", () => {
  assert.deepEqual(themeToggle("light", "light"), {theme: "dark", store: "dark"});
  assert.deepEqual(themeToggle("dark", "light"), {theme: "light", store: null});   // back to following the system
  assert.deepEqual(themeToggle("dark", "dark"), {theme: "light", store: "light"});
  assert.deepEqual(themeToggle("light", "dark"), {theme: "dark", store: null});
  // two presses leave it as it was, with nothing stored
  for (const base of ["light", "dark"]) {
    const a = themeToggle(base, base), b = themeToggle(a.theme, base);
    assert.deepEqual([b.theme, b.store], [base, null]);
  }
});

const CSS = fs.readFileSync(path.join(JS, "..", "estilos.css"), "utf8").replace(/\/\*[\s\S]*?\*\//g, "");
const VAL = String.raw`((?:[^(),]|\([^()]*\))+)`;

prueba("cada light-dark() es el valor entero de una variable, y el respaldo repite los dos lados", () => {
  const at = CSS.indexOf("@supports not (color:light-dark(#000,#fff)){");
  assert.ok(at > 0, "falta el respaldo @supports not (color:light-dark(#000,#fff))");
  const main = CSS.slice(0, at), fb = CSS.slice(at);
  const tokens = [...main.matchAll(new RegExp(String.raw`(--[\w-]+):light-dark\(${VAL},${VAL}\)`, "g"))].map(m => [m[1], m[2].trim(), m[3].trim()]);
  assert.equal(tokens.length, (main.match(/light-dark\(/g) || []).length, "un light-dark() fuera del valor de una variable");
  assert.ok(tokens.length >= 20);
  const block = re => { const m = fb.match(re); assert.ok(m, "falta en el respaldo: " + re); return m[1] };
  const decl = s => Object.fromEntries(s.split(";").filter(Boolean).map(d => { const i = d.indexOf(":"); return [d.slice(0, i).trim(), d.slice(i + 1).trim()] }));
  const light = decl(block(/\n\s*:root\{([^}]*)\}/)), dark = decl(block(/:root\[data-theme=dark\]\{([^}]*)\}/)),
        sys = decl(block(/@media\(prefers-color-scheme:dark\)\{:root:not\(\[data-theme=light\]\)\{([^}]*)\}\}/));
  for (const [k, l, d] of tokens) {
    assert.equal(light[k], l, `${k} en el tema claro del respaldo`);
    assert.equal(dark[k], d, `${k} con data-theme=dark en el respaldo`);
    assert.equal(sys[k], d, `${k} con el sistema en oscuro en el respaldo`);
  }
  assert.equal(Object.keys(light).length, tokens.length, "el respaldo tiene variables que no salen de un light-dark()");
});

prueba("el esqueleto: «Saltar al contenido» primero, <main> con todas las vistas y el pie, de dos renglones, fuera de él", () => {
  const html = fs.readFileSync(path.join(JS, "..", "pagina.html"), "utf8");
  const body = html.slice(html.indexOf("</style>"));
  const firstFocusable = body.match(/<(a|button|input|select|textarea)\b[^>]*>/)[0];
  assert.match(firstFocusable, /class="skip" href="#contenido" data-skip/);
  const a = body.indexOf('<main id="contenido" tabindex="-1">'), z = body.indexOf("</main>");
  assert.ok(a > 0 && z > a, "falta <main id=\"contenido\">");
  const sections = [...body.matchAll(/<section\b[^>]*data-tab="([^"]+)"/g)];
  assert.ok(sections.length >= 9);
  for (const s of sections) assert.ok(s.index > a && s.index < z, `la vista ${s[1]} está fuera de <main>`);
  assert.equal((body.match(/<main\b/g) || []).length, 1);
  const f = body.indexOf('<footer class="sitefoot">');
  assert.ok(f > z, "el pie va después de <main>, fuera de las vistas");
  const foot = body.slice(f, body.indexOf("</footer>", f));
  const lines = foot.replace(/^[\s\S]*?<p class="libfoot">|<\/p>[\s\S]*$/g, "").split(/<br\s*\/?>/);
  assert.equal(lines.length, 2, "el pie tiene dos renglones");
  assert.match(lines[0], /^<a href="https:\/\/github\.com\/RodrigoMartinVG\/estudio-matematica"[^>]*>El proyecto en GitHub<\/a> <span class="mute">· [^<]+<\/span>$/);
  for (const t of ["CC BY-SA 4.0", ">MIT<"]) assert.ok(lines[1].includes(t), "el renglón de la licencia no dice " + t);
  assert.doesNotMatch(foot, /href="#/, "la guía, el glosario y «Acerca de» están en «Más», no en el pie");
  assert.match(body, /<button type="button" class="sn-theme" data-theme-toggle/);
});

prueba("el tema elegido se aplica antes de dibujar, con la misma clave que js/tema.js", () => {
  const html = fs.readFileSync(path.join(JS, "..", "pagina.html"), "utf8");
  assert.ok(html.indexOf('localStorage.getItem("tema-v1")') < html.indexOf("<style>"));
  assert.match(fs.readFileSync(path.join(JS, "tema.js"), "utf8"), /THEME_KEY="tema-v1"/);
});
