"""Prueba el sitio armado en Chrome sin ventana, con la biblioteca estándar de Python (sin instalar nada).

Arma el sitio como se publica (tools/armar_sitio.py), lo sirve en un puerto libre y lo recorre con un progreso de
ejemplo cargado:
- en escritorio, la portada, Rutas, Empezar, Mi plan, la base y tres materias, «Cómo estudiar», el glosario, «Acerca de» y cada ruta, con todo lo
  plegable desplegado: falla si un texto dice «undefined», «NaN» o «[object», si a una ruta le falta su dibujo, si el
  catálogo no tiene una tarjeta con dibujo por ruta o si la búsqueda no encuentra nada;
- a 375 px, las mismas vistas, las rutas con «el camino desde cero»: falla si alguna se desborda a lo ancho;
- en cada una de esas vistas, en escritorio y a 375 px, el pie: falla si no tiene solo sus dos renglones («El proyecto en
  GitHub», con su descripción, y la licencia, CC BY-SA 4.0 y MIT) o si, al final de una ruta en el celular, la barra de
  abajo tapa su texto;
- la barra de arriba, en escritorio, a 601 px y a 375 px, en varias vistas: falla si no entra en un renglón, si se sale de
  la pantalla, si mide más de 52 px de alto o si no muestra lo que debe (en escritorio, la marca, «Rutas», «Base de
  posgrado», «Mi plan», «Más» y el tema; en el celular, la marca y «Menú»); si «Más» o «Menú» no abren, si una opción no
  lleva a su vista, no la cierra o no lleva aria-current, si «Más» no se ve activo en las vistas que tiene adentro, si un
  clic afuera no cierra, si en el celular una opción mide menos de 44 px; con teclas de verdad, si Enter o Espacio no
  abren, Tab no pasa a las opciones, Esc no cierra y devuelve el foco al botón, o salir con Tab no cierra; si al bajar
  no se esconde, al subir no vuelve, se esconde con la lista abierta o se anima con movimiento reducido; y si «Saltar al
  contenido» no es lo primero que alcanza Tab o no lleva el foco al contenido;
- «Acerca de»: falla si una de sus cifras (las que salen de data/indice.json) falta o no es la de los datos, o si la tabla
  de la bibliografía de referencia no tiene sus seis columnas («En castellano» entre ellas, no vacía), una fila por fila
  de data/indice.json, sus notas y, junto a cada libro, las etiquetas de su registro («libre y legal» y las de
  soluciones, tantas como dicen los datos);
- las cifras calculadas que se muestran: falla si la cabecera de una ruta que pide otras no dice cuántas horas trae de
  cada una, si la página de una materia que pide algo fuera de los caminos de la base no dice qué ni su costo real, si
  una ruta no marca dónde completa una materia de la base (Funcional, Banach–Hilbert, con sus horas; todo con las cifras
  de data/indice.json), si la ficha de Medida o de Probabilidad no dice por qué es de su nivel, su borde y sus horas
  desde cero (las de data/materias.json), si «Mi plan» no cuenta lo que piden antes las materias del núcleo que le faltan, si Esquemas no
  nombra el puente aconsejado antes de la meta o si Variable compleja, ruta para profundizar, no nombra las rutas cuyo
  mínimo tiene alguno de sus tramos;
- las soluciones en línea (soluciones_url): falla si en una lectura de la base cuyo libro las tiene, la etiqueta de
  soluciones o «Comprobá» no enlazan esa página;
- «Cómo estudiar», en escritorio y a 375 px: falla si un enlace a una de sus secciones (#estudiar/…), en cualquier vista, no
  tiene adónde ir, si uno suyo al glosario no encuentra el término, si abrir una sección no la deja arriba o si «Más», la
  línea de cada unidad, «Empezar» o «Acerca de» no la enlazan;
- con la red cortada a propósito (una ruta, un enlace que se redibuja mientras carga, la búsqueda y el arranque): falla
  si no aparece el aviso «No se pudo cargar…» o si «Reintentar», ya con la red de vuelta, no termina lo que se pidió;
- la práctica mezclada de la base: falla si no aparece con el progreso de ejemplo, si muestra el tema antes de pedirlo o
  si cambia al volver a dibujar la base;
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
VIEWS = ["#inicio", "#rutas", "#empezar", "#plan", "#base", "#base/medida", "#base/galois", "#base/fourier", "#estudiar",
         "#glosario", "#acerca"]


# What the page does when a request fails: the notice (netFail) and «Reintentar». Each step returns "" or what went wrong.
NET = r"""
(async (step, rid, title) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const until = async (f, n = 100) => { for (let i = 0; i < n; i++) { if (f()) return true; await sleep(50) } return false };
  const note = () => { const n = document.querySelector('#netErr'); return n && !n.hidden ? n.innerText : '' };
  const shown = () => { const s = [...document.querySelectorAll('[data-tab]')].find(s => !s.hidden); return s ? s.dataset.tab + ' ' + s.innerText : '' };
  if (step === 'ruta') { location.hash = '#ruta/' + rid;
    return await until(() => note().includes('No se pudo cargar la ruta')) ? '' : 'abrir una ruta sin red no mostró el aviso' }
  if (step === 'enlace') { const b = document.createElement('button'); b.dataset.goto = rid + '|2'; document.body.appendChild(b); b.click(); b.remove();
    return await until(() => note().includes('No se pudo cargar la ruta')) ? '' : 'un enlace a una unidad sin red no mostró el aviso' }
  if (step === 'reintentar') { const r = document.querySelector('[data-net-retry]'); if (!r) return 'el aviso no tiene «Reintentar»'; r.click();
    if (!await until(() => shown().startsWith('programas') && shown().includes(title))) return '«Reintentar» no abrió la ruta';
    return note() ? 'el aviso sigue a la vista después de reintentar' : '' }
  if (step === 'unidad') return document.querySelector(`#progView details.unit[data-key="${rid}:2"][open]`) ? '' : '«Reintentar» abrió la ruta pero no la unidad del enlace';
  if (step === 'buscar') { location.hash = '#rutas'; await sleep(300); const i = document.querySelector('#rutas input[data-search]'); if (!i) return 'no está el buscador';
    i.value = 'Sylow'; i.dispatchEvent(new Event('input', {bubbles: true}));
    return await until(() => !!document.querySelector('#rutas [data-search-retry]')) ? '' : 'la búsqueda sin red no lo dijo' }
  if (step === 'rebuscar') { const r = document.querySelector('#rutas [data-search-retry]'); if (!r) return 'la búsqueda sin red no tiene «Reintentar»'; r.click();
    return await until(() => document.querySelectorAll('#rutas .qres li').length > 0) ? '' : '«Reintentar» no trajo resultados de la búsqueda' }
  if (step === 'arranque') return note().includes('No se pudieron cargar las rutas') ? '' : 'el arranque sin red no mostró el aviso';
  if (step === 'rearrancar') { const r = document.querySelector('[data-net-retry]'); if (!r) return 'el aviso del arranque no tiene «Reintentar»'; r.click();
    return await until(() => document.querySelectorAll('#inicio .lh-car a, #homeView a').length > 5 && !note()) ? '' : '«Reintentar» no cargó las rutas' }
  return 'paso desconocido ' + step;
})
"""


# The mixed sets of the base, with the sample progress: "" or what went wrong. They are there, the topic is folded, and
# drawing the base again (another view and back) gives the same sets.
MIX = r"""
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const read = async () => { location.hash = '#base'; for (let i = 0; i < 100; i++) { await sleep(50); if (document.querySelector('#baseView .mezcla li')) break }
    const m = document.querySelector('#baseView .mezcla'); return m ? [...m.querySelectorAll('li')].map(li => li.querySelector('a, span') ? li.firstElementChild.textContent : li.textContent) : null };
  const a = await read(); if (!a || !a.length) return 'no aparece con el progreso de ejemplo';
  if (document.querySelector('#baseView .mezcla details.px[open]')) return 'muestra de dónde viene un problema antes de pedirlo';
  location.hash = '#plan'; await sleep(400);
  const b = await read();
  return JSON.stringify(a) === JSON.stringify(b) ? '' : 'cambió al volver a dibujar la base';
})()
"""


# The study guide (#estudiar): "" or what went wrong. Every link to one of its sections, anywhere on the page (a unit's
# «¿Cómo encararla?» among them, with a route open), has a heading to go to; every link of the guide to the glossary has
# its term; opening a section leaves its heading at the top (or, for the last ones, in view at the end of the page); and
# the bar's «Más», «Empezar» and «Acerca de» link it.
GUIDE = r"""
(async (rid) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const out = [];
  location.hash = '#ruta/' + rid; for (let i = 0; i < 100 && !document.querySelector('#progView details.unit'); i++) await sleep(50);
  const d = document.querySelector('#progView details.unit'); if (d) d.open = true;
  for (let i = 0; i < 60 && !document.querySelector('#progView a[href="#estudiar/ciclo"]'); i++) await sleep(50);
  if (!document.querySelector('#progView a[href="#estudiar/ciclo"]')) out.push('una unidad abierta no enlaza la guía');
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
# and of routes are the ones of data/indice.json. "" or what went wrong.
ABOUT = r"""
(async (want) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms)), out = [];
  location.hash = '#acerca'; await sleep(300);
  for (const el of document.querySelectorAll('#acerca [data-cifra]')) if (el.hidden || el.textContent.trim().length < 10) out.push('falta la frase «' + el.dataset.cifra + '»');
  const digits = k => ((document.querySelector(`#acerca [data-cifra="${k}"]`) || {}).textContent || '').replace(/(\d)\.(?=\d{3})/g, '$1');
  if (!new RegExp('\\b' + want.problemas + ' problemas').test(digits('comprueba'))) out.push('«Comprobá» no dice ' + want.problemas + ' problemas: ' + digits('comprueba'));
  if (!new RegExp('\\b' + want.rutas + ' rutas').test(digits('tamano'))) out.push('no dice ' + want.rutas + ' rutas: ' + digits('tamano'));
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


# Texts the page computes from the data, each one in its view: «Mínimo, unas N h desde cero · aconsejado, unas M h» (or
# «Unas N h desde cero: el mínimo y el aconsejado coinciden») and «El mínimo por partes, en horas: …» in a route's header
# (model v4, stage A), what a materia needs outside the base, the marks «Hasta acá: queda completa…». Each check is {hash,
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
const tabOf = href => href === '#plan' ? 'plan' : href.slice(1);
"""

# The bar in one row, inside the screen and lower than it was (58 px in a desktop, 88 px on a phone), with what it should
# show at that width, on several views.
BAR_ROW = r"""
(async (want) => {
  BAR_HELP
  const out = [];
  for (const h of ['#rutas', '#estudiar', '#acerca', '#ruta/' + want.rid]) {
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
  await go('#rutas');
  if (!vis(btn())) return `no se ve el botón «${k === 'mas' ? 'Más' : 'Menú'}»`;
  btn().click(); await sleep(100);
  if (!open(k) || !vis(list())) return `«${name(btn())}» no abre su lista`;
  const opts = [...list().querySelectorAll('a[href^="#"]')].filter(vis);
  const hrefs = opts.map(a => a.getAttribute('href'));
  if (k === 'menu') {
    const want = ['#rutas', '#base', '#plan', '#empezar', '#estudiar', '#glosario', '#acerca'];
    if (JSON.stringify(hrefs) !== JSON.stringify(want)) out.push('el panel tiene ' + JSON.stringify(hrefs));
    const th = list().querySelector('[data-theme-toggle]'); if (!vis(th)) out.push('el panel no tiene el botón del tema');
    for (const el of [...opts, th, btn(), q('.sn-brand')]) if (el && vis(el) && el.getBoundingClientRect().height < 44) out.push(`«${name(el)}» mide menos de 44 px de alto`);
    if (btn().getBoundingClientRect().width < 44) out.push('«Menú» mide menos de 44 px de ancho');
    const r = list().getBoundingClientRect(); if (r.left < 0 || r.right > innerWidth + 0.5) out.push('el panel se sale de la pantalla');
  } else if (JSON.stringify(hrefs) !== JSON.stringify(['#empezar', '#estudiar', '#glosario', '#acerca'])) out.push('«Más» tiene ' + JSON.stringify(hrefs));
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
    const more = q('.sn-more-btn'), inside = ['#empezar', '#estudiar', '#glosario', '#acerca'].includes(href);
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
            "perfil": {"plan": ["mira", "topologia-algebraica", "cardinales-grandes"], "horas": "10",
                       "demostraciones": "si"}}


def shown_checks(index, fichas=None):
    """What SHOWN must find, from data/indice.json: a route's hours, its own and the base's, in its header;
    what a materia needs outside the paths of the base, with its real cost, on its page; and «Mi plan» counting it.
    From data/materias.json (model v4, stage C): the ficha of a materia, with why its level, the border and its hours."""
    nf = lambda n: f"{n:,}".replace(",", ".")
    P = {p["id"]: p for p in index["rutas"]}
    out = []
    for pid in ("simplectica", "lie"):
        p = P[pid]
        h, ha = p['costo']['horas_desde_cero'], p['costo']['aconsejado']['horas_desde_cero']
        has = [f"Mínimo, unas {nf(h)} h desde cero · aconsejado, unas {nf(ha)} h" if ha > h
               else f"Unas {nf(h)} h desde cero: el mínimo y el aconsejado coinciden",
               f"El mínimo por partes, en horas: {nf(p['costo']['horas_propias'])} propias y {nf(p['resumen']['base']['horas'])} de la base."]
        out.append({"hash": f"#ruta/{pid}", "title": p["title"].replace("*", ""), "sel": "#progView .rh-costo, #progView .rh-horas",
                    "what": "la línea de horas propias y de la base", "has": has})
    M, L = {m["id"]: m for m in index["materias"]}, index["lecturas"]
    for mid in ("compleja", "homologia"):
        m = M[mid]
        names = [(L[k[2:]].get("corto") or L[k[2:]]["t"].split(":")[0]) for k in m["fuera"] if k.startswith("l:")]
        out.append({"hash": f"#base/{mid}", "title": m["t"], "sel": "#baseView .fuera", "what": "lo que pide fuera de la base",
                    "has": [f"unas {nf(m['costo_real']['horas'])} h"] + [n[0].upper() + n[1:] for n in names]})
    p = P["analisis-funcional"]
    bh = next(x for x in p["completa"]["pasos"] if x["m"] == "banach-hilbert")
    out.append({"hash": "#ruta/analisis-funcional", "title": p["title"].replace("*", ""), "sel": "#progView .mcomp",
                "what": "la marca de dónde queda completa una materia",
                "has": [f"Hasta acá: queda completa la materia {M['banach-hilbert']['t']} ({nf(bh['h'])} h)"]})
    for mid in ("medida", "probabilidad"):
        f = (fichas or {}).get(mid)
        if not f: continue
        h = f["desde_cero"]["minimo"]
        has = [f["nivel_por"].replace("*", ""), f"Desde cero, con todo lo que pide antes: {nf(h['paginas'])} pág., unas {nf(h['horas'])} h"]
        if f.get("borde"): has.append("Está en el borde")
        out.append({"hash": f"#base/{mid}", "title": M[mid]["t"], "sel": "#baseView .ficha", "what": "la ficha de la materia", "has": has})
    out.append({"hash": "#plan", "title": "Mi plan", "sel": "#planView", "what": "la base en «Mi plan»",
                "has": ["contando lo que piden antes", "antes pide"]})
    # Since stage B of model v4: a route that starts straight with its goal names the bridge its first tramo advises
    # (Leinster 4–5, of Orden y categorías, before Vakil), and a route to go deeper names the routes whose minimum holds
    # some of its tramos (Stein–Shakarchi 3, 5 and 6 in Aritmética, Teoría analítica de números and others)
    p = P["esquemas"]
    if (p.get("arranque") or {}).get("puente"):
        out.append({"hash": "#ruta/esquemas", "title": p["title"].replace("*", ""), "sel": "#progView .rh-arr",
                    "what": "el puente aconsejado antes de la meta", "has": ["con un puente aconsejado antes: Leinster"]})
    p = P["variable-compleja"]
    own = {"t:" + r["id"] for r in p.get("tramos", [])}
    users = [q["tag"] for q in index["rutas"] if q["id"] != p["id"] and own & set(q.get("cierre") or [])]
    if users:
        out.append({"hash": "#ruta/variable-compleja", "title": p["title"].replace("*", ""), "sel": "#progView .deepnote",
                    "what": "la nota de la ruta para profundizar", "has": ["No hace falta entera para seguir las otras rutas",
                    "piden en su mínimo solo"] + users})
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
            return {"hash": f"#base/{mat['l:' + lid]}/{lid}", "url": u}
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
  // the footer: its lines, and at the end of the page, whether the route's bar (on a phone) covers its text
  const lf = document.querySelector('.sitefoot .libfoot'), foot = lf ? lf.innerHTML.split(/<br\s*\/?>/).map(l => l.replace(/<[^>]+>/g, '').trim()) : [];
  // (where the bar sits when it shows, fixed at the bottom: at the end of the page the next step's card is out of sight)
  window.scrollTo(0, root.scrollHeight); await sleep(200);
  const bar = document.querySelector('.pbot'), rg = document.createRange(); if (lf) rg.selectNodeContents(lf);
  const covered = !!lf && !!bar && getComputedStyle(bar).display !== 'none' && rg.getBoundingClientRect().bottom > innerHeight - bar.offsetHeight + 0.5;
  window.scrollTo(0, 0);
  return {ready, tab: s.dataset.tab, bad: BAD.filter(w => t.includes(w)), art: !!s.querySelector('.rhero svg'),
          cards: s.querySelectorAll('svg.art').length, overflow: root.scrollWidth - root.clientWidth,
          foot, footSeen: !!lf && lf.getClientRects().length > 0, footLinks: lf ? lf.querySelectorAll('a[href^="#"]').length : -1, covered};
})
""".replace("BAD", json.dumps(BAD_WORDS))


def main():
    work = tempfile.mkdtemp(prefix="prueba-navegador-")
    site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(work, "sitio")
    if len(sys.argv) <= 1:
        armar_sitio.build(site)
    index = json.load(open(os.path.join(site, "data", "indice.json"), encoding="utf-8"))
    fichas = json.load(open(os.path.join(site, "data", "materias.json"), encoding="utf-8"))
    routes = [(p["id"], p["title"]) for p in index["rutas"]]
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

        def load(url):
            # through about:blank, so that it is a new document even when only the #fragment changes (otherwise the
            # browser just changes the hash, and what the page reads at the start, like «el camino desde cero», stays)
            cdp.call("Page.navigate", {"url": "about:blank"})
            cdp.call("Page.navigate", {"url": url})
            for _ in range(300):
                time.sleep(0.1)
                try:
                    if cdp.evaluate("document.readyState==='complete' && !document.querySelector('#homeView').innerText.includes('Cargando')"):
                        return
                except RuntimeError:
                    pass  # the new document is not ready yet
            failures.append(f"{url}: la página no terminó de cargar")

        def visit_all(width):
            nonlocal checked
            label = "escritorio" if width > 600 else f"{width} px"
            for hash_, title in [(v, None) for v in VIEWS] + [(f"#ruta/{rid}", t) for rid, t in routes]:
                r = cdp.evaluate(f"({VISIT})({json.dumps(hash_)}, {json.dumps(title)})")
                checked += 1
                where = f"{label} {hash_}"
                if not r["ready"]:
                    failures.append(f"{where}: no terminó de mostrarse")
                if r["bad"]:
                    failures.append(f"{where}: el texto dice {', '.join(r['bad'])}")
                if title and not r["art"]:
                    failures.append(f"{where}: falta el dibujo de la ruta")
                if hash_ == "#rutas" and r["cards"] < len(routes):
                    failures.append(f"{where}: {r['cards']} tarjetas con dibujo para {len(routes)} rutas")
                if width <= 600 and r["overflow"] > 1:
                    failures.append(f"{where}: se desborda {r['overflow']} px a lo ancho")
                foot = r["foot"]
                if not r["footSeen"] or len(foot) != 2 or not foot[0].startswith("El proyecto en GitHub ·") \
                        or "CC BY-SA 4.0" not in foot[1] or "MIT" not in foot[1] or r["footLinks"]:
                    failures.append(f"{where}: el pie no es el de dos renglones (GitHub y la licencia): {foot}")
                if r["covered"]:
                    failures.append(f"{where}: la barra de abajo tapa el pie")
                collect(where)

        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        load(base + "index.html#inicio")
        collect("carga")
        visit_all(1280)
        found = cdp.evaluate(r"""(async () => {
          location.hash = '#rutas'; await new Promise(r => setTimeout(r, 300));
          const i = document.querySelector('#rutas input[data-search]'); if (!i) return -1;
          i.value = 'Sylow'; i.dispatchEvent(new Event('input', {bubbles: true}));
          for (let k = 0; k < 100; k++) { await new Promise(r => setTimeout(r, 50));
            const n = document.querySelectorAll('#rutas .qres li').length; if (n) return n }
          return 0 })()""")
        if found <= 0:
            failures.append("búsqueda: «Sylow» no encontró nada" if found == 0 else "búsqueda: no está el buscador en Rutas")
        collect("búsqueda")

        # The network cut on purpose (Network.setBlockedURLs): the failed requests log an error of their own, which is the
        # point here, so only JavaScript errors count in this part.
        def net(step, rid="", title=""):
            r = cdp.evaluate(f"({NET})({json.dumps(step)}, {json.dumps(rid)}, {json.dumps(title)})")
            if r:
                failures.append(f"red cortada: {r}")
            errors.extend(f"red cortada, {step}: {(m['params'].get('exceptionDetails') or {}).get('text')}"
                          for m in cdp.events if m["method"] == "Runtime.exceptionThrown")
            cdp.events.clear()

        def block(*urls):
            cdp.call("Network.setBlockedURLs", {"urls": [f"*{u}*" for u in urls]})

        cdp.call("Network.enable")
        (a, ta), (b, tb) = routes[1], routes[2]
        block(f"data/rutas/{a}.json")
        load(base + "index.html#inicio")
        net("ruta", a)
        block()
        net("reintentar", a, ta)
        block(f"data/rutas/{b}.json")
        net("enlace", b)
        block()
        net("reintentar", b, tb)
        net("unidad", b)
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
        cdp.call("Network.disable")

        r = cdp.evaluate(MIX)
        if r:
            failures.append(f"práctica mezclada: {r}")
        collect("práctica mezclada")

        r = cdp.evaluate(f"({GUIDE})({json.dumps(routes[0][0])})")
        if r:
            failures.append(f"guía, escritorio: {r}")
        collect("guía")
        want = {"problemas": (index.get("problemas") or {}).get("distintos"), "rutas": len(routes),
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
        r = cdp.evaluate(f"({SHOWN})({json.dumps(shown_checks(index, fichas))})")
        if r:
            failures.append(f"cifras calculadas: {r}")
        collect("cifras calculadas")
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
            r = cdp.evaluate(f"({BAR_ROW})({json.dumps({'names': names, 'rid': routes[0][0]})})")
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
            cdp.evaluate("(async()=>{location.hash='#rutas';await new Promise(r=>setTimeout(r,300));window.scrollTo(0,0)})()")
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

        bar("escritorio", "mas", ["Orbis Mathematicus", "Rutas", "Base de posgrado", "Mi plan", "Más", "tema"])
        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 601, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        r = cdp.evaluate(f"({BAR_ROW})({json.dumps({'names': ['Orbis Mathematicus', 'Rutas', 'Base', 'Mi plan', 'Más', 'tema'], 'rid': routes[0][0]})})")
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
        # at 375 px the routes show «el camino desde cero», with the pieces of the base and of other routes in between
        cdp.call("Page.addScriptToEvaluateOnNewDocument", {"source": "try{localStorage.setItem('camino-cero-v1','1')}catch(e){}"})
        load(base + "index.html#inicio")
        collect("carga a 375 px")
        visit_all(375)
        r = cdp.evaluate(f"({GUIDE})({json.dumps(routes[0][0])})")
        if r:
            failures.append(f"guía, 375 px: {r}")
        collect("guía a 375 px")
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
    print(f"vistas revisadas: {checked} ({len(routes)} rutas y {len(VIEWS)} vistas, en escritorio y a 375 px), "
          f"más búsqueda, red cortada, práctica mezclada, guía, barra y menús, cifras de «Acerca de», cifras calculadas, soluciones en línea, tema y biblioteca; problemas {len(problems)}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
