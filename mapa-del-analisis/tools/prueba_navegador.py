"""Prueba el sitio armado en Chrome sin ventana, con la biblioteca estándar de Python (sin instalar nada).

Arma el sitio como se publica (tools/armar_sitio.py), lo sirve en un puerto libre y lo recorre con un progreso de
ejemplo cargado y, en «Mi plan», el plan del usuario (el del apéndice A de la propuesta 2, armado con Node por las
pruebas unitarias, `planDelUsuario` en site/src/pruebas/miplan.js: los tres planes sugeridos, Folland después de la
topología general, Hatcher para el grupo fundamental y la primera vuelta de Pinter antes de la topología general ∥
Artin 2, 6–7):
- en escritorio, la portada, Destinos, Planes, Empezar, Mi plan, el catálogo de materias y cuatro fichas, los exámenes de
  calificación y un bloque (también como destino), «Cómo estudiar», el glosario, «Acerca de», cada destino y cada plan
  sugerido, con todo lo plegable desplegado: falla si un texto dice «undefined», «NaN» o «[object», si a un destino o a
  un plan al que lleva una ruta le falta su dibujo, si Destinos no tiene una tarjeta por libro, si Planes no tiene una
  por plan o si la búsqueda no encuentra nada;
- los enlaces viejos (modelo v4, etapa D): falla si #ruta/<id> de alguna ruta no lleva al plan, al destino o a la
  materia que dice progtool/rutas_destino.json, con su título, o si uno con una unidad o un tramo no la abre allí; y si
  #rutas, #programas, #medida o #plan (ahora #mi-plan) no llevan adonde deben;
- a 375 px, las mismas vistas: falla si alguna se desborda a lo ancho;
- en cada una de esas vistas, en escritorio y a 375 px, el pie: falla si no tiene solo sus dos renglones («El proyecto en
  GitHub», con su descripción, y la licencia, CC BY-SA 4.0 y MIT);
- la barra de arriba, en escritorio, a 601 px y a 375 px, en varias vistas: falla si no entra en un renglón, si se sale de
  la pantalla, si mide más de 52 px de alto o si no muestra lo que debe (en escritorio, la marca, «Destinos», «Planes»,
  «Materias», «Mi plan», «Más» y el tema; en el celular, la marca y «Menú»); si «Más» o «Menú» no abren, si una opción no
  lleva a su vista, no la cierra o no lleva aria-current, si «Más» no se ve activo en las vistas que tiene adentro, si un
  clic afuera no cierra, si en el celular una opción mide menos de 44 px; con teclas de verdad, si Enter o Espacio no
  abren, Tab no pasa a las opciones, Esc no cierra y devuelve el foco al botón, o salir con Tab no cierra; si al bajar
  no se esconde, al subir no vuelve, se esconde con la lista abierta o se anima con movimiento reducido; y si «Saltar al
  contenido» no es lo primero que alcanza Tab o no lleva el foco al contenido;
- «Acerca de»: falla si una de sus cifras (las que salen de data/indice.json) falta o no es la de los datos, o si la tabla
  de la bibliografía de referencia no tiene sus seis columnas («En castellano» entre ellas, no vacía), una fila por fila
  de data/indice.json, sus notas y, junto a cada libro, las etiquetas de su registro («libre y legal» y las de
  soluciones, tantas como dicen los datos);
- las cifras calculadas que se muestran: falla si un destino no dice sus horas desde cero (mínimo y aconsejado), su
  repaso aparte y las de cada parada, si un plan no dice las de cada paso, las de cada camino de «uno de», su total o
  dónde completa una materia, si el del examen no dice lo común y todo (todo con las cifras de data/destinos.json y
  data/planes/), si la tarjeta de una materia en el catálogo no dice las horas de su camino y las de desde cero, mínimo
  y aconsejado, si la ficha de Medida o de Probabilidad no dice por qué es de su nivel, su borde y sus horas desde cero
  (las de data/materias.json, que son las de la tarjeta), si la de Probabilidad no dice lo que su camino usa de la
  misma materia fuera de él, o si «Mi plan», con el plan del usuario, no da 2.366 y 2.652 h, con las 132 h de la primera
  vuelta de Pinter aparte;
- «Mi plan», en escritorio: falla si bajar y subir un paso con sus botones no lo mueve (y no deja el foco en un botón),
  si «Borrar» no pide confirmación en la página o «Cancelar» no la cierra, o si la portada no ofrece seguir el plan;
- las soluciones en línea (soluciones_url): falla si en una lectura de la base cuyo libro las tiene, la etiqueta de
  soluciones o «Comprobá» no enlazan esa página;
- «Cómo estudiar», en escritorio y a 375 px: falla si un enlace a una de sus secciones (#estudiar/…), en cualquier vista, no
  tiene adónde ir, si uno suyo al glosario no encuentra el término, si abrir una sección no la deja arriba o si «Más», la
  línea de cada pieza, «Empezar» o «Acerca de» no la enlazan;
- con la red cortada a propósito (un destino, un enlace viejo a una unidad que lleva a un plan, la búsqueda, el arranque
  y los índices de los destinos y los planes, que se piden después de la primera pintada): falla si no aparece el aviso
  «No se pudo cargar…» o si «Reintentar», ya con la red de vuelta, no termina lo que se pidió;
- la práctica mezclada de la base: falla si no aparece con el progreso de ejemplo, si muestra el tema antes de pedirlo o
  si cambia al volver a dibujar la base;
- las materias y el examen como destino (modelo v4, etapa C), en escritorio y a 375 px: falla si el catálogo no muestra
  una tarjeta por materia (las de grado, calificación y área a la vista, por nivel; las de especialidad plegadas), si una
  tarjeta no tiene su enlace, su nivel (con la marca del borde) y «La cubrió mi carrera», o si no enlaza los exámenes; si
  la ficha de Medida (de calificación) o la de una materia de especialidad no tiene sus filas en orden (arriba, hasta
  «Horas»; al final, desde «La piden»), el camino entre las dos partes, su temario y su «al terminar» enteros, una fuente
  por programa que la pide, el camino con sus pasos y tres problemas de exámenes distintos en «¿Ya la tenés?» (en
  Medida, el primero de calificación general); si los exámenes no muestran un bloque por tarjeta y los programas de
  siempre elegidos, o si en Análisis real faltan las horas (desde cero y con lo marcado), lo que piden todos, o un
  simulacro con ocho exámenes a la vista, el resto plegado, los dos primeros de instituciones distintas, cuántos
  problemas caen en lo marcado y cada problema enlazado; si sacar un programa no lo saca de lo que lo evalúa y del
  simulacro, o volver a elegirlo no lo devuelve; y, cuando los datos traen temas que un programa pide fuera del camino
  de una materia (`fuera`), si su ficha no los dice en «La piden» («También pide:») o el bloque no los muestra en «Fuera
  de las materias del bloque»;
- el botón del tema: falla si no pasa al otro tema, si la elección no sigue después de recargar o si volver al tema del
  sistema deja algo guardado;
- la biblioteca: falla si no carga;
- en todo el recorrido, falla con cualquier error de JavaScript o de consola.

Uso: python3 mapa-del-analisis/tools/prueba_navegador.py [carpeta ya armada]
Chrome se busca en los lugares de siempre, o en la variable CHROME. En el flujo de GitHub (CI=true) corre con
--no-sandbox, porque los ejecutores de Ubuntu no dejan usar el sandbox de Chrome.
"""
import base64
import functools
import http.server
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armar_sitio  # noqa: E402

BAD_WORDS = ["undefined", "NaN", "[object"]
REF_CELDAS = ("referencia", "siguiente", "alternativas", "castellano")  # the book cells of the reference table
VIEWS = ["#inicio", "#destinos", "#planes", "#empezar", "#mi-plan", "#materias", "#materia/medida", "#materia/galois",
         "#materia/fourier", "#materia/ordenes", "#examen", "#examen/analisis-real", "#destino/examen:analisis-real",
         "#estudiar", "#glosario", "#acerca"]


# What the page does when a request fails: the notice (netFail) and «Reintentar». Each step returns "" or what went wrong.
NET = r"""
(async (step, w) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const until = async (f, n = 100) => { for (let i = 0; i < n; i++) { if (f()) return true; await sleep(50) } return false };
  const note = () => { const n = document.querySelector('#netErr'); return n && !n.hidden ? n.innerText : '' };
  const shown = () => { const s = [...document.querySelectorAll('[data-tab]')].find(s => !s.hidden); return s ? s.dataset.tab + ' ' + s.innerText : '' };
  const retry = async (tab, t, what) => { const r = document.querySelector('[data-net-retry]'); if (!r) return 'el aviso no tiene «Reintentar»'; r.click();
    if (!await until(() => shown().startsWith(tab + ' ') && shown().includes(t))) return '«Reintentar» no abrió ' + what;
    return note() ? 'el aviso sigue a la vista después de reintentar' : '' };
  if (step === 'destino') { location.hash = '#destino/' + w.b;
    return await until(() => note().includes('No se pudo cargar')) ? '' : 'abrir un destino sin red no mostró el aviso' }
  if (step === 'redestino') return retry('destino', w.t, 'el destino');
  if (step === 'enlace') { const b = document.createElement('button'); b.dataset.goto = w.rid + '|' + w.n; document.body.appendChild(b); b.click(); b.remove();
    return await until(() => note().includes('No se pudo cargar el plan')) ? '' : 'un enlace viejo a una unidad, sin red, no mostró el aviso' }
  if (step === 'replan') return retry('sugerido', w.t, 'el plan');
  if (step === 'unidad') return await until(() => [...document.querySelectorAll('[data-tab]:not([hidden]) details.unit[open]')].some(d => (d.dataset.key || '').endsWith(w.k)))
    ? '' : `«Reintentar» abrió el plan pero no la pieza del enlace (${w.k}, en ${location.hash})`;
  if (step === 'buscar') { location.hash = '#destinos'; await sleep(300); const i = document.querySelector('#destinos input[data-search]'); if (!i) return 'no está el buscador';
    i.value = 'Sylow'; i.dispatchEvent(new Event('input', {bubbles: true}));
    return await until(() => !!document.querySelector('#destinos [data-search-retry]')) ? '' : 'la búsqueda sin red no lo dijo' }
  if (step === 'rebuscar') { const r = document.querySelector('#destinos [data-search-retry]'); if (!r) return 'la búsqueda sin red no tiene «Reintentar»'; r.click();
    return await until(() => document.querySelectorAll('#destinos .qres li').length > 0) ? '' : '«Reintentar» no trajo resultados de la búsqueda' }
  if (step === 'arranque') return note().includes('No se pudieron cargar los datos del sitio') ? '' : 'el arranque sin red no mostró el aviso';
  if (step === 'rearrancar') { const r = document.querySelector('[data-net-retry]'); if (!r) return 'el aviso del arranque no tiene «Reintentar»'; r.click();
    return await until(() => document.querySelectorAll('#homeView a').length > 5 && !note()) ? '' : '«Reintentar» no cargó los datos' }
  // the indexes of the destinations and the plans come after the first paint: the home page is there without them
  if (step === 'indices') { if (!await until(() => note().includes('No se pudieron cargar los destinos y los planes'))) return 'la portada sin los índices no mostró el aviso';
    return document.querySelector('#homeView .lh-steps, #homeView .land-sec') ? '' : 'sin los índices, la portada no se pintó' }
  if (step === 'reindices') { const r = document.querySelector('[data-net-retry]'); if (!r) return 'el aviso de los índices no tiene «Reintentar»'; r.click();
    return await until(() => document.querySelectorAll('#homeView .adonde a').length > 5 && !note()) ? '' : '«Reintentar» no cargó «¿Adónde querés llegar?»' }
  return 'paso desconocido ' + step;
})
"""


