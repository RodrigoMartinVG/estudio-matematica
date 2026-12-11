# Chequeos

Lista de verificación para no perder detalles. Cada sección es una tarea que se repite; las casillas se recorren
enteras cada vez, y lo que se encuentre se corrige antes de commitear. Los comandos se corren desde `mapa-del-analisis/`.

## 1. Al agregar una ruta

**Antes de escribir**
- [ ] Antes de fijar la meta, se anotó qué libro usan para esa materia los programas de otras universidades
      (`programas` en `progtool/referencia.json`) y si está en la carpeta de libros. Si la meta es otro, ese libro va
      en `alternatives` («Otros caminos»), con cuándo conviene. Así no queda sin usar un libro que ya está.
- [ ] La meta está en la carpeta de libros, entera (cantidad de páginas contra la del libro impreso) y con texto
      extraíble. Si es un escaneo sin texto, hay que generar el texto antes de leerla.
- [ ] El libro meta está registrado (sección 2).
- [ ] El libro meta tiene su contrato de entrada en `progtool/destinos.json`, leído en su prefacio, su introducción o su
      guía de lectura: lo que supone, con la página y una cita de hasta 15 palabras verificada en el texto (o `null`, con
      dónde se buscó); lo que dice que se puede saltear; si está pensado para leerse en orden, y el destino o la materia
      que aconseja leer antes, si lo dice el libro y no solo la ruta (`check/contratos.py`, que en local verifica cada cita
      en su página). Lo que el mínimo calculado trae y el contrato no nombra es una arista para releer.
- [ ] Lo que nombra `supone` está en sus dos listas: `usa`, lo que el libro usa sin probar en los tramos que lee el
      sitio, y `conviene`, lo que aconseja, repasa o vuelve a desarrollar. Cada cosa, lo más chica que la cubra, leyendo
      los `temas` y el `trata` de las piezas: la materia entera (`m:<id>`) solo si el texto pide toda la materia; una
      pieza (`l:<id>`, `t:<id>`) si nombra un tema preciso; el comienzo del camino de una materia hasta una pieza
      (`{"m": <id>, "hasta": <pieza>}`) si nombra lo básico. Lo que nombra para un pasaje, para capítulos que el sitio
      no lee o como algo que no supone no va en ninguna. Lo de `usa` está en el mínimo desde cero del libro (sus tramos
      meta, en todas las rutas) y lo de `conviene`, en el aconsejado (`check/contratos.py`, con `libros_meta` de
      `.build/programs.json`). Si falta, se relee el libro: una arista fuerte con lo que se usa y la página, o un
      requisito `madurez` a esas mismas piezas con la página del prefacio, sin contradecir otro requisito del tramo;
      nunca se saca de la lista.
- [ ] El libro es también un destino (etapa D): sus `paradas`, en el orden del libro, dónde tiene sentido detenerse
      (el final de una parte que el libro mismo separa o de un curso habitual), cada una con la pieza hasta la cual se
      lee y un nombre corto; nunca la última pieza. Un tomo que completa otro libro lleva `parte_de` y las paradas van
      en el libro principal. Un libro que es destino sin ser meta de ninguna ruta lleva su `objetivo`, las lecturas
      del sitio que se leen en él, en su orden (`check/contratos.py`). Si el texto extraído del libro está vacío y hay
      otra extracción (`TEXTO_ALT`), alcanza con la página impresa: la cita se busca en la otra extracción.
- [ ] Un `supone` que el libro dice solo para una parte (la apertura de un capítulo) lleva `parcial: true`, y su texto
      dice qué parte. Un `en_orden` sin cita lleva `inferido: true` y una `nota` con la estructura de la que sale el
      valor (las dependencias entre capítulos, las referencias cruzadas); con cita, nunca. Un pasaje leído en otra
      edición lleva `ed` (cuál) y `pag`, sin `pdf`, y su cita queda sin verificar contra el texto (`check/contratos.py`
      las cuenta aparte).
- [ ] Los avisos de `check/contratos.py` se leyeron: una parada o un destino cuyo aconsejado pasa de tres veces su
      mínimo, o cuyo mínimo es casi solo el libro (hasta un 10 % más) cuando el contrato nombra lo que usa. No fallan:
      cada uno es una arista para releer en el libro (una `madurez` que quizá es `puntual`, o un requisito que falta).
