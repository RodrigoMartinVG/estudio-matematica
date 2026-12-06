"""Arma site/index.html desde sus fuentes, en site/src/, con la biblioteca estándar de Python.

Las fuentes son el esqueleto (pagina.html), el CSS (estilos.css) y el JavaScript partido por áreas (js/*.js), en el
orden de js/orden.json: primero los archivos puros, que no tocan el DOM ni el almacenamiento y que cargan las pruebas
unitarias (site/src/pruebas/), después los que dibujan y atienden la página. El esqueleto tiene dos marcas, cada una sola
en su línea: {{estilos}} se reemplaza por el CSS y {{javascript}} por los archivos de JavaScript, uno tras otro, cada uno
con un encabezado que dice de dónde viene. Todo el JavaScript queda en un solo <script>, dentro de un bloque, como antes.

site/index.html sigue en Git: es lo que se publica en el artifact (una sola página, sin doctype), y tools/armar_sitio.py
le agrega el envoltorio para GitHub Pages. El flujo de GitHub comprueba que coincida con lo que arman las fuentes.

Uso, desde mapa-del-analisis/:
  python3 tools/armar_pagina.py               escribe site/index.html (si cambió)
  python3 tools/armar_pagina.py --comprobar   falla si site/index.html no es lo que arman las fuentes
  python3 tools/armar_pagina.py --donde N     de qué archivo fuente sale la línea N de site/index.html
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # mapa-del-analisis/
SITE = os.path.join(HERE, "site")
SRC = os.path.join(SITE, "src")
PAGE = os.path.join(SITE, "index.html")
MARKS = {"{{estilos}}": "estilos", "{{javascript}}": "javascript"}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def order():
    """The JavaScript files in the order they go in the page: the pure ones first, then the ones that touch the DOM.
    Every file of js/ is listed once, and every listed file exists."""
    o = json.loads(read(os.path.join(SRC, "js", "orden.json")))
    names = o["puros"] + o["dom"]
    there = sorted(n for n in os.listdir(os.path.join(SRC, "js")) if n.endswith(".js"))
    problems = [f"js/orden.json nombra dos veces {n}" for n in sorted(set(names)) if names.count(n) > 1]
    problems += [f"js/orden.json nombra {n}, que no existe" for n in names if n not in there]
    problems += [f"js/{n} no está en js/orden.json" for n in there if n not in names]
    if problems:
        sys.exit("\n".join(problems))
    return names


def pieces():
    """The page as a list of (source, its lines): the skeleton's lines, and in place of each mark, what it stands for."""
    skel = read(os.path.join(SRC, "pagina.html")).split("\n")
    for mark in MARKS:
        if skel.count(mark) != 1:
            sys.exit(f"pagina.html tiene que tener la marca {mark} una vez, sola en su línea")
    out, run = [], []
    for line in skel:
        if line not in MARKS:
            run.append(line)
            continue
        out.append(("pagina.html", run))
        run = []
        if MARKS[line] == "estilos":
            out.append(("estilos.css", read(os.path.join(SRC, "estilos.css")).rstrip("\n").split("\n")))
        else:
            for name in order():
                out.append((f"js/{name}", [f"/* ---------- js/{name} ---------- */"] +
                            read(os.path.join(SRC, "js", name)).rstrip("\n").split("\n")))
    out.append(("pagina.html", run))
    return out


def build():
    """The text of site/index.html."""
    return "\n".join(line for _, lines in pieces() for line in lines)


def where(n):
    """The source file and line that line n of site/index.html comes from (n counts from 1)."""
    seen = 0
    skel_line = 0
    for src, lines in pieces():
        if n <= seen + len(lines):
            i = n - seen
            if src == "pagina.html":
                return f"site/src/pagina.html:{skel_line + i}"
            if src.startswith("js/"):
                return f"site/src/{src}:{i - 1}" if i > 1 else f"encabezado de site/src/{src}"
            return f"site/src/{src}:{i}"
        seen += len(lines)
        if src == "pagina.html":
            skel_line += len(lines) + 1  # the mark's own line
    return None


def sources():
    """Every source of the page, and js/ itself (its time changes when a file is added or removed)."""
    js = os.path.join(SRC, "js")
    return [os.path.join(SRC, "pagina.html"), os.path.join(SRC, "estilos.css"), js] + [
        os.path.join(js, n) for n in os.listdir(js) if n.endswith(".js") or n == "orden.json"]


def refresh():
    """Rebuilds site/index.html when a source changed after it, and says whether it wrote it. tools/serve.py calls it
    before serving the page, so an edited source shows on reload."""
    if os.path.exists(PAGE) and all(os.path.getmtime(p) <= os.path.getmtime(PAGE) for p in sources()):
        return False
    page = build()
    if os.path.exists(PAGE) and read(PAGE) == page:
        os.utime(PAGE)  # up to date: do not compare again until a source changes
        return False
    with open(PAGE, "w", encoding="utf-8") as f:
        f.write(page)
    return True


def main(args):
    if args[:1] == ["--donde"] and len(args) == 2 and args[1].isdigit():
        print(where(int(args[1])) or f"site/index.html no tiene línea {args[1]}")
        return 0
    page = build()
    old = read(PAGE) if os.path.exists(PAGE) else None
    if args == ["--comprobar"]:
        if page == old:
            print("site/index.html coincide con site/src/")
            return 0
        a, b = (old or "").split("\n"), page.split("\n")
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        print(f"site/index.html no coincide con lo que arman site/src/ (primera diferencia en la línea {i + 1}, "
              f"de {where(i + 1) or 'después del final'}): corré python3 tools/armar_pagina.py")
        return 1
    if args:
        print(__doc__)
        return 2
    if page == old:
        print("site/index.html ya estaba al día")
    else:
        with open(PAGE, "w", encoding="utf-8") as f:
            f.write(page)
        print(f"site/index.html armado: {len(page.encode('utf-8')):,} bytes".replace(",", "."))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
