# Estudio de matemática

Rutas de estudio, como el programa de una materia, hacia los libros clásicos de posgrado de cada área de la matemática pura. Son 30 rutas principales: teoría de la medida (Axler, *MIRA*), topología algebraica (Hatcher), geometría algebraica (Shafarevich), teoría de números (Neukirch y Silverman), la hipótesis de Riemann (Edwards, Davenport, Iwaniec–Kowalski), geometría diferencial (Lee), análisis funcional y EDP (Brezis y Evans), probabilidad (Durrett), superficies de Riemann (Forster), teoría de representaciones (Fulton–Harris), lógica (Tent–Ziegler y Kunen), combinatoria (Diestel y Stanley), sistemas dinámicos (Brin–Stuck y Einsiedler–Ward), geometría compleja (Lee, *Complex Manifolds*), análisis estocástico (Pascucci), álgebras de operadores (Davidson), teoría descriptiva de conjuntos (Moschovakis), formas modulares (Diamond–Shurman), clases características (Milnor–Stasheff), geometría simpléctica (Cannas da Silva y McDuff–Salamon), esquemas (Vakil), cuerpos de clases (Neukirch), teoría de homotopía (Hatcher, cap. 4), álgebra homológica (Weibel), EDP no lineales (Evans, parte III), teoría geométrica de la medida (Evans–Gariepy), topología de baja dimensión (Lickorish y Hatcher), álgebra conmutativa (Matsumura), combinatoria probabilística (Alon y Spencer) y cardinales grandes (Jech). Y 6 rutas opcionales para profundizar: topología general (Munkres), variable compleja (Stein–Shakarchi), álgebra (Aluffi), orden y categorías (Davey–Priestley y Leinster), análisis armónico (Grafakos) y grupos de Lie (Hall y Bump).

Cada lectura tiene lectura principal, complemento, alternativas, ejercicios y páginas exactas. Cada ruta ordena sus lecturas e intercala los tramos del libro meta, y los fundamentos que piden muchas rutas están en la base de posgrado, por materia. El sitio, *Orbis Mathematicus*, está publicado en https://rodrigomartinvg.github.io/estudio-matematica/.

La [biblioteca de análisis](https://rodrigomartinvg.github.io/estudio-matematica/biblioteca.html) es una página aparte: la comparación de 166 libros de cálculo y análisis real por sus índices, de la que salieron las primeras rutas.

## Ver el sitio

```bash
python3 mapa-del-analisis/tools/serve.py
```

Después abrí http://localhost:8766 (las rutas) o http://localhost:8766/biblioteca.html (la biblioteca). El servidor muestra las páginas como se publican, con el doctype y el viewport que les agrega `tools/armar_sitio.py`: sin eso, abiertas solas, se ven en modo de compatibilidad y se desbordan en el celular. El progreso que marques se guarda en el navegador.

## Regenerar los programas

```bash
cd mapa-del-analisis
python3 progtool/build_programs.py
```

Los programas están en `mapa-del-analisis/progtool/programs/*.json`. El detalle del generador y de cómo agregar un programa está en [mapa-del-analisis/README.md](mapa-del-analisis/README.md).

## Qué no incluye

Ni los PDF ni el texto extraído de los libros, que tienen derechos de autor. Solo los índices (títulos y páginas), en `mapa-del-analisis/outlines/` y `toc_parsed/`. Para volver a extraer índices o verificar páginas con tus propios PDF, definí `BOOKS_DIR` con la carpeta donde están y compilá las herramientas de `mapa-del-analisis/tools/` (Swift, macOS).

## Licencia

Los textos y los datos de las rutas tienen la licencia CC BY-SA 4.0: se pueden copiar y adaptar citando la fuente, y lo que se haga con ellos se publica con la misma licencia. [LICENSE-CONTENIDO.md](LICENSE-CONTENIDO.md) dice qué cubre y qué no. El código tiene la licencia MIT ([LICENSE](LICENSE)).