- [ ] Si el libro es destino sin ser meta de ninguna ruta, sus tramos van en `progtool/tramos/<libro>.json` (con
      `python3 progtool/nuevo_destino.py <carpeta>`, desde lo que escribieron los lectores con
      `progtool/lectores/brief.md`), nunca en una ruta. Su nombre en `check/aristas.py` sale del registro (el autor de
      `name`); solo va a mano en `NAMES_A_MANO` si choca con el de otro libro meta, y el chequeo lo dice. Un libro
      vive en un solo archivo: el de su ruta o el suyo (`check/ids.py`, que también pide que el identificador de cada
      tramo empiece por su libro). Esos tramos pasan por los mismos chequeos que los de una ruta (`ids`, `etapas`,
      `ubicaciones`, `solapes`, `saltos`, `aristas`, `contratos` y `pages`); `needs` y `phases` solo los cuentan, porque
      no tienen unidades ni grilla de fases. También los leen `check/planes.py`, `progtool/planes.py`,
      `progtool/para_conseguir.py` y las pruebas de la página (`detalles()` en `site/src/pruebas/cargar.js`). Al menos
      uno de sus tramos cuenta en su materia (camino o alternativa): un destino hecho solo de opcionales no tiene piezas,
      y el generador falla.
- [ ] La ruta de la que viene está decidida, y también de qué materias de la base y de qué rutas toma requisitos.
      Los identificadores de lecturas, tramos y materias están en `.build/programs.json` (`lecturas`,
      `rutas[].tramos`, `materias`).
- [ ] Si la meta es densa, o si se pasa de temas de la carrera a un tramo P1 o P2, hay una unidad puente obligatoria,
      que el primer tramo pide en su `requiere` (`check/saltos.py`).

**Lecturas** (modelo v3: `DISENO-MODELO-V3.md`, sección 2)
- [ ] Antes de crear una, se buscó si ya existe en el catálogo o en la base: si existe, se reusa.
- [ ] Está en exactamente una materia, con un papel: su camino, una alternativa, su primera vuelta, sus opcionales o
      su repaso (`progtool/materias/<id>.json`; `check/materias.py`). Una pieza nueva de una ruta nueva va en la
      materia de su tema, aunque solo la lea esa ruta.
- [ ] Sus requisitos están en su propio `requiere`, con peso, y no en la ruta.
- [ ] Si su lectura principal comparte páginas con tramos de una meta, lo declara en `lee_tramos`
      (`check/solapes.py`). Si lee exactamente las páginas de unos tramos, no es una lectura: lo que la pediría pide
      esos tramos.
- [ ] No comparte páginas de su lectura principal con otra lectura del catálogo, salvo una página de frontera, donde
      una termina y la otra empieza (`check/solapes.py` las lista).
- [ ] Al fundir una lectura en tramos o partirla, sus problemas de examen, ejercicios, complementos y alternativas van a
      las piezas que tienen ahora su material: ninguno queda sin lugar. Se comprueba con
      `python3 progtool/rangos.py comparar` (cada rango que desaparece está en otra pieza) y contando los problemas
      distintos antes y después.
- [ ] Al sumar o sacar una alternativa o un complemento (sobre todo uno con soluciones, libre o en castellano), se
      revisa su fila en `progtool/referencia.json`: «alternativas» y «castellano» dicen lo que usan las lecturas, cada
      libro con su clave. `check/referencia.py` avisa si la tabla nombra un libro que ya nadie usa, pero no si le falta
      uno nuevo.

**Tramos** (cada uno escrito leyendo el texto)
- [ ] `num` coincide con la ubicación que saca `progtool/ubicacion.py` («§§7–9», «8», «L1–L2»).
- [ ] `first` y `last` dan un único título del índice.
- [ ] `needs` tiene hasta 1.200 caracteres, termina en punto y nombra lecturas, tramos, materias y rutas con enlaces
      simbólicos (`[[l:…]]`, `[[t:…]]`, `[[m:…]]`, `[[r:…]]`), nunca «unidad N» (`check/destinos.py`).