def user_plans():
    """The user's plan (appendix A of the second proposal), as the unit tests build it with the page's pure functions
    (planDelUsuario in site/src/pruebas/miplan.js, run with Node): the saved plans of «Mi plan», for perfil.planes."""
    js = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", "src", "pruebas", "miplan.js")
    try:
        r = subprocess.run(["node", "-e", f"process.stdout.write(JSON.stringify(require({json.dumps(js)}).planDelUsuario()))"],
                           capture_output=True, text=True, timeout=300)
    except FileNotFoundError:
        sys.exit("Hace falta Node para armar el plan del usuario (site/src/pruebas/miplan.js).")
    if r.returncode:
        sys.exit("No se pudo armar el plan del usuario:\n" + r.stderr)
    return {"activo": "p1", "guardados": [json.loads(r.stdout)]}


# «Mi plan» with the user's plan: moving a step down and up with its buttons (the focus stays on a button), deleting asks
# inside the page and «Cancelar» closes it, and the home page offers to continue the plan. "" or what went wrong.
MIPLAN = r"""
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms)), out = [];
  const until = async (f, n = 100) => { for (let i = 0; i < n; i++) { if (f()) return true; await sleep(50) } return false };
  const rows = () => [...document.querySelectorAll('#planView li.mp-r[data-uid]')].map(li => li.dataset.uid);
  location.hash = '#mi-plan';
  if (!await until(() => rows().length > 3)) return 'no muestra los pasos del plan';
  const a = rows();
  document.querySelector(`[data-mp-paso="down:${a[0]}"]`).click();
  if (!await until(() => rows()[1] === a[0])) out.push('«Bajar» no baja el paso');
  else {
    const f = document.activeElement;
    if (!f || !f.matches('[data-mp-paso]')) out.push('después de bajar, el foco no queda en un botón del paso');
    document.querySelector(`[data-mp-paso="up:${a[0]}"]`).click();
    if (!await until(() => rows()[0] === a[0])) out.push('«Subir» no sube el paso');
  }
  document.querySelector('[data-mp="borrar"]').click();
  if (!await until(() => document.querySelector('#planView .mp-conf [data-mp="borrar-si"]'))) out.push('«Borrar» no pide confirmación en la página');
  else {
    document.querySelector('#planView .mp-conf [data-mp="cancelar"]').click();
    if (!await until(() => !document.querySelector('#planView .mp-conf [data-mp="borrar-si"]'))) out.push('«Cancelar» no cierra la confirmación');
    if (rows().length !== a.length) out.push('cancelar el borrado cambió el plan');
  }
  location.hash = '#inicio';
  if (!await until(() => { const h = document.querySelector('#homeView .hero'); return h && h.innerText.includes('Ver Mi plan') })) out.push('la portada no ofrece seguir el plan');
  return out.join('; ');
})()
"""


# The mixed sets of the base, with the sample progress: "" or what went wrong. They are there, the topic is folded, and
# drawing the base again (another view and back) gives the same sets.
MIX = r"""
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const read = async () => { location.hash = '#materias'; for (let i = 0; i < 100; i++) { await sleep(50); if (document.querySelector('#baseView .mezcla li')) break }
    const m = document.querySelector('#baseView .mezcla'); return m ? [...m.querySelectorAll('li')].map(li => li.querySelector('a, span') ? li.firstElementChild.textContent : li.textContent) : null };
  const a = await read(); if (!a || !a.length) return 'no aparece con el progreso de ejemplo';
  if (document.querySelector('#baseView .mezcla details.px[open]')) return 'muestra de dónde viene un problema antes de pedirlo';
  location.hash = '#mi-plan'; await sleep(400);
  const b = await read();
  return JSON.stringify(a) === JSON.stringify(b) ? '' : 'cambió al volver a dibujar la base';
})()
"""


# The study guide (#estudiar): "" or what went wrong. Every link to one of its sections, anywhere on the page (a piece's
# «¿Cómo encararlo?» among them, with a destination open), has a heading to go to; every link of the guide to the glossary has
# its term; opening a section leaves its heading at the top (or, for the last ones, in view at the end of the page); and
# the bar's «Más», «Empezar» and «Acerca de» link it.
GUIDE = r"""
(async (b) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const out = [];
  location.hash = '#destino/' + b; for (let i = 0; i < 100 && !document.querySelector('#destinoView details.unit'); i++) await sleep(50);
  const d = document.querySelector('#destinoView details.unit'); if (d) d.open = true;
  for (let i = 0; i < 60 && !document.querySelector('#destinoView a[href="#estudiar/ciclo"]'); i++) await sleep(50);
  if (!document.querySelector('#destinoView a[href="#estudiar/ciclo"]')) out.push('una pieza abierta no enlaza la guía');
  location.hash = '#empezar'; await sleep(300);
  if (!document.querySelector('#empezarView a[href="#estudiar"]')) out.push('«Empezar» no enlaza la guía');
  for (const [sel, what] of [['.sitenav .sn-pop a[href="#estudiar"]', '«Más», en la barra,'], ['#acerca a[href^="#estudiar"]', '«Acerca de»']])
    if (!document.querySelector(sel)) out.push(what + ' no enlaza la guía');
  const secs = new Set([...document.querySelectorAll('a[href^="#estudiar/"]')].map(a => a.getAttribute('href').slice(10)));
  for (const s of secs) if (!document.getElementById('e-' + s)) out.push('#estudiar/' + s + ' no tiene sección');
  for (const a of document.querySelectorAll('#estudiar a[href^="#glosario/"]'))
    if (!document.getElementById('g-' + a.getAttribute('href').slice(10))) out.push(a.getAttribute('href') + ' no está en el glosario');
  for (const s of ['repasar', 'trabado']) { location.hash = '#estudiar/' + s; await sleep(300);
    const h = document.getElementById('e-' + s), top = h ? h.getBoundingClientRect().top : -1, root = document.documentElement;
    const atEnd = Math.ceil(scrollY + innerHeight) >= root.scrollHeight - 2;  // the last section cannot go higher than the end of the page
    if (document.body.dataset.cur !== 'estudiar' || top < 0 || top > innerHeight - 60 || (top > 160 && !atEnd)) out.push('#estudiar/' + s + ' no deja su sección arriba (' + Math.round(top) + ' px)') }
  return out.join('; ');
})
"""


# The figures of «Acerca de» (cifras.js): every sentence with a figure is there, and the number of distinct exam problems
# is the one of data/indice.json, and those of books and plans the ones of data/destinos.json and data/planes.json (once
# their indexes are there; until stage D, the number of routes). "" or what went wrong.
ABOUT = r"""
(async (want) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms)), out = [];
  location.hash = '#acerca'; await sleep(300);
  for (const el of document.querySelectorAll('#acerca [data-cifra]')) if (el.hidden || el.textContent.trim().length < 10) out.push('falta la frase «' + el.dataset.cifra + '»');
  const digits = k => ((document.querySelector(`#acerca [data-cifra="${k}"]`) || {}).textContent || '').replace(/(\d)\.(?=\d{3})/g, '$1');
  if (!new RegExp('\\b' + want.problemas + ' problemas').test(digits('comprueba'))) out.push('«Comprobá» no dice ' + want.problemas + ' problemas: ' + digits('comprueba'));
  for (let i = 0; i < 30 && !/planes sugeridos/.test(digits('tamano')); i++) await sleep(100);
  if (!new RegExp('\\b' + want.libros + ' libros de destino y ' + want.planes + ' planes sugeridos').test(digits('tamano'))) out.push('no dice ' + want.libros + ' libros de destino y ' + want.planes + ' planes sugeridos: ' + digits('tamano'));
  // the reference table: its columns, the one in Spanish among them, and a row per row of data/indice.json
  const heads = [...document.querySelectorAll('#refTabla thead th')].map(th => th.textContent.trim());
  if (JSON.stringify(heads) !== JSON.stringify(want.columnas)) out.push('la tabla de referencia tiene las columnas ' + JSON.stringify(heads));
  const filas = document.querySelectorAll('#refTabla tbody th[scope="row"]').length;
  if (filas !== want.filas) out.push(`la tabla de referencia tiene ${filas} filas, no ${want.filas}`);
  if (![...document.querySelectorAll('#refTabla td[data-l="En castellano"]:not(.none)')].length) out.push('la columna «En castellano» está vacía');
  // the tags of each book, from its registry entry: as many «libre y legal» and «… soluciones …» as data/indice.json has
  const libres = document.querySelectorAll('#refTabla .ri a.tag.libre').length;
  const sols = [...document.querySelectorAll('#refTabla .ri .tag')].filter(t => /soluciones/.test(t.textContent)).length;
  if (libres !== want.libres) out.push(`la tabla de referencia tiene ${libres} etiquetas «libre y legal», no ${want.libres}`);
  if (sols !== want.soluciones) out.push(`la tabla de referencia tiene ${sols} etiquetas de soluciones, no ${want.soluciones}`);
  if (document.querySelectorAll('#refTabla tr.rnota').length !== want.notas) out.push('la tabla de referencia no muestra sus ' + want.notas + ' notas');
  return out.join('; ');
})
"""


