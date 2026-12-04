# Hoja de ruta del refactor

Seguimiento del plan de la revisión del 4 de diciembre de 2026 (informe «Revisión y refactor», en `reports/`, sin publicar). Lo alimentan cuatro informes, también en `reports/`: «Feedback sobre estudio-matematica» (contenido y estructura), «Areas y rutas de la matematica pura de posgrado» (mapa de áreas y etapas), «Mejoras para la web» (la web como producto) y «La puerta de entrada» (madurez, retroalimentación y constancia). Se marca cada casilla cuando el cambio está hecho y verificado. Cada fase termina con los chequeos en cero (`check/needs.py`, `pages.py`, `refs.py`, `phases.py`, `ids.py`, `pesos.py`, `etapas.py`, `ubicaciones.py`, `libros.py`) y con `python3 progtool/rangos.py comparar` sin cambios, salvo los que la fase busca a propósito.

Estado: **fase 1 terminada (4 de diciembre). Sigue la fase 2: la web.**

## Decisiones

- [x] Las fases 0 y 1 van antes de cualquier ruta nueva (4 de diciembre).
- [x] Lecturas principales de Geometría algebraica sin Pablos Romo (4 de diciembre, decisión tuya: «los tres, el principal el que recomiendas»). Unidad 8: *LADR*, cap. 9, y Roman, caps. 11 y 14 (complemento: Roman, cap. 3, y Artin, cap. 8; alternativa: Romo II, caps. 3–4 y 6, y Shafarevich–Remizov; opcional: *LADR*, cap. 8, y Romo II, cap. 5). Unidad 14: Atiyah–Macdonald, caps. 1–3 y 5–7 (complemento: Ferretti, caps. 1–2, 5 y 8; alternativa: Romo, *ACGAL*, caps. 1–5, 11 y apéndice A, y Sancho). Unidad 15: Atiyah–Macdonald, caps. 8–11, y Matsumura, *Commutative Algebra*, §§25–26 para las diferenciales (registrado ahora, con su numeración verificada en el texto; complemento: Ferretti, caps. 9–10; alternativa: Romo, caps. 6, 8–10 y 12–13). Las tres unidades tienen texto disponible.
- [x] Nombres de las etapas en la página (4 de diciembre): «grado avanzado», «nivel de examen de calificación» y «especialidad», en lugar de G, P1 y P2.
- [x] Para quién es el sitio (4 de diciembre): por ahora es para uso personal; se va a dar a conocer después de usarlo para estudiar. Primero va lo que sirve para estudiar. Lo público (licencia, «Acerca de», «reportar un error», estadísticas, versión en inglés) queda en una etapa final, «Antes de publicar», sin decisiones que la compliquen mientras tanto.
- [x] Licencia (4 de diciembre, decisión tuya): MIT para el código y CC BY-SA 4.0 para los textos de las rutas. Los archivos se agregan en «Antes de publicar».
- [ ] Alojar las fuentes en el sitio. Hay que bajar los archivos de Google Fonts, que tienen licencia OFL.

## Fase 0 · Cimientos

Sin cambios de contenido. Objetivo: que todo se pueda regenerar y verificar desde el repositorio.

- [x] `progtool/rangos.py`: guarda y compara todos los rangos de páginas (772 hoy). Es la red de seguridad del refactor.
- [x] Plantilla de lectores en el repositorio (`progtool/lectores/`): el brief y un tramo de ejemplo.
- [x] `progtool/nueva_ruta.py`: arma una ruta nueva desde la salida de los lectores, sin pisar una ruta existente. Rearma idénticas las siete rutas de segunda etapa.
- [x] Las rutas de `progtool/programs/` pasan a ser la única fuente. Se verificó que estaban sincronizadas con los archivos de entrada de la carpeta temporal, que dejan de usarse.
- [x] Índices de libros como datos: 131 archivos en `progtool/libros/`, y `books.py` pasó de 98 KB a 6 KB. Se verificó que `BOOKS`, las páginas especiales, los 772 rangos y `site/programs.json` quedan idénticos.
- [x] Los chequeos terminan con código de error cuando encuentran problemas.
- [x] GitHub regenera `programs.json`, comprueba que coincide con el del commit y corre los chequeos que no necesitan el texto de los libros, antes de publicar. Se probó en una copia sin los textos: resultado idéntico.
- [ ] Web, arreglos rápidos:
  - [x] ícono;
  - [x] descripción y etiquetas para compartir (sin imagen todavía);
  - [x] rojo oscuro en el texto chico (`--acc-t`), porque el acento da 4,2:1 y el mínimo es 4,5:1;
  - [x] foco de teclado visible también en enlaces y desplegables;
  - [x] cifras del encabezado que no se pisen con la fuente de respaldo (más espacio y respaldo condensado);
  - [ ] fuentes alojadas en el sitio (espera la decisión de bajarlas).