- [ ] Cada requisito está en `requiere`: nombra una lectura, un tramo o, si alcanza con lo que da una materia de la base
      en cualquiera de sus formas, la materia (`m`); si alcanza con el principio de su camino, la materia hasta la última
      pieza que usa (`{"m", "hasta"}`: la pieza está en el camino o en una forma, y no es la última de todas las formas
      que la tienen; `check/tipos.py`); con un peso justificado (`fuerte` solo si el
      uso es sostenido) y, si sirve, `por`. Lo de los capítulos anteriores del mismo libro no se escribe: lo da la
      regla del libro. Si una materia de la base lee el tramo sin esos capítulos, `sin_anterior` dice por qué, y lo que
      use de ellos va en `requiere`, leído en el libro.
- [ ] Cada requisito tiene el tipo que dice el libro: `usa` (no se escribe) si necesita sus resultados; `madurez` si
      conviene leerlo antes pero la pieza desarrolla lo que usa; `consulta`, siempre `puntual`, si el libro pide tenerlo a
      mano. Los dos últimos llevan `por` con la fuente (`check/tipos.py`). Si el tema se puede estudiar de dos formas que
      ya existen, el requisito nombra la equivalencia (`e`, en `progtool/equivalencias.json`), no una de sus formas.
      Desde la etapa E, las formas de una equivalencia pueden estar en materias distintas (Munkres 5–8 y Lee *Smooth*
      14–16): una materia cuya forma tiene una pieza de repaso porque la otra forma de la equivalencia está se cumple
      igual, y el generador prueba cada una con sus dos formas, sus materias en un paso y cada una después de otra
      (`check/tipos.py` valida que cada pieza sea de una materia; la prueba de la página, `cierre.js`). Si una forma
      cubre a la otra y no al revés (Lee 14–16 y Munkres 5–8: Munkres no da Lee 1–13), van de menos a más con
      `de_menos_a_mas`.
- [ ] Lo que `needs` usa de otro libro meta (de la misma ruta o de otra), con enlace (`[[t:…]]`) o por autor y lugar
      («Neukirch II.4–II.6», «Lee, *Smooth Manifolds* 21»), está en `requiere`, con su peso leído en el libro, o en el
      cierre del tramo (`check/aristas.py`). Lo que solo se compara, una prueba que el libro rehace, un ejercicio, otra
      referencia de lo que da una lectura que el tramo ya pide o un lugar más adelante en la ruta no es un requisito: va
      como excepción declarada, con su motivo, en `EXCEPCIONES` de `check/aristas.py`.
- [ ] Lo que se cita sin prueba lo dice.
- [ ] Está en exactamente una materia, como las lecturas (`check/materias.py`): la de su tema, sin mezclar en un camino
      tramos P1 y P2. Si la materia es nueva, su nivel lo mide el generador con `progtool/examenes.json`.
- [ ] Los ejercicios que el libro retoma más adelante están nombrados.
- [ ] `ej` nombra de 3 a 5 ejercicios del libro meta, elegidos leyendo el libro y con su numeración: primero los que
      el libro usa después y los que tienen solución, cada uno con una frase de qué pide y dónde está la solución o la
      pista, si la hay. Si una lectura de `lado` resuelve ejercicios del mismo tema, se suman 1 o 2, con dónde está
      la solución. Cada número se verificó en el texto.
- [ ] `clave` usa la numeración del libro.
- [ ] `aprender` tiene entre 4 y 6 oraciones que empiezan en infinitivo.
- [ ] `lado` tiene a lo sumo 2 lecturas por tramo, con regex verificadas.
- [ ] Los problemas de examen (`control`) salen de exámenes escritos y públicos con número impreso, empezando por la
      Part III de Cambridge; nunca de orales sin fecha ni de los generals de Princeton. Un examen final de un curso (por
      ejemplo, los de Columbia que reproduce el Stacks Project, enlazados por su etiqueta) entra solo en un tramo cuyo
      tema no trata ningún examen de calificación ni de la Part III. Se enlazan, nunca se copian.
