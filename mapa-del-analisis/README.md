# Mapa del análisis

Sitio que ordena la biblioteca de matemática del Drive para estudiar. Tiene dos grupos de pestañas. Las de las rutas:

- **Inicio**: un tablero con todas las rutas agrupadas por área (análisis, números, álgebra, geometría y topología, lógica). Cada una muestra su meta, el avance, el próximo paso y sus páginas (las de las unidades obligatorias y las del libro meta, contadas por separado), y arriba está la última ruta abierta con lo que toca leer. El encabezado de la página muestra el avance general (rutas empezadas, unidades hechas, páginas leídas de unidades y metas, y tramos de las metas) o, sin progreso guardado, el tamaño de las rutas.
- **Programas**: programas por unidades hacia una meta, como el programa de una materia. Hoy hay once, todas con libro meta: *Camino a MIRA* (Axler, teoría de la medida), *Camino a la geometría algebraica* (Shafarevich, con Vakil después), *Camino a la topología algebraica* (Hatcher, caps. 0–3), *Camino a la teoría de números* (Neukirch, caps. I–II, y Silverman, *The Arithmetic of Elliptic Curves*), *Camino a la hipótesis de Riemann* (Edwards, y después Davenport, Neukirch VII e Iwaniec–Kowalski), *Camino a la geometría diferencial* (Lee, *Smooth Manifolds*, y después Lee, *Riemannian Manifolds*), *Camino al análisis funcional y las EDP* (Brezis, y después Evans), *Camino a la probabilidad* (Williams de puente, hacia Durrett), *Camino a las superficies de Riemann* (Forster), *Camino a la teoría de representaciones* (Fulton–Harris) y *Camino a la lógica* (Tent–Ziegler, y después Kunen).
  Cada ruta empieza con una tarjeta «Tu próximo paso» (o «Para empezar»), con las lecturas, un botón a la unidad y la casilla para marcarla. Siguen el avance, el plan por fases (las celdas llevan a su unidad; en celular es una lista por fase y empieza cerrado) y el paso a paso. Las tarjetas cerradas muestran número y estado, título, temas, «antes de» y materia de la carrera. Abiertas, empiezan por lo que hay que leer. En pantallas anchas, un panel lateral fijo muestra el avance y el recorrido entero, con enlaces a cada paso. En pantallas angostas, una barra fija abajo lleva al próximo paso y se esconde cuando la tarjeta de arriba está a la vista. «Suponer otras rutas ya hechas», la nota larga de la ruta y la explicación de la lista van en desplegables.
- **Dependencias**: qué unidad se apoya en cuál. Empieza con la ruta abierta: sus unidades, su meta y las unidades o metas de otras rutas que usa, con borde punteado. Con «Todas las rutas» se ve el mapa entero con zoom. «Lista» muestra lo mismo por niveles y es la vista de entrada en celular. Los colores van por área.

Y las de la biblioteca de análisis:

- **Temario**: temario armable por subtemas, con el ranking de libros por profundidad, amplitud y rigor.
- **Combinaciones**: rutas de libros y un armador de combinaciones.
- **Biblioteca**: los 166 libros, tema por tema, con las cifras de la biblioteca arriba.
- **Método**: cómo se midió y cómo se arma un programa.

## Carpetas

| Carpeta | Qué tiene |
|---|---|
| `site/` | La página (`index.html`) y sus datos: `data.json` (libros y temas), `sub.json` (subtemas), `programs.json` (programas, generado). |
| `progtool/` | El generador de programas. `books.py` registra los libros con su índice; `build_programs.py` arma `site/programs.json`. |
| `progtool/programs/` | Una especificación por programa (`mira.json`) y `_plantilla.json` para empezar uno nuevo. Los archivos que empiezan con `_` no se publican. |
| `toc/`, `grad/toc/`, `toc_parsed/` | Índices extraídos de los PDF (marcadores, texto y OCR). |
| `alg/` | Índices y texto de los candidatos para la ruta de geometría algebraica (Vakil, Shafarevich, Aluffi, Artin, conmutativa, proyectiva) y los índices de Fernando Pablos Romo (`alg/romo/`). `alg/run.py` los extrae. |
| `pipeline/` | Los scripts del análisis de índices (temas, subtemas, orden, rigor). |
| `tools/` | Fuentes Swift para leer PDF: índice (`tocx`), conteo de teoremas por página (`scan`), encabezados (`heads`) y texto (`pagetext`). |

## Agregar un programa nuevo

