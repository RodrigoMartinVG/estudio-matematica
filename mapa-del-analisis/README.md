# Mapa del análisis

Sitio que ordena la biblioteca de matemática del Drive para estudiar. Tiene dos páginas. La principal, `site/index.html`, se llama *Rutas de matemática* y es solo de las rutas, sin barra de pestañas; al pie, un enlace lleva al repositorio en GitHub:

- **Rutas** (`#inicio`, la portada): arriba, una presentación desplegable («Qué es esto y cómo se usa»: qué son las rutas, para quién, cómo es una ruta y cómo se armó), abierta en la primera visita y plegada cuando hay progreso. Debajo, un tablero con todas las rutas agrupadas por área (análisis, probabilidad y dinámica, teoría de números, álgebra, geometría y topología, fundamentos y lógica, combinatoria; la geometría algebraica va en geometría y topología); cada tarjeta dice también con qué otras áreas se cruza (`ALSO` en `site/index.html`), y las rutas para profundizar van aparte, ordenadas por área y con su área en la tarjeta. Cada tarjeta lleva un dibujo hecho con la matemática de su área (las funciones están en `ART`, en `site/index.html`) y muestra su meta; si arranca de cero o qué pide su primer paso de otras rutas («Para arrancar: Medida 9 y 12»), y qué otras rutas usa en el camino; el avance, el próximo paso y sus páginas (las de las unidades obligatorias y las del libro meta, contadas por separado), y arriba está la última ruta abierta con lo que toca leer. Solo la portada lleva el encabezado grande, que muestra el avance general (rutas empezadas, unidades hechas, páginas leídas de unidades y metas, y tramos de las metas) o, sin progreso guardado, el tamaño de las rutas.
- **Cada ruta** (`#ruta/<id>`, por ejemplo `#ruta/mira`): se abre desde su tarjeta, sin pestaña propia ni selector, y se vuelve con «← Todas las rutas». Cada ruta es un programa por unidades hacia una meta, como el programa de una materia. Hoy hay veintitrés, todas con libro meta: *Camino a MIRA* (Axler, teoría de la medida; su etiqueta es «Medida»), *Camino a la geometría algebraica* (Shafarevich, con Vakil después), *Camino a la topología algebraica* (Hatcher, caps. 0–3), *Camino a la teoría de números* (Neukirch, caps. I–II, y Silverman, *The Arithmetic of Elliptic Curves*), *Camino a la hipótesis de Riemann* (Edwards, y después Davenport, Neukirch VII e Iwaniec–Kowalski), *Camino a la geometría diferencial* (Lee, *Smooth Manifolds*, y después Lee, *Riemannian Manifolds*), *Camino al análisis funcional y las EDP* (Brezis, y después Evans), *Camino a la probabilidad* (Williams de puente, hacia Durrett), *Camino a las superficies de Riemann* (Forster), *Camino a la teoría de representaciones* (Fulton–Harris), *Camino a la lógica* (Tent–Ziegler, y después Kunen), *Camino a la combinatoria* (Diestel, *Graph Theory*, y después Stanley, *Enumerative Combinatorics* 1), *Camino a la dinámica* (Brin–Stuck, y después Einsiedler–Ward, *Ergodic Theory with a view towards Number Theory*), *Camino a la geometría compleja* (Lee, *Introduction to Complex Manifolds*), *Camino al análisis estocástico* (Pascucci, *Probability Theory II: Stochastic Calculus*), *Camino a las álgebras de operadores* (Davidson, *Functional Analysis and Operator Algebras*, caps. 5–10), *Camino a la teoría descriptiva* (Moschovakis, *Descriptive Set Theory*, caps. 1–6), y seis rutas para profundizar, opcionales, que juntan áreas que las otras leen en pedazos: *Camino a la topología general* (Munkres, parte I), *Camino a la variable compleja* (Stein–Shakarchi, caps. 1–8), *Camino al álgebra* (Artin y después Aluffi, *Chapter 0*, caps. I–VII), *Camino al orden y las categorías* (Davey–Priestley y después Leinster, con Givant–Halmos para las álgebras de Boole), *Camino al análisis armónico* (Grafakos, *Classical Fourier Analysis*, caps. 1–5) y *Camino a los grupos de Lie* (Hall, 1ª ed., y después Bump, parte II). Llevan `"kind": "profundizacion"` y `covered_by` (las unidades de otras rutas donde ya está lo necesario): la portada las muestra aparte, en «Para profundizar», con borde punteado, y su página lo explica arriba. La ruta de Hatcher tiene la etiqueta «Topología algebraica».
  Arriba van el área, el título, la descripción y el dibujo de la ruta; después, una tarjeta «Tu próximo paso» (o «Para empezar»), con las lecturas, un botón a la unidad y la casilla para marcarla. Siguen el avance, el plan por fases (las celdas llevan a su unidad; en celular es una lista por fase y empieza cerrado) y el paso a paso. Las tarjetas cerradas muestran número y estado, título, temas, «antes de» y materia de la carrera. Abiertas, empiezan por lo que hay que leer. En pantallas anchas, un panel lateral fijo muestra el avance y el recorrido entero, con enlaces a cada paso. En pantallas angostas, una barra fija abajo lleva al próximo paso y se esconde cuando la tarjeta de arriba está a la vista. «Suponer otras rutas ya hechas», la nota larga de la ruta y la explicación de la lista van en desplegables.