- [ ] Cada problema de examen sin `sol` (`control`, en los tramos y en las lecturas) lleva `ref` si un libro registrado
      prueba ese resultado, la herramienta exacta que pide o un caso muy parecido. Se busca primero en el libro del tramo
      o de la lectura, después en sus lecturas al lado y complementos, y después en otro libro de la misma materia. Se
      escribe como una lectura al lado (`{book, first, last?, label}`), después de leer esas páginas: el rótulo nombra
      el resultado con el número del libro («Teorema 11.43: la prueba completa») o dice que es un caso parecido. Si
      nada le corresponde de verdad, queda sin `ref`.

**Ficha de la ruta**
- [ ] `lede`, `note`, `phases`, `after` y `footnote` coinciden con los tramos y las unidades.
- [ ] Dónde la ruta completa una materia de la base lo calcula el generador (`completa`) y lo muestra la página («Hasta
      acá: queda completa la materia…»): no se escriben «paradas» a mano, ni en la nota ni en las fases.
- [ ] Los libros que no están en la carpeta llevan «(para conseguir)», y los que están no lo llevan.
- [ ] `divulga` (tres párrafos), `alternatives` y `examenes`. Cada URL de examen se abrió y se leyó, y la descripción
      no promete más de lo que hay.
- [ ] La ruta está en su área (`progtool/areas.json`: `rutas`, subárea, `tambien` si cruza a otra) y en el
      «Después de» de la ruta de la que viene, con `t` igual a la etiqueta de la ruta nueva.
- [ ] Tiene su dibujo en `ART` (`site/src/js/dibujos.js`), la página se volvió a armar (`python3 tools/armar_pagina.py`)
      y el dibujo se probó en tema claro y oscuro.
- [ ] `HOJA-DE-RUTA.md`, `README.md` en la raíz (conteo y lista de rutas) y, si cambió algo del modelo,
      `mapa-del-analisis/README.md`.
- [ ] Se regeneró `LIBROS-PARA-CONSEGUIR.md` con `BIBLIOTECA` (sección 6).

### Los planes y los destinos (modelo v4, etapa D)

Al tocar `progtool/planes.json`, `progtool/rutas_destino.json`, las paradas de `progtool/destinos.json` o cualquier
requisito que cambie las horas de un plan (`check/planes.py` corre sobre lo que calcula `progtool/planes.py`):
- [ ] Cada paso nombra algo que existe: un destino (un libro de `destinos.json` que no es parte de otro), con `desde` y
      `hasta` piezas suyas (un tramo opcional en su materia que ninguna pieza del libro usa no es pieza del destino: no
      suma y la página lo muestra aparte; tampoco puede ser una parada); una materia, con su `forma` si el plan elige una; un bloque del examen, hasta «comun» o
      «todo»; o un libro de la etapa E, que se muestra y no suma. `extiende` no tiene ciclos y cada `hasta` es un paso
      del plan extendido.
- [ ] Ningún paso trae más de 15 h (en el mínimo, y cada opción de un «uno de» por separado) de fuera de sus piezas, de
      lo que declara en `incluye` y de la cadena anterior; y lo que declara, lo trae. Si un cambio de requisitos hace
      que un paso traiga algo nuevo, se declara y se dice en «Tené en cuenta…»; si deja de traerlo, se saca de las dos.
      Una materia que un paso completa sin leer ninguna pieza suya va como paso o en `incluye`, y ninguna parte de un
      «en paralelo» está casi entera (85 % de sus horas) en otra. Avisan, sin fallar, una cadena de más de tres planes,
      un paso que trae 15 h o más de las piezas de un paso posterior y, desde la etapa E, un paso que trae de 4 a 15 h
      de una materia o una pieza que no declara y que «Tené en cuenta…» no nombra por su título o su nombre corto (se
      nombra con el lugar del libro que lo pide: «Matsumura trae el grado de trascendencia, que usa en §26…»).
- [ ] Cada libro meta, el de una ruta y el que tiene sus tramos en `progtool/tramos/`, se lee en algún plan (entero, o
      por partes en sus paradas), cada destino propio es paso o continuación de algún plan, y cada ruta lleva a un solo
      plan (o a una materia).
