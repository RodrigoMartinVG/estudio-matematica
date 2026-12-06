"""Revisa la sintaxis del JavaScript de las dos páginas con `node --check`, sin abrirlas.

Saca cada bloque <script> de site/index.html y site/biblioteca.html a un archivo temporal y lo compila con Node. Un
error de sintaxis deja la página en blanco, y así se ve antes de publicar. Lo corre el flujo de GitHub.

Uso: python3 mapa-del-analisis/tools/revisar_js.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armar_sitio import PAGES, SITE  # noqa: E402

node = shutil.which("node")
if not node:
    sys.exit("No encontré node: hace falta para revisar la sintaxis.")
bad, n = 0, 0
with tempfile.TemporaryDirectory() as tmp:
    for page in PAGES:
        with open(os.path.join(SITE, page), encoding="utf-8") as f:
            html = f.read()
        for i, m in enumerate(re.finditer(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S)):
            path = os.path.join(tmp, f"{page}.{i}.js")
            with open(path, "w", encoding="utf-8") as f:
                f.write(m.group(1))
            n += 1
            r = subprocess.run([node, "--check", path], capture_output=True, text=True)
            if r.returncode:
                bad += 1
                print(f"{page}, bloque {i + 1}:\n{r.stderr.strip()}")
print(f"bloques de JavaScript revisados: {n}; con errores de sintaxis: {bad}")
sys.exit(1 if bad else 0)
