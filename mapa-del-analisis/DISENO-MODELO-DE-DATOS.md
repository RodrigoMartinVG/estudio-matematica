# Diseño del modelo de datos (fase 1 del refactor)

> La versión 3, en revisión desde el 6 de diciembre, está en [DISENO-MODELO-V3.md](DISENO-MODELO-V3.md): lecturas, materias y rutas por separado, y la base rediseñada. Reemplaza lo que este documento dice de unidades, requisitos y base.

Borrador para aprobar antes de tocar nada. Sigue la [hoja de ruta](HOJA-DE-RUTA.md). Cada paso se implementa por separado, con su verificación, y en cada uno se puede volver atrás.

## 1. Qué hay hoy y qué cambia

**Unidades.** Hay 103 unidades en las rutas, pero solo 85 lecturas distintas. 14 lecturas están copiadas en dos o tres rutas, y sus copias ya difieren. Algunas diferencias son esperables: la nota y lo que usa cada meta. Otras no: temas, resultados clave, complementos y alternativas.

**Claves del progreso.** El progreso se guarda con claves armadas con el número de unidad o de tramo:
- `ruta:número` para cada unidad (103 claves);
- `ruta:meta:tramo` para cada paso de una meta (260 claves; 28 de esos pasos agrupan varios tramos).

Esto trae tres problemas:
- **Se pierden marcas en silencio.** Al cargar, la página descarta toda marca cuya clave ya no existe (`cleanDone`). Si una unidad se renumera, su marca desaparece en el siguiente guardado. Pudo haber pasado con las renumeraciones del 3 de diciembre.
- **Las lecturas compartidas se cuentan de más.** Marcar la misma lectura en tres rutas cuenta como tres unidades.
- **Sin identificadores estables** no se pueden tener enlaces directos, buscador, notas ni «reportar un error».

**Dependencias.** Las 1.144 referencias entre rutas no tienen peso. Además, citar un tramo de otra meta se interpreta como pedir también todos sus tramos anteriores.

**Lo que falta en los datos.** No hay etapa, capítulos ni secciones como dato, edición, exigencia de cada libro ni si tiene soluciones.

**El sitio.** Hoy se baja un archivo de 2,2 MB. El 72 % son los textos de los tramos.

## 2. Identificadores

Son legibles, en minúsculas, y no cambian aunque cambie el orden o el número dentro de una ruta.

- **Lectura:** un nombre corto sacado del tema, por ejemplo `algebra-lineal-i`, `lenguaje-demostracion-conjuntos` o `grupos-acciones`. Con el borrador automático salen 85 distintos, sin repetir. Se revisan a mano una sola vez y después quedan fijos.
- **Tramo:** la clave del libro más el número del tramo, por ejemplo `hatcher:2.1`, `lee_sm:14-16` o `mcduff_salamon:ms-12.1-12.3`. Son 373, sin repetir. No dependen de la ruta, porque cada libro meta pertenece a una sola ruta.
- **Enlaces directos:** `#ruta/<ruta>/<lectura>` y `#ruta/<ruta>/<tramo>`, por ejemplo `#ruta/geometria-algebraica/algebra-lineal-i`.

Un identificador nunca se reutiliza. Si una lectura se divide o se reemplaza, nace un identificador nuevo, y una tabla de equivalencias pasa las marcas viejas al nuevo.

## 3. Catálogo de lecturas

Cada lectura vive una sola vez, en `progtool/lecturas/<id>.json`, con lo que es de la lectura misma:
- título, temas, de qué se trata, resultados clave, qué hay que saber hacer al terminar y ejercicios;
- lectura principal, complementos, alternativas y opcionales.
- `control`: los problemas de control de la lectura (problemas de examen, con la referencia al examen). Se agregan de a poco y valen en todas las rutas que la usan. Además, la página genera controles a partir de `clave` (reescribir dos resultados sin el libro) y de `aprender` (lista de lo que hay que saber hacer).