- [ ] Cada campo visible de cada ruta tiene su lugar en `rutas_destino.json` (cada unidad y cada ítem de `after`), y el
      generador lo copió una vez a su destino o a su plan. Una ruta, un campo o un ítem nuevo lleva su lugar.
- [ ] Los textos de los planes son neutros y sin horas (las calcula el generador); la cursiva es solo para títulos de
      libros, y los nombres de los planes van entre comillas latinas. Cada fuente tiene nombre y una dirección https
      leída (sin descargar nada).
- [ ] La página da las mismas cifras que el generador y no pierde ningún texto de las rutas: lo prueban
      `site/src/pruebas/planes.js` (cada paso de cada plan, el plan del examen, cada destino y sus paradas, y adónde
      lleva cada `#ruta/<id>`) y `site/src/pruebas/vistas.js` (cada destino y cada plan se dibujan, y cada texto de
      cada ruta está en la página adonde lo manda `rutas_destino.json`). Un campo nuevo de una ruta o de un plan que se
      muestre lleva su lugar en `textosRutaHTML` o en la vista, y su prueba.

## 2. Al registrar un libro

- [ ] El archivo de la carpeta es el libro entero. Se mira la cantidad de páginas y el índice, y alcanza con que una
      copia incompleta quede anotada en `progtool/para_conseguir_extra.json`.
- [ ] `toc` tiene [título, página del PDF contando desde 0, nivel], con los títulos como los imprime el libro y cada
      comienzo verificado en el texto.
- [ ] Los comienzos a mitad de página que el test automático juzga mal van en `mid_force` o `mid_never`.
- [ ] `n` es la cantidad de páginas del PDF.
- [ ] `ed`, `anio` y `ed_nota` salen de las primeras páginas del PDF, nunca de memoria.
- [ ] Si el libro es meta de una ruta, `ed_posterior` dice si hay una edición posterior: la edición con su año
      («3ª ed., 2014»), o `false` si se verificó en la editorial o en el catálogo que no la hay.
- [ ] `name` tiene la forma «Autor, *Título*», con «(2ª ed.)» solo si corresponde.
- [ ] `exigencia` y `soluciones` llevan su nota (criterios en `DISENO-MODELO-DE-DATOS.md` §6).
- [ ] Si los autores o la editorial publican soluciones en línea, confirmadas en una página oficial sin descargar nada,
      van en `soluciones_url` (`{url, nota}`, con https) y cuentan para `soluciones`; lo leído se anota en `notes`.
      Las de terceros no cuentan (criterio en `EXIGENCIA-Y-SOLUCIONES.md`).
- [ ] Si trae soluciones solo para algunos capítulos, cada referencia a los demás (lectura principal, complemento,
      alternativa, al lado o tramo) lleva `"soluciones": "ninguna"`, para que «Comprobá» no las prometa ahí.
- [ ] `python3 progtool/impresas.py calcular <libro>`. El comienzo de cada capítulo no tiene número impreso, así que
      hay que revisar que la página de apertura quede con el número correcto (el desfase suele cambiar justo ahí).
- [ ] El texto está en `check/text/<libro>.json`; esa carpeta no se publica.
- [ ] Se buscó el libro en todas las rutas y lecturas, y cada capítulo citado se cotejó con el índice real.
- [ ] Ya no lleva «(para conseguir)» en ningún lado.

## 3. Estilo de todo texto nuevo o tocado

- [ ] Castellano neutro e impersonal, sin voseo: nada de «tenés», «podés», «querés», «hiciste», «leíste», «leé»,
      «mirá» o «sumá». `check/estilo.py` lo busca en las rutas, las lecturas y las materias, junto con «el lector»,
      «sólo» y las menciones de PDF, Drive u OCR. La interfaz de `index.html`, y la introducción y las explicaciones
      de la base, tutean a propósito.
- [ ] «Al terminar deberías poder» (`aprender`) tiene de 4 a 6 oraciones y cada una empieza con un infinitivo; un
      tramo tiene a lo sumo 2 lecturas al lado (`lado`). `check/estilo.py` lo exige en todos los textos, viejos y
      nuevos, sin tolerancia. Como la página guarda por posición las casillas de `aprender` y de `clave`, al tocar una
      lista que ya existe cada oración conserva su lugar y su sentido: se puede pulir o ampliar sobre el mismo tema,
      las sobrantes se funden con la 6.ª o se quitan del final, y las nuevas van al final.