1. Leer el prefacio y el texto completo de la meta para ver qué usa de verdad.
2. Si un libro no está registrado, sumar su índice en `progtool/books.py` (con `_outline` si el PDF tiene marcadores, o con `register` y el desfase entre página impresa y página del PDF).
3. Copiar `progtool/programs/_plantilla.json` a `progtool/programs/<id>.json` y completarlo. Cada lectura apunta a un libro registrado y a una expresión regular sobre los títulos del índice (`first`, y `last` si abarca varios capítulos). El generador calcula las páginas del PDF.
4. Generar los datos:

   ```bash
   python3 progtool/build_programs.py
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

Las rutas también se apoyan unas en otras. Una unidad puede llevar en `pre_ext` unidades de otra ruta (`{"p": "mira", "n": "13"}`) o tramos de su libro meta (`{"p": "mira", "meta": "12"}`, con el `num` del tramo); una fila de la meta puede llevar lo mismo en `ext`. La página los muestra con enlace, y el mapa de dependencias dibuja las flechas (desde el libro meta, cuando es un tramo). En los textos de `needs`, una unidad de otra ruta se nombra con su etiqueta y una coma, «Geometría, unidad 14», para que el generador no la confunda con una unidad propia. La meta puede abarcar varios libros: cada fila lleva su `book`. Si el libro no está en el Drive y no se conoce su índice, la fila lleva `book_name` en lugar de `first` y figura «para conseguir», sin páginas, como Edwards; lo mismo vale para una lectura de una unidad (`book_name`, `label`, `note`), como Ireland–Rosen. Cuando el PDF llega al Drive se registra el libro y se pasan a páginas reales. Las unidades se listan en el orden de sus números: si una tiene que ir antes que otra, se renumeran (con todas las referencias, también las de otras rutas) en lugar de usar `order`. Si el OCR rompe el título de una sección que empieza a mitad de página, `MID_FORCE` en `books.py` lo marca a mano. Cuando un PDF tiene texto pero no marcadores (Fulton–Harris), los comienzos de capítulo se buscan en `check/text/<clave>.json` y se registran a mano. Los libros escaneados (Davenport, Titchmarsh, Forster) se leen con `tools/tocx <pdf> <out.json> ocr <primera> <última>`; pasado a `check/text/<clave>.json` (una lista con el texto de cada página), ese texto sirve para ubicar los comienzos de sección, para detectar las que empiezan a mitad de página y para que los lectores escriban los tramos.

Cada ruta puede llevar `examenes`, una lista de exámenes de calificación públicos de su área (`{"t", "url", "x"}`); la página los muestra en «Para practicar: exámenes de doctorado», antes de «Después de», con enlace solo si la dirección empieza con https. Salieron de comparar las rutas con programas de universidades (informe *Rutas frente a programas universitarios*, en `reports/` del repositorio, sin publicar), igual que las unidades agregadas entonces: Galois en Geometría, unidad 7; computabilidad (Lógica, unidad 4); distribuciones, Fourier y teorema espectral (Funcional, unidad 6, entre Brezis y Evans); topología diferencial (Diferencial, unidad 4); los enunciados de los cuerpos de clases (Aritmética, unidad 7); Folland después de *MIRA* (MIRA, unidad 15); y los tramos cortos 2.C y 3.B de Hatcher.

El área de cada ruta (para el inicio, el selector y los colores del mapa) y su nombre corto en el mapa están en `AREAS` y `PAB`, dentro de `site/index.html`. Una ruta nueva aparece en «Otras» hasta que se la agregue ahí.

Para un libro que no está en el Drive pero del que tenés el índice, registralo con `register(..., off=-1, printed=True, buy=True)` y las páginas impresas: la página lo muestra como «p. … · para conseguir». Así están los tres libros de Fernando Pablos Romo. El orden de los programas en la página lo da la clave `order` de cada especificación, y la clave `tag` es el nombre corto que se usa en las etiquetas («Topología, unidad 4»).

Cada unidad lleva `pre`, las unidades del mismo programa en que se apoya. Con eso, `build_programs.py` calcula para cada fila de la meta `upto`: todo lo que hay que tener hecho para leerla (lo que piden esa fila y las anteriores en «Necesitás», más sus `pre`). Las unidades opcionales se pueden nombrar en `needs` pero no entran en `upto`, así que la ruta nunca las espera. Con `upto` y las fases, el generador arma también la ruta de estudio (`route`): las unidades en el orden de las fases, con cada tramo del libro meta intercalado apenas está disponible todo lo que usa. Una unidad opcional no frena ningún tramo, pero va, a más tardar, justo antes del primer tramo que la nombra en `needs` (siempre como «unidad N»), una vez hechas sus `pre`: así acompaña la parte de la meta para la que sirve en lugar de quedar al final. La página la muestra como una sola lista, «El programa, paso a paso», donde unidades y tramos se abren con su detalle; un interruptor saca los tramos del medio y los pone al final. Los tramos se marcan como leídos con claves `programa:meta:<tramo>`. El generador arma además `graph`, el mapa de la pestaña Dependencias: un nodo por unidad (las de distintos programas con las mismas lecturas se juntan en uno), flechas de `pre` y de `pre_ext` sin las redundantes, flechas a cada libro meta y líneas punteadas cuando las lecturas de una unidad contienen las de otra. `check/needs.py` verifica que cada unidad esté disponible en la primera fila que la usa según su campo `uses`; `check/pages.py`, que cada rango de páginas, de las unidades y de los tramos de las metas, empiece y termine donde dice (tolera el texto partido de algunos PDF y las secciones que empiezan a mitad de página, y anota los casos verificados a mano); y `check/refs.py`, que cada «Etiqueta, unidad N» y cada «unidad N» propia existan, que las unidades de otras rutas se nombren con su etiqueta, que no queden palabras de rutas viejas, que las unidades vayan en orden también en el paso a paso y en la grilla de fases, y que cada texto de «needs» termine con punto. Los tres se corren después de `build_programs.py`.

`build_programs.py` también calcula para cada unidad qué unidades de otros programas comparten páginas de lectura principal (`shared`). La página muestra esos enlaces y permite marcar unidades como hechas: lo marcado cubre también las unidades de otros programas con las mismas páginas, y cada programa muestra su porcentaje. En el artifact, el progreso se guarda en la base de datos de la página, en `data/users/<id>/progreso`, privado para cada persona. En una copia local se guarda en el navegador.