- **Cómo se conecta con otras rutas**: el mapa de dependencias ya no es una pestaña. Es una sección desplegable dentro de cada ruta que empieza con el mapa de esa ruta: sus unidades, su meta y las unidades o metas de otras rutas que usa, con borde punteado. Desde ahí se puede ver otra ruta o «Todas las rutas», el mapa entero con zoom. «Lista» muestra lo mismo por niveles y es la vista de entrada en celular. Los colores van por área. Los enlaces viejos a `#dependencias` abren la última ruta en su mapa.

La otra página, `site/biblioteca.html` (*Biblioteca de análisis*), es la comparación de 166 libros de cálculo y análisis real por sus índices. Ya no está en la página de rutas: se llega desde el README del repositorio (publicada en https://rodrigomartinvg.github.io/estudio-matematica/biblioteca.html) y vuelve a las rutas con «← Rutas de matemática». Usa `data.json` y `sub.json`, tiene su propio encabezado con las cifras de la biblioteca y estas pestañas:

- **Temario**: temario armable por subtemas, con el ranking de libros por profundidad, amplitud y teoremas por página.
- **Combinaciones**: combinaciones de libros y un armador; el puntaje de 0 a 100 se llama *cobertura*.
- **Libros**: los 166 libros, tema por tema (los enlaces viejos a `#biblioteca` llevan acá).
- **Método**: cómo se midió y cómo se arma un programa.

Los subtemas salen de `pipeline/subtopics.py`. Sus patrones usan límites de palabra donde una raíz corta empataba palabras ajenas («cota» dentro de «cotangente» o «acotada», «diagonal» dentro de «tridiagonal», «holder» dentro de «Householder» o de la desigualdad de Hölder). `site/sub.json` se corrigió a mano para esas entradas, porque los insumos intermedios del análisis (`works_resolved.json`, `qc_status.json`, `sub_raw.json`) no están en el repositorio; al regenerarlo con `pipeline/build_sub.py` y `finalize_sub.py`, los patrones nuevos dan lo mismo.

## Bibliografía de referencia

Regla: **una materia, al mismo nivel, se lee con el mismo libro en todas las rutas**, y las alternativas se repiten igual. Además de ser más claro, es lo que hace que una unidad hecha en una ruta se marque sola en las otras: el progreso compartido se calcula por páginas del mismo libro. Cambiar de libro está bien cuando cambia el nivel, o cuando una ruta necesita algo que el libro de referencia no trae; en ese caso se dice por qué en la nota de la unidad y el libro de referencia queda como alternativa.

| Materia | Referencia | Nivel siguiente | Alternativas habituales |
|---|---|---|---|
| Lenguaje y demostración | Velleman, *How to Prove It* | — | Halmos, *Naive Set Theory* |
| Teoría de conjuntos | Hrbacek y Jech (Lógica, unidad 2) | Kunen (meta de Lógica) | Halmos |
| Análisis de una variable | Abbott, *Understanding Analysis* | Axler, *MIRA* (meta de Medida) | Thomson–Bruckner (complemento) |
| Espacios métricos y de funciones | Lindstrøm, *Spaces* | Folland | — |
| Cálculo en ℝⁿ y formas | Terrell; Munkres, *Analysis on Manifolds* | Lee, *Smooth Manifolds* | Tao II, Pugh, Edwards |
| Teoría de la medida | Axler, *MIRA* (meta de Medida) | Folland (Medida, unidad 15) | Bass, Tao |
| Grupo fundamental y recubrimientos | Lee, *Topological Manifolds*, caps. 7–8 y 11–12 (Diferencial, unidad 3) | Hatcher, cap. 1 (meta de Topología algebraica) | Forster, §§3–5 |
| Geometría proyectiva | Casas-Alvero (Geometría, unidad 9) | — | Shafarevich–Remizov, Richter-Gebert |
| Probabilidad | Blitzstein–Hwang; Williams | Durrett | Rosenthal |
| Álgebra lineal | Axler, *Linear Algebra Done Right* | Pablos Romo, *Álgebra lineal y geometría II* | Shafarevich–Remizov, Roman |
| Álgebra (grupos, anillos, módulos, cuerpos) | Artin, *Algebra* | Aluffi, *Algebra: Chapter 0* | Judson; Aluffi, *Notes from the Underground*; Dummit–Foote como banco de ejercicios |
| Teoría de Galois | Artin, cap. 16 (versión compacta) | Stewart, *Galois Theory* (versión completa) | cada una es alternativa de la otra |
| Topología general | Lee, *Topological Manifolds*, caps. 2–4 | Munkres, *Topology*, caps. 4–8 | Munkres, caps. 2–3; Jänich |
| Variable compleja | Sasane y Sasane | Stein–Shakarchi, y Ahlfors para la geometría y las funciones armónicas | Stewart y Tall, Howie, Needham |
| Análisis armónico | Stein–Shakarchi, *Fourier Analysis*; Folland, caps. 8–9 | Grafakos, *Classical Fourier Analysis* | Stein–Shakarchi, *Functional Analysis*, cap. 2 |
| Teoría de categorías | Aluffi, cap. I | Leinster, *Basic Category Theory* | Riehl, Mac Lane |
| Álgebra homológica | tom Dieck, cap. 11, la versión compacta (Topología algebraica, unidad 7) | Aluffi, caps. VIII–IX (Geometría, unidades 12–13); Weibel | — |
| Orden y retículos | — | Davey–Priestley, *Introduction to Lattices and Order* | Roman, *Lattices and Ordered Sets* |
| Álgebras de Boole | Davey–Priestley, caps. 4–5 y 10–11 | Givant–Halmos, *Introduction to Boolean Algebras* | — |
| Álgebra conmutativa | Pablos Romo, *ACGAL* | — | Atiyah–Macdonald, Ferretti |
| Teoría de grafos | Harris–Hirst–Mossinghoff, cap. 1 | Diestel, *Graph Theory* | West |
| Combinatoria enumerativa | Harris–Hirst–Mossinghoff, cap. 2 | Stanley, *Enumerative Combinatorics* 1 | Loehr |
| Sistemas dinámicos | Hirsch–Smale–Devaney (Funcional, unidad 5) | Brin–Stuck | Meiss |
| Teoría ergódica | Dajani–Kalle | Einsiedler–Ward | Petersen, Coudène |
| Grupos y álgebras de Lie | Artin, cap. 9; Lal, *Algebra 4* | Hall; Bump, parte II | Fulton–Harris (meta de Representaciones) |
| Grupos compactos | Kowalski, cap. 5 | Bump, parte II | — |
| Varias variables complejas | Lee, *Complex Manifolds*, §1.4 | Freitag, *Complex Analysis 2*, caps. V–VI (Geometría compleja, unidad 1, opcional) | Taylor, *Several Complex Variables* |
| Geometría compleja | — | Lee, *Introduction to Complex Manifolds* | Shafarevich, *Basic Algebraic Geometry 2*, cap. 8 |
| Martingalas y cálculo estocástico | Williams (Probabilidad, unidad 2) | Pascucci, *Probability Theory II* | — |
| Teoría espectral y álgebras de Banach | Kreyszig, caps. 7–8 (complemento de Funcional, unidad 1) | Davidson, caps. 5–10 | Conway; Rudin, *Functional Analysis*; Davidson, cap. 4 |
| Computabilidad | Enderton (Lógica, unidad 4) | Moschovakis, cap. 3 (meta de Teoría descriptiva) | Cooper |
| Teoría descriptiva de conjuntos | — | Moschovakis, *Descriptive Set Theory* | Kechris (para conseguir) |

Excepciones documentadas:
- **Álgebra homológica**: Topología algebraica, unidad 7, lee la versión compacta (tom Dieck, cap. 11), porque Hatcher pide poco; Geometría, unidad 13, la completa (Aluffi, cap. IX). Cada una es alternativa de la otra.
- **Aritmética elemental**: Aritmética lee Ireland–Rosen y Riemann lee Apostol, caps. 1–10, porque Apostol prepara las funciones aritméticas y la distribución de los primos que pide Edwards. Cada ruta nombra a la otra como alternativa.
- **Topología general** lee Munkres desde el cap. 2, no Lee: sus caps. 4–8 usan sus propios ejemplos de los caps. 2–3 (ℝ_ℓ y ℝ_K, la topología del orden y el cuadrado ordenado, S_Ω, la métrica uniforme en ℝ^ω), que Lee no trae. Lee 2–4 queda como unidad opcional, compartida con Topología algebraica y Geometría.
- **Teoría de Galois**: Geometría, unidad 7, usa la versión compacta (Artin 16), porque Shafarevich casi no usa Galois y está por los exámenes; Aritmética, unidad 2, la completa (Stewart), que sí necesita. Cada una figura como alternativa de la otra.
- **Conjuntos en Topología general**: su unidad 1 es Munkres, cap. 1, más corto que Hrbacek–Jech y justo lo que el resto del libro cita. Hrbacek–Jech queda como alternativa.
- **Álgebra**: la ruta lee primero las mismas unidades de Artin que Geometría (4–7) y sigue con Aluffi, *Chapter 0*, no con Dummit–Foote, para no cambiar de libro en la misma materia. Dummit–Foote queda como banco de ejercicios.

## Carpetas

| Carpeta | Qué tiene |
|---|---|
| `site/` | La página (`index.html`) y sus datos: `data.json` (libros y temas), `sub.json` (subtemas), `programs.json` (programas, generado). |
| `progtool/` | El generador de programas. `books.py` registra los libros con su índice; `build_programs.py` arma `site/programs.json`. |
| `progtool/programs/` | Una especificación por programa (`mira.json`) y `_plantilla.json` para empezar uno nuevo. Los archivos que empiezan con `_` no se publican. |
| `toc/`, `grad/toc/`, `toc_parsed/` | Índices extraídos de los PDF (marcadores, texto y OCR). |
| `alg/` | Índices y texto de los candidatos para la ruta de geometría algebraica (Vakil, Shafarevich, Aluffi, Artin, conmutativa, proyectiva) y los índices de Fernando Pablos Romo (`alg/romo/`). `alg/run.py` los extrae. |
| `pipeline/` | Los scripts del análisis de índices (temas, subtemas, orden, rigor). |
| `check/` | Los cuatro chequeos (`needs.py`, `pages.py`, `refs.py`, `phases.py`) y, en `check/text/`, el texto por página de cada PDF (no se publica). |
| `top/` | Índices y texto de los libros de topología (Hatcher, Lee, tom Dieck…). |
| `outlines/` | Copia liviana de los índices (solo títulos y páginas) que lee `books.py` en el repositorio público. |
| `tools/` | Fuentes Swift para leer PDF: índice (`tocx`), conteo de teoremas por página (`scan`), encabezados (`heads`) y texto (`pagetext`). |

## Agregar un programa nuevo

1. Leer el prefacio y el texto completo de la meta para ver qué usa de verdad.
2. Si un libro no está registrado, sumar su índice en `progtool/books.py` (con `_outline` si el PDF tiene marcadores, o con `register` y el desfase entre página impresa y página del PDF).
3. Copiar `progtool/programs/_plantilla.json` a `progtool/programs/<id>.json` y completarlo. Cada lectura apunta a un libro registrado y a una expresión regular sobre los títulos del índice (`first`, y `last` si abarca varios capítulos). El generador calcula las páginas del PDF.
4. Generar los datos y correr los cuatro chequeos (todos tienen que dar 0):

   ```bash
   python3 progtool/build_programs.py
   python3 check/needs.py && python3 check/pages.py && python3 check/refs.py && python3 check/phases.py
   ```

5. Ver la página en local:

   ```bash
   python3 -m http.server 8765 --directory site
   ```

6. Republicar el artifact con `site/index.html` y `site/programs.json`.

En los textos se puede usar `*itálica*` y `**negrita**`. Un asterisco abre la itálica solo después de un espacio o de un signo de apertura y la cierra solo antes de un espacio o de un signo de puntuación, así que los asteriscos matemáticos (K*, T*, V*, ⊩*) y las secciones optativas marcadas «§2.5*» se muestran tal cual.

Además de `t`, `temas` (una línea) y `obj`, cada unidad puede tener `trata` (de qué se trata, en dos o tres frases), `temas_lista` (los temas en el orden de la lectura), `clave` (resultados y definiciones a dominar) y `aprender` (lo que deberías poder hacer al terminar; reemplaza a `obj` en la ficha). Se redactaron a partir de las secciones de los índices de cada lectura principal.

Las filas de la meta (`next.rows`) se escriben como objetos con `num`, `name`, `first`, `needs` y `side`, y pueden llevar los mismos campos de detalle: `trata`, `temas`, `clave` y `aprender`. Con ellos, cada tramo del libro meta se abre en la página igual que una unidad. Se redactaron leyendo el texto de la meta, y al hacerlo se anotó en `needs` lo que el tramo usa sin probar: qué unidad lo cubre, qué sección adicional del libro conviene leer antes o qué se cita como caja negra.

Mientras faltaban rutas, las áreas que ningún libro meta usaba iban en *Complementos*, un catálogo sin libro meta. Cada unidad pasó a su ruta cuando esa ruta se armó, como pasó con la variable compleja II, la teoría de Galois, la teoría de números, curvas y superficies, las ecuaciones diferenciales, la topología general, la probabilidad, las representaciones de grupos finitos y, al final, la lógica; entonces *Complementos* quedó vacía y se eliminó. El generador y la página siguen aceptando catálogos así, por si hace falta otro: no tiene `next` (libro meta), cada unidad lleva un campo `area` que la página usa para agruparlas, y en lugar de `pre` usa `pre_ext`, una lista de unidades de las rutas principales (`{"p": "mira", "n": "13"}`). La página muestra esas unidades en «Antes de empezar», con un enlace a cada una, y marca «lista para empezar» cuando están hechas; el generador las convierte en flechas del mapa de dependencias. Las rutas posibles que todavía no se armaron van en `progtool/pendientes.json` (hoy está vacía: la página oculta la sección), y cada una dice qué unidad cubre lo básico mientras tanto.

Las rutas también se apoyan unas en otras. Una unidad puede llevar en `pre_ext` unidades de otra ruta (`{"p": "mira", "n": "13"}`) o tramos de su libro meta (`{"p": "mira", "meta": "12"}`, con el `num` del tramo); una fila de la meta puede llevar lo mismo en `ext`. La página los muestra con enlace, y el mapa de dependencias dibuja las flechas (desde el libro meta, cuando es un tramo). En los textos de `needs`, una unidad de otra ruta se nombra con su etiqueta y una coma, «Geometría, unidad 14», para que el generador no la confunda con una unidad propia. La meta puede abarcar varios libros: cada fila lleva su `book`. Si el libro no está en el Drive y no se conoce su índice, la fila lleva `book_name` en lugar de `first` y figura «para conseguir», sin páginas; lo mismo vale para una lectura de una unidad (`book_name`, `label`, `note`), como Weissman o Hulek. Cuando el PDF llega al Drive se registra el libro y se pasan a páginas reales. Las unidades se listan en el orden de sus números: si una tiene que ir antes que otra, se renumeran (con todas las referencias, también las de otras rutas) en lugar de usar `order`. Si el OCR rompe el título de una sección que empieza a mitad de página, `MID_FORCE` en `books.py` lo marca a mano. Lo mismo cuando el encabezado de página repite el título de la sección arriba de todo (Davidson, Lee). Si el libro no numera sus secciones (Lee, *Complex Manifolds*), `books.py` las numera por su lugar en cada capítulo («6.1 Definitions», «6 Problems»), igual que la ruta. Cuando un PDF tiene texto pero no marcadores (Fulton–Harris), los comienzos de capítulo se buscan en `check/text/<clave>.json` y se registran a mano. Los libros escaneados (Davenport, Titchmarsh, Forster) se leen con `tools/tocx <pdf> <out.json> ocr <primera> <última>`; pasado a `check/text/<clave>.json` (una lista con el texto de cada página), ese texto sirve para ubicar los comienzos de sección, para detectar las que empiezan a mitad de página y para que los lectores escriban los tramos.

Cada ruta puede llevar `examenes`, una lista de exámenes de calificación, temarios y programas de posgrado públicos de su área (`{"t", "url", "x"}`); la página los muestra en «Para practicar: exámenes y temarios de posgrado», antes de «Después de», con enlace solo si la dirección empieza con https. Salieron de comparar las rutas con programas de universidades (informe *Rutas frente a programas universitarios*, en `reports/` del repositorio, sin publicar), igual que las unidades agregadas entonces: Galois en Geometría, unidad 7; computabilidad (Lógica, unidad 4); distribuciones, Fourier y teorema espectral (Funcional, unidad 6, entre Brezis y Evans); topología diferencial (Diferencial, unidad 4); los enunciados de los cuerpos de clases (Aritmética, unidad 7); Folland después de *MIRA* (Medida, unidad 15); y los tramos cortos 2.C y 3.B de Hatcher.

Con `"goal_steps": "rows"` en el spec, cada tramo del libro meta es un paso propio, con su casilla; sin eso, los tramos consecutivos que quedan listos al mismo tiempo forman un solo paso. Lo usan las seis rutas para profundizar, Combinatoria, Dinámica, Probabilidad, Geometría compleja, Análisis estocástico, Álgebras de operadores y Teoría descriptiva. Activarlo en una ruta que ya tiene tramos marcados cambia sus pasos: lo marcado queda solo en el primer tramo de cada bloque.

El área de cada ruta (para el inicio, el selector y los colores del mapa) y su nombre corto en el mapa están en `AREAS` y `PAB`, dentro de `site/index.html`. Una ruta nueva aparece en «Otras» hasta que se la agregue ahí, y sin dibujo hasta que tenga su función en `ART`.

Los textos de las rutas no nombran el Drive ni le hablan al autor sobre sus archivos («tu copia», «la que bajaste»): se da por hecho que el libro está, y solo se avisa lo que falta («para conseguir») o una copia incompleta («tu PDF llega hasta la p. …»). Las páginas son «PDF p.» o, sin PDF, «p.» impresas.

Para un libro que no está en el Drive pero del que tenés el índice, registralo con `register(..., off=-1, printed=True, buy=True)` y las páginas impresas: la página lo muestra como «p. … · para conseguir». Así están los tres libros de Fernando Pablos Romo. El orden de los programas en la página lo da la clave `order` de cada especificación, y la clave `tag` es el nombre corto que se usa en las etiquetas («Topología algebraica, unidad 4»).

Cada unidad lleva `pre`, las unidades del mismo programa en que se apoya. Con eso, `build_programs.py` calcula para cada fila de la meta `upto`: todo lo que hay que tener hecho para leerla (lo que piden esa fila y las anteriores en «Necesitás», más sus `pre`). Las unidades opcionales se pueden nombrar en `needs` pero no entran en `upto`, así que la ruta nunca las espera. Con `upto` y las fases, el generador arma también la ruta de estudio (`route`): las unidades en el orden de las fases, con cada tramo del libro meta intercalado apenas está disponible todo lo que usa. Una unidad opcional no frena ningún tramo, pero va, a más tardar, justo antes del primer tramo que la nombra en `needs` (siempre como «unidad N»), una vez hechas sus `pre`: así acompaña la parte de la meta para la que sirve en lugar de quedar al final. La página la muestra como una sola lista, «El programa, paso a paso», donde unidades y tramos se abren con su detalle; un interruptor saca los tramos del medio y los pone al final. Los tramos se marcan como leídos con claves `programa:meta:<tramo>`. El generador arma además `graph`, el mapa de la pestaña Dependencias: un nodo por unidad (las de distintos programas con las mismas lecturas se juntan en uno), flechas de `pre` y de `pre_ext` sin las redundantes, flechas a cada libro meta y líneas punteadas cuando las lecturas de una unidad contienen las de otra. `check/needs.py` verifica que cada unidad esté disponible en la primera fila que la usa según su campo `uses`; `check/pages.py`, que cada rango de páginas, de las unidades y de los tramos de las metas, empiece y termine donde dice (tolera el texto partido de algunos PDF y las secciones que empiezan a mitad de página, y anota los casos verificados a mano); y `check/refs.py`, que cada «Etiqueta, unidad N» y cada «unidad N» propia existan, que las unidades de otras rutas se nombren con su etiqueta, que no queden palabras de rutas viejas, que las unidades vayan en orden también en el paso a paso y en la grilla de fases, y que cada texto de «needs» termine con punto. Los tres se corren después de `build_programs.py`.

`check/phases.py` compara el plan por fases de cada ruta con lo que necesita cada tramo (`upto`): un tramo no puede necesitar una unidad que el plan pone en una fase posterior, y un «después de la unidad N» no puede quedarse corto. Como los otros chequeos, tiene que dar 0.

`build_programs.py` también calcula para cada unidad qué unidades de otros programas comparten páginas de lectura principal (`shared`). La página muestra esos enlaces y permite marcar unidades como hechas: lo marcado cubre también las unidades de otros programas con las mismas páginas, y cada programa muestra su porcentaje. En el artifact, el progreso se guarda en la base de datos de la página, en `data/users/<id>/progreso`, privado para cada persona. En una copia local se guarda en el navegador.