- [x] README: documentar las herramientas nuevas y la regla de única fuente.

## Fase 1 · Modelo de datos

Objetivo: que los datos sostengan todo lo que piden los tres informes. Cada paso con migración y verificación.

- [x] Diseño escrito: [DISENO-MODELO-DE-DATOS.md](DISENO-MODELO-DE-DATOS.md), con la prueba en seco de la migración (las 363 claves de hoy se traducen todas).
- [x] Aprobación del diseño (4 de diciembre): una lectura compartida es una sola marca; las 14 compartidas las reconcilio yo y paso la lista de cambios; identificadores legibles en castellano.
- [x] Identificadores estables: `lectura` en cada unidad (85, revisados a mano) e `id` en cada tramo (373, libro y número). `check/ids.py` los verifica, también en GitHub.
- [x] Migración del progreso guardado a las claves nuevas, con la tabla fija `site/migracion-v1.json` (363 claves), respaldo intacto del original y huérfanos en lugar de borrar. Probada en seco con todas las claves y en el navegador con un progreso de ejemplo (unidades compartidas, pasos agrupados, una clave inválida).
- [x] Catálogo único de lecturas: 85 lecturas en `progtool/lecturas/`, leídas por el generador y los chequeos con `progtool/catalogo.py`. Las 14 compartidas, reconciliadas: lista de cambios en [RECONCILIACION-LECTURAS.md](RECONCILIACION-LECTURAS.md), con dos puntos para revisar. 85 de 103 unidades quedaron idénticas, y en las otras 18 no se perdió ninguna lectura. Cada lectura tiene lugar para `control`. `check/ids.py` impide volver a copiar una lectura en una ruta.
- [x] Revisar la lista de cambios de la reconciliación (4 de diciembre, la hice yo a tu pedido): Romo I queda como complemento en las tres rutas; Munkres, caps. 2–3, queda como alternativa, y en Topología general la nota de la unidad 2 aclara que ahí no hace falta.
- [x] Actualizar `progtool/programs/_plantilla.json` al formato del catálogo: unidades que apuntan a una lectura, modelo de lectura nueva, pesos, etapa y ayuda en claves `_`. Una copia, sin las claves de ayuda, genera una ruta válida.
- [x] Peso de cada referencia (`w`: fuerte, puntual, opt) en `ext` y `pre_ext`: 283 fuertes, 837 puntuales y 24 opcionales. La heurística v3 (`progtool/pesos.py proponer`) propuso; se revisaron a mano 405 (todas las fuertes y opcionales y 70 puntuales al azar) y cambiaron 162, casi todas de fuerte a puntual. Los 115 `pre_ext` son fuertes. En la muestra, 3 de 70 puntuales eran fuertes: puede quedar una veintena mal puesta, que se corrige al usar la ruta. `check/pesos.py` exige el peso, también en GitHub, y el brief de los lectores lo pide.
- [x] Regla «tramos anteriores de otra meta», revisada: el peso decide. Una referencia puntual u opcional solo se consulta; una fuerte a un tramo trae ese tramo y los anteriores del mismo libro, con lo que usan. El mapa de dependencias ya la aplica (antes, citar un tramo arrastraba la meta entera): lo fuerte que pide Forster bajó de 36 a 17 nodos, Moschovakis de 31 a 9 y Simpléctica de 51 a 22. Detalle en el diseño, sección 5.
- [x] Etapa (G, P1, P2) en cada tramo y en cada ruta: 51 tramos en G, 155 en P1 y 167 en P2. Va por libro, según los niveles del informe de áreas, con cortes donde la meta cruza etapas; 12 rutas cruzan. El generador calcula la etapa de cada ruta y `check/etapas.py` exige la de cada tramo, también en GitHub. Detalle en el diseño, sección 6.
- [x] Ubicación estructurada de cada lectura: capítulos o secciones (`ubic`, leída del índice por `progtool/ubicacion.py`) y edición (`ed`) como datos; las páginas como dato secundario. 799 de 803 lecturas y tramos tienen ubicación, y `check/ubicaciones.py` la compara con el texto de cada lectura y con el número de cada tramo (753 comparadas, 0 diferencias), también en GitHub. Se completó el índice de Castellet. Edición conocida en 55 de los 124 libros usados. Mostrarla en la página va en la fase 2.
- [x] Exigencia de cada libro usado (guiada, estándar, densa), con criterios escritos y una nota que la justifique: 41 guiadas, 68 estándar y 19 densas, propuestas a partir del prefacio y páginas de muestra de cada libro. Sirve para estimar el tiempo y para detectar saltos. Reemplaza la «densidad» del primer borrador (informe «La puerta de entrada»).
- [x] Soluciones de cada libro usado (completas, seleccionadas, ninguna): 7, 22 y 99. Solo cuentan los apartados del libro y los solucionarios del Drive que son de ese libro.
- [x] Revisar la propuesta de exigencia y soluciones (4 de diciembre, la hice yo a tu pedido): Vakil pasa a densa; el resto queda como estaba. Detalle en [EXIGENCIA-Y-SOLUCIONES.md](EXIGENCIA-Y-SOLUCIONES.md).
- [x] Rutas de entrada (`entrada`): Medida y Álgebra, las que suben de a poco y entrenan para las demás.
- [x] Salida partida del generador: un índice para la portada y el mapa (`site/data/indice.json`, 300 KB en lugar de 2,35 MB), un archivo por ruta que la página carga al abrirla (`data/rutas/<id>.json`) y un índice de búsqueda (`data/busqueda.json`, para la fase 2). La página muestra lo mismo que antes en las 26 rutas; GitHub verifica y publica `site/data/`.
- [x] Progreso, versión 2: fecha de cada marca, exportar e importar (con confirmación en la página). Notas, avance parcial y desfase ya tienen lugar en el formato; se muestran en la fase 2.
- [x] Tres estados: `marcas` es «leída»; se agregan `practicada` y `comprobada` como mapas aparte, en la misma versión 2 y sin migrar. La página los guarda, importa y exporta; mostrarlos va en la fase 2.
- [x] Chequeos nuevos: exigencia y soluciones en cada libro usado (`check/libros.py`, también en GitHub). Los identificadores y las lecturas sin copiar los verifica `check/ids.py`; los pesos, `check/pesos.py`; las etapas, `check/etapas.py`; la ubicación y la edición, `check/ubicaciones.py`.