# Texts the page computes from the data, each one in its view: «mínimo, unas N h · aconsejado, unas M h» (or «unas N h»
# when they coincide) of a destination, of its stops and of each step of a plan (model v4, stage D), what a materia needs
# outside the base, the marks «Hasta acá: queda completa…». Each check is {hash,
# title (to know the view is drawn), sel (every element it matches counts), what, has: [texts they must say]}. "" or what
# went wrong.
SHOWN = r"""
(async (checks) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms)), out = [];
  for (const c of checks) {
    location.hash = c.hash;
    let el = null;
    for (let i = 0; i < 160; i++) { await sleep(50); const h = document.querySelector('[data-tab]:not([hidden]) h2');
      if (h && h.textContent.includes(c.title) && (el = document.querySelector(c.sel))) break }
    if (!el) { out.push(`${c.hash}: no está ${c.what}`); continue }
    const t = [...document.querySelectorAll(c.sel)].map(e => e.textContent).join(' | ').replace(/\s+/g, ' ');
    for (const w of c.has) if (!t.includes(w)) out.push(`${c.hash}: ${c.what} no dice «${w}» (${t.slice(0, 160)})`);
  }
  return out.join('; ');
})
"""


# The site's bar (menu.js). Helpers shared by the steps below; each step returns "" or what went wrong.
BAR_HELP = r"""
const sleep = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, n = 60) => { for (let i = 0; i < n; i++) { if (f()) return true; await sleep(50) } return false };
const q = s => document.querySelector(s);
const vis = el => !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
const name = el => el.matches('[data-theme-toggle]') ? 'tema' : (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').replace(/ ?▾$/, '');
const go = async h => { location.hash = h; await sleep(250); window.scrollTo(0, 0); await sleep(150) };
const open = k => q(`[data-sn-open="${k}"]`).getAttribute('aria-expanded') === 'true';
const tabOf = href => href.slice(1);
"""

# The bar in one row, inside the screen and lower than it was (58 px in a desktop, 88 px on a phone), with what it should
# show at that width, on several views.
BAR_ROW = r"""
(async (want) => {
  BAR_HELP
  const out = [];
  for (const h of ['#destinos', '#estudiar', '#acerca', '#destino/' + want.b, '#plan/' + want.p]) {
    await go(h);
    const n = q('.sitenav'), nr = n.getBoundingClientRect();
    const items = [...n.querySelectorAll('.sn-brand,.sn-menu,.sn-nav>a,.sn-more-btn,.sn-theme')].filter(vis);
    const names = items.map(name);
    if (JSON.stringify(names) !== JSON.stringify(want.names)) out.push(`${h}: la barra muestra ${JSON.stringify(names)}`);
    if (nr.height > 52) out.push(`${h}: la barra mide ${Math.round(nr.height)} px de alto`);
    let right = -1;
    for (const el of items) { const r = el.getBoundingClientRect();
      if (r.top < nr.top - 0.5 || r.bottom > nr.bottom + 0.5) out.push(`${h}: «${name(el)}» no entra en el renglón de la barra`);
      if (r.left < -0.5 || r.right > innerWidth + 0.5) out.push(`${h}: «${name(el)}» se sale de la pantalla`);
      if (r.left < right - 0.5) out.push(`${h}: «${name(el)}» se encima con lo anterior`);
      right = r.right }
    if (document.documentElement.scrollWidth > innerWidth + 1) out.push(`${h}: la página se desborda a lo ancho`);
  }
  return out.join('; ');
})
""".replace("BAR_HELP", BAR_HELP)

# «Más» (desktop) or «Menú» (phone): it opens; each option leads to its view, closes the list and carries aria-current;
# «Más» looks active when the view is inside it; a click outside closes it. On a phone, every row is at least 44 px tall.
BAR_OPTIONS = r"""
(async (k) => {
  BAR_HELP
  const out = [], list = () => document.getElementById(q(`[data-sn-open="${k}"]`).getAttribute('aria-controls'));
  const btn = () => q(`[data-sn-open="${k}"]`);
  await go('#destinos');
  if (!vis(btn())) return `no se ve el botón «${k === 'mas' ? 'Más' : 'Menú'}»`;
  btn().click(); await sleep(100);
  if (!open(k) || !vis(list())) return `«${name(btn())}» no abre su lista`;
  const opts = [...list().querySelectorAll('a[href^="#"]')].filter(vis);
  const hrefs = opts.map(a => a.getAttribute('href'));
  if (k === 'menu') {
    const want = ['#destinos', '#planes', '#materias', '#mi-plan', '#empezar', '#examen', '#estudiar', '#glosario', '#acerca'];
    if (JSON.stringify(hrefs) !== JSON.stringify(want)) out.push('el panel tiene ' + JSON.stringify(hrefs));
    const th = list().querySelector('[data-theme-toggle]'); if (!vis(th)) out.push('el panel no tiene el botón del tema');
    for (const el of [...opts, th, btn(), q('.sn-brand')]) if (el && vis(el) && el.getBoundingClientRect().height < 44) out.push(`«${name(el)}» mide menos de 44 px de alto`);
    if (btn().getBoundingClientRect().width < 44) out.push('«Menú» mide menos de 44 px de ancho');
    const r = list().getBoundingClientRect(); if (r.left < 0 || r.right > innerWidth + 0.5) out.push('el panel se sale de la pantalla');
  } else if (JSON.stringify(hrefs) !== JSON.stringify(['#empezar', '#examen', '#estudiar', '#glosario', '#acerca'])) out.push('«Más» tiene ' + JSON.stringify(hrefs));
  if (k === 'mas' && !opts.some(a => a.textContent.trim() === 'Acerca de')) out.push('«Más» no dice «Acerca de»');
  q('main h2').click(); await sleep(100);
  if (open(k) || vis(list())) out.push('un clic afuera no la cierra');
  for (const href of hrefs) {
    if (!open(k)) { btn().click(); await sleep(80) }
    const a = [...list().querySelectorAll(`a[href="${href}"]`)].find(vis); if (!a) { out.push(href + ' no se ve en la lista'); continue }
    a.click();
    if (!await until(() => document.body.dataset.cur === tabOf(href))) { out.push(`${href} no lleva a su vista (${document.body.dataset.cur})`); continue }
    await sleep(80);
    if (open(k) || vis(list())) out.push(`elegir ${href} no cierra la lista`);
    if (a.getAttribute('aria-current') !== 'page') out.push(`${href} no lleva aria-current en su vista`);
    const more = q('.sn-more-btn'), inside = ['#empezar', '#examen', '#estudiar', '#glosario', '#acerca'].includes(href);
    if (more.classList.contains('on') !== inside) out.push(`«Más» ${inside ? 'no se ve activo' : 'se ve activo'} en ${href}`);
  }
  return out.join('; ');
})
""".replace("BAR_HELP", BAR_HELP)

# The keyboard, with real key presses (Input.dispatchKeyEvent, from Python): steps that look at the state in between.
BAR_STATE = r"""
((k, what) => {
  BAR_HELP
  const b = q(`[data-sn-open="${k}"]`), a = document.activeElement;
  if (what === 'focus') { b.focus(); return document.activeElement === b ? '' : 'el botón no toma el foco' }
  if (what === 'open') return open(k) ? '' : 'Enter o Espacio no abren la lista';
  if (what === 'first') return open(k) && a && a.closest('#' + b.getAttribute('aria-controls')) && a.matches('a') ? '' : 'Tab no pasa a la primera opción (' + (a && name(a)) + ')';
  if (what === 'closed') return !open(k) && document.activeElement === b ? '' : 'Esc no cierra la lista o no devuelve el foco al botón';
  if (what === 'left') return !open(k) ? '' : 'sacar el foco de la lista con Tab no la cierra';
  if (what === 'skip') return a && a.matches('a[data-skip]') ? '' : 'lo primero que alcanza Tab no es «Saltar al contenido»';
  if (what === 'main') return a && a.id === 'contenido' ? '' : '«Saltar al contenido» no lleva el foco al contenido';
  return 'paso desconocido ' + what;
})
""".replace("BAR_HELP", BAR_HELP)

# Going down hides the bar, going up brings it back; not with a list open; without animation with reduced motion.
BAR_SCROLL = r"""
(async (k) => {
  BAR_HELP
  const out = [], n = q('.sitenav'), hidden = () => n.getBoundingClientRect().bottom <= 1;
  await go('#estudiar');
  window.scrollTo(0, 900); if (!await until(() => hidden())) out.push('al bajar, la barra no se esconde');
  window.scrollTo(0, 600); if (!await until(() => n.getBoundingClientRect().top >= -0.5)) out.push('al subir, la barra no vuelve');
  q(`[data-sn-open="${k}"]`).click(); await sleep(80);
  window.scrollTo(0, 1500); await sleep(400); if (hidden()) out.push('la barra se esconde con la lista abierta');
  q('main h2').click(); await sleep(80);
  const d = getComputedStyle(n).transitionDuration;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches ? d !== '0s' : d === '0s') out.push('la animación de la barra con movimiento reducido: ' + d);
  return out.join('; ');
})
""".replace("BAR_HELP", BAR_HELP)


