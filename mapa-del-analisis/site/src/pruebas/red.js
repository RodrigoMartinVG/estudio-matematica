// Los pedidos a la red que fallan se avisan (netFail, o un mensaje con «Reintentar» donde iba lo pedido), y lo que se
// retoma después de una carga llama a su lógica, no al botón que la pidió, que pudo redibujarse mientras tanto. Estas
// pruebas revisan las fuentes; tools/prueba_navegador.py corta la red de verdad y prueba el aviso y «Reintentar».
"use strict";
const assert = require("assert/strict");
const fs = require("fs");
const path = require("path");
const {prueba, JS, ORDEN} = require("./cargar.js");

const code = f => fs.readFileSync(path.join(JS, f), "utf8").split("\n").map(l => l.replace(/^\s*\/\/.*$/, ""));
const every = (re, why) => {
  const bad = [];
  for (const f of ORDEN.puros.concat(ORDEN.dom)) code(f).forEach((l, i) => { if (re.test(l)) bad.push(`${f}:${i + 1}: ${why}`) });
  return bad;
};

prueba("ningún pedido se traga el error", () => {
  assert.deepEqual([
    ...every(/\.then\([^;]*?,\s*\(\s*\w*\s*\)\s*=>\s*\{\s*\}\s*\)/, "un .then(…, ()=>{}) que deja el error sin aviso"),
    ...every(/\.catch\(\s*\(\s*\w*\s*\)\s*=>\s*\{\s*\}\s*\)/, "un .catch(()=>{}) que deja el error sin aviso"),
  ], []);
});

prueba("lo que se retoma después de cargar no vuelve a hacer clic en un botón", () => {
  assert.deepEqual(every(/\.then\([^;]*?=>\s*\w+\.click\(\)/, "un .then(()=>x.click()): el botón pudo desmontarse durante la carga"), []);
});

prueba("cada fetch comprueba la respuesta antes de leerla", () => {
  const bad = [];
  for (const f of ORDEN.puros.concat(ORDEN.dom)) code(f).forEach((l, i) => {
    for (const m of l.matchAll(/fetch\([^)]*\)\.then\(r=>([^;]*?)\)\./g)) if (!/r\.ok/.test(m[1])) bad.push(`${f}:${i + 1}`);
  });
  assert.deepEqual(bad, []);
});

prueba("el aviso de la red está en el esqueleto, y cada vista nueva lo cierra", () => {
  const html = fs.readFileSync(path.join(JS, "..", "pagina.html"), "utf8");
  assert.match(html, /<div id="netErr" class="neterr" role="alert" hidden><\/div>/);
  assert.match(code("arranque.js").join("\n"), /function showTab\(t\)\{netClear\(\);/);
});