Cada ruta puede llevar `"entrada": true` si es una buena primera ruta: sube de a poco y entrena para las demás. Al principio serían Medida y Álgebra; desde el 4 de diciembre también Topología algebraica y Geometría algebraica, y el generador calcula para cada ruta su `arranque` (README). Hecho (4 de diciembre): Medida y Álgebra lo llevan; el generador solo acepta `true`.

Cada ruta la referencia y agrega solo lo suyo:

```json
{"n": "4", "lectura": "topologia-cocientes", "opt": false, "pre": ["2"], "pre_ext": [],
 "nota": "…lo que esta ruta necesita decir…", "uses": "…para qué la usa esta meta…", "carrera": "…"}
```

Las 71 lecturas que hoy están en una sola ruta pasan al catálogo tal cual. Las 14 compartidas se reconcilian una vez:
- **Contenido propio de la lectura** (temas, resultados clave, complementos): queda una sola versión, la más completa. Te paso la lista de lo que se unió o se descartó.
- **Lo que difiere por ruta:** queda en esa ruta (`nota`, `uses`, `obj`, si es opcional, sus requisitos).

Consecuencia: marcar una lectura la marca en todas las rutas que la usan, y cuenta una sola vez. Es lo que ya pasa hoy con las páginas cubiertas («hecha en Topología, unidad 4»), pero ahora sin contar de más.

## 4. Progreso, versión 2, y la migración

**Formato.** Es el mismo en tu cuenta de Claude (el artifact) y en el navegador (GitHub Pages):

```json
{"v": 2,
 "marcas":   {"l:algebra-lineal-i": "2026-12-04", "t:hatcher:2.1": "2026-12-10"},
 "notas":    {"l:algebra-lineal-i": "Rehacer el ejercicio 3.B.7"},
 "parcial":  {"t:durrett:d3": "§3.4"},
 "desfase":  {"ladr": 2},
 "huerfanos": {"probabilidad:5": true}}
```

**Tres estados** (agregado el 4 de diciembre, a partir del informe «La puerta de entrada»). `marcas` es «leída». Dos mapas opcionales con la misma forma, `practicada` (se resolvieron los ejercicios recomendados) y `comprobada` (se pasó el control de la unidad), registran los otros dos estados. Son campos nuevos de la misma versión 2, así que no hace falta otra migración. El progreso compartido entre rutas y la portada siguen contando a partir de «leída». Hecho (4 de diciembre): la página los acepta, los conserva al importar y exportar, y completa con mapas vacíos un progreso guardado antes.

- `marcas` guarda la fecha de cada marca, con lo que se puede calcular el ritmo y estimar cuándo termina cada ruta.
- Libros (`progtool/libros/`), desde el 4 de diciembre: `impresas` ([[primera página del PDF, corrimiento]], las páginas impresas, de `progtool/impresas.py`), `anio` y `ed_nota` (año de la edición y de dónde sale), `libre` ({url, nota}, verificado en la página del autor o la editorial).
- `lista` (desde el 4 de diciembre): lo marcado en «Comprobá», `{clave: {c: [índices de clave reescritos], a: [índices de aprender]}}`.
- `notas` se muestran desde el 4 de diciembre: un campo por unidad y por tramo (la clave de un paso de la meta es la de su primer tramo). `parcial` (hasta dónde se llegó en un tramo) y `desfase` (páginas corridas de un PDF) por ahora se guardan pero no se muestran.
- `huerfanos` guarda toda marca que no se pueda pasar al formato nuevo, en lugar de borrarla.

**Migración.** Corre una sola vez, en la página, al cargar:
1. Lee el progreso viejo y guarda una copia intacta: `progreso-v1` sigue en el navegador, y `progreso-v1-respaldo` queda en la cuenta.
2. Traduce cada clave con una tabla fija, `site/migracion-v1.json`, que se genera ahora desde la estructura actual y no se vuelve a tocar:
   - `ruta:n` pasa a `l:<lectura>`;
   - `ruta:meta:tramo` pasa a `t:<tramo>`; si el paso agrupaba varios tramos, los marca todos.
3. Si una clave no figura en la tabla, va a `huerfanos`.
4. Escribe la versión 2.

`cleanDone` deja de borrar: lo desconocido va a `huerfanos`.