# The theme button: "" or what went wrong. Step "elegir" presses it once (the other theme, stored); "sigue" checks, after a
# reload, that the choice is still applied, and presses it again (back to the system's theme, nothing stored).
THEME = r"""
((step) => {
  const r = document.documentElement, b = document.querySelector('[data-theme-toggle]');
  if (!b) return 'falta el botón del tema';
  const sys = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light', other = sys === 'dark' ? 'light' : 'dark';
  const bg = () => getComputedStyle(document.body).backgroundColor;
  if (step === 'elegir') { const bg0 = bg(); b.click();
    if (r.getAttribute('data-theme') !== other || localStorage.getItem('tema-v1') !== other) return 'el botón no pasó al otro tema';
    return bg() === bg0 ? 'el fondo no cambió con el tema' : '' }
  if (r.getAttribute('data-theme') !== other) return 'el tema elegido no siguió después de recargar';
  if (!/tema/.test(b.getAttribute('aria-label') || '')) return 'el botón del tema no tiene su nombre';
  b.click();
  return r.hasAttribute('data-theme') || localStorage.getItem('tema-v1') !== null ? 'volver al tema del sistema dejó algo guardado' : '';
})
"""


# ---------- A minimal WebSocket client: enough for the Chrome DevTools protocol on localhost ----------

