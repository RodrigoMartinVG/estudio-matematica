# Hoja de ruta

Qué está publicado, qué falta y en qué orden, y lo hecho, en pocas líneas por etapa. El modelo y cada decisión con sus cifras están en [DECISIONES-V3.md](DECISIONES-V3.md); la lista de verificación de cada tarea, en [CHEQUEOS.md](CHEQUEOS.md); los planes y los informes, en `reports/` (sin publicar). Una casilla se marca cuando el cambio está hecho y verificado.

## Estado (12 de diciembre)

- **Publicado:** el modelo v4 hasta la subetapa E1, «Cifras honestas», publicada el 12 de diciembre: `main` en `cd7e5ec`, el sitio en GitHub Pages (https://rodrigomartinvg.github.io/estudio-matematica/), que publica el flujo de GitHub en cada push a `main`, y el artifact de claude.ai, versión `1797073606-ddc1`.
- **Publicado antes:** las fases 0 a 4 (hasta el modelo v3), el plan de acción del 10 de diciembre y las etapas A, B, C y D del modelo v4 (ver «Historial»).
- **Sigue:** la subetapa E2, «Tu camino».
- **Cifras de control:** tu plan (Medida → Topología algebraica → Geometría algebraica) da 2.366 / 2.652 h, mínimo / aconsejado, más 132 h de Pinter. El examen con los cinco programas por defecto da 2.106 / 2.133 h en lo común y 5.839 / 6.087 h en todo.

## Pendientes, en orden

Las subetapas E2 a E7 salen del plan de la etapa E (`reports/etapa-e/Plan de la etapa E.md`, §6; entre paréntesis, el ítem de su §3), con lo que E1 dejó abierto donde corresponde.

- **Se hacen de corrido, de E2 a E7,** y cada subetapa se publica sola, con tu visto bueno. Así lo pediste el 10 de diciembre: «continua con la etapa D, y luego la E». Cada parada útil de más abajo es un buen lugar para cortar si lo pedís.
- **Todas abren y cierran igual** (plan, §2):
  - abren con su línea de base en `reports/etapa-e/`;
  - cierran con los chequeos en cero, las pruebas de la página, la prueba del navegador y la simulación de CI;
  - se documentan en DECISIONES-V3.md (§19 en adelante), el README, `CHEQUEOS.md` y esta hoja;
  - dejan un informe y los textos nuevos, que se aprueban antes de publicar.
- **Cada libro nuevo lleva** contrato con cita verificada y `ed_posterior` (C4), tramos con páginas verificadas, requisitos con `tipo` y `por`, `needs`, `clave`, «al terminar», problemas de «Comprobá» y una materia por pieza. No lleva ejercicios elegidos (`ej`), que están en pausa.
- **Paradas útiles:**
  - después de E2, tu camino entero, sin «próximamente»;
  - después de E5, todas las capas de contenido;
  - después de E6, ningún plan termina en «próximamente».

### E2 · Tu camino

**Objetivo:** que tu camino quede entero, sin «próximamente». Entran Hartshorne como la otra opción de tu paso de esquemas, el camino analítico, la topología algebraica que sigue a Hatcher y los temas de examen sin pieza. Son cuatro trabajos en paralelo y la integración, unas 8 tareas.

- [ ] **E2a · Hartshorne II–III,** el primer libro en `progtool/tramos/`, armado con `progtool/nuevo_destino.py` (F1):
  - sus tramos entran como «vale igual» en las materias de esquemas y cohomología donde está Vakil, cortados donde coinciden los temarios;
  - Vakil 22 lleva `sin_anterior` con lo que de verdad usa, para que Hartshorne cuente;
  - el contrato está en las pp. vii y xv;
  - lleva problemas de geometría algebraica.
  - **Riesgo:** sus capítulos no coinciden uno a uno con las materias, que se cortaron sobre Vakil.
- [ ] **E2b · El camino analítico** (D1). Faltaba al comparar el sitio con un plan publicado hacia la geometría algebraica (11 de diciembre).
  - Shafarevich, t. 2, entra como tramos de `bag2` en la ruta Geometría algebraica.
  - Con Forster, forma un plan nuevo entre Superficies de Riemann y Geometría algebraica, con motivo, fuentes y dibujo.
  - El corte se fija leyendo. Esta hoja decía caps. 8–9, pero en la 3ª ed. registrada el cap. 7 es la topología de las variedades, el 8 las variedades complejas y el 9 la uniformización. Probablemente sean los caps. 7–9, unas 75 h.
  - El destino Shafarevich lleva una parada después del cap. 6, para que el paso de Geometría algebraica no crezca.
- [ ] **E2c · Sucesiones espectrales y K-teoría** (F2):
  - McCleary 1–2, 5 y 6.1–6.2 (88 h) y Hatcher, *VBKT* 2 (23 h), en `progtool/tramos/`;
  - la materia nueva `topologia-algebraica-ii` y dos destinos con contrato;
  - llenan los pasos de Homotopía, Álgebra homológica y Clases características.
  - **Aviso (H1):** `top/toc/mccleary.json` y el `mccleary` de `top/files.json` son de otro libro, *A First Course in Topology*. El registrado es el *User's Guide*.
- [ ] **E2d · Los 13 temas de examen sin pieza** (F3; la tabla está en el plan):
  - Hatcher §3.G (transferencia) y §3.H (coeficientes locales) entran como tramos de Topología algebraica;
  - se declaran los complementos que ya existen: las integrales impropias, la extensión de homotopía de Borsuk y Cauchy homológico;
  - van piezas chicas donde hagan falta: las series centrales y los grupos nilpotentes, los filtros y Nielsen–Schreier por grafos;
  - lleva una nota lo que queda sin pieza a propósito: las variedades de Chow, los fibrados asociados con la conexión principal y la finitud de los automorfismos en género ≥ 2, si Forster no la trae.
- [ ] **Integración:**
  - las altas pasan a `destinos.json`, `planes.json`, las materias, `base.json`, `referencia.json` y `areas.json`, y los pasos `etapa_e` de estos libros pasan a `d`;
  - Folland y Humphreys hoy aparecen solo como continuaciones (D3). Folland entra como opción del último paso de Fundamentos de análisis: así tu plan se copia sin editarlo a mano. Humphreys entra como «uno de» con Hall 7–10 en Grupos de Lie; hoy, como continuación de Grupos de Lie, suma +0;
  - tu «Mi plan» va a avisar que el plan sugerido cambió.
- [ ] **Chequeos nuevos:**
  - `check/planes.py` falla si un `etapa_e` nombra un libro que ya tiene piezas, y avisa si uno que queda no tiene texto local;
  - `check/examenes.py` pide una nota con el motivo en cada tema `fuera` sin pieza.

### E3 · Contraejemplos y «Comprobá»

**Objetivo:** de 4 a 6 contraejemplos en cada una de las 20 materias de calificación, cada uno con su nombre, la propiedad que rompe y su lugar en un libro registrado, con página (G1). También más problemas donde menos se puede comprobar (G2). Son unas 6 tareas.

- [ ] **E3a · Análisis,** 8 materias: Medida e integración, Medidas de Radon, Banach–Hilbert, Fourier, Distribuciones, Variable compleja básica, Variable compleja y Funciones especiales. Se registra Gelbaum–Olmsted, que está en la biblioteca, y se extrae su texto.
- [ ] **E3b · Álgebra,** 7 materias: Álgebra lineal, Grupos y anillos, Módulos, Galois, Representaciones, Álgebra homológica y Conmutativa. Suma problemas nuevos en Álgebra lineal.
- [ ] **E3c · Topología y geometría,** 5 materias: Grupo fundamental, Homología, Variedades, Topología diferencial, y Formas y de Rham. Suma problemas nuevos en Grupo fundamental y en Topología general. Se registra Steen–Seebach, que está en la biblioteca, y se extrae su texto.
- [ ] **E3d · Página:** los contraejemplos en la ficha de la materia.
- [ ] **Chequeos nuevos:**
  - `check/contraejemplos.py`: de 4 a 6 por materia de calificación, en un libro registrado y con la página que verifica `pages.py`;
  - `check/examenes.py` pide un mínimo de problemas en Grupo fundamental, Topología general y Álgebra lineal.

### E4 · Lo que se usa sin probar

**Objetivo:** que cada pieza diga qué usa sin probar y dónde se prueba (las cajas negras, `sin_prueba`; G3), empezando por los libros de tu camino. Incluye el piloto de la capa de resultados (G4). Son unas 6 tareas.

- [ ] **E4a · El piloto de resultados en Hatcher 0–3** (13 tramos), solo con los resultados que cruzan de una pieza a otra:
  - mide cuánto baja el cierre frente al retipado a mano, qué equivalencias nuevas aparecen y cuántos minutos lleva cada tramo;
  - deja de paso el `sin_prueba` de Hatcher 0–3;
  - **la regla, acordada:** si cuesta menos de 30 minutos por tramo y encuentra algo que el retipado no encontró, sigue en una subetapa aparte, Vakil 18–29, con la dualidad de Serre como primer «destino teorema». Si no, quedan las equivalencias declaradas.
- [ ] **E4b · Propuesta y álgebra:** `progtool/sin_prueba.py` propone candidatos desde `needs` y `por`, y se confirman leyendo en Shafarevich y en Vakil 1–29. Una búsqueda marca 341 de 497 tramos, pero eso es una cota, no un conteo.
- [ ] **E4c · Topología y análisis:** Hatcher 4, las lecturas de Folland y las de Atiyah–Macdonald.
- [ ] **Los cruces que el diseño ya nombra:**
  - Vakil 18–20 → 29, la dualidad de Serre;
  - Hatcher 4.1–4.2 y 4.J–4.L → McCleary;
  - Hatcher 4.2 → *VBKT* 2.
- [ ] **E4d · Página:** «Usa sin probar … se prueba en …», en la ficha de la pieza y en el destino. Lo controla `check/cajas.py`: cada `sin_prueba` tiene resultado, página y el lugar donde se prueba, que es una pieza que existe y no está ya en el mínimo, o `null` con una nota.

### E5 · Leer acompañado y la página sin rutas

**Objetivo:** los compañeros de lectura, los hilos y una página que ya no dependa de las rutas (G5, G6, E-1 a E-4, D4, D5). Son unas 7 tareas.

- [ ] **E5a · Los compañeros** (`companero` en `destinos.json`), con páginas que verifica `check/contratos.py`:
  - de *MIRA*, Hatcher y Vakil, que están acordados, y de Folland y Shafarevich, que están en tu plan;
  - dicen cómo leer el libro, sus ediciones, qué es opcional según el autor y dónde se traba la gente, con páginas.
- [ ] **E5b · Los hilos:** tres pilotos, con una vista nueva y `check/hilos.py` (cada pieza nombrada existe, y cada hilo cruza al menos tres áreas):
  - «Espacios y sus álgebras de funciones»;
  - «Del espectro de una matriz al de un operador»;
  - «La cohomología en cuatro idiomas».
- [ ] **E5c · Las áreas por planes** (E-1, E-2):
  - hoy «Lo que cubren los planes» sale de las subáreas y sus rutas (`progtool/areas.json`), y la tarjeta de cada área agrega por familia los ocho planes sin ruta. Por eso Variedades cae en Topología, y Probabilidad y teoría ergódica, en Análisis;
  - cada subárea pasa a tener sus planes;
  - se adelgaza `site/data/indice.json`, que lleva las rutas para las redirecciones, las áreas y los dibujos. Las redirecciones siguen.
- [ ] **E5c · Los dibujos:**
  - el de Fundamentos de lógica, que no tiene porque ninguna ruta llevaba a él (D5);
  - los de los planes nuevos;
  - un libro sin ruta no tiene dibujo en su destino. Si los dibujos pasan a planes, quizás convenga uno por destino (E1d, duda 6).
- [ ] **E5d · Los textos de las rutas** (E-3):
  - de los 719 textos copiados a destinos y planes, unos 244 dicen «la ruta», «esta ruta», «otras rutas», «la meta» o «Camino a…». El más visible es la entrada de Hatcher, «el Camino a la geometría algebraica»;
  - un script los lista, y se reescriben solo los que hoy son falsos o confunden. El resto queda como historia.
- [ ] **E5d · Las fuentes del motivo** de los cinco planes que no tienen, leídas sin descargar nada (D4): Fundamentos de álgebra, Fundamentos de topología, Clases características, Formas modulares y Geometría aritmética.
- [ ] **E5d · Prolijidad** (E-4, de la etapa 5 del plan de acción): una fila de Geometría riemanniana en la tabla de referencia, y una nota de Varias variables complejas dentro de Geometría compleja.
- [ ] **El mínimo mayor que el aconsejado en un paso** (de E1):
  - pasa en 22 pasos, «después» y continuaciones (26 en la línea de base), porque el aconsejado ya trajo algo en un paso anterior;
  - el caso nuevo es Simpléctica, paso McDuff–Salamon, 278 / 180 h (Lee 17–18 trae antes Hatcher 2.1 al aconsejado), y su «después», 409 / 359 h;
  - ya estaban Geometría compleja, paso de Lee, *Complex Manifolds*, 330 / 304 h, y Álgebra conmutativa, paso Atiyah–Macdonald, 138 / 119 h;
  - la página tiene que explicarlo («el aconsejado ya lo trajo antes») o mostrar las cifras acumuladas.
- [ ] **Pablos Romo en la página** (E1e, duda 5): la página sigue mostrando sus libros con sus páginas como «para conseguir». La lista de libros ya los pone en «Por ahora no se consiguen». El rótulo se cambia en `site/src/`.
- [ ] **Integración:** la vista del compañero en el destino (`destinos.js`) y el enrutador.
- [ ] **Chequeos nuevos:**
  - `check/planes.py` falla si un plan no tiene fuentes en su motivo o no está en ningún área;
  - `check/estilo.py` avisa de «ruta», «Camino a…» o «la meta» en un texto nuevo.

### E6 · Los planes que terminan en «próximamente»

**Objetivo:** que ningún plan termine en «próximamente».

- **Qué entra:** los 12 libros que cierran un plan; Conway con Kreyszig 10 y Riehl 5–6, que son piezas del diseño (F2); y Le Gall, adelantado de E7.
- **Cómo:** cuatro tandas de hasta cuatro trabajos, cada una con su integración y publicada sola. Son unas 23 tareas, más Le Gall.
- **Control:** `rangos.py comparar` solo puede dar rangos nuevos.

- [ ] **E6a, lo más cercano a tu plan:**
  - Liu 1–7 (Geometría aritmética);
  - Griffiths–Harris, caps. 0–1 o 0–2 (Geometría compleja);
  - Rolfsen 1–11 y A–B (Baja dimensión; las otras dos opciones van a E7);
  - Conway IX.1–IX.4 y X con Kreyszig 10, que forman la materia Teoría espectral.
- [ ] **E6b, análisis y simpléctica:**
  - Gilbarg–Trudinger 2–9;
  - Stein (*Singular Integrals*) I–III;
  - Hofer–Zehnder 1–5;
  - Revuz–Yor entero y Le Gall 1–9.
  - **Revuz–Yor y Le Gall (decisión del 11 de diciembre).** A la única copia de Revuz–Yor le faltan dos pares de páginas:
    - las pp. 222–223, con la fórmula de Tanaka y la definición del tiempo local;
    - las pp. 240–241, con el teorema de Lévy sobre |B| y el tiempo local.

    Le Gall desarrolla los dos resultados en §9.1 y §9.4. Revuz–Yor sigue como destino entero, porque nada de la biblioteca lo reemplaza a ese nivel. Le Gall es una opción del paso anterior y se adelanta: quien sigue el plan lo elige ahí y llega al cap. VI con los dos resultados leídos. Los textos del sitio no mencionan la copia.
- [ ] **E6c, números, Lie y categorías:**
  - Artin–Tate, preliminares y V–VIII;
  - Shimura 1–3;
  - Bröcker–tom Dieck I–VI;
  - Riehl 5 y 6 con el epílogo, que forman la materia Mónadas y extensiones de Kan. Riehl está en la biblioteca: falta registrarlo y extraer su texto.
- [ ] **E6d, lógica y combinatoria:**
  - Kanamori 0–6, con el corte por fijar;
  - Zhao 0–5 o 0–9, que cierra Teoría de grafos y Combinatoria probabilística. Cubre también la subárea «Combinatoria extremal y teoría de Ramsey», que `progtool/areas.json` marca como plan guardado.

### E7 · Las alternativas y las continuaciones

**Objetivo:** más opciones en los pasos y las continuaciones que faltan. Ninguna cierra un plan, así que es el primer lugar natural para parar; el plan la deja para cuando se pida. Va en cuatro o cinco tandas por área, unas 27 tareas.

- [ ] **Las alternativas «uno de»:** Murphy, Katznelson, Karatzas–Shreve, Walters (en dos planes), Bott–Tu, Huybrechts, Eisenbud, Cassels–Fröhlich, Serre (*Local Fields*), Marker, Kechris I–IV y May. Le Gall pasó a E6b.
- [ ] **Baja dimensión:** Schultens y Hempel, las opciones que no se eligen en E6a.
- [ ] **Las continuaciones que faltan en `planes.json`** (D6):
  - Takesaki I, después de Operadores;
  - el *Course* de Serre, como primera lectura de Formas modulares;
  - Hinman, con un plan nuevo, «Computabilidad», y su dibujo.
- [ ] **Dummit–Foote,** alternativa en Fundamentos de álgebra (D2). Está en la biblioteca, con su índice en `alg/toc/dummit.json`. Falta registrarlo y extraer el texto, en local.
- [ ] **Clader–Ross,** alternativa libre en el primer contacto con curvas, donde hoy están Reid 0–7, Garrity y Hulek (D2). Se bajó de Springer a la biblioteca el 11 de diciembre (acceso abierto, CC BY-NC 4.0). Falta registrarlo y extraer el texto.
  - Nerode–Greenberg no entra: no tiene versión libre y legal.

### Dudas abiertas, sin subetapa

Cada una se decide leyendo el libro o mirando las cifras; ninguna subetapa las tiene asignadas.

**El cálculo**
- [ ] El mínimo elige la forma de una materia por la meta, no por el costo: «todo» de Álgebra elige Aluffi VII, y con Artin 2 en la meta bajaría 44 h. Cambiarlo movería muchas cifras (E1a, duda 1).
- [ ] Dos clases de casos del repaso siguen bajando el aconsejado, y `monotonia.js` las acepta con tope. En una, un paso anterior completa una forma y vuelve repaso otra leída en parte: son 4 casos, de 8 a 45 h (E1a, duda 1).
- [ ] Hall 11.x e Iwaniec–Kowalski 25 podrían pedir `e:formas-diferenciales` y `e:fourier` en vez de una de sus formas. Hoy da lo mismo, por el repaso (E1a, pedido 5).
- [ ] El aviso de 4 a 15 h (A5) reconoce lo declarado solo por el título o el nombre corto, y eso es frágil. Se podría exigir el `incluye` desde 4 h (E1a, duda 3).

**Aristas y contratos**
- [ ] Jech pide la lógica como `usa` por la apertura del cap. 12, que el sitio no lee; los caps. 17–21 sí usan esas técnicas. Podría pasar a `conviene` (E1d, duda 1).
- [ ] Bump tiene vacías las dos listas de `supone`: lo único que supone lo que lee el sitio es un teorema que el libro enuncia, el de la función inversa. Podría ir el cálculo en ℝⁿ en `conviene` (E1d, duda 2).
- [ ] Brin–Stuck lleva la medida en `conviene` y no en `usa`, porque el §4.1 la repasa, igual que en Durrett (E1d, duda 3).
- [ ] Las citas del contrato de Munkres son de la traducción castellana, y `check/contratos.py` no las puede verificar: son 2, «en otra edición» (E1d, duda 4).
- [ ] Durrett 1 → probabilidad de grado quedó `puntual` y no `opt`. Las cifras son iguales (E1d, duda 5).
- [ ] `diestel:11` pide la probabilidad elemental como fuerte. Si el cap. 11 usa solo definiciones, sería `madurez` o `puntual`; no se releyó. `check/contratos.py` avisa de Diestel: 576 h de aconsejado contra 181 de mínimo (E1d, §9.3).
- [ ] Cálculo en ℝⁿ → Álgebra multilineal y determinantes (Axler 9). Terrell 11–13 usa determinantes de forma sostenida, pero quizás no Axler 9 entero. Es la arista que hay que releer si se quiere bajar el mínimo de todo lo que usa el cálculo en ℝⁿ (E1d, §9.2).
- [ ] Weibel §10.9 → Hatcher 4.1 quedó puntual, porque la definición 10.9.4 y Whitehead son citas. Si la sección se lee en serio, sería fuerte (E1b, duda 1).
- [ ] Lee, *Smooth Manifolds* 7–8 pide la lectura de grupos y acciones (Artin 2 y 6–7), pero usa solo lo de Artin 2. Un tramo de Artin 2 resolvería la granularidad (E1c).
- [ ] Lee, *Complex Manifolds* baja 98 h (1.719 → 1.621) por el cambio en Lee, *Smooth Manifolds* 17–18. Es coherente, pero conviene mirarlo (E1c).
- [ ] Los títulos de las dos lecturas de Galois: «Teoría de Galois» (`galois-stewart`) y «Teoría de Galois, versión compacta» (`galois-artin`) (E1b, duda 7).

**Libros**
- [ ] Álgebra lineal queda sin soluciones en castellano. Castellet no las trae, y Rojo II sí las traía. Hernández, Vázquez y Zurro no entró porque pone los determinantes primero, y sus soluciones son numéricas. ¿Sumarlo igual, como práctica? (E1e, duda 1).
- [ ] Hammack:
  - está en inglés: no hay candidato en castellano a la altura, y el castellano lo da Krick;
  - va en tres tramos, sin los caps. 3 y 13; un solo tramo serían 73 páginas más;
  - lleva `ed_posterior` aunque no es libro destino.

  (E1e, dudas 2–4.)


### En pausa

- [ ] **Los ejercicios elegidos por tramo (`ej`).** Se pausaron el 10 de diciembre: llevan mucho tiempo y todavía no hacen falta. Hoy los tienen 262 de 505 tramos. Faltan:
  - en 9 tramos de P1: 3 de Tent–Ziegler, 4 de Kunen y 2 de Neukirch. Los otros 17 tramos de P1 sin `ej` son de libros o capítulos sin ejercicios: Edwards, Davenport y Brezis 7, 9 y 10;
  - en el resto de P2: 217 de sus 276 tramos.
- [ ] **«Dónde se prueba»** para los problemas sin solución:
  - en Módulos y Representaciones (etapa 5 del plan de acción);
  - en P1 fuera del núcleo, unos 290, de Brezis, Evans, Durrett, Neukirch, Shafarevich, Lee (*Riemannian Manifolds*) y otros;
  - en P2, unos 485, casi todos de la Part III de Cambridge.

  Pausado el mismo día. Las cifras son de la nota de traspaso del 10 de diciembre, en `reports/`.
- [ ] **Los problemas de la UNAM:**
  - los que no tienen «dónde se prueba», 36 en la etapa G;
  - la pasada por sus exámenes de Análisis Funcional y de EDP, para los tramos de Brezis y Evans con menos de 3 problemas.

  Su sitio no respondió el 6 y el 7 de diciembre. La copia del archivo web serviría, si se autoriza ese sitio en el navegador.
- [ ] **La calibración en «Comprobá»:** seguro, dudoso o no salió, y al contrastar, si estaba bien. Es una clave nueva en el progreso, y va después de lo anterior, para que haya contra qué comparar.
- [ ] **La versión en inglés,** última de todo: después de recorrer la ruta de Medida, cuando el producto esté maduro (decisión tuya, 7 de diciembre).

### Pendientes viejos que siguen abiertos

Se comprobaron contra el código, los datos y DECISIONES-V3 el 12 de diciembre. Ninguno tiene subetapa.

- [ ] **Las 13 direcciones de la UNAM sin copia en el archivo web:** los exámenes de 2026 y Topología General 2024-2.
  - Hay que volver a probarlas. Si el servidor vuelve, también regresan a la dirección oficial las 31 que hoy apuntan al archivo web (etapa C).
  - El plan las daba al paso 0 de la integración de E1 (H3), y no se hizo.
- [ ] **Teoría geométrica de grupos,** con Löh, *Geometric Group Theory: An Introduction*, o Farb–Margalit, *A Primer on Mapping Class Groups*. Falta conseguir los libros: no están en la biblioteca (revisado el 12 de diciembre).
  - Viene del 5 de diciembre, al armar Baja dimensión.
  - `progtool/areas.json` la marca como plan guardado en esta hoja, y la página del área lo dice.
- [ ] **El año de los libros que ya tenían edición** cuando se cargaron las ediciones (fase 2, 4 de diciembre). Hoy siguen 55 libros con `ed` y sin `anio`.
- [ ] **Confirmar si son libres y legales Cannas da Silva, Moschovakis y Durrett** (fase 2, 4 de diciembre). La página del autor tiene el texto sin decir que se permita bajarlo, o no respondió. Hoy ninguno tiene `libre`. Judson y Blitzstein–Hwang se confirmaron el 10 de diciembre.
- [ ] **Estadísticas sin cookies,** opcionales. Hace falta elegir un servicio y crear una cuenta: es decisión tuya.
- [ ] **«La traba y el asombro»** (`reports/la-traba-y-el-asombro.md`, 7 de diciembre, para considerar sin apuro). Explica qué dice la investigación sobre aprender matemática difícil por cuenta propia, y es «el porqué» de los consejos de «Cómo estudiar». Falta decidir tres cosas:
  - **dónde va:** mejor en una sección «Escritos», enlazada desde «Cómo estudiar» y desde «Más»;
  - **qué hay que verificar:** cada afirmación de investigación y cada cita (Thurston, Grothendieck, Wiles, Mirzakhani, Tao, Pólya), con las citas cortas;
  - **la autoría,** que es decisión tuya. Se recomendó una línea en «Acerca de» sobre cómo se hizo el sitio con asistentes de IA, y una firma en el escrito.

  Quién hace el sitio quedó fuera de «Acerca de» hasta difundirlo (6 de diciembre).
- [ ] **Opcionales del análisis de madurez** (7 de diciembre):
  - los libros de problemas resueltos en castellano de Bujalance–Tarrés y de Hernando Boto, que primero necesitan texto;
  - un artículo y una nota expositiva para cerrar cada ruta de P2, que hoy es cada destino de especialidad.

  Gelbaum–Olmsted y Steen–Seebach pasaron a E3.
- [ ] **El mapa de retorno.** El diseño lo deja para después, porque depende de completar `por`: al planear la etapa E lo tenían 725 de 2.663 requisitos (plan, «Fuera de la etapa E»).

## Decisiones vigentes

Son las reglas que siguen guiando el trabajo. El modelo está en DECISIONES-V3.md: los requisitos, sus tipos, las equivalencias, los dos costos, el repaso, las materias, los destinos, los planes y los contratos. Las §§1–13 son del modelo v3, y las §§14–18, del v4.

- **No se quita contenido.** Lo que sobra pasa a madurez, consulta, opcional o repaso, con su página. En la etapa E, ninguna pieza sale de ninguna lista, y cada integración lo comprueba contra su línea de base (DECISIONES-V3, §18).
- **Sin retrocompatibilidad** (10 de diciembre). Nadie usa el sistema todavía, así que las claves y el progreso guardado pueden cambiar sin tabla de traducción.
- **Cada arista dudosa se decide leyendo el libro,** con la página en su `por`. Lo que un libro dice suponer va en su contrato, con la cita verificada.
- **Cómo se trabaja una subetapa** (plan de la etapa E, §2):
  - va en una rama propia;
  - tiene a lo sumo cuatro trabajos en paralelo, cada uno en su worktree y dueño de sus archivos;
  - los archivos compartidos los toca solo el dueño que nombra la subetapa, o si no el integrador. Son `destinos.json`, `planes.json`, `base.json`, `referencia.json`, `examenes.json`, `areas.json` y las materias que ya existen;
  - los trabajos de libros dejan un «alta» en `reports/etapa-e/altas/<libro>.json`;
  - nadie commitea `site/data/` ni `.build/`: los regenera el integrador.
- **Publicar** (push a `main`, GitHub Pages y el artifact) pide tu visto bueno, después de aprobar los textos nuevos.
- **Dónde van los tramos** (plan, §7):
  - los de un libro sin ruta, en `progtool/tramos/<libro>.json`;
  - los de un libro con ruta, en su ruta. Por ejemplo, Hatcher §§3.G y 3.H van en Topología algebraica, y Shafarevich 7–9, en Geometría algebraica.
- **Los textos** son neutros e impersonales, sin voseo, con «solo» sin tilde; la interfaz de la página tutea. Al describir el contenido no nombran Drive, PDF, copias, escaneos ni OCR, y `check/estilo.py` lo controla.
- **Los problemas de «Comprobá»** salen solo de exámenes escritos y numerados, con la Part III de Cambridge primero. No entran preguntas orales ni los generales de Princeton.
- **`progtool/para_conseguir.py --fix` no se corre** (E1e). Marcaría como vieja la cita de Spivak, vol. 5, porque compara el título sin el volumen, y la biblioteca tiene solo el vol. 1.
- **Las fuentes tipográficas** siguen en Google Fonts por ahora (6 de diciembre). Si se retoma, hay que bajar los archivos, que tienen licencia OFL.
- **Para quién** (4 de diciembre): por ahora el sitio es de uso personal, y se da a conocer después de usarlo para estudiar.
- **Licencia** (6 de diciembre): MIT para el código y CC BY-SA 4.0 para los textos.

## Historial

### Modelo v4: el rediseño de arriba hacia abajo (10 al 12 de diciembre)

Se decidió el 10 de diciembre («Sí, etapa A»), sobre el diseño de `reports/Diseño del modelo v4 ambicioso.md`. Su catálogo está en `reports/v4a-catalogo.json`, y sus scripts, en `reports/v4a-scripts/`. El diseño conservador (`reports/Diseño del modelo v4.md`) quedó como comparación.

Se construye por etapas que se publican por separado, y después de cada una se puede parar con algo que ya sirve:
- A, los requisitos que dicen por qué;
- B, las piezas que encajan;
- C, el mapa de materias;
- D, los destinos y los planes;
- E, lo que se agrega sobre el modelo.

Cada etapa tiene su línea de base y su informe en `reports/etapa-<x>/`.

#### Etapa A · Requisitos que dicen por qué

Hecha y publicada el 10 de diciembre (DECISIONES-V3, §14).

- **Decisiones para la etapa A,** de la sección 11 del diseño:
  - cada requisito tiene un tipo además de su peso. `usa` entra en el mínimo; `madurez`, solo en el aconsejado; y lo que «solo se consulta» no entra en ningún costo, como Aluffi y Weibel en Vakil, §0.3.2;
  - hay dos costos: el mínimo es la cifra principal, con el aconsejado al lado;
  - las sugerencias quedan fuera de todo costo: las primeras vueltas, como Pinter, y los destinos que conviene hacer antes, como Shafarevich antes de Vakil;
  - nada sale de las rutas.
- **Hecho:**
  - las cinco aristas dudosas, releídas en los libros;
  - 2.533 requisitos con tipo, 69 de madurez y 6 de consulta, cada uno con su `por`;
  - 8 equivalencias, en `progtool/equivalencias.json`;
  - el mínimo y el aconsejado en el generador y en la página;
  - `check/tipos.py`.
- **Cifras:** línea de base en `470e2db`; de 1.386 rangos, ninguno cambió.

#### Etapa B · Piezas que encajan

Hecha y publicada el 10 de diciembre («si, continua»; §15).

- **Decisiones para la etapa B:**
  - no se conserva el progreso guardado, porque nadie usa el sistema. La sección 8.3 del diseño queda sin efecto, y se retira la migración del progreso viejo;
  - Vakil 22–29 entra en la meta de Esquemas, que pasa a ser *The Rising Sea*, caps. 1–29. La dualidad de Serre que citan los caps. 18–20 se prueba en el 29, y los exámenes piden lo de Hartshorne III;
  - Folland 1.4–1.5 pasa a obligatoria en Medida e integración y en la ruta Medida: la piden UCLA, Stanford y la UNAM, y *MIRA* no la hace;
  - Folland 9.3 va con las distribuciones;
  - lo que el diseño llama repaso sigue en las listas, marcado.
- **Hecho:**
  - cuatro fusiones y seis recortes, con los bordes verificados en el texto;
  - `e:debiles` y los requisitos reapuntados a una equivalencia (las 17 reglas `reapunta`);
  - Aluffi VII, como alternativa de Galois;
  - Folland 1.4–1.5 (13 h), Folland 9.3 (10 h) y Vakil 22–29, en siete tramos (143 h, 14 problemas);
  - `lee_tramos` se quedó: lo usa la lectura de los enunciados de cuerpos de clases.
- **Cifras:** línea de base en `e06889a`; de 1.398 rangos cambiaron 82, todos explicados.

#### Etapa C · El mapa de materias

Hecha y publicada el 11 de diciembre («Sí, etapa C»; §16).

- **Decisiones para la etapa C:**
  - una materia por temario, como único contenedor: cada pieza está en exactamente una, con su papel (camino, alternativa, primera vuelta, opcional o repaso);
  - el nivel se calcula de `progtool/examenes.json`, con el umbral de 2,5 de 5 calificaciones generales;
  - el temario y «al terminar» se escriben a mano;
  - el papel de repaso es para Munkres 1, Durrett 1, Ahlfors 1–3.1 y las páginas de tom Dieck;
  - cada materia dice «con qué corregirte»;
  - el examen pasa a ser un destino, con simulacro.
- **Hecho:**
  - 105 materias: Fulton–Harris se partió en dos, y Distribuciones y Sobolev L² quedó aparte de Fourier. Son 20 de calificación, 34 de área, 12 de grado y 39 de especialidad;
  - 54 temas que los exámenes piden fuera del camino (`fuera`): 41 con pieza y 13 sin pieza, que van a E2;
  - el catálogo, la ficha, el examen y el simulacro;
  - `check/materias.py`, que reemplaza a `casas.py` y `ciclos.py`, y `check/examenes.py`.
- **Un fallo que venía de la etapa A:** el repaso cumplía requisitos, y el mínimo podía no ser cerrado. Ahora el generador falla si no lo es.
- **Los exámenes de la UNAM** de 2024 y 2025 apuntan a su copia del archivo web: desde diciembre, el servidor del posgrado da error 500 en todo lo subido después de octubre de 2023. Las 13 direcciones sin copia están en «Pendientes viejos».
- **Cifras:** línea de base en `a33827f`.

#### Etapa D · Destinos y planes

Hecha y publicada el 11 de diciembre (§17).

- **Para la etapa D** se decidió:
  - el recorrido por libros enteros en «Mi plan», con las dos cifras y lo repetido como repaso (10 de diciembre);
  - que las rutas dejaran de ser la unidad principal (11 de diciembre: «sí, hagamos ese cambio, pero pensemos bien en cuáles serán esos planes»). Las 36 eran una herencia de la estructura vieja: cuatro eran en realidad una materia, varios libros se repetían en dos o tres rutas y varias juntaban destinos independientes;
  - la unidad pasó a ser el destino: un libro de posgrado, un bloque del examen o una materia;
  - los planes sugeridos encadenan destinos con un motivo. Su cantidad salió de los criterios y de la evidencia, y la lista se aprobó antes de construirlos.
- **Hecho:**
  - **los contratos de entrada** de los 46 libros meta, con `check/contratos.py`. Trajeron 28 requisitos nuevos o cambiados. Por ejemplo, el mínimo de Variable compleja pasó de 207 a 305 h, y el de Análisis armónico, de 561 a 758 h;
  - **la relectura de 124 aristas** que los contradecían: el mínimo baja donde el libro desarrolla lo que pedía, y el aconsejado casi no cambia;
  - **42 planes sugeridos,** en `progtool/planes.json`, con `check/planes.py`;
  - **la página:** la portada pregunta «¿Adónde querés llegar?»; `#destinos` y `#planes`; «Mi plan» por destinos, con planes guardados, la copia con aviso, «uno de», «en paralelo», paradas y «libros enteros». Tu plan da 2.366 / 2.652 h, más 132 h de Pinter;
  - **los 719 textos de las rutas,** copiados a su destino, plan o materia; `#ruta/…` lleva al lugar nuevo.
- **Al cerrar** se borraron la página de las rutas, el mapa de dependencias, las cuentas de «Mi plan» por rutas y `progtool/pendientes.json`.

#### Etapa E1 · Cifras honestas

Hecha el 11 y el 12 de diciembre, y publicada el 12 (§18). Corrige el cálculo y relee contra el texto las aristas que la D dejó anotadas, sin libros nuevos y sin que ninguna pieza salga de ninguna lista. La hicieron cinco trabajos en paralelo y una integración, en la rama `v4e1`.

- **E1a, el motor:**
  - el comienzo del camino de una materia como requisito (`{"m", "hasta"}`);
  - las equivalencias entre materias distintas, de menos a más: las formas diferenciales y el Fourier, que eran arrastres declarados de 135 y 116 h;
  - el aconsejado, comprobado con el mínimo presente;
  - los tramos opcionales ya no suman al destino de su libro;
  - la monotonía del repaso, probada con `monotonia.js`;
  - la madurez de pieza en pieza, como la definió la etapa A;
  - el aviso de 4 a 15 h;
  - «todo» del examen, en dos partes.
- **E1b, álgebra y números:**
  - Galois se partió en `cuerpos-artin` y `galois-artin`, y nueve requisitos piden solo los cuerpos. Por ejemplo, Shafarevich supone las extensiones, «but not Galois theory» (p. viii);
  - Matsumura y su apéndice B: pasa de 770 / 799 a 530 / 730 h;
  - Diamond–Shurman 7 consulta Shafarevich 3.1–3.4: pasa de 1.798 / 2.683 a 1.609 / 2.263 h;
  - Weibel §10.9 queda aparte y opcional;
  - Iwaniec–Kowalski §§5.13–5.14 quedan como consulta.
- **E1c, análisis y topología:**
  - Milnor–Stasheff §§4–16 piden la cohomología como fuerte. Hasta §§15–16, el mínimo pasa de 190 a 743 h;
  - Variable compleja básica pasa de 347 / 347 a 144 / 361 h, y con ella el mínimo de Grafakos pasa de 758 a 608 h;
  - se releyeron las aristas de Lee, *Smooth Manifolds* 7–8 y 17–18, Lickorish, Diestel y Pascucci.
- **E1d, los contratos y la casa de los tramos:**
  - `supone` parcial en Brin–Stuck, Jech y Bump, y `en_orden` inferido;
  - Munkres, leído en la traducción castellana;
  - Durrett, sin la probabilidad de grado: su aconsejado pasa de 1.080 a 934 h;
  - `progtool/tramos/<libro>.json` y `progtool/nuevo_destino.py`, probados con un libro temporal y hoy vacíos;
  - el aviso de las paradas desproporcionadas.
- **E1e, los libros que reemplazan a Rojo** (decisión tuya del 11 de diciembre: las copias de Rojo, *Álgebra I* y *II*, son las únicas, y están incompletas):
  - Hammack, *Book of Proof*, entra en Lenguaje y demostración;
  - Castellet–Llerena IV–V entra en Álgebra lineal I;
  - la lista para conseguir acepta `libro` y `no_se_consigue`. Revuz–Yor sale de la lista, y Pablos Romo pasa a «Por ahora no se consiguen».
- **La integración:**
  - Marcus, como Ireland–Rosen, no pide Galois para cuerpos abstractos, que queda como ayuda optativa;
  - los `incluye` y los textos de `planes.json`, y el contrato de Milnor–Stasheff;
  - quedaron como estaban, por decisión de la integración: los textos de `galois-artin` en la ficha de Shafarevich, Iwaniec–Kowalski sin Galois en el mínimo, Neukirch I.1–I.3 y Tent–Ziegler 3 pidiendo la materia entera, y la cadena vieja de `lecturas_retiradas.json`.
- **Cifras:**
  - cambian 712, de 23 destinos, 32 planes y 39 materias, todas explicadas;
  - tu plan no cambia;
  - lo común del examen sigue en 2.106 / 2.133 h;
  - «todo» pasa de 6.051 / 6.561 a 5.839 / 6.087 h: 5.008 / 5.142 en sus materias y 831 / 945 fuera de ellas.
- **Verificación:** los chequeos en 0, las 158 pruebas de la página y 206 vistas en el navegador.
- **Dónde está:** línea de base en `eeda9eb`; informes en `reports/etapa-e/`.

### Plan de acción del 10 de diciembre: bibliografía y estructura

Sale del análisis de cinco informes del 7 y el 8 de diciembre:
- dos sobre la bibliografía de referencia;
- dos sobre cómo se arman las rutas;
- uno que proponía un «modelo v3.1».

Los veredictos están en `reports/`. **El diagnóstico:** los informes acertaban en lo grande, pero varios remedios estaban equivocados y no justificaban un refactor grande. Lo urgente era la calidad de los datos:
- faltaban requisitos entre los libros de algunas rutas;
- la base dependía de piezas que vivían en rutas, y no lo mostraba;
- la tabla de referencia estaba desfasada.

**Decisiones** (10 de diciembre, «sigamos tus recomendaciones»):
- Masullo sale de las rutas;
- la medida en ℝⁿ pasa a obligatoria en Medida;
- do Carmo y Munkres pasan a opcionales en Diferencial;
- una equivalencia cumplida cuenta para requisitos y costos, sin tildar sola la unidad;
- Variedades, Banach–Hilbert y la doble lectura de Sobolev se postergan hasta medir lo que piden los exámenes;
- las soluciones oficiales en línea cuentan (`soluciones_url`);
- la tabla de referencia lleva claves de libro, un chequeo y una columna «En castellano»;
- las dos metas, el examen y los libros de posgrado, se explican con texto.

**Lo hecho, por etapa:**

- **Etapa 0 · Integrar lo pausado** (10 de diciembre, `3ef0472`):
  - las ramas de ejercicios de P1, con 135 tramos. Los tramos P1 con ejercicios pasan de 34 a 152 de 178;
  - las horas de P1 con canal para comprobar bajan de 48,8 % a 47,0 %, que es la cifra real;
  - los errores de datos que anotaron esas ramas: siete `mid_force`, seis citas y los títulos de tres índices.
- **Etapa 1 · Cambios baratos:**
  - Masullo, fuera;
  - Bass, Judson y Blitzstein–Hwang, marcados libres, con la página de cada autor leída;
  - la teoría espectral, antes de las EDP en Funcional;
  - el paso repetido de Variable compleja, fuera;
  - las horas que cada ruta trae de otras;
  - el costo real de cada materia, con lo que pide fuera. Lo que faltaba del núcleo en tu plan pasó a 1.267 h, no 585;
  - las marcas calculadas «acá queda completa la materia X», 29 en 15 rutas.
- **Etapa 2 · Datos leídos en los libros:**
  - do Carmo y Munkres pasan a rampas puntuales y opcionales en Diferencial, releyendo los pasajes de Lee: −326 h en cuatro rutas;
  - la medida en ℝⁿ, obligatoria en Medida: +27 h;
  - `check/aristas.py`, con 128 requisitos nuevos entre libros de una misma ruta, 5 de ellos fuertes. Formas modulares pasa de 2.675 a 2.769 h;
  - Galois pide la materia en sus 29 requisitos fuertes (DECISIONES-V3, §13).
- **Etapa 3 · Bibliografía de referencia:**
  - `progtool/referencia.json`, sincronizada con las lecturas, pasa de 38 a 44 filas, con claves de libro, materias, notas, la columna «En castellano» y `check/referencia.py`;
  - `soluciones_url`: Blitzstein–Hwang pasa a «seleccionadas»;
  - las dos metas, explicadas en la base, «Por dónde empezar», «Acerca de» y «Cómo estudiar»;
  - por qué Lógica lee Kunen en la edición de 1980: pide solo ordinales y cardinales y apunta a MA + ¬CH. La de 2011 supone un curso de lógica de posgrado.
- **Etapa 4 · Equivalencias entre lecturas:** pasó a la etapa A, que las hizo.
- **Etapa 5:** lo que quedaba está en «Pendientes».
  - Los ejercicios y «dónde se prueba» están en pausa.
  - Los problemas de Grupo fundamental, Topología general y Álgebra lineal pasaron a E3.
  - La prolijidad pasó a E5.
  - Cargar `piden` quedó superado (ver abajo).

### Fases 0 a 4 y lo anterior (hasta el 7 de diciembre)

Es el plan de la revisión del 4 de diciembre, que está en el informe «Revisión y refactor», en `reports/`. Lo alimentan cuatro informes: «Feedback sobre estudio-matematica», «Areas y rutas de la matematica pura de posgrado», «Mejoras para la web» y «La puerta de entrada».

- **Antes del refactor:**
  - las rutas Formas modulares, Clases características y Simpléctica (`caa6554`);
  - la lista de libros para conseguir, que se actualiza sola (`LIBROS-PARA-CONSEGUIR.md`, `progtool/para_conseguir.py`);
  - las notas de cada tramo, en la página.
- **Decisiones del 4 al 6 de diciembre:**
  - las fases 0 y 1 van antes de cualquier ruta nueva;
  - las lecturas principales de Geometría algebraica, sin Pablos Romo (decisión tuya: «los tres, el principal el que recomiendas»). Son *LADR* 9 con Roman 11 y 14; Atiyah–Macdonald 1–3 y 5–7; y Atiyah–Macdonald 8–11 con Matsumura, §§25–26. Pablos Romo queda como alternativa, y las tres unidades tienen texto disponible;
  - las etapas se llaman «grado avanzado», «nivel de examen de calificación» y «especialidad»;
  - el sitio es de uso personal por ahora, y lo público va al final;
  - la licencia y las fuentes tipográficas (ver «Decisiones vigentes»).
- **Fase 0 · Cimientos.** Sin cambios de contenido, para que todo se regenere y se verifique desde el repositorio:
  - `progtool/rangos.py`, con 772 rangos;
  - la plantilla de lectores y `progtool/nueva_ruta.py`;
  - las rutas de `progtool/programs/` como única fuente;
  - los índices de libros como datos: 131 archivos en `progtool/libros/`;
  - los chequeos, con código de error;
  - el flujo de GitHub que regenera, comprueba y publica;
  - arreglos rápidos de la web: el contraste, el foco visible y las cifras del encabezado.
- **Fase 1 · Modelo de datos** ([DISENO-MODELO-DE-DATOS.md](DISENO-MODELO-DE-DATOS.md), 4 de diciembre):
  - identificadores estables, con `check/ids.py`;
  - el catálogo único de 85 lecturas, con las 14 compartidas reconciliadas ([RECONCILIACION-LECTURAS.md](RECONCILIACION-LECTURAS.md));
  - el peso de cada referencia: 283 fuertes, 837 puntuales y 24 opcionales. De 405 revisadas a mano cambiaron 162, y puede quedar una veintena mal puesta. Solo lo fuerte trae el tramo y los anteriores;
  - la etapa de cada tramo (G, P1 o P2);
  - la ubicación estructurada y la edición;
  - la exigencia de cada libro (41 guiados, 68 estándar y 19 densos) y sus soluciones ([EXIGENCIA-Y-SOLUCIONES.md](EXIGENCIA-Y-SOLUCIONES.md));
  - las rutas de entrada;
  - la salida del generador, partida;
  - el progreso v2, con fechas y tres estados.
- **Fase 2 · La web** (4 y 5 de diciembre). Lo que era de las rutas lo reemplazó después la etapa D.
  - «Mi plan» y el recorrido por bloques;
  - la base de posgrado, con sus materias, previas, alternativas y «la cubrió mi carrera»;
  - en tarjetas y rutas, la etapa, el costo, la exigencia, el arranque y el tiempo estimado (2,5, 1,5 o 1 página por hora, según la exigencia), y el ritmo real;
  - ocho áreas, con su ficha, y los filtros;
  - el mapa, con modo foco y «¿Qué me falta?»;
  - el buscador, el resumen por defecto, el glosario, los enlaces directos y el asistente de tres preguntas;
  - las notas, los tres estados, «Comprobá» generado y el protocolo de autocorrección;
  - la unidad 0, recomendada;
  - la marca libre y legal, las páginas impresas (118 libros) y la edición de cada libro (115 de 128);
  - `aria-live`, y cada unidad armada al abrirla;
  - la revisión de la base frente a exámenes reales (decisiones 1 a 10, 5 de diciembre). Entre otras cosas, Representaciones pasa al núcleo y se arma Distribuciones, Sobolev y EDP;
  - los recorridos sugeridos del núcleo.
- **Fase 3 · Contenido** (4 al 7 de diciembre):
  - un paso por tramo en las diez rutas originales, y los 14 tramos largos, partidos;
  - los apuntes del DM de la UBA en castellano, como complementos: 17 fascículos en 25 lecturas;
  - quince libros conseguidos y registrados, con 55 lecturas al lado con páginas;
  - los caps. 6–12 de Edwards, releídos con el libro completo;
  - «Comprobá», con problemas de exámenes escritos de UCLA, Berkeley, la UBA y la UNAM: 1.222 problemas distintos al 7 de diciembre;
  - los huecos de la base que mostraron los exámenes: Atiyah–Macdonald 4, Leinster 1–2 y 4, Evans 3.1–3.6, y los anillos no conmutativos con Lam;
  - la rampa de Pinter en Álgebra, y Leary–Kristiansen en Lógica;
  - lecturas al lado en los saltos de exigencia (`check/saltos.py`), y el control de entrada antes de cada meta densa;
  - tramos tan completos como las unidades;
  - Stein–Shakarchi III, junto a Folland;
  - puentes en Teoría descriptiva, Superficies y Clases características, y «Antes de empezar» en cada ruta y cada pieza;
  - la ruta Riemann pasa a llamarse «Teoría analítica de números», con el mismo id, `riemann`;
  - Vakil, en la edición de Princeton de 2025, con 22 tramos reescritos.
- **Rutas nuevas** (5 y 6 de diciembre):
  - diez rutas, cada una con su meta leída en el texto: Baja dimensión, Álgebra conmutativa, Álgebra homológica, Cuerpos de clases, Homotopía, Medida geométrica, EDP no lineales, Esquemas, Cardinales grandes y Combinatoria probabilística;
  - 15 libros más registrados, con 83 lecturas al lado en 17 rutas;
  - Jech y Hinman, analizados. Jech dio la ruta Cardinales grandes. Hinman no necesitó ruta: su aporte quedó en «Después de».
- **Antes de publicar** (4 al 6 de diciembre):
  - la licencia y «Acerca de»;
  - «Para quién», con las cuatro barreras, y «Antes de empezar»;
  - «Reportar un error» y la imagen para compartir;
  - la descripción divulgativa de cada ruta;
  - la portada nueva, ya como Orbis Mathematicus;
  - la revisión del código: 16 errores corregidos, y después la limpieza;
  - los textos, sin voseo y sin hablarle al autor.
- **Fase 4 · Modelo v3** (6 y 7 de diciembre; [DISENO-MODELO-V3.md](DISENO-MODELO-V3.md) y DECISIONES-V3, §§1–12). Separa la lectura, su casa y el orden de cada ruta, con los requisitos por pieza, las materias como casa de los fundamentos y enlaces simbólicos.
  - Se hizo en seis pasos, con cada cifra explicada contra la línea de base ([linea-base/](linea-base/README.md)): preparación, línea de base, decisiones, migración, generador y chequeos, página y documentación.
  - Después vinieron el requisito a una materia (§12), Lee, *Riemannian Manifolds*, en su 2ª ed., y Hall, en su 2ª ed., en Grupos de Lie.
  - También el guardado al cerrar y el rendimiento al marcar (en `#ruta/mira`, de 80 a 18 ms).
  - Las fuentes de la página pasaron a `site/src/`, con pruebas unitarias.
  - Se arreglaron los índices de libros, con `check/libros.py`, y los textos que marcaba el chequeo de estilo.
  - Se sumaron contraejemplos y bisagras en el núcleo.
  - Las mejoras F7, F9 y F10: los avisos de red, el código muerto, la accesibilidad y el tema.
- **El análisis de los informes de madurez y didáctica** (7 de diciembre). El criterio: primero poder comprobar lo resuelto, después la madurez y la autocorrección, y lo cosmético al final.
  - libros con soluciones donde faltaban;
  - «Comprobá» en todas las rutas y en los tramos de la meta: 1.334 problemas, 183 con solución y 157 con «dónde se prueba»;
  - ejercicios por tramo en el núcleo de P1 y G, en la etapa G y en seis metas de P2 con soluciones;
  - «dónde se prueba» en las materias del núcleo;
  - la práctica mezclada por bloque, en la base;
  - los textos, sin nombrar la copia de un libro.
  - **Las cifras** de `python3 progtool/indicador.py`: entre `b5dc1bb` y el 7 de diciembre, las horas con algún canal para comprobar pasaron de 40,5 % a 61,3 % en las lecturas, de 14,6 % a 20,4 % en G, de 13,9 % a 48,8 % en P1 y de 22,4 % a 41,3 % en P2.
- **Revisión global** (6 de diciembre, con [CHEQUEOS.md](CHEQUEOS.md)):
  - los chequeos en 0;
  - las 36 rutas y todas las vistas, sin errores en escritorio y a 375 px;
  - el estilo y los 269 enlaces;
  - conteos coherentes: 36 rutas, 99 lecturas, 491 tramos y 190 libros.

### Descartado o superado, con motivo

**Superado por el modelo v4**
- **`equivale` solo para dos lecturas** (etapa 4 del plan de acción): la etapa A hizo esas dos equivalencias y seis más.
- **Cargar `piden` en las materias,** para decidir Variedades, Banach–Hilbert y la doble lectura de Sobolev (etapa 5 del plan de acción). La etapa C mide en `progtool/examenes.json` lo que toman los exámenes y calcula el nivel:
  - Variedades y Banach–Hilbert quedaron de calificación;
  - Sobolev quedó de área, y sus dos lecturas son la equivalencia `e:sobolev` (Evans 5–6 o Brezis 8–9).
- **Las rutas como unidad principal,** con «Mi plan» por rutas, el turno «Núcleo de la base», el mapa de dependencias y las rutas pendientes (`progtool/pendientes.json`). En la etapa D los reemplazaron los destinos, los planes y «Mi plan» por destinos. Lo pendiente vive en esta hoja.
- **La migración del progreso guardado:** las tablas de `progtool/renombres/`, `applyRenames` y la versión 1. Se retiró en la etapa B, porque nadie usa el sistema.
- **Las alternativas con páginas por tramo** (fase 3): en el modelo v4 las alternativas son de la materia («vale igual») y de los pasos de los planes («uno de», E7).

**Libros**
- **Nerode–Greenberg:** no tiene versión libre y legal (11 de diciembre).
- **Rojo, *Álgebra I* y *II*:** las únicas copias están incompletas, y las reemplazan Hammack y Castellet–Llerena (E1e).
- **Los otros candidatos para reemplazar a Rojo:** López Mateos, Solow, Friedberg–Insel–Spence en castellano, y Hernández, Vázquez y Zurro. Se descartaron por el temario, por no tener texto o por poner los determinantes primero (DECISIONES-V3, §18).
- **Revuz–Yor, en la lista para conseguir:** la copia es la única, y el libro sigue como destino entero, con Le Gall para lo que falta (11 de diciembre).
- **Masullo:** es un borrador sin revisión que su autor pide no hacer circular (10 de diciembre).

**Del plan de acción del 10 de diciembre**
- **Partir Funcional o Diferencial en dos rutas:** las marcas «acá queda completa la materia X» resolvían lo mismo.
- **Pasar en masa los requisitos a una materia:** inflaba costos (Variable compleja básica, de +133 a +301 h en 12 rutas) y formaba ciclos. Se hizo solo con Galois.
- **Hacer obligatorias en Medida las medidas de Radon de Folland:** sumaban entre 138 y 165 h, y contradecían tu plan, que pone Folland después de Lee 2–4.
- **«Paradas» escritas a mano y cambiar el orden de `pasos()`:** alcanzaban las marcas calculadas.
- **El «modelo v3.1» como plan:** de sus seis equivalencias, solo dos servían y dos formaban ciclos.
- **Un campo `examen` en la tabla de referencia:** las materias salen de otra fuente, y las dos metas se explican con texto.
- **Cambiar referencias o sumar libros sin registrar.** Las referencias eran Topología general, Lógica, Martingalas y Cálculo en ℝⁿ. Hammack entró después, en E1e, para reemplazar a Rojo.
- **Respaldar la columna «En muchos programas»:** ya se presenta como orientación.

**Del análisis de los informes de madurez** (7 de diciembre)
- **Releer cada materia en un clásico:** costaba entre 460 y 690 h, sin un resultado nuevo.
- **Los «linajes» en «Acerca de»:** es cosmético.
- **Libros sin soluciones como banco de problemas** (Rudin, Conway, Ahlfors): dan dificultad sin forma de comprobar.
- **Plegar el tema en «Comprobá»:** el tramo ya lo dice.

**Otros**
- **Partir los cuatro tramos de 61 a 63 páginas** (Brezis 8 y 9, Durrett 2 y Shafarevich t. 2, cap. 6): darían pasos de unas 30.
- **Rutas de secundaria, precálculo o cálculo operativo:** ya hay buenos recursos, y el proyecto lleva a libros de posgrado.
- **Videos, resúmenes o apuntes propios** que reemplacen la lectura de los libros.
- **Bajar las metas,** o cambiar un libro meta por uno más fácil.
- **Bloquear una ruta hasta aprobar un control:** rompe la autonomía, y los controles son autodeclarados.
- **Puntos, rachas o medallas:** premian la constancia aparente, no el dominio.
- **Promesas de tiempo** que no salgan de datos reales, y etiquetas de dificultad sin un criterio escrito.
- **Reorganizar las rutas por área,** cambiar libros por los del informe de áreas, o armar calendarios por semestre.
- **Rutas para áreas de cruce** de nivel de investigación.
