# Hoja de ruta del refactor

Seguimiento del plan de la revisión del 4 de diciembre de 2026 (informe «Revisión y refactor», en `reports/`, sin publicar). Se marca cada casilla cuando el cambio está hecho y verificado. Cada fase termina con los cuatro chequeos en cero (`check/needs.py`, `pages.py`, `refs.py`, `phases.py`) y con `python3 progtool/rangos.py comparar` sin cambios, salvo los que la fase busca a propósito.

Estado: **fase 1 en curso: identificadores y progreso versión 2 hechos; sigue el catálogo de lecturas.**

## Decisiones

- [x] Las fases 0 y 1 van antes de cualquier ruta nueva (4 de diciembre).
- [ ] Atiyah–Macdonald (unidades 14–15) y *LADR*/Roman (unidad 8) como lecturas principales de Geometría, con Pablos Romo de alternativa. Desbloquea Geometría, Aritmética, Riemann y Formas modulares.
- [ ] Nombres de las etapas en la página. Propuesta: «grado avanzado», «nivel de examen de calificación», «especialidad», en lugar de G, P1 y P2.
- [x] Para quién es el sitio (4 de diciembre): por ahora es para uso personal; se va a dar a conocer después de usarlo para estudiar. Primero va lo que sirve para estudiar. Lo público (licencia, «Acerca de», «reportar un error», estadísticas, versión en inglés) queda en una etapa final, «Antes de publicar», sin decisiones que la compliquen mientras tanto.
- [ ] Licencia, al publicar. Propuesta: MIT para el código y CC BY-SA 4.0 para los textos de las rutas.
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
- [ ] Catálogo único de lecturas: 85 lecturas, de las cuales 14 están hoy copiadas entre rutas y 6 ya divergen. Las rutas las referencian y solo agregan lo propio (número, opcional, nota para su meta).
- [ ] Peso de cada referencia (`w`: fuerte, puntual, opt) en `ext` y `pre_ext`. Se propone con la heurística v3 de la revisión y se revisan a mano los unos 300 fuertes.
- [ ] Revisar la regla «tramos anteriores de otra meta»: hoy citar *MIRA*, cap. 9 arrastra los caps. 1–8.
- [ ] Etapa (G, P1, P2) en cada tramo y en cada ruta. 7 metas cruzan etapas.
- [ ] Ubicación estructurada de cada lectura: capítulos o secciones y edición como datos; las páginas como dato secundario.
- [ ] Densidad de cada libro (introductorio, estándar, denso), para estimar semanas.
- [ ] Salida partida del generador: un índice para la portada y el mapa, un archivo por ruta y un índice de búsqueda.
- [x] Progreso, versión 2: fecha de cada marca, exportar e importar (con confirmación en la página). Notas, avance parcial y desfase ya tienen lugar en el formato; se muestran en la fase 2.
- [ ] Chequeos nuevos: pesos presentes y lecturas sin copiar (los identificadores ya los verifica `check/ids.py`).

## Fase 2 · La web

- [ ] Tarjetas con etapa y costo: páginas propias y páginas después de la base.
- [ ] Filtros por área y etapa, y orden por costo.
- [ ] «Base de posgrado» como vista y como primera tarjeta, a partir del tronco común: catálogo sin meta con `pre_ext`.
- [ ] «Para arrancar» y el mapa solo con lo fuerte; lo puntual como «consulta puntual».
- [ ] Mapa: modo foco, «qué me falta para llegar a…» y «Lista» como vista principal de todas las rutas.
- [ ] Buscador de temas y resultados (portada y cada ruta).
- [ ] Rutas con modo resumen por defecto y presentación plegada.
- [ ] Glosario breve; renombrar «Suponer otras rutas ya hechas».
- [ ] Enlaces directos a cada unidad y tramo (`#ruta/<id>/<unidad o tramo>`).
- [ ] Apoyos naturales de cada ruta, calculados de las dependencias fuertes.
- [ ] Ficha por área: qué estudia, subáreas, qué falta, adónde seguir.
- [ ] Asistente de elección de tres preguntas, después de tener costo y etapa.
- [ ] Notas, fechas y ritmo personal.
- [ ] Marca de versión libre y legal en los libros que la tienen (9 confirmados).
- [ ] Accesibilidad: anunciar los cambios de progreso con `aria-live`.
- [ ] Rendimiento: armar el contenido de cada unidad recién al abrirla.

## Antes de publicar

- [ ] Licencia (ver decisiones).
- [ ] Página «Acerca de»: quién lo hace, cómo se armaron las rutas, qué tan verificadas están.
- [ ] «Reportar un error» en cada unidad y tramo (issue de GitHub prellenado).
- [ ] Imagen para compartir.
- [ ] Revisar que ningún texto le hable al autor ni nombre su biblioteca.
- [ ] Opcional: estadísticas sin cookies; versión en inglés.

## Fase 3 · Contenido

- [ ] Álgebra conmutativa y multilineal, según la decisión: Atiyah–Macdonald (más Matsumura §26 para las diferenciales) y *LADR* 9 con Roman.
- [ ] Partir los tramos de más de 60 páginas (Lee 19–22: 106; 14–16: 91; Riemann 6–8: 86; Durrett D3: 80…).
- [ ] Recortar los textos de «Usa» de más de 2.000 caracteres.
- [ ] «Comprobá»: 3 o 4 problemas de los exámenes recopilados por unidad.
- [ ] Renombrar la ruta Riemann: etiqueta «Teoría analítica de números», con la hipótesis de Riemann como subtítulo.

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