## Fase 2 · La web

- [x] «Mi plan» (`#plan`, 4 de diciembre, pedido tuyo): una secuencia de rutas para el largo plazo. Suma lo que cada ruta pide sin contar dos veces lo compartido, da páginas, horas y duración según las horas por semana, avance, orden según las dependencias y qué cubre de la base. Cada ruta tiene «agregar a mi plan». Tu plan de ejemplo (Medida, Topología algebraica, Funcional, Geometría y Aritmética) suma 5.873 pág. y unas 3.506 h, contra 11.786 pág. de sumar las rutas por separado, y cubre 12 de las 14 materias del núcleo.
  - [x] Recorrido por bloques (4 de diciembre, pedido tuyo): las rutas del plan se turnan, cada turno avanza una ruta unas 12 semanas de tus horas (80 h como mínimo) y corta antes si el paso siguiente pide algo de otra ruta; eso entra como bloque «puente» con lo justo que falta. Una lectura compartida aparece una sola vez. Los bloques no dependen del progreso, así que no se mueven; la página marca lo hecho y «estás acá». Con Medida, Topología algebraica y Geometría a 15 h por semana salen 11 bloques.
- [x] Base: escalones previos (`previas`, 4 de diciembre, pedido tuyo). Variedades contaba Munkres caps. 5–8 (formas en ℝⁿ) y Lee 1–16, el mismo tema dos veces: 641 páginas. Ahora la materia es Lee 1–16 (439) y Munkres va en «Antes, si hace falta», como unidad completa que se despliega y se marca, sin contar para darla por hecha. Igual las primeras vueltas guiadas de Grupos y anillos, Galois y Banach y Hilbert. En el recorrido por bloques, Munkres entra como puente donde Lee lo necesita.
- [x] Base: caminos equivalentes que también cuentan (`alternativas`): Galois con la versión de Geometría o con Stewart, el grupo fundamental con Hatcher, cap. 1; desde el 4 de diciembre (lo notaste al sumar Variable compleja y Topología general a tu plan), variable compleja con Stein–Shakarchi, caps. 1–3 y 5, topología general con Munkres, §§12–38, y Banach y Hilbert con Brezis, caps. 1–2, 4–5 y 6. Álgebra lineal queda sin equivalencia: Geometría algebraica no trae determinantes.
- [x] «Por dónde empezar» en la portada (4 de diciembre, pedido tuyo): la base de posgrado, las rutas de entrada (Medida y Álgebra) y la unidad 0, abierto mientras no hay progreso. Álgebra ahora empieza por Artin y deja *Chapter 0* para después de la unidad 2.
- [x] Tarjetas con etapa y costo: páginas propias y páginas después de la base.
  - [x] Etapa en tarjetas, cabecera de cada ruta y tramos (donde la meta cambia de etapa), con los nombres decididos (4 de diciembre).
  - [x] Costo (4 de diciembre): en cada tarjeta, además de las páginas propias, las páginas desde cero contando lo que la ruta pide de otras (solo lo fuerte) y las que quedan si ya hiciste Medida, la base de casi todas. Lo calcula el generador (`costo`).