**Prueba antes de aplicarla.** Un script toma todas las claves válidas de hoy (103 de unidades y 260 de pasos), las migra y comprueba tres cosas: que ninguna se pierda, que cada tramo de un paso agrupado quede marcado, y que el porcentaje de cada ruta no cambie (salvo por las lecturas compartidas, que dejan de contarse de más). La misma prueba se repite en el navegador con un progreso de ejemplo. **Prueba en seco, ya hecha:** las 363 claves de hoy se traducen todas; los 260 pasos cubren los 373 tramos, incluidos los 28 pasos que agrupaban varios; con todo marcado, las unidades hechas pasan de 103 a 85, porque las compartidas dejan de contarse de más.

**Exportar e importar.** Se agregan dos botones: uno baja el progreso como archivo JSON y el otro lo carga. El archivo exportado lleva la versión, así que también se puede importar un archivo viejo.

**Lo que no se puede recuperar.** Las marcas que ya se hayan perdido en renumeraciones anteriores no quedaron guardadas en ningún lado.

## 5. Peso de las dependencias

Cada referencia a otra ruta, en `ext` o en `pre_ext`, lleva `w`:
- `fuerte`: el tramo usa ese material de forma sostenida.
- `puntual`: usa uno o dos resultados, que se pueden tomar como caja negra.
- `opt`: solo lo usan ejercicios, secciones optativas o comparaciones.

```json
{"p": "riemann", "n": "1", "w": "opt"}
```

Todas las referencias llevan `w` explícito; un chequeo lo exige. Así nada queda fuerte por omisión, que era el error de la heurística del feedback.

Cómo se asignan:
1. La heurística v3 propone un peso para las 1.144 referencias. En una muestra revisada a mano acertó el 86 % de las veces si una referencia es fuerte o no.
2. Se revisan a mano las ~300 fuertes y las 26 opcionales, y una muestra de las puntuales.

Resultado (hecho): 405 referencias revisadas a mano (las 309 fuertes de la heurística, las 26 opcionales y 70 puntuales al azar); cambiaron 162. Quedaron 283 fuertes, 837 puntuales y 24 opcionales; de esas fuertes, 115 son `pre_ext` de unidades, que se tomaron como fuertes porque son requisitos explícitos. Casi todos los cambios bajaron de fuerte a puntual (137): un par de teoremas usados como caja negra (Fubini, Riesz, Radon–Nikodym) no hacen fuerte una referencia. En la muestra de puntuales, 3 de 70 resultaron fuertes, así que entre las 624 puntuales no revisadas puede haber unas 25 que en realidad son fuertes.

Hasta dónde llega una referencia lo decide su peso (revisado al implementarlo):
- **Puntual u opcional:** se consulta lo citado y nada más. No arrastra sus requisitos ni, si es un tramo, los tramos anteriores.
- **Fuerte a una unidad:** la unidad y sus `pre`.
- **Fuerte a un tramo de otra meta:** ese tramo y los anteriores **del mismo libro**, con las unidades que esos tramos usan y lo que citan como fuerte.

La primera versión de esta sección decía «ese tramo, no los anteriores». Pero las metas se leen en orden y se construyen sobre sí mismas: el cap. 9 de *MIRA* usa los caps. 6–8, y Hatcher 2.2 usa 2.1. Lo que un tramo necesita de su propio libro no está anotado en ningún lado, así que tomarlo solo dejaría afuera justo eso. «Todos los anteriores» es una cota superior, y la correcta para un uso sostenido. Si algún día se anota de qué tramos anteriores depende cada tramo, la regla puede afinarse sin cambiar el formato.

Hoy la regla la usa el mapa de dependencias: al tocar un nodo marca lo que necesita según esta regla, en lugar de seguir todas las flechas. Antes, citar un solo tramo arrastraba la meta entera. Lo que piden las metas como fuerte bajó así: Forster de 36 a 17 nodos (3.108 a 1.330 páginas de unidades), Moschovakis de 31 a 9, Simpléctica de 51 a 22. Lo puntual sigue marcado, como consulta. El tiempo ponderado de la fase 2 va a usar la misma regla.