- [ ] Sin «el lector» y sin primera persona.
- [ ] «solo» va sin tilde.
- [ ] La cursiva es solo para títulos de libros; las palabras extranjeras van entre comillas («generals»).
- [ ] Nunca se nombran Drive, PDF, copias, escaneos ni OCR. La excepción son `LIBROS-PARA-CONSEGUIR.md`, la hoja de
      ruta y los README, que son para quien mantiene el sitio.
- [ ] Sin dobles espacios, sin espacio antes de coma y sin palabras repetidas («de de», «la la»).
- [ ] Los enunciados de exámenes se enlazan y se citan, nunca se copian.
- [ ] Nada de nombres ni notas de estudiantes.

## 4. Antes de commitear

- [ ] `python3 progtool/build_programs.py`.
- [ ] Los diecinueve chequeos, todos con 0 problemas: los dieciocho del flujo (`ids`, `pesos`, `destinos`, `materias`,
      `examenes`, `solapes`, `needs`, `phases`, `etapas`, `ubicaciones`, `libros`, `saltos`, `estilo`, `aristas`,
      `referencia`, `tipos`, `contratos` y `planes`, con las pruebas de `referencia`, `check/pruebas/referencia.py`) y `pages`, que
      necesita el texto de los libros y corre solo en local (también verifica las páginas de cada `ref`).
- [ ] Si se tocó la página, se editó en `site/src/` (nunca `site/index.html` a mano) y se volvió a armar con
      `python3 tools/armar_pagina.py`; `python3 tools/armar_pagina.py --comprobar` dice que coincide.
- [ ] `node site/src/pruebas/correr.js`, con 0 fallas: las pruebas unitarias de las funciones puras de la página (el
      requisito a una materia, cada página una vez, «Mi plan» con las cifras del generador, las ubicaciones contra `check/ubicaciones.py`, `md` y
      los enlaces simbólicos, que ningún pedido a la red se trague el error, las cifras de los planes y los destinos,
      que cada destino y cada plan se dibujen sin perder ningún texto de las rutas, y, desde la etapa E, que sumar un
      destino a un plan nunca baje el aconsejado de otro, `monotonia.js`, con todos los pares de destinos y bloques). Una
      función pura nueva o cambiada lleva su prueba. Si `monotonia.js` encuentra un caso nuevo, se mira antes de
      aceptarlo: solo valen un cambio de la forma elegida o una forma leída en parte que un paso anterior vuelve repaso.
- [ ] Simulación de CI sobre lo que se va a commitear: `git checkout-index -a --prefix=<carpeta>/` después de
      `git add`, regenerar ahí, correr los dieciocho chequeos del workflow (y `check/pruebas/referencia.py`), `tools/armar_pagina.py --comprobar` y las
      pruebas unitarias, y comprobar que `site/` y `progtool/midpages.json` queden idénticos a lo preparado.