- [x] «No pide otras rutas» en lugar de «arranca de cero»: hoy Topología algebraica «arranca de cero» y su meta es Hatcher. Ahora dice «no pide otras rutas para arrancar; en el camino usa Medida» (4 de diciembre).
- [x] Exigencia visible en tarjetas y tramos, y una nota en las rutas con saltos: «la meta es más densa que las unidades: leela con …».
  - [x] Exigencia de la meta en tarjetas y cabecera; en cada lectura, la exigencia del libro y si trae soluciones; en los tramos, donde empieza un libro nuevo (4 de diciembre). Cada lectura muestra además su ubicación («caps. 1–4») antes de las páginas, y la edición.
  - [x] Nota en las rutas con saltos de dos niveles: una parte densa de la meta a la que se llega solo con libros guiados. Hoy aparece en Combinatoria (Stanley, después de Harris–Hirst–Mossinghoff); la lectura al lado específica de cada salto va en la fase 3.
- [x] Tiempo estimado por unidad y por ruta, ponderado por exigencia, y el ritmo real a partir de las fechas de las marcas.
  - [x] Tiempo estimado (4 de diciembre): 2,5 páginas por hora en un libro guiado, 1,5 en uno estándar y 1 en uno denso, ejercicios incluidos (`PAGINAS_POR_HORA` en el generador). Horas por unidad, tramo y ruta (propias, desde cero y con Medida hecha), en las tarjetas, la cabecera de cada ruta y «Mi plan».
  - [x] Ritmo real (4 de diciembre): en «Mi plan», las horas estimadas de lo que marcaste en las últimas 8 semanas, por semana, contadas desde el primer día con marcas en ese lapso. No cuenta los días en que marcaste tres pasos o más (suele ser lo que ya sabías) ni las marcas sin fecha. Hace falta llevar dos semanas. Un botón recalcula la duración con ese ritmo.
- [x] Ocho áreas (4 de diciembre, pedido tuyo): «Geometría y topología» tenía 7 rutas y «Álgebra» mostraba solo Representaciones. Ahora: Análisis; Probabilidad y dinámica; Álgebra y geometría algebraica; Teoría de números; Topología; Geometría diferencial y compleja; Fundamentos y lógica; Combinatoria. Las opcionales van dentro de su área, no en una sección aparte. La ruta de Shafarevich se llama «Geometría algebraica» (antes «Geometría»), también en las referencias («Geometría algebraica, unidad 4»).
- [x] Arranque de cada ruta (4 de diciembre, pedido tuyo): lo calcula el generador (`arranque`) y lo muestran tarjetas y rutas con tres barras: «Se empieza de una», «Pide temas de la carrera» (dice cuáles) o «Pide nivel de examen de calificación» (dice qué meta), con qué libro empieza, si hay una primera vuelta guiada y si entra directo por la meta. En cada área van primero las que se empiezan de una. Topología algebraica y Geometría algebraica pasan a ser rutas de entrada; «Por dónde empezar» muestra las cuatro.
- [x] Filtros por área y etapa, y orden por costo (4 de diciembre): en «Todas las rutas», cuatro selectores: área, hasta qué etapa llega, arranque y orden (por área, por costo desde cero o por costo con Medida hecha). Se guardan en el navegador (no en el progreso), con «Quitar los filtros» y la cuenta de rutas anunciada a los lectores de pantalla.
- [x] «Base de posgrado» como vista (`#base`) y como primera tarjeta de «Por dónde empezar», a partir del tronco común: 20 materias (14 en el núcleo) que nombran lecturas y tramos de las rutas, sin copiarlos, en `progtool/base.json` (4 de diciembre). El progreso es el de las rutas; cada materia se puede marcar como «la cubrió mi carrera» y queda como repaso (`cubiertas` en el progreso). Las lecturas y los tramos se despliegan dentro de la base y se marcan ahí; la ruta queda como enlace secundario (a pedido tuyo, para no salir de la base).
  - [x] Diagnóstico de huecos según la carrera: cada materia se marca como cubierta por la carrera y la base muestra lo que falta, con las páginas. Las materias que varían entre licenciaturas están señaladas («varía entre carreras»), así que no depende del plan de la UAI.
  - Las materias que unas licenciaturas tienen y otras no (4 de diciembre, observación tuya): teoría de la medida, análisis funcional, geometría proyectiva, y en álgebra módulos y teoría de Galois, entre otras. Para eso cada lectura necesita una etiqueta de materia (`materia`), y la persona marca cuáles cubrió su carrera; el sitio da esas lecturas como repaso y muestra el resto como hueco. Así no depende solo de la UAI.
  - La etapa de cada tramo separa lo que es de grado de lo que es de primer año de posgrado.
  - El criterio de llegada son los problemas de control, sacados de exámenes de calificación.
  - Contenido nuevo solo donde haya un hueco real (por ejemplo, la aplicación de Riemann, hoy solo en una ruta opcional).