Hasta la fase 2, los pesos no cambian lo que muestra la página, salvo el alcance de lo marcado en el mapa.

## 6. Etapa, ubicación, edición, exigencia y soluciones

- **Etapa:** `G`, `P1` o `P2` en cada tramo. La etapa de una ruta va de la de su primer tramo a la de su último.
  - Se asigna por libro, con excepciones por tramo donde la meta cruza etapas: Fulton–Harris 1–5 frente a 6–26, Davidson 5–8 frente a 9–10, Tent–Ziegler 1–4 y Kunen I–VI frente al resto, Lee *Riemannian* 10–11.
  - Los nombres en la página son una decisión aparte.
  - Hecho (4 de diciembre): 373 tramos, 51 en G, 155 en P1 y 167 en P2. Al bajar al tramo aparecieron más cortes que en la revisión. Hatcher 0–1.3 (grupo fundamental y recubrimientos) es G para el informe, y Davidson 8 (representaciones, radical de Jacobson) pasó a P2. También se cortan Lee *Riemannian* 10–11, Forster §§28–31, Hall 6–8 (álgebras semisimples, P2) y Leinster (P1) frente a Davey–Priestley (G). Quedan 12 rutas que cruzan etapas.
- **Ubicación:** el generador saca «caps. 1–4» o «§§2.6–2.7» de los títulos del índice entre `first` y `last`, sin escribirla a mano. Un chequeo compara ese resultado con el texto de cada lectura. Las páginas del PDF siguen, como dato secundario.
- **Edición:** `ed` en cada libro de `progtool/libros/`, por ejemplo `"ed": "2ª"`.
  - Agregado el 6 de diciembre: `ed_posterior`, la edición posterior a la de las páginas («6ª ed., 2025»), con `ed_posterior_nota` si hace falta; la página la muestra como etiqueta junto al libro. Es obligatorio en los libros meta (`check/libros.py`), con `false` cuando se verificó que no hay una posterior. Reemplaza los avisos escritos a mano en las notas al pie de las rutas.
  - Hecho (4 de diciembre): la ubicación sale de `progtool/ubicacion.py` para 799 de las 803 lecturas y tramos, y concuerda con el texto en las 753 que se pueden comparar. Las 4 restantes son lecturas de títulos sin número (unos ejercicios suplementarios de Munkres, un apéndice de Romo y dos capítulos de Sancho). La comparación encontró un índice incompleto: al de Castellet le faltaban 9 de sus 13 capítulos, y se completó desde el texto. La edición se tomó del nombre del libro o, si no, de las primeras páginas del PDF (portada, prefacio, página de créditos): 55 de los libros usados la tienen; los otros 69 quedan sin dato, porque no se infiere de memoria.
- **Exigencia** (agregado el 4 de diciembre, a partir del informe «La puerta de entrada»; reemplaza la «densidad» del primer borrador):
  - Cada libro usado lleva `exigencia` (`guiada`, `estandar` o `densa`) y una nota `exigencia_nota` que la justifica, verificable como los `needs`. Los criterios:
    - **Guiada:** pruebas completas paso a paso, muchos ejemplos y motivación, ritmo lento, ejercicios graduados.
    - **Estándar:** pruebas completas sin repetir lo rutinario; ejemplos selectivos; algunos pasos quedan como ejercicio.
    - **Densa:** muchos pasos dejados al lector, pocos ejemplos, mucho contenido por página, requisitos implícitos.
  - Sirve para dos cosas:
    - estimar el tiempo, con más horas por página en un libro denso;
    - detectar saltos, es decir, un tramo de un libro denso al que se llega solo con lecturas guiadas.
  - Propongo los valores para los 83 libros usados y los revisás.