- [ ] `python3 tools/revisar_js.py` y `python3 tools/prueba_navegador.py`, con 0 problemas. La prueba arma el sitio como
      lo publica GitHub y recorre, con un progreso de ejemplo, la portada, Destinos, Planes, Empezar, Mi plan, la base,
      el glosario, «Acerca de», cada destino y cada plan con todo desplegado, en escritorio y a 375 px: falla con errores
      de consola, «undefined», «NaN» o «[object», un destino o un plan que viene de una ruta sin su dibujo, un desborde
      o un pie que no sea el de dos renglones (GitHub y la licencia). Comprueba que cada `#ruta/<id>` lleve a su plan,
      destino o materia, con la unidad o el tramo abierto. Mira también las cifras calculadas: las de un destino y sus
      paradas, las de cada paso y cada camino de un plan, lo común y todo del examen, las horas desde cero en las
      tarjetas del catálogo y en la ficha de una materia, una marca de «queda completa» y, en «Mi plan», el plan del usuario
      (armado en la página, con sus 2.366 y 2.652 h y las 132 h de la primera vuelta de Pinter aparte; subir y bajar un
      paso, la confirmación de «Borrar» en la página y la portada que lo sigue). También
      corta la red a propósito (un destino, un enlace viejo a una unidad, la búsqueda, el arranque y los índices de los
      destinos y los planes) y falla si no aparece el aviso o si «Reintentar» no termina lo pedido; prueba la práctica mezclada de la base (aparece, con el tema plegado, y no cambia al redibujar), el botón
      del tema (cambia, sigue al recargar y vuelve al del sistema sin dejar nada guardado) y la barra de arriba (un
      renglón en escritorio, a 601 y a 375 px; «Más» y «Menú» con clics y con teclas de verdad, cada opción a su vista;
      se esconde al bajar y vuelve al subir; «Saltar al contenido»). GitHub corre las dos antes de publicar, después de
      comprobar la página contra sus fuentes y de correr las pruebas unitarias.
- [ ] Lo que la prueba no ve se mira a mano en `python3 tools/serve.py` (el sitio como se publica):
  - el dibujo de cada ruta nueva, en tema claro y oscuro;
  - lo que cambió, con la vista que corresponda.
- [ ] `git status`: nunca `reports/` ni `research_notes/` (están en `.gitignore`).
- [ ] Si otra sesión tiene cambios sin commitear en los mismos archivos, se commitean solo los propios, separando los
      cambios por partes, y se prueba esa versión sola.
- [ ] El mensaje de commit va en castellano y dice qué cambió y por qué, con la línea de coautoría.

## 5. Publicar

- [ ] `git push` a `main`: el workflow `pages.yml` regenera, chequea y publica.
- [ ] Artifact: `git show HEAD:mapa-del-analisis/site/index.html` va a `pub/index.html`, con el mapa de archivos
      `data/indice.json`, `data/lecturas.json`, `data/busqueda.json`, `data/materias.json`, `data/examenes.json`,
      todos los `data/rutas/*.json`, que hay que contar contra la cantidad de rutas, `data/planes.json` con todos los
      `data/planes/*.json` (uno por plan) y `data/destinos.json` con todos los `data/destinos/*.json` (uno por libro
      destino, más `materias.json`), y `og.png`, la imagen de la tarjeta. Siempre se arma desde lo commiteado.
- [ ] Se avisa al usuario el commit y la versión del artifact.

## 6. Libros para conseguir

- [ ] `BIBLIOTECA="$(ls -d ~/Library/CloudStorage/GoogleDrive-*/'Other computers/My PC/books/matematica' | head -1)"`,
      seguido de `python3 progtool/para_conseguir.py`. Si informa marcas viejas, `--fix`, y lo que no detecte
      (nombres cortos sin título en cursiva) se busca a mano.
- [ ] Una copia incompleta va a `progtool/para_conseguir_extra.json`, no al campo `buy` de la ruta.
- [ ] Un libro que se buscó y no se consigue lleva `no_se_consigue: true` en `para_conseguir_extra.json` y sale en
      «Por ahora no se consiguen». Si está registrado con `buy`, la entrada lleva `libro: <clave>` y reemplaza la
      automática, para que no salga dos veces.
- [ ] `--fix` no se corre a ciegas: la cita de Spivak, *A Comprehensive Introduction to Differential Geometry*, vol. 5
      (`geometria-diferencial.json`) sale como marca vieja porque el script compara el título sin el volumen, y la
      biblioteca tiene solo el vol. 1.

## 7. Revisión global

Se hace al cerrar una tanda grande. Se recorre todo y se anota lo encontrado en la hoja de ruta.

- [ ] Las secciones 3 (estilo) y 4 (chequeos y navegador), sobre todo el sitio, no solo lo nuevo.
- [ ] **Conteos coherentes:** rutas, lecturas, tramos, materias y libros, en el README de la raíz, la hoja de ruta,
      la portada (cifras) y `.build/programs.json`.
- [ ] **Cada ruta:**
  - está en exactamente un área;
  - tiene su dibujo (`ART`);
  - su «Después de» y sus `alternatives` nombran libros que existen y rutas con su etiqueta exacta.
- [ ] **Exámenes:** las URL siguen respondiendo (muestra o todas). Las descripciones no prometen de más, y las
      atribuciones son correctas: las preguntas orales que están en la página de Harvard son de Berkeley.
- [ ] **Libros:**
  - cada libro usado tiene exigencia, soluciones y nota;
  - los capítulos citados de memoria se cotejan con el índice registrado;
  - ninguna marca «(para conseguir)» queda vieja.
- [ ] **Verificación:** `python3 progtool/indicador.py` (solo informa) dice, por etapa, qué parte de las horas tiene algún
      canal para comprobar lo resuelto (libros con soluciones, problemas con `sol` o con «dónde se prueba»), cuántos
      problemas de examen hay y cuántos tramos dicen qué ejercicios hacer, y qué materias del núcleo no tienen una tarea
      de contraejemplo. Se anota la cifra en la hoja de ruta para ver si sube.
- [ ] **Lecturas compartidas:** cada una está en una sola materia, y las notas de las rutas que la leen dicen la verdad
      sobre por qué va ahí.
- [ ] **Exámenes y niveles:** `check/examenes.py` no deja marcas provisorias (cada marca de `progtool/examenes.json`
      con su fuente y su cita del temario) ni materias de calificación sin un problema de calificación general; el
      nivel que mide el generador sigue siendo el guardado en cada materia. Los exámenes de área se miden por los
      problemas de clase A del camino; la lista a mano (`examenes_de_area`) tiene solo materias sin ninguno, cada una
      con su fuente y su cita. Un prefijo de `examenes_comprueba` que es el examen de un programa lo nombra
      (`programa`, uno de `programas`): el simulacro de la página va por ese dato.
- [ ] **Lo que el camino no enseña:** `check/examenes.py` (al final, `temas_fuera`) revisa el campo `fuera` de las
      marcas: va solo en marcas numéricas (1, 0,5 o 0,25); cada entrada tiene su tema (`t`, no vacío) y la pieza más
      chica del sitio que lo enseña (`en`, una lectura `l:…` o un tramo `t:…` que existe y no es del camino de la misma
      materia; si es del camino, el tema no va en `fuera`) o `null` si ninguna lo enseña; la `nota`, si la hay, es
      breve y sus enlaces apuntan a algo que existe. Al cerrar cuenta cuántos temas tienen pieza y cuántos no: los que
      no la tienen esperan la etapa E. Al agregar una entrada se coteja la pieza con el índice del libro y sus páginas,
      y el tema con la cita o la fuente; lo que no se pudo confirmar no entra.
- [ ] **Temario y exámenes:** `check/materias.py` revisa que cada programa que toma una materia con marca 1 o 0,5
      aparezca en algún tema de su temario, y que ningún tema nombre un programa que no la toma (por su id: Hv, St,
      UA, Pr, UN, Bk, UB). Mientras la materia es provisoria, solo avisa; al escribir su temario a mano, se saca
      `provisorio` y los avisos pasan a ser errores.
- [ ] **Página:**
  - accesibilidad básica: contraste, foco con teclado, etiquetas de los botones;
  - tema oscuro;
  - celular;
  - tiempos de carga, por el tamaño de `index.html` y de `data/`.
- [ ] **Código:**
  - funciones muertas;
  - claves que nadie lee;
  - chequeos y pruebas unitarias que siguen probando lo que dicen;
  - lo que se agregó a la página está en el archivo de `site/src/js/` que le corresponde, y lo puro, en un archivo puro.
- [ ] **«Acerca de»** sigue diciendo la verdad: lo que revisan los chequeos, cómo se eligen los libros y los problemas, dónde se guarda el progreso y la fecha en que se comprobaron los enlaces. Las cifras salen de los datos (`problemas` en `data/indice.json` y `site/src/js/cifras.js`), pero las frases que las rodean se releen.
- [ ] **Coordinación entre sesiones:** nada a medio commitear y el artifact al día con `main`.

## 8. Entre sesiones en paralelo

- [ ] Antes de editar, se mira con `git status` si hay cambios ajenos y en qué archivos.
- [ ] No se regenera el sitio ni se tocan las especificaciones de otra sesión sin avisar.
- [ ] Al terminar se avisa qué commit queda en `main` y qué queda sin commitear, y de quién es.
