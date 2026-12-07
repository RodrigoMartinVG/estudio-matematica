"""Prueba el sitio armado en Chrome sin ventana, con la biblioteca estándar de Python (sin instalar nada).

Arma el sitio como se publica (tools/armar_sitio.py), lo sirve en un puerto libre y lo recorre con un progreso de
ejemplo cargado:
- en escritorio, la portada, Rutas, Empezar, Mi plan, la base y tres materias, «Cómo estudiar», el glosario, «Acerca de» y cada ruta, con todo lo
  plegable desplegado: falla si un texto dice «undefined», «NaN» o «[object», si a una ruta le falta su dibujo, si el
  catálogo no tiene una tarjeta con dibujo por ruta o si la búsqueda no encuentra nada;
- a 375 px, las mismas vistas, las rutas con «el camino desde cero»: falla si alguna se desborda a lo ancho, o si los enlaces
  del menú no entran en su renglón;
- «Acerca de»: falla si una de sus cifras (las que salen de data/indice.json) falta o no es la de los datos;
- «Cómo estudiar», en escritorio y a 375 px: falla si un enlace a una de sus secciones (#estudiar/…), en cualquier vista, no
  tiene adónde ir, si uno suyo al glosario no encuentra el término, si abrir una sección no la deja arriba o si el menú, la
  línea de cada unidad, el pie, «Empezar» o «Acerca de» no la enlazan;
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
# the menu, the footer, «Empezar» and «Acerca de» link it.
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
  for (const [sel, what] of [['.sitenav a[href="#estudiar"]', 'el menú'], ['.sitefoot a[href="#estudiar"]', 'el pie'], ['#acerca a[href^="#estudiar"]', '«Acerca de»']])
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
  return out.join('; ');
})
"""


# The menu on a phone: its links fit in their row, on the home page (which shares it with the theme button) and elsewhere.
MENU = r"""
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms)), out = [];
  for (const h of ['#inicio', '#estudiar']) { location.hash = h; await sleep(300); window.scrollTo(0, 0);
    const n = document.querySelector('.sn-links'); if (n && n.scrollWidth > n.clientWidth + 1) out.push(`en ${h} los enlaces del menú no entran (${n.scrollWidth} de ${n.clientWidth} px)`) }
  return out.join('; ');
})()
"""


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
            "desfase": {}, "huerfanos": {},
            "perfil": {"plan": ["mira", "topologia-algebraica", "cardinales-grandes"], "horas": "10",
                       "demostraciones": "si"}}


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
  return {ready, tab: s.dataset.tab, bad: BAD.filter(w => t.includes(w)), art: !!s.querySelector('.rhero svg'),
          cards: s.querySelectorAll('svg.art').length, overflow: root.scrollWidth - root.clientWidth};
})
""".replace("BAD", json.dumps(BAD_WORDS))


def main():
    work = tempfile.mkdtemp(prefix="prueba-navegador-")
    site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(work, "sitio")
    if len(sys.argv) <= 1:
        armar_sitio.build(site)
    index = json.load(open(os.path.join(site, "data", "indice.json"), encoding="utf-8"))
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
        want = {"problemas": (index.get("problemas") or {}).get("distintos"), "rutas": len(routes)}
        r = cdp.evaluate(f"({ABOUT})({json.dumps(want)})")
        if r:
            failures.append(f"«Acerca de»: {r}")
        collect("«Acerca de»")

        for step in ("elegir", "sigue"):
            if step == "sigue":
                load(base + "index.html#inicio")
            r = cdp.evaluate(f"({THEME})({json.dumps(step)})")
            if r:
                failures.append(f"tema: {r}")
        collect("tema")

        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 375, "height": 812, "deviceScaleFactor": 2, "mobile": True})
        # at 375 px the routes show «el camino desde cero», with the pieces of the base and of other routes in between
        cdp.call("Page.addScriptToEvaluateOnNewDocument", {"source": "try{localStorage.setItem('camino-cero-v1','1')}catch(e){}"})
        load(base + "index.html#inicio")
        collect("carga a 375 px")
        visit_all(375)
        r = cdp.evaluate(f"({GUIDE})({json.dumps(routes[0][0])})")
        if r:
            failures.append(f"guía, 375 px: {r}")
        r = cdp.evaluate(MENU)
        if r:
            failures.append(f"menú, 375 px: {r}")
        collect("guía y menú a 375 px")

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
          f"más búsqueda, red cortada, práctica mezclada, guía, menú, cifras de «Acerca de», tema y biblioteca; problemas {len(problems)}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