- [x] «Para arrancar» y el mapa solo con lo fuerte; lo puntual como «consulta puntual» (4 de diciembre). En la cabecera de cada ruta, «se apoya en» cuenta solo lo fuerte y «consulta puntual» nombra el resto; en los tramos, cada referencia puntual lo dice. El mapa muestra lo fuerte, y una casilla agrega lo que solo se consulta, con línea punteada: en Simpléctica son 6 nodos en lugar de 18.
- [x] Mapa: modo foco, «qué me falta para llegar a…» y «Lista» como vista principal de todas las rutas (4 de diciembre). Cada unidad y cada tramo de la meta tiene «¿Qué me falta para llegar acá?»: lo pendiente en todas las rutas, siguiendo solo lo fuerte, agrupado por ruta y en orden de dependencias, con horas, descontando lo marcado, lo cubierto por la carrera en la base y la unidad 0 si ya escribís demostraciones. El modo foco (tocar una unidad resalta lo que necesita y lo que habilita) funciona también en la vista «Lista», con el detalle abierto en la misma unidad, y el panel del mapa suma lo que falta. «Todas las rutas» abre como lista y el mapa completo queda como segunda vista.
- [x] Buscador de temas y resultados (portada y cada ruta), sobre `data/busqueda.json`: busca en títulos, temas y resultados clave, sin importar tildes, marca la coincidencia y lleva a la unidad o al tramo (4 de diciembre).
- [x] Rutas con modo resumen por defecto y presentación plegada (4 de diciembre). «Resumen»: cada paso en una línea, con su casilla para marcarlo sin abrirlo, título, libro, capítulos y páginas; nada se abre solo. «Detalle»: lo de antes (temas, etiquetas y el próximo paso abierto). La elección se guarda en el navegador. El plan por fases y «Más sobre esta ruta» pasaron abajo del programa, plegados. La página de Geometría algebraica bajó de unos 7.700 a 4.800 píxeles en escritorio y de unos 11.300 a 8.100 en celular.
- [x] Glosario breve; renombrar «Suponer otras rutas ya hechas» (4 de diciembre). Vista `#glosario` con 22 términos (ruta, libro meta, unidad, tramo, intercalar, lectura principal, complemento, opcional, alternativas, primera vuelta, arranque, se apoya en y consulta puntual, etapa, exigencia, soluciones, base, costo, horas y ritmo, los tres estados, simular, puente, PDF p.); `#glosario/<término>` lleva a uno y lo resalta, y «Volver» regresa adonde estabas. Enlaces desde la portada, cada ruta, la base y «Mi plan». Ahora se llama «Simular que ya hiciste otras rutas» («Es solo una prueba: no cuenta como progreso»), y el titular dice «Si ya hubieras hecho Medida, llevarías…».
- [x] Enlaces directos a cada unidad y tramo (`#ruta/<id>/<lectura o tramo>`, con los identificadores estables): abren la ruta con esa unidad o ese tramo desplegado; cada unidad y cada tramo muestran su enlace (4 de diciembre).
- [x] Apoyos naturales de cada ruta, calculados de las dependencias fuertes: «se apoya en» en la cabecera de cada ruta y en las sugerencias del asistente (4 de diciembre).
- [x] Ficha por área: qué estudia, subáreas, qué falta, adónde seguir (4 de diciembre). `progtool/areas.json` tiene ahora las 8 áreas (sus rutas, color y cruces, antes escritos en `index.html`) y la ficha de cada una, a partir del informe de áreas: qué estudia, subáreas con las rutas que las cubren, las que todavía no tienen ruta (con qué libros empezar y si hay una ruta guardada en esta hoja), adónde seguir y algo para tener en cuenta. El generador verifica que cada ruta esté en exactamente un área. Vista `#area/<id>`, enlazada desde cada área de la portada y desde la cabecera de cada ruta.
- [x] La base en «Mi plan» (4 de diciembre, pedido tuyo): «La base de posgrado y tu plan» dice qué materias del núcleo cubre tu plan, tu carrera o lo que ya hiciste, y para las que faltan, las lecturas y tramos pendientes con enlace y horas. En la base, cada materia dice «en tu plan» o «en parte en tu plan»; `#base/<materia>` abre una.
- [x] «Cómo funcionan los doctorados y de dónde sale la base» (4 de diciembre, pedido tuyo): texto plegable en la base (`explica` y `fuentes` en `base.json`) sobre los tres modelos de doctorado, qué evalúan los exámenes de calificación, de dónde sale la base y para qué sirve si estudiás en la Argentina. En el glosario, «Examen de calificación» y «Tronco común».
- [x] El núcleo de la base en el recorrido por bloques (4 de diciembre, pedido tuyo): lo que le falta al plan del núcleo entra como un turno más, «Núcleo de la base», después de las rutas, con sus puentes. Una casilla lo saca (`perfil.planBase`). Las horas y la duración del plan lo suman, contando lo que sus lecturas piden antes (los bloques con la base menos los bloques sin ella). Con Medida, Topología algebraica y Geometría algebraica a 15 h por semana: unas 858 h más y 3,8 años en lugar de 2,7. Después (pedido tuyo): se elige dónde va (al principio, después de una vuelta por tus rutas o al final; `perfil.basePos`), cada materia se puede sacar de los bloques (`perfil.baseFuera`), la lista de lo que falta dice en qué bloque cae cada una (con enlace) y Lenguaje y demostración, si falta, va siempre primero.
- [x] Los archivos de datos se revalidan en cada carga (`cache: "no-cache"`), para que una página nueva nunca lea un índice viejo del caché.
- [x] Asistente de elección de tres preguntas, después de tener costo y etapa (4 de diciembre): qué área atrae, hasta dónde llegar (examen de calificación o especialidad) y qué está hecho (nada, teoría de la medida o la base). Sugiere hasta tres rutas, ordenadas por etapa y por el costo que corresponde a lo hecho, con sus apoyos naturales («se apoya en»).
- [x] Notas, fechas y ritmo personal (4 de diciembre). «Tus notas» en cada unidad y cada tramo de la meta, también desde la base; se guardan con el progreso mientras escribís (`notas`, por clave de lectura o del primer tramo del paso, así que una lectura compartida comparte su nota) y la línea del paso muestra «nota». Junto a cada casilla marcada, el día en que se marcó. En «Mi plan», «Lo último que marcaste» (con fechas) y «Tus notas», todas juntas. El ritmo personal ya estaba (ritmo real, más arriba).
- [x] Tres estados en cada unidad: leída, practicada, comprobada. La portada sigue contando «leída». Cada unidad tiene «Marcar como hecha», «Hice los ejercicios» y «Pasé el control», y muestra «practicada» o «comprobada» (4 de diciembre).
- [x] «Comprobá» generado de los datos: reescribir dos resultados de `clave` sin el libro, al día siguiente, y una lista de control desde `aprender` (4 de diciembre). En cada unidad (y desde la base), los resultados clave se marcan al reescribirlos y «Al terminar deberías poder» es una lista con casillas; la fila «Comprobá» explica el método, dice cuánto llevás y, con dos reescrituras y toda la lista, avisa que podés marcar «Pasé el control» (ahí mismo). Se guarda en `lista` del progreso; no bloquea nada. Si una lectura trae `control` (fase 3), sus problemas aparecen ahí.
- [x] Protocolo de autocorrección y caminos de retroalimentación (libros con soluciones, grupos de estudio, foros, Lean, asistentes de IA con sus límites), plegados (4 de diciembre). Dentro de «Comprobá» de cada unidad (y desde la base), plegado: qué libros de esa unidad traen soluciones (principal, complementos y alternativas), las cinco preguntas para revisar una demostración propia y seis caminos para pedir una corrección, cada uno con sus límites. Texto tomado del informe «La puerta de entrada», sección 5.5 y anexo.
- [x] Unidad 0 recomendada, no opcional, para quien nunca escribió demostraciones, con una pregunta corta.
  - [x] Primer paso (4 de diciembre): «Por dónde empezar» la recomienda y es la primera materia de la base.
  - [x] La pregunta corta (4 de diciembre): «¿Ya escribiste demostraciones?». Con «No, nunca» o «Algunas, me cuesta», la unidad 0 pasa a ser el primer paso de las rutas que la tienen y aparece como «recomendada para vos».
