"""Arma el sitio tal como se publica: copia lo que usan las dos páginas y les agrega el doctype y el viewport.

Las páginas están escritas para el visor de artifacts de Claude, que les pone el esqueleto del documento. Publicadas
solas (GitHub Pages, o en local) necesitan el doctype y el viewport para verse en modo estándar y en el celular.
Este archivo es el único lugar donde se decide qué se publica y cómo se envuelve: lo usan el flujo de GitHub
(.github/workflows/pages.yml), el servidor local (tools/serve.py) y la prueba en Chrome (tools/prueba_navegador.py).

Uso: python3 mapa-del-analisis/tools/armar_sitio.py <carpeta de salida>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # mapa-del-analisis/
SITE = os.path.join(HERE, "site")
PAGES = ["index.html", "biblioteca.html"]
# index.html carga data/ y migracion-v1.json, y og.png es su imagen al compartir; biblioteca.html carga data.json y sub.json
FILES = ["og.png", "migracion-v1.json", "data.json", "sub.json"]
DIRS = ["data"]
HEAD = ('<!doctype html>\n<html lang="es">\n<head>\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n')


def wrap(html):
    """The page as it is published: the same doctype, language and viewport the artifact viewer gives it."""
    return HEAD + html


def published(name):
    """Whether a path relative to site/ is published (the local server answers 404 for the rest, like GitHub Pages)."""
    return name in PAGES or name in FILES or any(name.startswith(d + "/") for d in DIRS)


def build(out):
    os.makedirs(out, exist_ok=True)
    for page in PAGES:
        with open(os.path.join(SITE, page), encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(out, page), "w", encoding="utf-8") as f:
            f.write(wrap(html))
    for name in FILES:
        shutil.copy2(os.path.join(SITE, name), os.path.join(out, name))
    for d in DIRS:
        shutil.copytree(os.path.join(SITE, d), os.path.join(out, d), dirs_exist_ok=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("uso: armar_sitio.py <carpeta de salida>")
    build(sys.argv[1])
