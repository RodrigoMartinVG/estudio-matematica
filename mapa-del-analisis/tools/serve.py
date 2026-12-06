"""Sirve el sitio en local tal como se publica: las páginas con el doctype y el viewport, y solo los archivos que se
publican (tools/armar_sitio.py decide cuáles). Lee site/ en cada pedido, así que lo editado se ve al recargar; antes de
servir site/index.html lo vuelve a armar si cambió alguna de sus fuentes, en site/src/ (tools/armar_pagina.py).

Uso: python3 mapa-del-analisis/tools/serve.py [puerto]   (por defecto 8766)
"""
import http.server
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armar_pagina  # noqa: E402
from armar_sitio import PAGES, SITE, published, wrap  # noqa: E402


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SITE, **kwargs)

    def _name(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        return "index.html" if path in ("", "/") else path.lstrip("/")

    def _send_page(self, head_only):
        if self._name() == "index.html":
            try:
                if armar_pagina.refresh():
                    print("site/index.html armado de nuevo desde site/src/", flush=True)
            except SystemExit as e:  # a source that does not build: say why instead of serving the old page
                return self.send_error(500, "No se pudo armar site/index.html", str(e))
        with open(os.path.join(SITE, self._name()), encoding="utf-8") as f:
            body = wrap(f.read()).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def _route(self, head_only):
        name = self._name()
        if name in PAGES:
            return self._send_page(head_only)
        if not published(name):
            return self.send_error(404, "No se publica")
        return super().do_HEAD() if head_only else super().do_GET()

    def do_GET(self):
        self._route(False)

    def do_HEAD(self):
        self._route(True)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
    print(f"Sitio en http://localhost:{port}/ (biblioteca: /biblioteca.html). Ctrl+C para parar.")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