- [x] Marca de versión libre y legal (4 de diciembre). Se verificaron en sus páginas los 9 de la lista y 4 candidatos más: quedan marcados 6 con el enlace oficial y una nota (*MIRA*, *LADR* y Hatcher en el sitio del autor; Leinster en arXiv; Vakil, notas gratuitas del autor; Leary–Kristiansen, libro abierto de SUNY Geneseo). Sin confirmar: Cannas da Silva y Moschovakis (el PDF está en la página del autor pero no dice que sea de descarga permitida), Durrett y Judson (el sitio no respondió), Blitzstein–Hwang (redirige a un Drive sin verificar); Diestel ofrece solo una vista previa y Stanley ya no está gratis. `libre` en `progtool/libros/`, validado por `check/libros.py`.
- [x] Páginas impresas en lugar de «PDF p.» (4 de diciembre, pedido tuyo). `progtool/impresas.py` lee de cada página del texto el número impreso (encabezado o pie; dígitos partidos; una segunda numeración del escaneo; capítulos fuera de orden) y guarda el corrimiento por tramos (`impresas`); el generador da `pa`/`pb` a cada lectura y tramo. 118 libros tienen páginas impresas, 745 de 766 lecturas y tramos; en 2.750 páginas al azar hay menos de 1 % dudosas. Los 21 restantes (Cox–Little–O'Shea, Hrbacek–Jech, Meiss, Munkres *Analysis on Manifolds*, Rojo I y II y Taylor, sin numeración legible en el texto, y una lectura de Munkres *Topology* que cae donde el archivo trae los capítulos fuera de orden) muestran la ubicación y la cantidad de páginas. Las notas al pie que decían «del PDF» se corrigieron.
- [x] Edición y año de cada libro (4 de diciembre, pedido tuyo). Un agente leyó el frente de los 73 libros sin edición (portada, página de copyright, prefacio) con la cita que lo prueba (`progtool/ediciones.py` y la revisión): se cargaron 60 ediciones y 69 años, con la editorial y la cita en `ed_nota`. Hoy 115 de los 128 libros dicen su edición; las páginas muestran «(1ª ed., 2020)». Sin edición: los tres de Pablos Romo (sin texto legible), Taylor y unos pocos que no la declaran. Pendiente: el año de los 55 libros que ya tenían edición.
- [x] Accesibilidad: anunciar los cambios de progreso con `aria-live` (4 de diciembre). Una región `aria-live` anuncia cada marca («Marcado: Medida, unidad 3… Llevás 12 % de Medida»), los ejercicios, el control, las listas de «Comprobá» y las materias cubiertas; y la casilla conserva el foco cuando la página se redibuja, para marcar con el teclado sin perder el lugar.
- [x] Rendimiento: armar el contenido de cada unidad recién al abrirla (4 de diciembre). Las unidades y los pasos de la meta cerrados guardan cómo armar su contenido (`LAZY`) y lo arman al abrirse. Geometría algebraica pasó de unos 5.100 elementos y 290 KB a 1.050 y 64 KB, y redibujar al marcar bajó de 95–140 ms a 45–55 ms.

## Antes de publicar

- [ ] Licencia (ver decisiones).
- [ ] Página «Acerca de»: quién lo hace, cómo se armaron las rutas, qué tan verificadas están.
- [ ] Nuevo «Para quién», con las cuatro barreras: poco conocimiento previo, madurez que se construye en el camino, alguna forma de retroalimentación y meses de constancia. Hay un borrador en el informe «La puerta de entrada».
- [ ] Página «Antes de empezar», que no es una ruta:
  - autodiagnóstico de conocimiento y de forma de estudiar;
  - tres caminos según el perfil, con pocos recursos externos e institucionales (OpenStax *Cálculo 1*, notas de *Álgebra I* de Krick);
  - el consejo de un curso con docente para la primera etapa.
- [ ] «Reportar un error» en cada unidad y tramo (issue de GitHub prellenado).
- [ ] Imagen para compartir.
- [ ] Revisar que ningún texto le hable al autor ni nombre su biblioteca.
- [ ] Opcional: estadísticas sin cookies; versión en inglés.

## Fase 3 · Contenido

- [x] Álgebra conmutativa y multilineal, según la decisión: Atiyah–Macdonald (más Matsumura §26 para las diferenciales) y *LADR* 9 con Roman (ver «Decisiones»).
- [ ] Partir los tramos de más de 60 páginas (Lee 19–22: 106; 14–16: 91; Riemann 6–8: 86; Durrett D3: 80…).
- [ ] Recortar los textos de «Usa» de más de 2.000 caracteres.
- [ ] «Comprobá»: 3 o 4 problemas de los exámenes recopilados por lectura (`control`), de a poco.
- [x] Rampa guiada en la entrada al álgebra (4 de diciembre, pedido tuyo): el álgebra entraba directo por Artin, sin un equivalente de Abbott. Ahora Álgebra tiene tres unidades opcionales con Pinter, *A Book of Abstract Algebra* (grupos, anillos y polinomios, cuerpos y Galois), cada una antes del bloque de Artin del mismo tema y con respuestas a ejercicios elegidos. Las unidades de Álgebra se renumeraron (las de Artin son ahora 2, 4, 5 y 7), y Geometría y Topología algebraica avisan de la rampa en sus unidades de Artin. Gallian, con su manual de soluciones, queda como banco de ejercicios.
- [x] Lógica, unidad 1: Leary–Kristiansen como alternativa guiada a Ebbinghaus–Flum–Thomas, con soluciones (caps. 1–3, y 4–6 para la incompletitud). En la revisión, las demás materias ya entran por un libro guiado (Silverman, Blitzstein–Hwang, Kreyszig, Sasane, Harris–Hirst–Mossinghoff, Dajani–Kalle, Apostol).
- [ ] Lectura al lado en todo salto de dos niveles de exigencia, con un chequeo nuevo (`check/saltos.py`).
- [ ] Control de entrada antes de cada meta densa: problemas de examen y reescrituras de las unidades. Informa, no bloquea.
- [ ] Puentes en las rutas que entran directo por la meta (4 de diciembre, pedido tuyo; sale del `arranque`). Las tres primeras rutas se arman desde cero y las demás se apoyan en ellas, a propósito; pero 8 rutas no tienen ninguna unidad entre lo que piden y la meta. Está bien cuando lo que piden es una meta entera (Simpléctica después de Lee). Faltan puentes en tres:
  - [ ] Teoría descriptiva: de espacios métricos directo a Moschovakis, un libro denso. Es el salto más brusco.
  - [ ] Superficies: de topología con cocientes directo a Forster, con 40 páginas propias.
  - [ ] Clases características: directo a Milnor–Stasheff, un libro denso, aunque después de todo Lee.
- [ ] Que `check/saltos.py` marque además toda ruta que entre directo a una meta densa, o que pase de temas de la carrera a la meta sin ningún puente (`arranque`: `directo` con `rampa` densa, o con nivel `carrera`).
- [x] Renombrar la ruta Riemann (4 de diciembre, decisión tuya): etiqueta «Teoría analítica de números», título «Hacia la teoría analítica de números: la hipótesis de Riemann»; las referencias pasan a «Teoría analítica de números, unidad N». El identificador sigue siendo `riemann`, así que los planes y enlaces guardados no cambian.

## Rutas nuevas guardadas

Recién después de la fase 1, para que nazcan en el modelo nuevo.

- [ ] Topología de baja dimensión (Lickorish, Hatcher *3-Manifolds*, Gompf–Stipsicz; Rolfsen en djvu). Teoría geométrica de grupos con Farb–Margalit o Löh, para conseguir.
- [ ] Álgebra conmutativa (Matsumura).
- [ ] Álgebra homológica (Weibel).
- [ ] Teoría de cuerpos de clases (Neukirch IV–VI).
- [ ] Teoría de homotopía (Hatcher 4 completo, Switzer).
- [ ] Teoría geométrica de la medida (Evans–Gariepy, Mattila).
- [ ] EDP no lineales (Evans, parte III; Gilbarg–Trudinger, para conseguir).
- [ ] Esquemas (Vakil, libre).
- [ ] Combinatoria de segundo año (Alon–Spencer o Zhao, para conseguir).

## Hecho antes del refactor

- [x] Formas modulares, Clases características y Simpléctica (commit `caa6554`).
- [x] Listado de libros que faltan, que se actualiza solo (`LIBROS-PARA-CONSEGUIR.md`, `progtool/para_conseguir.py`).
- [x] Las notas de cada tramo se ven en la página.

## Descartado, con motivo

- Rutas de secundaria, precálculo o cálculo operativo: ya hay buenos recursos, y el proyecto lleva a libros de posgrado.
- Videos, resúmenes o apuntes propios que reemplacen la lectura de los libros.
- Bajar las metas o cambiar un libro meta por uno más fácil.
- Bloquear una ruta hasta aprobar un control: rompe la autonomía, y los controles son autodeclarados.
- Puntos, rachas o medallas: premian la constancia aparente, no el dominio.
- Promesas de tiempo que no salgan de datos reales, y etiquetas de dificultad sin criterio escrito.
- Reorganizar las rutas por área, cambiar libros por los del informe de áreas, calendarios por semestre.
- Rutas para áreas de cruce de nivel de investigación.