- **Soluciones:** `soluciones` en cada libro usado (`completas`, `seleccionadas` o `ninguna`), para preferir como complemento los que tienen, cuando la lectura principal no las tiene. Desde el 10 de diciembre cuentan también las que los autores o la editorial publican en línea, con su página en `soluciones_url` (`{url, nota}`; criterio en [EXIGENCIA-Y-SOLUCIONES.md](EXIGENCIA-Y-SOLUCIONES.md)).
- Hecho (4 de diciembre), como propuesta para revisar: los 128 libros usados tienen exigencia (41 guiadas, 68 estándar, 19 densas, tras la revisión) y soluciones (7 completas, 22 seleccionadas, 99 ninguna), cada una con su nota. Tres revisores leyeron prefacios y páginas de muestra, con referencias fijas para calibrar. Las pistas dentro de los enunciados no cuentan como soluciones. Detalle y casos discutibles en [EXIGENCIA-Y-SOLUCIONES.md](EXIGENCIA-Y-SOLUCIONES.md).

## 7. Salida partida y búsqueda

El generador escribe, en `site/data/`:
- `indice.json`: lo que necesitan la portada y el mapa (rutas, tarjetas, costos, el grafo). Se estiman menos de 150 KB.
- `rutas/<id>.json`: el detalle de cada ruta, que se carga al abrirla.
- `busqueda.json`: título, temas y resultados clave de cada lectura y tramo, con su ruta y su identificador.
- `migracion-v1.json`: la tabla fija de la sección 4.

Durante la transición, `programs.json` sigue existiendo, hasta que la página use los archivos nuevos. El artifact sube estos archivos junto a la página, y el flujo de GitHub Pages copia `site/data/`.

Hecho (4 de diciembre): la página carga `data/indice.json` al entrar y `data/rutas/<id>.json` la primera vez que abre cada ruta (también al saltar a una unidad de otra ruta desde un enlace, desde el mapa o con el botón de volver). El índice pesa 300 KB, el doble de lo estimado, porque lleva las lecturas principales y las referencias entre rutas que usan el progreso y la portada; antes la página bajaba 2,35 MB. Cada ruta pesa entre 20 y 130 KB. Al juntar el índice con las 26 rutas sale exactamente `programs.json`, que se sigue generando entero para los chequeos. Comparada con la versión anterior, la página muestra el mismo texto en las 26 rutas, con todas las unidades y tramos desplegados. `busqueda.json` todavía no lo usa la página (la búsqueda va en la fase 2). La tabla de migración quedó en `site/migracion-v1.json`, donde ya estaba.

## 8. Chequeos nuevos

- Identificadores de lecturas y tramos únicos y sin reutilizar.
- La tabla de migración cubre todas las claves de la versión 1.
- Ninguna lectura copiada: no hay dos lecturas del catálogo con la misma lectura principal.
- Toda referencia lleva `w`, y todo tramo lleva etapa.
- La ubicación derivada coincide con el texto de la lectura.
- Todo libro usado tiene exigencia, con su nota, y soluciones.
- (Fase 3) Todo salto de dos niveles de exigencia (de guiada a densa) tiene una lectura al lado.

## 9. Orden de implementación

Cada paso tiene su propio commit. En los pasos que no deberían mover páginas, `rangos.py comparar` tiene que dar 0 cambios.

1. **Identificadores y tabla de migración.** Se agregan al generador sin cambiar nada más, más la prueba de la migración con todas las claves.
2. **Progreso, versión 2, en la página.** Migración con respaldo, huérfanos en lugar de borrar, exportar e importar. Se prueba en el navegador con un progreso de ejemplo antes de publicarlo.
3. **Catálogo de lecturas.** Se mueven las 85 lecturas y se reconcilian las 14 compartidas, con la lista de cambios para que la revises. Los rangos de páginas no cambian.
4. **Pesos.** Primero se propone el peso de cada referencia y después se revisa a mano.
5. **Etapa, edición, exigencia y soluciones.**
6. **Salida partida y búsqueda**, y la página pasa a cargar por partes.

## 10. Decisiones que necesito

1. ¿Una lectura compartida es una sola marca en todas las rutas? Recomiendo que sí: es lo que dice la regla «una materia, un libro».
2. ¿Te parece bien que reconcilie yo las 14 lecturas compartidas y te pase la lista de cambios, en lugar de consultarte cada una?
3. ¿Identificadores legibles en castellano, en las direcciones, como `#ruta/geometria-algebraica/algebra-lineal-i`?
