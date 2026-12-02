# Estudio de matemática

Programas de estudio por unidades, como el programa de una materia, hacia tres metas:

- **Camino a MIRA:** Axler, *Measure, Integration & Real Analysis*.
- **Camino a la topología algebraica:** Hatcher, *Algebraic Topology*, caps. 0–3.
- **Camino a la geometría algebraica:** Shafarevich, *Basic Algebraic Geometry 1* (y los caps. 5–6 del tomo 2), con Vakil después.

Cada unidad tiene lectura principal, complemento, alternativas, ejercicios y páginas exactas. Hay también una ruta de estudio que intercala las unidades con el libro meta, un mapa de dependencias entre las unidades de los tres programas y la comparación de 166 libros de cálculo y análisis por su índice.

## Ver el sitio

```bash
python3 -m http.server 8766 --directory mapa-del-analisis/site
```

Después abrí http://localhost:8766. El progreso que marques se guarda en el navegador.

## Regenerar los programas

```bash
cd mapa-del-analisis
python3 progtool/build_programs.py
```

Los programas están en `mapa-del-analisis/progtool/programs/*.json`. El detalle del generador y de cómo agregar un programa está en [mapa-del-analisis/README.md](mapa-del-analisis/README.md).

## Qué no incluye

Ni los PDF ni el texto extraído de los libros, que tienen derechos de autor. Solo los índices (títulos y páginas), en `mapa-del-analisis/outlines/` y `toc_parsed/`. Para volver a extraer índices o verificar páginas con tus propios PDF, definí `BOOKS_DIR` con la carpeta donde están y compilá las herramientas de `mapa-del-analisis/tools/` (Swift, macOS).