class WebSocket:
    def __init__(self, url, timeout=180):
        hostport, path = url[len("ws://"):].split("/", 1)
        host, port = hostport.rsplit(":", 1)
        self.sock = socket.create_connection((host, int(port)), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall((f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                           f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("Chrome no respondió al abrir la conexión")
            buf += chunk
        head, self.buf = buf.split(b"\r\n\r\n", 1)
        if b" 101 " not in head.split(b"\r\n", 1)[0]:
            raise RuntimeError("Chrome rechazó la conexión: " + head.decode(errors="replace"))

    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(1 << 16)
            if not chunk:
                raise RuntimeError("Chrome cerró la conexión")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _frame(self, opcode, data):
        head = bytearray([0x80 | opcode])
        n = len(data)
        if n < 126:
            head.append(0x80 | n)
        elif n < 65536:
            head.append(0x80 | 126)
            head += struct.pack(">H", n)
        else:
            head.append(0x80 | 127)
            head += struct.pack(">Q", n)
        mask = os.urandom(4)
        head += mask
        self.sock.sendall(bytes(head) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def send(self, text):
        self._frame(0x1, text.encode("utf-8"))

    def recv(self):
        parts = []
        while True:
            b1, b2 = self._read(2)
            opcode, n = b1 & 0x0F, b2 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            if b2 & 0x80:
                mask = self._read(4)
                payload = bytes(c ^ mask[i % 4] for i, c in enumerate(self._read(n)))
            else:
                payload = self._read(n)
            if opcode == 0x8:
                raise RuntimeError("Chrome cerró la conexión")
            if opcode == 0x9:
                self._frame(0xA, payload)
                continue
            if opcode == 0xA:
                continue
            parts.append(payload)
            if b1 & 0x80:
                return b"".join(parts).decode("utf-8")


class DevTools:
    """Commands to one page over the browser's connection (flattened session); events are kept for later."""

    def __init__(self, ws):
        self.ws, self.n, self.session, self.events = ws, 0, None, []

    def call(self, method, params=None, browser=False):
        self.n += 1
        msg = {"id": self.n, "method": method, "params": params or {}}
        if self.session and not browser:
            msg["sessionId"] = self.session
        self.ws.send(json.dumps(msg))
        while True:
            m = json.loads(self.ws.recv())
            if m.get("id") == self.n:
                if "error" in m:
                    raise RuntimeError(f"{method}: {m['error'].get('message')}")
                return m.get("result", {})
            if "method" in m:
                self.events.append(m)

    def evaluate(self, expression):
        r = self.call("Runtime.evaluate", {"expression": expression, "awaitPromise": True, "returnByValue": True})
        if "exceptionDetails" in r:
            d = r["exceptionDetails"]
            raise RuntimeError((d.get("exception") or {}).get("description") or d.get("text"))
        return r["result"].get("value")


# ---------- Chrome and a static server ----------

def find_chrome():
    found = [os.environ.get("CHROME"),
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    found += [shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")]
    for path in found:
        if path and os.path.exists(path):
            return path
    sys.exit("No encontré Chrome: definí CHROME con la ruta al ejecutable.")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve(directory):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=directory))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def start_chrome(profile):
    args = [find_chrome(), "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={profile}",
            "--no-first-run", "--no-default-browser-check", "--disable-gpu", "--disable-extensions",
            "--hide-scrollbars", "--mute-audio", "about:blank"]
    if os.environ.get("CI"):
        args.insert(1, "--no-sandbox")
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    port_file = os.path.join(profile, "DevToolsActivePort")
    for _ in range(300):
        if os.path.exists(port_file):
            lines = open(port_file).read().split()
            if len(lines) >= 2:
                return proc, f"ws://127.0.0.1:{lines[0]}{lines[1]}"
        time.sleep(0.1)
    proc.kill()
    sys.exit("Chrome no arrancó (no apareció DevToolsActivePort).")


# ---------- What the page should look like ----------

def sample_progress(index):
    """A saved progress that touches the paths a new visitor does not: done units and tramos, a plan, a degree."""
    P = {p["id"]: p for p in index["rutas"]}
    marks = {}
    for pid, k in (("mira", 2), ("logica", 2)):
        for u in [u for u in P[pid]["units"] if not u.get("opt")][:k]:
            marks["l:" + u["lectura"]] = "2026-12-01"
    for pid, k in (("logica", 3), ("cardinales-grandes", 1)):
        for r in P[pid]["tramos"][:k]:
            marks["t:" + r["id"]] = "2026-12-02"
    first_tramo = "t:" + P["cardinales-grandes"]["tramos"][0]["id"]
    return {"v": 2, "marcas": marks, "practicada": {first_tramo: "2026-12-03"}, "comprobada": {},
            "cubiertas": {"analisis-real": True}, "notas": {first_tramo: "nota de prueba"}, "lista": {}, "parcial": {},
            "desfase": {},
            "perfil": {"horas": "10", "demostraciones": "si", "planes": user_plans()}}


def shown_checks(index, fichas, site):
    """What SHOWN must find. From data/destinos/ and data/planes/ (model v4, stage D): a destination's hours from scratch,
    its review apart and its stops; a plan's steps, the paths of its «uno de», its total and where it completes a materia;
    the exam plan's common part and all of it (with the programs of its rule, the page's by default). From
    data/indice.json: the hours of a materia's card in the catalog, its path's and from scratch; and «Mi plan», with the
    user's plan, its two figures and Pinter's first pass apart (appendix A of the second proposal). From data/materias.json (model v4, stage C): the ficha of a materia, with why its level,
    the border and its hours from scratch, the same as its card, and what its path uses of its own materia outside it."""
    nf = lambda n: f"{n:,}".replace(",", ".")
    dos = lambda mn, ac: f"mínimo, unas {nf(mn)} h · aconsejado, unas {nf(ac)} h" if ac > mn else f"unas {nf(mn)} h"  # dosCifras
    suma = lambda mn, ac: dos(mn, ac) if ac >= mn else f"mínimo, unas {nf(mn)} h · aconsejado, unas {nf(ac)} h"  # sumaCifras
    data = lambda *p: json.load(open(os.path.join(site, "data", *p), encoding="utf-8"))
    plain = lambda t: t.replace("*", "")
    out = []
    for b in ("hatcher", "mira", "vakil2025"):
        x = data("destinos", b + ".json")
        has = [dos(x["minimo"]["horas"], x["aconsejado"]["horas"])]
        if x["repaso"]["minimo"] or x["repaso"]["aconsejado"]:
            has.append(f"Aparte, el repaso: unas {nf(max(x['repaso']['minimo'], x['repaso']['aconsejado']))} h, que no suman.")
        out.append({"hash": f"#destino/{b}", "title": plain(x["t"]), "sel": "#destinoView .dcifras", "what": "las cifras del destino", "has": has})
        if x["paradas"]:
            out.append({"hash": f"#destino/{b}", "title": plain(x["t"]), "sel": "#destinoView .dparadas", "what": "las paradas",
                        "has": [f"{plain(p['t'])}: {dos(p['minimo'], p['aconsejado'])}" for p in x["paradas"]]
                        + [f"El libro entero: {dos(x['minimo']['horas'], x['aconsejado']['horas'])}"]})
    for pid in ("fundamentos-topologia", "operadores", "algebra-homologica"):
        x = data("planes", pid + ".json")
        has = [f"En total, desde cero: {dos(x['desde_cero']['minimo'], x['desde_cero']['aconsejado'])}"]
        for r in x["pasos"]:
            if r.get("etapa_e"):
                continue
            rep = (r.get("repaso") or {}).get("minimo") or (r.get("repaso") or {}).get("aconsejado")
            has.append(f"Suma {suma(r['minimo'], r['aconsejado'])}" + (", y unas " if rep else "."))
            for o in r.get("opciones") or []:
                if not o.get("etapa_e"):
                    has.append(f"{plain(o['t'])}: {dos(o['minimo'], o['aconsejado'])}")
        out.append({"hash": f"#plan/{pid}", "title": plain(x["t"]), "sel": "#sugeridoView .pps, #sugeridoView .ptot", "what": "las cifras de los pasos", "has": has})
    out.append({"hash": "#plan/fundamentos-topologia", "title": "Fundamentos de topología", "sel": "#sugeridoView .mcomp",
                "what": "la marca de dónde queda completa una materia", "has": ["Hasta acá: queda completa la materia Topología general"]})
    x = data("planes", "examen.json")
    out.append({"hash": "#plan/examen", "title": plain(x["t"]), "sel": "#sugeridoView .dcifras", "what": "lo común y todo",
                "has": [f"Lo común, desde cero{dos(x['lo_comun']['minimo'], x['lo_comun']['aconsejado'])}",
                        f"Todo lo que piden, desde cero{dos(x['todo']['minimo'], x['todo']['aconsejado'])}"]})
    M = {m["id"]: m for m in index["materias"]}

    def card(c):  # horasCard in texto.js: the path's hours and, when it asks for something before, from scratch
        h, z = c["horas"], c.get("horas_desde_cero", c["horas"])
        a = c.get("horas_aconsejado", z)
        return f"unas {nf(h)} h" + (f" · desde cero, unas {nf(z)} h" + (f" (aconsejado, unas {nf(a)} h)" if a > z else "") if z > h or a > z else "")
    out.append({"hash": "#materias", "title": "Materias", "sel": "#baseView .mat-c .rc-m", "what": "las horas de las tarjetas",
                "has": [card(M[mid]["costo"]) for mid in ("homologia", "medida", "analisis-real")]})
    for mid in ("medida", "probabilidad"):
        f = (fichas or {}).get(mid)
        if not f: continue
        h = f["desde_cero"]["minimo"]
        has = [f["nivel_por"].replace("*", ""), f"Desde cero, con todo lo que pide antes: {nf(h['paginas'])} pág., unas {nf(h['horas'])} h"]
        if f.get("borde"): has.append("Está en el borde")
        if any(x["m"] == mid for x in f.get("pide") or []): has.append("Esta misma materia, fuera de su camino:")
        out.append({"hash": f"#materia/{mid}", "title": M[mid]["t"], "sel": "#baseView .ficha", "what": "la ficha de la materia", "has": has})
    out.append({"hash": "#mi-plan", "title": "Mi plan", "sel": "#planView", "what": "el plan del usuario en «Mi plan»",
                "has": ["En total: " + dos(2366, 2652), "y las primeras vueltas, aparte: unas 132 h"]})
    return out


# The old links (model v4, stage D): each #ruta/<id> goes to the plan, destination or materia of
# progtool/rutas_destino.json, whose title is shown; with a unit or a tramo, that piece is open there. Each check is
# {from, to (the address it must end at, or its beginning), t (the title shown), k (the piece open, if any)}. "" or what
# went wrong.
REDIRECTS = r"""
(async (checks) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms)), out = [];
  const until = async (f, n = 120) => { for (let i = 0; i < n; i++) { if (f()) return true; await sleep(50) } return false };
  const sec = () => [...document.querySelectorAll('[data-tab]')].find(s => !s.hidden);
  for (const c of checks) {
    location.hash = '#inicio'; await sleep(60); location.hash = c.from;
    const at = () => c.to.some(t => location.hash === t || location.hash.startsWith(t + '/'));
    if (!await until(at)) { out.push(`${c.from} lleva a ${location.hash}, no a ${c.to.join(' o ')}`); continue }
    if (c.t && !await until(() => { const h = sec() && sec().querySelector('h2'); return h && h.textContent.includes(c.t) })) out.push(`${c.from}: no muestra «${c.t}»`);
    if (c.k && !await until(() => [...sec().querySelectorAll('details.unit[open]')].some(d => (d.dataset.key || '').endsWith(c.k)))) out.push(`${c.from}: no abre ${c.k} (${location.hash})`);
  }
  return out.slice(0, 12).join('; ');
})
"""


def redirect_checks(index, site):
    """What REDIRECTS must find: every route of progtool/rutas_destino.json, three with a piece (a unit whose route goes to
    a plan, a tramo of a destination, a unit whose route goes to a materia), and the old views."""
    data = lambda *p: json.load(open(os.path.join(site, "data", *p), encoding="utf-8"))
    plain = lambda t: t.replace("*", "")
    P = {p["id"]: p for p in index["rutas"]}
    M = {m["id"]: m for m in index["materias"]}
    dests, plans = data("destinos.json")["libros"], {p["id"]: p for p in data("planes.json")["planes"]}
    lleva = {rid: x["lleva_a"] for rid, x in data("planes.json")["rutas"].items()}
    def where(x):
        k, i = x.split(":", 1)
        return (f"#plan/{i}", plain(plans[i]["t"])) if k == "plan" else (f"#destino/{i}", plain(dests[i]["t"])) if k == "destino" \
            else (f"#materia/{i}", M[i]["t"])
    out = []
    for rid, x in lleva.items():
        to, t = where(x)
        out.append({"from": f"#ruta/{rid}", "to": [to], "t": t})
    by = lambda k: next(rid for rid, x in lleva.items() if x.startswith(k) and P.get(rid, {}).get("units"))
    for rid in (by("plan:"), by("materia:")):
        us = list(enumerate(P[rid]["units"], 1))  # the page numbers them from 1
        n, u = next(((n, u) for n, u in us if not u.get("opt")), us[0])
        out.append({"from": f"#ruta/{rid}/{n}", "to": [where(lleva[rid])[0], "#materia"], "k": u["lectura"]})
    r = P["topologia-algebraica"]["tramos"][2]
    out.append({"from": f"#ruta/topologia-algebraica/{r['id']}", "to": [f"#destino/{r['id'].split(':')[0]}"], "k": "t:" + r["id"]})
    out += [{"from": "#rutas", "to": ["#planes"]}, {"from": "#medida", "to": [where(lleva["mira"])[0]]},
            {"from": "#programas", "to": ["#plan", "#destino", "#materia", "#planes"]},  # the last route opened, if any
            {"from": "#plan", "to": ["#mi-plan"], "t": "Mi plan"},
            {"from": "#ruta/no-existe", "to": ["#planes"], "t": "Planes sugeridos"}]
    return out


def online_solutions(index):
    """A reading of the base whose main book has solutions online (soluciones_url), to see the link in its tag and in
    «Comprobá»: {hash, url}, or None if there is none."""
    mat = {}
    for m in index["materias"]:
        for k in m.get("camino", []) + m.get("primera_vuelta", []) + m.get("opcionales", []) + m.get("repaso", []) + [x for a in m.get("alternativas", []) for x in a["piezas"]]:
            mat.setdefault(k, m["id"])
    for lid, l in index["lecturas"].items():
        u = next((r["soluciones_url"]["url"] for r in l.get("main", []) if (r.get("soluciones_url") or {}).get("url")), None)
        if u and "l:" + lid in mat:
            return {"hash": f"#materia/{mat['l:' + lid]}/{lid}", "url": u}
    return None


# Solutions online: the reading's tag links to them, and so does «Comprobá». "" or what went wrong.
SOLS = r"""
(async (want) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  location.hash = want.hash;
  const sel = `#baseView a.tag.sol[href="${want.url}"]`, cmp = `#baseView .autoc a[href="${want.url}"]`;
  for (let i = 0; i < 160 && !(document.querySelector(sel) && document.querySelector(cmp)); i++) await sleep(50);
  return [document.querySelector(sel) ? '' : 'la etiqueta de soluciones no enlaza la página de las soluciones en línea',
          document.querySelector(cmp) ? '' : '«Comprobá» no enlaza las soluciones en línea'].filter(Boolean).join('; ');
})
"""


# The materias and the exam as a destination (model v4, stage C): "" or what went wrong. Step "catalogo": a card per
# materia, those of the specialty folded, each with its link, its level and «La cubrió mi carrera»; "ficha": the rows of
# one ficha, in order, with what they must hold; "examen": the blocks, the programs chosen, one block's hours, lists and
# simulacro, and taking a program out and back.
MATERIAS = r"""
(async (w) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms)), out = [];
  const until = async (f, n = 160) => { for (let i = 0; i < n; i++) { if (f()) return true; await sleep(50) } return false };
  const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)], txt = el => el ? el.textContent.replace(/\s+/g, ' ').trim() : '';
  const exam = t => t.replace(/,\s*(problema|ejercicio|pregunta|question|paper|parte)\b.*$/i, '');
  if (w.step === 'catalogo') {
    location.hash = '#materias';
    if (!await until(() => qa('#baseView .mat-c').length >= w.total)) return `muestra ${qa('#baseView .mat-c').length} tarjetas para ${w.total} materias`;
    const cards = qa('#baseView .mat-c'), esp = cards.filter(c => c.closest('details.esp'));
    if (cards.length !== w.total) out.push(`${cards.length} tarjetas para ${w.total} materias`);
    if (cards.length - esp.length !== w.visibles) out.push(`${cards.length - esp.length} tarjetas a la vista, no ${w.visibles}`);
    if (esp.length !== w.esp) out.push(`${esp.length} de especialidad, no ${w.esp}`);
    const sum = txt(q('#baseView details.esp > summary'));
    if (sum !== `Ver las ${w.esp} de especialidad, por libro destino`) out.push(`la especialidad no está plegada con su cantidad («${sum}»)`);
    const heads = qa('#baseView h3.sub-h').map(txt).filter(t => w.niveles.includes(t));
    if (JSON.stringify(heads) !== JSON.stringify(w.niveles)) out.push('los niveles son ' + JSON.stringify(heads));
    for (const c of cards) {
      const a = c.querySelector('a.rc-t'), id = a ? (a.getAttribute('href') || '').replace('#materia/', '') : '';
      if (!a || !w.ids.includes(id)) { out.push(`una tarjeta no enlaza su materia (${a && a.getAttribute('href')})`); continue }
      const niv = txt(c.querySelector('.ch.niv'));
      if (!niv) out.push(`${id}: la tarjeta no dice su nivel`);
      if (w.borde.includes(id) !== niv.endsWith(', en el borde')) out.push(`${id}: la marca del borde («${niv}»)`);
      if (!c.querySelector('label.rc-cub input[data-cubre]') || !txt(c.querySelector('label.rc-cub')).includes('La cubrió mi carrera')) out.push(`${id}: falta «La cubrió mi carrera»`);
    }
    if (!q('#baseView .cat-ex a[href="#examen"]')) out.push('no enlaza los exámenes de calificación');
    return out.slice(0, 8).join('; ');
  }
  if (w.step === 'ficha') {
    location.hash = '#materia/' + w.id;
    const h2 = () => txt(q('#baseView h2'));
    if (!await until(() => h2().includes(w.t) && q('#baseView .ficha .ul'))) return `${w.id}: no aparece la ficha`;
    const rows = qa('#baseView .ficha > .ul'), ks = rows.map(r => txt(r.querySelector('.k'))), row = k => rows.find(r => txt(r.querySelector('.k')) === k);
    let i = 0; for (const k of ks) if (k === w.filas[i]) i++;
    if (i < w.filas.length) out.push(`${w.id}: las filas son ${JSON.stringify(ks)}`);
    const lis = k => row(k) ? row(k).querySelectorAll('ul.tl > li').length : 0;
    if (lis('Temario') !== w.temario) out.push(`${w.id}: el temario tiene ${lis('Temario')} temas, no ${w.temario}`);
    if (lis('Al terminar podés') !== w.al_terminar) out.push(`${w.id}: «Al terminar podés» tiene ${lis('Al terminar podés')}, no ${w.al_terminar}`);
    const fu = row('La piden') ? [...row('La piden').querySelectorAll('a')].filter(a => a.textContent === 'Fuente') : [];
    if (fu.length !== w.fuentes || fu.some(a => !a.href.startsWith('https://'))) out.push(`${w.id}: «La piden» tiene ${fu.length} fuentes, no ${w.fuentes}`);
    if (!txt(row('Abre'))) out.push(`${w.id}: falta «Abre»`);
    // the pieces between the two parts of the ficha: the path after «Horas» and before «La piden»
    const camH = qa('#baseView h3.sub-h').find(h => txt(h) === 'El camino'), after = (a, b) => !!(a && b && (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING));
    if (!after(row('Horas'), camH) || !after(camH, row('La piden'))) out.push(`${w.id}: el camino no está entre «Horas» y «La piden»`);
    if (w.tambien && !txt(row('La piden')).includes('También pide: ')) out.push(`${w.id}: «La piden» no dice «También pide:»`);
    if (qa('#baseView details.bpc').length < w.camino) out.push(`${w.id}: el camino muestra ${qa('#baseView details.bpc').length} pasos de ${w.camino}`);
    const back = q('#baseView a[href="#materias"]'); if (!back || txt(back) !== '← Materias') out.push(`${w.id}: falta «← Materias»`);
    const ya = () => { const r = qa('#baseView .ficha > .ul').find(r => txt(r.querySelector('.k')) === '¿Ya la tenés?'); return r ? [...r.querySelectorAll('ul.ya-p > li')] : [] };
    if (w.ya == null) return out.join('; ');  // a ficha seen only for what a program asks outside its path
    await until(() => ya().length >= w.ya);
    const ps = ya(), ex = ps.map(li => exam(txt(li.querySelector('a')) || txt(li)));
    if (ps.length !== w.ya) out.push(`${w.id}: «¿Ya la tenés?» propone ${ps.length} problemas, no ${w.ya}`);
    if (new Set(ex).size !== ex.length) out.push(`${w.id}: «¿Ya la tenés?» repite examen (${ex.join(' | ')})`);
    if (w.g && !(ps[0] && txt(ps[0]).includes('· ' + w.g))) out.push(`${w.id}: el primero de «¿Ya la tenés?» no es de ${w.g} (${txt(ps[0])})`);
    return out.join('; ');
  }
  if (w.step === 'examen') {
    location.hash = '#examen';
    if (!await until(() => qa('#examenView a.ex-c').length >= w.bloques.length)) return `muestra ${qa('#examenView a.ex-c').length} bloques de ${w.bloques.length}`;
    const hrefs = qa('#examenView a.ex-c').map(a => a.getAttribute('href'));
    if (JSON.stringify(hrefs) !== JSON.stringify(w.bloques.map(b => '#examen/' + b))) out.push('los bloques son ' + JSON.stringify(hrefs));
    const chosen = () => qa('#examenView input[data-examprog]:checked').map(c => c.dataset.examprog);
    if (qa('#examenView input[data-examprog]').length !== w.programas) out.push(`elige entre ${qa('#examenView input[data-examprog]').length} programas, no ${w.programas}`);
    if (JSON.stringify(chosen()) !== JSON.stringify(w.def)) out.push('de entrada están elegidos ' + JSON.stringify(chosen()));
    q(`#examenView a.ex-c[href="#examen/${w.bloque}"]`).click();
    const h2 = () => txt(q('#examenView h2'));
    if (!await until(() => h2() === w.titulo && q('#examenView table.hx'))) return `${w.bloque}: no aparece (${h2()})`;
    const rows = qa('#examenView table.hx tbody tr').map(txt);
    if (rows.length !== 4 || !rows.every(r => /unas [\d.]+ h/.test(r)) || rows.filter(r => r.includes('con lo que marcaste')).length !== 2)
      out.push(`${w.bloque}: las horas son ${JSON.stringify(rows)}`);
    const body = txt(q('#examenView'));
    for (const t of ['Lo que piden todos', 'Simulacro']) if (!body.includes(t)) out.push(`${w.bloque}: no dice «${t}»`);
    const sims = () => qa('#examenView details.simu'), top = () => sims().filter(d => !d.parentElement.closest('details')), title = d => txt(d.querySelector('summary b'));
    const n = sims().length;
    if (!n) out.push(`${w.bloque}: el simulacro está vacío`);
    if (top().length !== Math.min(8, n)) out.push(`${w.bloque}: ${top().length} exámenes a la vista, no ${Math.min(8, n)}`);
    // among the ones equally ready, the institutions take turns: two in a row of one only when no other one is left
    const rk = sims().filter(d => !d.parentElement.closest('details[data-key^="sim-otros"]')).map(d => { const m = txt(d.querySelector('summary .ch')).match(/^(\d+) de (\d+)/); return {i: title(d).split(',')[0], r: m ? +m[1] / +m[2] : -1} });
    for (let j = 1; j < rk.length; j++) if (rk[j].i === rk[j - 1].i && rk[j].r === rk[j - 1].r && rk.slice(j).some(x => x.r === rk[j].r && x.i !== rk[j].i)) {
      out.push(`${w.bloque}: el simulacro no alterna instituciones (${rk.slice(Math.max(0, j - 2), j + 2).map(x => x.i).join(', ')})`); break }
    if (w.fuera && !qa('#examenView h3.sub-h').some(h => txt(h) === 'Fuera de las materias del bloque')) out.push(`${w.bloque}: falta «Fuera de las materias del bloque»`);
    if (n > 8) { const more = qa('#examenView details.more:not(.simu) > summary').map(txt).find(t => t.startsWith('Ver ') && t.endsWith(' más'));
      if (more !== `Ver ${n - 8} más`) out.push(`${w.bloque}: el resto del simulacro no está plegado como «Ver ${n - 8} más» (${more})`) }
    for (const d of sims()) {
      const m = txt(d.querySelector('summary .ch')).match(/^(\d+) de (\d+) problemas en lo que marcaste$/), lis = d.querySelectorAll('ol > li'), links = d.querySelectorAll('ol > li a[href^="https://"]');
      if (!m || +m[1] > +m[2]) { out.push(`${title(d)}: no dice cuántos problemas caen en lo marcado`); break }
      if (lis.length !== +m[2] || links.length < lis.length) { out.push(`${title(d)}: ${lis.length} problemas, ${links.length} enlazados, para ${m[2]}`); break }
      if (![...d.querySelectorAll('a')].some(a => a.textContent === 'El examen completo' && a.href.startsWith('https://'))) { out.push(`${title(d)}: no enlaza el examen completo`); break }
    }
    // taking a program out takes it out of who evaluates the block and of the simulacro; choosing it again brings both back
    const meta = () => txt(q('#examenView .rh-meta')), mine = () => sims().filter(d => title(d).startsWith(w.quitarT)).length, before = mine();
    if (!meta().includes(w.quitarT) || !before) out.push(`${w.bloque}: antes de sacarlo, ${w.quitarT} no está (${meta()}; ${before} exámenes)`);
    q(`#examenView input[data-examprog="${w.quitar}"]`).click();
    if (!await until(() => !meta().split(' · no lo')[0].includes(w.quitarT))) out.push(`${w.bloque}: sacar ${w.quitarT} no lo saca de «Lo evalúan» (${meta()})`);
    if (mine()) out.push(`${w.bloque}: sin ${w.quitarT}, el simulacro sigue con ${mine()} de sus exámenes`);
    if (chosen().includes(w.quitar)) out.push(`${w.bloque}: ${w.quitarT} sigue elegido`);
    q(`#examenView input[data-examprog="${w.quitar}"]`).click();
    if (!await until(() => meta().includes(w.quitarT) && mine() === before)) out.push(`${w.bloque}: volver a elegir ${w.quitarT} no lo devuelve (${meta()}; ${mine()} de ${before} exámenes)`);
    return out.join('; ');
  }
  return 'paso desconocido: ' + w.step;
})
"""


def materias_checks(index, fichas, exams):
    """What MATERIAS must find, from data/indice.json, data/materias.json and data/examenes.json: the catalog, two fichas
    (Medida, of qualifying level, and one of the specialty) and the exam as a destination, with Análisis real."""
    M = [m for m in index["materias"]]
    esp = [m for m in M if m["nivel"] == "especialidad"]
    out = [{"step": "catalogo", "total": len(M), "esp": len(esp), "visibles": len(M) - len(esp), "ids": [m["id"] for m in M],
            "borde": [m["id"] for m in M if m.get("borde")],
            "niveles": ["De grado", "De calificación", "De área", "De especialidad"]}]
    clase_g = ((exams.get("clases") or {}).get("G") or {}).get("t", "")
    otra = next((m["id"] for m in esp if m["id"] == "armonico"), None) or next(m["id"] for m in esp if fichas[m["id"]].get("temario"))
    # what a program asks under a materia that its path does not bring (`fuera`, under a numeric mark): once the data
    # has it, the first materia with it gets its ficha checked too, and its block
    tiene = lambda f: any(isinstance(x.get("marca"), (int, float)) and x.get("fuera") for x in f.get("piden") or [])
    con_fuera = next((m["id"] for m in M if tiene(fichas[m["id"]])), None)
    fichas_v = [("medida", 3, clase_g[:1].lower() + clase_g[1:]), (otra, 3, None)] + ([(con_fuera, None, None)] if con_fuera not in (None, "medida", otra) else [])
    for mid, ya, g in fichas_v:
        f, m = fichas[mid], next(x for x in M if x["id"] == mid)
        filas = ["Nivel"] + (["Libro destino"] if f.get("meta") else []) + (["Temario"] if f.get("temario") else []) \
            + (["Al terminar podés"] if f.get("al_terminar") else []) \
            + ["Textos", "Pide", "Horas", "La piden", "Abre", "Verificación", "¿Ya la tenés?", "Con qué corregirte"]
        out.append({"step": "ficha", "id": mid, "t": m["t"], "filas": filas, "temario": len(f.get("temario") or []),
                    "al_terminar": len(f.get("al_terminar") or []), "camino": len(m.get("camino") or []), "ya": ya, "g": g,
                    "fuentes": sum(1 for x in f.get("piden") or [] if str(x.get("fuente", "")).startswith("https://")), "tambien": tiene(f)})
    B = {b["id"]: b for b in exams["bloques"]}
    cinco = ("Hv", "St", "UA", "Pr", "UN")
    pide_fuera = lambda b: any(isinstance(x.get("marca"), (int, float)) and x.get("fuera") and x["p"] in cinco
                               for mid in b["materias"] for x in (fichas.get(mid) or {}).get("piden") or [])
    out.append({"step": "examen", "bloques": [b["id"] for b in exams["bloques"]], "programas": len(exams["programas"]),
                "def": [p["id"] for p in exams["programas"] if p["id"] in cinco],
                "bloque": "analisis-real", "titulo": B["analisis-real"]["t"], "quitar": "Hv", "fuera": pide_fuera(B["analisis-real"]),
                "quitarT": next(p["t"] for p in exams["programas"] if p["id"] == "Hv")})
    return out

VISIT = r"""
(async (hash, title) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const section = () => [...document.querySelectorAll('[data-tab]')].find(s => !s.hidden);
  location.hash = hash;
  let ready = false;
  for (let i = 0; i < 160 && !ready; i++) {
    await sleep(50);
    const s = section(), t = s ? s.innerText : '';
    ready = !!s && t.length > 40 && !t.includes('Cargando') && (!title || t.includes(title));
  }
  const s = section();
  for (let pass = 0; pass < 3; pass++) { s.querySelectorAll('details:not([open])').forEach(d => { d.open = true }); await sleep(120) }
  for (let i = 0; i < 60 && s.innerText.includes('Cargando…'); i++) await sleep(50);
  const t = s.innerText, root = document.documentElement;
  // the footer: its lines, and at the end of the page, whether a bar at the bottom (on a phone) covers its text
  const lf = document.querySelector('.sitefoot .libfoot'), foot = lf ? lf.innerHTML.split(/<br\s*\/?>/).map(l => l.replace(/<[^>]+>/g, '').trim()) : [];
  // (where the bar sits when it shows, fixed at the bottom: at the end of the page the next step's card is out of sight)
  window.scrollTo(0, root.scrollHeight); await sleep(200);
  window.scrollTo(0, 0);
  return {ready, tab: s.dataset.tab, bad: BAD.filter(w => t.includes(w)), art: !!s.querySelector('.rhero svg'),
          dests: s.querySelectorAll('a.dest-c').length, plans: s.querySelectorAll('.plan-c').length, overflow: root.scrollWidth - root.clientWidth,
          foot, footSeen: !!lf && lf.getClientRects().length > 0, footLinks: lf ? lf.querySelectorAll('a[href^="#"]').length : -1};
})
""".replace("BAD", json.dumps(BAD_WORDS))


def main():
    work = tempfile.mkdtemp(prefix="prueba-navegador-")
    site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(work, "sitio")
    if len(sys.argv) <= 1:
        armar_sitio.build(site)
    index = json.load(open(os.path.join(site, "data", "indice.json"), encoding="utf-8"))
    fichas = json.load(open(os.path.join(site, "data", "materias.json"), encoding="utf-8"))
    exams = json.load(open(os.path.join(site, "data", "examenes.json"), encoding="utf-8"))
    dests = json.load(open(os.path.join(site, "data", "destinos.json"), encoding="utf-8"))["libros"]
    plans = json.load(open(os.path.join(site, "data", "planes.json"), encoding="utf-8"))["planes"]
    routes = {p["id"] for p in index["rutas"]}
    # every destination and every plan, with its title; every destination carries a drawing (of a route that read it, or
    # of the route of its first tramo), and so does a plan a route leads to
    libres = {q["libro"] for q in index.get("sin_ruta", [])}  # a book without a route has no route to take its drawing from
    pages = [(f"#destino/{b}", e["t"].replace("*", ""), b not in libres) for b, e in dests.items()] \
        + [(f"#plan/{p['id']}", p["t"].replace("*", ""), bool(set(p.get("rutas") or []) & routes)) for p in plans]
    server = serve(site)
    base = f"http://127.0.0.1:{server.server_address[1]}/"
    proc, ws_url = start_chrome(os.path.join(work, "perfil"))
    failures, errors, checked = [], [], 0
    try:
        cdp = DevTools(WebSocket(ws_url))
        target = cdp.call("Target.createTarget", {"url": "about:blank"}, browser=True)["targetId"]
        cdp.session = cdp.call("Target.attachToTarget", {"targetId": target, "flatten": True}, browser=True)["sessionId"]
        for domain in ("Page", "Runtime", "Log"):
            cdp.call(domain + ".enable")
        seed = json.dumps(json.dumps(sample_progress(index)))
        cdp.call("Page.addScriptToEvaluateOnNewDocument",
                 {"source": f"try{{localStorage.setItem('progreso-v2',{seed})}}catch(e){{}}"})

        def collect(where):
            for m in cdp.events:
                p = m.get("params", {})
                if m["method"] == "Runtime.exceptionThrown":
                    d = p.get("exceptionDetails", {})
                    errors.append(f"{where}: {(d.get('exception') or {}).get('description') or d.get('text')}")
                elif m["method"] == "Runtime.consoleAPICalled" and p.get("type") == "error":
                    errors.append(f"{where}: consola: " + " ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", [])))
                elif m["method"] == "Log.entryAdded" and p.get("entry", {}).get("level") == "error":
                    e = p["entry"]
                    if not str(e.get("url", "")).endswith("favicon.ico"):
                        errors.append(f"{where}: {e.get('text')} {e.get('url', '')}".strip())
            cdp.events.clear()

        def load(url, home=True):
            # through about:blank, so that it is a new document even when only the #fragment changes (otherwise the
            # browser just changes the hash, and what the page reads at the start stays); with home, until the home
            # page has drawn what it loads
            cdp.call("Page.navigate", {"url": "about:blank"})
            cdp.call("Page.navigate", {"url": url})
            ready = "document.readyState==='complete'" + (" && !document.querySelector('#homeView').innerText.includes('Cargando')" if home else "")
            for _ in range(300):
                time.sleep(0.1)
                try:
                    if cdp.evaluate(ready):
                        return
                except RuntimeError:
                    pass  # the new document is not ready yet
            failures.append(f"{url}: la página no terminó de cargar")

        def materias(width):
            label = "escritorio" if width > 600 else f"{width} px"
            for c in materias_checks(index, fichas, exams):
                r = cdp.evaluate(f"({MATERIAS})({json.dumps(c)})")
                if r:
                    failures.append(f"materias, {label}: {r}")
                collect(f"materias, {label}, {c['step']}")

        def visit_all(width):
            nonlocal checked
            label = "escritorio" if width > 600 else f"{width} px"
            for hash_, title, art in [(v, None, False) for v in VIEWS] + pages:
                r = cdp.evaluate(f"({VISIT})({json.dumps(hash_)}, {json.dumps(title)})")
                checked += 1
                where = f"{label} {hash_}"
                if not r["ready"]:
                    failures.append(f"{where}: no terminó de mostrarse")
                if r["bad"]:
                    failures.append(f"{where}: el texto dice {', '.join(r['bad'])}")
                if art and not r["art"]:
                    failures.append(f"{where}: falta el dibujo de la ruta de la que viene")
                if hash_ == "#destinos" and r["dests"] != len(dests):
                    failures.append(f"{where}: {r['dests']} tarjetas para {len(dests)} libros")
                if hash_ == "#planes" and r["plans"] != len(plans):
                    failures.append(f"{where}: {r['plans']} tarjetas para {len(plans)} planes")
                if width <= 600 and r["overflow"] > 1:
                    failures.append(f"{where}: se desborda {r['overflow']} px a lo ancho")
                foot = r["foot"]
                if not r["footSeen"] or len(foot) != 2 or not foot[0].startswith("El proyecto en GitHub ·") \
                        or "CC BY-SA 4.0" not in foot[1] or "MIT" not in foot[1] or r["footLinks"]:
                    failures.append(f"{where}: el pie no es el de dos renglones (GitHub y la licencia): {foot}")
                collect(where)

        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        load(base + "index.html#inicio")
        collect("carga")
        visit_all(1280)
        r = cdp.evaluate(f"({REDIRECTS})({json.dumps(redirect_checks(index, site))})")
        if r:
            failures.append(f"enlaces viejos: {r}")
        collect("enlaces viejos")
        found = cdp.evaluate(r"""(async () => {
          location.hash = '#destinos'; await new Promise(r => setTimeout(r, 300));
          const i = document.querySelector('#destinos input[data-search]'); if (!i) return -1;
          i.value = 'Sylow'; i.dispatchEvent(new Event('input', {bubbles: true}));
          for (let k = 0; k < 100; k++) { await new Promise(r => setTimeout(r, 50));
            const n = document.querySelectorAll('#destinos .qres li').length; if (n) return n }
          return 0 })()""")
        if found <= 0:
            failures.append("búsqueda: «Sylow» no encontró nada" if found == 0 else "búsqueda: no está el buscador en Destinos")
        collect("búsqueda")

        # The network cut on purpose (Network.setBlockedURLs): the failed requests log an error of their own, which is the
        # point here, so only JavaScript errors count in this part.
        def net(step, w=None):
            r = cdp.evaluate(f"({NET})({json.dumps(step)}, {json.dumps(w or {})})")
            if r:
                failures.append(f"red cortada: {r}")
            errors.extend(f"red cortada, {step}: {(m['params'].get('exceptionDetails') or {}).get('text')}"
                          for m in cdp.events if m["method"] == "Runtime.exceptionThrown")
            cdp.events.clear()

        def block(*urls):
            cdp.call("Network.setBlockedURLs", {"urls": [f"*{u}*" for u in urls]})

        cdp.call("Network.enable")
        # a destination; an old link to a unit of MIRA, that goes to the plan of its fundamentals (or, if no step of the
        # plan brings it, to its materia), with the plan's data cut
        mira = json.load(open(os.path.join(site, "data", "planes.json"), encoding="utf-8"))["rutas"]["mira"]["lleva_a"].split(":", 1)[1]
        plan_t = next(p["t"] for p in plans if p["id"] == mira).replace("*", "")
        n, u = next((n, u) for n, u in enumerate(next(p for p in index["rutas"] if p["id"] == "mira")["units"], 1) if not u.get("opt"))
        block("data/destinos/hatcher.json")
        load(base + "index.html#inicio")
        net("destino", {"b": "hatcher"})
        block()
        net("redestino", {"t": dests["hatcher"]["t"].replace("*", "")})
        block(f"data/planes/{mira}.json")
        net("enlace", {"rid": "mira", "n": n})
        block()
        net("replan", {"t": plan_t})
        net("unidad", {"k": u["lectura"]})
        block("data/busqueda.json")
        load(base + "index.html#inicio")
        net("buscar")
        block()
        net("rebuscar")
        block("data/indice.json")
        load(base + "index.html#inicio")
        net("arranque")
        block()
        net("rearrancar")
        block("data/planes.json")
        load(base + "index.html#inicio", home=False)  # without the indexes, «¿Adónde querés llegar?» stays «Cargando»
        net("indices")
        block()
        net("reindices")
        cdp.call("Network.disable")

        r = cdp.evaluate(MIX)
        if r:
            failures.append(f"práctica mezclada: {r}")
        collect("práctica mezclada")

        r = cdp.evaluate(f"({GUIDE})('hatcher')")
        if r:
            failures.append(f"guía, escritorio: {r}")
        collect("guía")
        want = {"problemas": (index.get("problemas") or {}).get("distintos"),
                "libros": len(json.load(open(os.path.join(site, "data", "destinos.json"), encoding="utf-8"))["libros"]),
                "planes": len(json.load(open(os.path.join(site, "data", "planes.json"), encoding="utf-8"))["planes"]),
                "filas": len(index.get("referencia") or []),
                "libres": sum(1 for f in index.get("referencia") or [] for c in REF_CELDAS for x in f[c]
                              if str((x.get("libre") or {}).get("url", "")).startswith("https://")),
                "soluciones": sum(1 for f in index.get("referencia") or [] for c in REF_CELDAS for x in f[c]
                                  if x.get("soluciones") in ("completas", "seleccionadas")),
                "notas": sum(1 for f in index.get("referencia") or [] if f.get("nota")),
                "columnas": ["Materia", "Referencia", "Nivel siguiente", "Alternativas", "En castellano", "En muchos programas"]}
        r = cdp.evaluate(f"({ABOUT})({json.dumps(want)})")
        if r:
            failures.append(f"«Acerca de»: {r}")
        collect("«Acerca de»")
        r = cdp.evaluate(f"({SHOWN})({json.dumps(shown_checks(index, fichas, site))})")
        if r:
            failures.append(f"cifras calculadas: {r}")
        collect("cifras calculadas")
        r = cdp.evaluate(MIPLAN)
        if r:
            failures.append(f"«Mi plan»: {r}")
        collect("«Mi plan»")
        materias(1280)
        sols = online_solutions(index)
        r = cdp.evaluate(f"({SOLS})({json.dumps(sols)})") if sols else "ninguna lectura de la base tiene soluciones en línea"
        if r:
            failures.append(f"soluciones en línea: {r}")
        collect("soluciones en línea")

        for step in ("elegir", "sigue"):
            if step == "sigue":
                load(base + "index.html#inicio")
            r = cdp.evaluate(f"({THEME})({json.dumps(step)})")
            if r:
                failures.append(f"tema: {r}")
        collect("tema")

        # The bar: one row, «Más» and its options, the keyboard, hiding on the way down; then «Saltar al contenido».
        def press(key, times=1):
            k, vk, text = {"Enter": ("Enter", 13, "\r"), "Space": (" ", 32, " "), "Tab": ("Tab", 9, ""),
                           "Escape": ("Escape", 27, "")}[key]
            ev = {"key": k, "code": "Space" if key == "Space" else key, "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk}
            for _ in range(times):
                cdp.call("Input.dispatchKeyEvent", dict(ev, type="keyDown", **({"text": text} if text else {})))
                cdp.call("Input.dispatchKeyEvent", dict(ev, type="keyUp"))
            time.sleep(0.15)

        def bar(label, k, names):
            r = cdp.evaluate(f"({BAR_ROW})({json.dumps({'names': names, 'b': 'hatcher', 'p': 'fundamentos-topologia'})})")
            if r:
                failures.append(f"barra, {label}: {r}")
            for check in (BAR_OPTIONS, BAR_SCROLL):
                r = cdp.evaluate(f"({check})({json.dumps(k)})")
                if r:
                    failures.append(f"barra, {label}: {r}")
            cdp.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]})
            r = cdp.evaluate(f"({BAR_SCROLL})({json.dumps(k)})")
            if r:
                failures.append(f"barra, {label}, movimiento reducido: {r}")
            cdp.call("Emulation.setEmulatedMedia", {"features": []})
            # Enter opens, Tab goes to the first option, Esc closes and gives the focus back to the button; Space opens
            # again, and Tab past the last option (the list's links and buttons that are on screen) closes it.
            cdp.evaluate("(async()=>{location.hash='#destinos';await new Promise(r=>setTimeout(r,300));window.scrollTo(0,0)})()")
            stops = f"(()=>{{const b=document.querySelector('[data-sn-open=\"{k}\"]'),l=document.getElementById(b.getAttribute('aria-controls'));" \
                    "return [...l.querySelectorAll('a,button')].filter(e=>e.getClientRects().length).length})()"
            for what, key, times in (("focus", None, 0), ("open", "Enter", 1), ("first", "Tab", 1), ("closed", "Escape", 1),
                                     ("open", "Space", 1), ("left", "Tab", None)):
                if key:
                    press(key, times if times is not None else cdp.evaluate(stops) + 1)  # the list is open: count what is in it
                r = cdp.evaluate(f"({BAR_STATE})({json.dumps(k)}, {json.dumps(what)})")
                if r:
                    failures.append(f"barra, {label}, teclado: {r}")
                    break
            collect(f"barra, {label}")

        names = ["Orbis Mathematicus", "Destinos", "Planes", "Materias", "Mi plan", "Más", "tema"]
        bar("escritorio", "mas", names)
        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 601, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        r = cdp.evaluate(f"({BAR_ROW})({json.dumps({'names': names, 'b': 'hatcher', 'p': 'fundamentos-topologia'})})")
        if r:
            failures.append(f"barra, 601 px: {r}")
        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        load(base + "index.html")  # without a #fragment, which would be where Tab starts from
        for what, key in (("skip", "Tab"), ("main", "Enter")):
            press(key)
            r = cdp.evaluate(f"({BAR_STATE})('mas', {json.dumps(what)})")
            if r:
                failures.append(f"barra: {r}")
        collect("barra y «Saltar al contenido»")

        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 375, "height": 812, "deviceScaleFactor": 2, "mobile": True})
        load(base + "index.html#inicio")
        collect("carga a 375 px")
        visit_all(375)
        r = cdp.evaluate(f"({GUIDE})('hatcher')")
        if r:
            failures.append(f"guía, 375 px: {r}")
        collect("guía a 375 px")
        materias(375)
        bar("375 px", "menu", ["Orbis Mathematicus", "Menú"])

        cdp.call("Emulation.clearDeviceMetricsOverride")
        cdp.call("Page.navigate", {"url": base + "biblioteca.html"})
        time.sleep(2)
        if cdp.evaluate("document.body ? document.body.innerText.length : 0") < 2000:
            failures.append("biblioteca: no cargó")
        collect("biblioteca")
        try:
            cdp.call("Browser.close", browser=True)
        except RuntimeError:
            pass
    finally:
        proc.kill()
        server.shutdown()
        shutil.rmtree(work, ignore_errors=True)

    problems = failures + errors
    for p in problems:
        print(p)
    print(f"vistas revisadas: {checked} ({len(dests)} destinos, {len(plans)} planes y {len(VIEWS)} vistas, en escritorio y a 375 px), "
          f"más enlaces viejos, búsqueda, red cortada, práctica mezclada, catálogo, fichas, examen y simulacro, guía, barra y menús, cifras de «Acerca de», cifras calculadas, soluciones en línea, tema y biblioteca; problemas {len(problems)}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
