# Diseño del modelo, versión 3: lecturas, materias y rutas

Aprobado el 6 de diciembre de 2026, con las decisiones de contenido de [DECISIONES-V3.md](DECISIONES-V3.md), que también se aprobaron y corrigen este documento donde lo dicen (la regla de páginas compartidas, en la sección 2.1). Reemplaza las partes de la [versión 2](DISENO-MODELO-DE-DATOS.md) que tratan de unidades, requisitos y base. El resto de la versión 2 sigue valiendo: los identificadores, el formato del progreso, los pesos, la etapa, la exigencia y la salida partida.

Nadie usa el sitio todavía. Por eso este diseño no conserva compatibilidad con nada y no migra progreso de nadie: corrige el modelo de raíz.

## 1. Por qué

### El problema

Hoy una misma pieza cumple tres papeles a la vez. «Geometría algebraica, unidad 4» es la lectura «Grupos y acciones», pero también es la casa de grupos en el sitio y el cuarto paso de esa ruta. Como esos tres papeles van juntos, aparecen cinco problemas.

1. **Los requisitos nombran rutas, no temas.**
   - Las rutas se citan entre sí 1.637 veces, y 884 de esas referencias van a unidades.
   - El 80 % de las que van a unidades (710) apuntan a Medida, Topología algebraica y Geometría algebraica. Esas tres rutas tienen 41 de las 120 unidades.
   - La causa es histórica: fueron las primeras rutas, y cada una se armó con toda la base de la carrera que necesitaba. Las 33 rutas que vinieron después le piden esa base a donde ya estaba.
   - Por eso Aritmética pide grupos a Geometría algebraica, aunque la misma lectura es la unidad 2 de Álgebra, y Lógica dice que «en el camino usa Topología algebraica y Geometría algebraica».

2. **Lo que hay que leer antes depende de quién aloja la lectura.**
   - Los requisitos de una unidad (`pre`) se escriben en cada ruta, y quien cita esa unidad hereda los de la ruta que la aloja.
   - Hay 16 lecturas que están en más de una ruta, y en 4 lo que piden antes cambia según la ruta.
   - El caso que pesa es la topología conjuntista. En Topología algebraica pide «Grupos y acciones»; en Geometría algebraica y en Topología general no pide nada.
   - Siete rutas la reciben por Topología algebraica y suman unas 77 h de grupos que no necesitan: Análisis funcional, Dinámica, Superficies de Riemann, Álgebras de operadores, EDP no lineales, Medida geométrica y Cardinales grandes. Cardinales grandes suma además Álgebra lineal I, unas 52 h más. (Corregido en el paso 2: la primera versión ponía Análisis estocástico, que no los tenía, en lugar de Superficies de Riemann.)

3. **El orden de la ruta y lo que la lectura necesita están mezclados.** Los 81 `pre` de las rutas dicen a veces «esta lectura lo usa» y a veces «esta ruta prefiere este orden», y el modelo no los distingue.

4. **Hay lecturas que se pisan.** Siete pares de lecturas distintas leen las mismas páginas (sección 5.1). Por ejemplo, Medida 14 y la unidad 1 de Análisis armónico leen las mismas 174 páginas de Stein–Shakarchi con dos identificadores distintos.

5. **Los textos nombran direcciones.** «Geometría algebraica, unidad 7» aparece 1.065 veces escrito en 50 archivos, y los requisitos de cada tramo dentro de su ruta se deducen de esas menciones en la prosa (`upto`).

### Qué tan arreglable es cambiando solo la ruta citada

Se clasificaron las 884 referencias a unidades:

| Referencias | Situación |
|---|---|
| 234 | Ya apuntan a la ruta del tema |
| 143 | La ruta del tema tiene la misma lectura |
| 42 | La ruta del tema tiene otra lectura del mismo tema (Galois) |
| 145 | La ruta del tema lo trae solo en su meta densa, y la versión introductoria vive en otra ruta |
| 116 | El tema no tiene ruta (álgebra lineal, geometría proyectiva) |
| 204 | Lecturas fuera de la base o la unidad 0 |

Cambiar la ruta citada arregla una de cada seis referencias. El resto necesita que los fundamentos tengan una casa que no sea una ruta.

### Lo que confirma el análisis externo

El informe «Análisis exhaustivo de estudio-matematica» (6 de diciembre, en `reports/`, sin publicar) llega por otro camino a los mismos síntomas:
- **Dos ciclos entre rutas.**
  - Teoría analítica de números y Aritmética dependen una de otra. Lo único fuerte que Aritmética le pide a esa ruta es Variable compleja II, una lectura de la base. Con este diseño pasa a su materia y el ciclo desaparece.
  - Geometría diferencial depende de Análisis funcional por la lectura de EDO, y Análisis funcional consulta las formas diferenciales de Geometría diferencial. Las dos lecturas pasan a materias compartidas.
- **La concentración:** Medida es apoyo fuerte de 26 rutas, Topología algebraica de 13 y Geometría algebraica de 10. Es la acumulación de fundamentos que describe el problema 1.

El resto del informe va a la preparación (paso 0), a lo que se corrige dentro del refactor (secciones 3, 4 y 6) o a lo que queda para después (sección 9).

### Lo que está sano y se queda

- El catálogo de lecturas, con una lectura por archivo.
- Los identificadores de lecturas y de tramos.
- El progreso por lectura y por tramo: claves `l:` y `t:`, y los tres estados.
- El costo, que cuenta cada página una sola vez.
- Los pesos de las referencias, la etapa, la ubicación, la exigencia y las soluciones.

## 2. El modelo: tres capas

### 2.1 Piezas: lecturas y tramos

Una **pieza** es algo que se lee y se marca. Hay dos clases:
- **Lectura:** vive en el catálogo (`progtool/lecturas/<id>.json`).
- **Tramo:** es una parte del libro meta de una ruta y vive en esa ruta (`next.rows`).

Las dos clases siguen dos reglas nuevas.

**Dos lecturas del catálogo nunca comparten páginas.** Los siete solapamientos se resuelven separando la parte que sobra o uniendo las lecturas iguales (sección 5.1 y [DECISIONES-V3.md](DECISIONES-V3.md), sección 1). Una unidad sigue siendo una lectura: no se parte el catálogo en capítulos sueltos.

**Una lectura puede leer tramos de la meta de otra ruta**, y sigue siendo una pieza distinta, con sus propios requisitos: leer Stein–Shakarchi, cap. 3, desde Teoría analítica de números pide la variable compleja básica, no los caps. 1–2 que pediría el tramo por el orden de su meta. Esas lecturas se declaran (`lee_tramos`, con los tramos que leen) para que el solapamiento sea a propósito. El progreso lo decide la regla de páginas: una pieza cuenta como hecha si todas sus páginas están en piezas hechas, y eso vale para lecturas y para tramos. Una lectura que lee solo los enunciados de un tramo no lo cubre (`cubre: false`). (Agregado al aprobar las decisiones de contenido.)

**Lo que una pieza necesita antes es de la pieza.** Se escribe una sola vez, como una propiedad del texto, con su peso. En este ejemplo, el peso de grupos y la parte que lo usa son ilustrativos: se confirman en el paso 2.

```json
// progtool/lecturas/topologia-con-cocientes.json
{"id": "topologia-con-cocientes", "t": "Topología conjuntista con cocientes",
 "materia": "topologia-general",
 "requiere": [{"l": "espacios-metricos", "w": "fuerte"},
              {"l": "grupos-acciones", "w": "puntual", "por": "acciones de grupos sobre espacios"}],
 "temas": ["…"], "clave": ["…"], "aprender": ["…"], "main": ["…"], "control": ["…"]}
```

- `por` es optativo. Dice qué parte del texto usa el requisito, para que se pueda verificar, como hoy los `needs`.
- `control` (en las lecturas y en los tramos): los problemas de examen de la pieza, cada uno `{t, url, x, sol?, ref?}`: el examen y el número de problema, el enlace al examen, el tema, la solución oficial si la hay y dónde se prueba (agregado el 7 de diciembre).
  - `ref` dice dónde se prueba ese resultado, o uno equivalente, en un libro registrado. Se escribe como una lectura al lado, `{book, first, last?, label}`, y `label` dice qué hay ahí: «Teorema 11.43: la prueba completa», «§3.3: la técnica, con un caso parecido».
  - El generador resuelve sus páginas con la misma función que las de `lado`; `check/pages.py` y `check/ubicaciones.py` las verifican igual. La página la muestra plegada debajo del problema («Dónde se prueba»), para abrirla después de intentarlo.
  - Va solo si el libro prueba de verdad eso, la herramienta exacta que pide o un caso muy parecido (y entonces el rótulo lo dice), leído en sus páginas. Si no hay nada que le corresponda de verdad, el problema queda sin `ref`: una referencia floja engaña más que ninguna.
- **Tramos:** en cada tramo, `requiere` reemplaza a `ext` y a `upto`. El texto de `needs` queda como explicación y ya no es la fuente de los datos.
- **Tramos del mismo libro:** sigue valiendo la regla de la versión 2. Un tramo pide los tramos anteriores de su libro, porque la meta se lee en orden. Esos requisitos no se escriben.
  - La excepción (agregada en el paso 5, 6 de diciembre): una materia de la base puede tomar un tramo del medio de un libro meta, y entonces la regla arrastra capítulos que otras lecturas de la base ya dan. En ese caso el tramo dice `sin_anterior`, con el motivo, y la regla no se aplica a él. Lo que use de verdad de los capítulos anteriores se escribe en su `requiere`, como cualquier requisito (por ejemplo, un pasaje que se consulta de pasada). La página muestra el motivo en «Antes de empezar». Se decide leyendo el libro, como los requisitos del paso 2. El orden de la ruta no cambia: sus tramos se leen igual en el orden del libro.
- **Requisito a una materia** (agregado el 6 de diciembre, después del refactor): un requisito puede nombrar una materia de la base, `{"m": "<materia>", "w", "por"}`. Se cumple con el camino de la materia o con cualquiera de sus «vale igual», así que lo que la base ya declara equivalente no se cuenta dos veces. Para contar: si una forma ya está completa (en el cierre, en lo que un paso anterior trajo, en el plan o en lo hecho), no suma nada; si la ruta lee una forma como propia, esa; si ninguna está empezada, el camino de la materia; si no, la que agrega menos páginas. El generador (`pick_option`) y la página (`pickOpt`) aplican la misma regla. Se usa donde un libro necesita lo que da la materia entera y no su desarrollo propio: hoy, Hatcher §2.A y §3.3, que piden «Grupo fundamental y recubrimientos» (DECISIONES-V3.md, sección 12), y desde el 10 de diciembre los requisitos fuertes a Galois, cuyo camino es una sola lectura (sección 13). Si solo hace falta una parte de la materia, se pide esa lectura.

```json
// un tramo de Cardinales grandes
{"num": "17", "id": "jech:17", "requiere": [
  {"t": "kunen80:v-vi", "w": "fuerte"},
  {"l": "cardinales-grandes-primera-vuelta", "w": "fuerte"},
  {"l": "logica-primer-orden", "w": "fuerte"},
  {"t": "tent_ziegler:1-2", "w": "puntual"}]}
```

### 2.2 Materias: la casa de los fundamentos

Una **materia** es un tema compartido. Tiene un camino de piezas en orden, su primera vuelta guiada si la hay, sus opcionales y sus alternativas. Las materias reemplazan a `progtool/base.json` con `progtool/materias.json`. En el ejemplo, `piden` es ilustrativo.

```json
{"id": "galois", "t": "Cuerpos y teoría de Galois", "area": "Álgebra y geometría algebraica",
 "nivel": "nucleo", "etapa": "G", "varia": true,
 "nota": "Extensiones, cuerpos de descomposición, cuerpos finitos y la correspondencia de Galois.",
 "camino": [{"l": "cuerpos-y-galois-artin"}],
 "primera_vuelta": [{"l": "cuerpos-galois-primera-vuelta"}],
 "opcionales": [{"l": "trascendencia"}],
 "alternativas": [{"piezas": [{"l": "galois-stewart"}], "nota": "Más completa y guiada."}],
 "piden": ["harvard", "stanford", "ucla", "unam"]}
```

- **`nivel`** separa tres grupos:
  - `nucleo`: lo que evalúan los exámenes de calificación (las 15 materias de hoy);
  - `area`: lo que piden según el área (las 5 de hoy);
  - `compartida`: un tema de la carrera que usan varias rutas y que no entra en el examen. Hoy no tiene casa (sección 5.5).
- **`area`:** usa las mismas 8 áreas que las rutas, con sus colores. «Según el área» deja de ser un área y pasa a ser un nivel.
- **`camino`:** puede incluir tramos de una meta. Teoría de la medida, por ejemplo, son los tramos de *MIRA*. El tramo sigue viviendo en su ruta; la materia solo lo nombra.
- **`alternativas`:** dice qué piezas valen igual que el camino. Una alternativa terminada cumple los requisitos que apuntan al camino (sección 2.4).
- **`piden`:** son los exámenes que la toman. Hoy esa información está escrita en la nota y pasa a ser un dato.

**Toda pieza tiene una sola casa.** Es una materia si la pieza es un fundamento compartido, o una ruta si es propia de esa ruta: los tramos, y lecturas como «Cuerpos finitos, sumas de Gauss» en Aritmética. La casa decide cómo se nombra la pieza en todo el sitio y adónde lleva su enlace.

### 2.3 Rutas: una meta y lo propio

Una ruta es su libro meta (los tramos), sus lecturas y lo que la ruta dice de cada una:

```json
{"id": "aritmetica", "tag": "Aritmética", "goal": "…", "next": {"rows": ["…"]},
 "units": [{"l": "primeros-pasos-aritmetica", "opt": true, "nota": "…"},
           {"l": "aritmetica-elemental", "uses": "…para qué la usa Neukirch…"},
           {"l": "cuerpos-finitos-y-sumas-de-gauss"}],
 "phases": {"…": "…"}}
```

- **Sin requisitos propios.** Una ruta ya no tiene `pre` ni `pre_ext`: lo que cada pieza necesita está en la pieza.
- **El orden:** el generador lo calcula a partir de los requisitos, con las fases. Una ruta puede pedir otro orden didáctico con `orden`, pero eso no cuenta como requisito.
- **Sin número de unidad.** `n` desaparece del dato. La página numera las unidades por su posición, y nada se refiere a ellas por número.
- **Fundamentos anotados:** una ruta puede listar en `units` una lectura de la base para anotarla, por ejemplo su `uses` («para *MIRA*…»). Igual se muestra como pieza de su materia.
- **Medida, Topología algebraica y Geometría algebraica dejan de ser depósitos de fundamentos.** Sus lecturas de la carrera pasan a sus materias, y las tres rutas quedan como las demás.

### 2.4 Referencias

**Una referencia apunta a una cosa, nunca a una dirección.**
- La forma es `{"l": <lectura>}` o `{"t": <tramo>}`, siempre con su peso.
- No hay referencias «a la materia». Lo que agrupa por materia es la casa de cada pieza.
- **Cuándo se cumple un requisito:** cuando su pieza está marcada, o cuando está marcada una alternativa que su materia declara para esa pieza.
- **El costo** cuenta la pieza del camino. Si alguien ya hizo la alternativa, cuenta lo que hizo.
- **Hasta dónde llega una referencia:** depende del peso, igual que en la versión 2. Una referencia fuerte arrastra lo que su pieza requiere como fuerte; una puntual o una opcional no arrastra nada.

**En la prosa, enlaces simbólicos.** Donde un texto nombra una pieza, una materia o una ruta, lleva un enlace:
- `[[l:grupos-acciones]]`, `[[t:kunen80:v-vi]]`, `[[m:galois]]`, `[[r:logica]]`;
- con otro texto visible: `[[l:grupos-acciones|los grupos]]`.

Cómo funcionan:
- **En la página:** se muestran con el nombre vigente y un enlace a la casa de la pieza.
- **En la búsqueda:** se indexa el nombre.
- **En el generador:** comprueba que cada destino exista.
- **Ningún nombre queda viejo** al mover o renombrar una pieza, porque los textos no lo escriben.

## 3. Lo que calcula el generador

Todo sale de **un solo grafo**: los nodos son las piezas, y las flechas son los `requiere` y la regla de los tramos anteriores.

- **Costo de cada ruta:** propio, desde cero y tras Medida. Sale del cierre fuerte, contando cada página una vez. Ya no depende de qué ruta aloja cada lectura.
- **Camino de cada ruta:** es el orden topológico de lo que la ruta necesita, con las fases y los `orden`.
  - Lleva marcado qué pasos son de la ruta, cuáles son de la base (con su materia) y cuáles son de otras rutas.
  - Hoy una ruta muestra como pasos solo sus unidades, y lo que pide de otras rutas aparece como requisito. Con esto, cada ruta puede mostrar su camino entero desde cero.
  - Un paso de la base o de otra ruta cuyas páginas ya leyeron todas los pasos anteriores no se muestra otra vez: por la regla de páginas ya cuenta como hecho, y el costo cuenta cada página una vez (agregado el 10 de diciembre: era Variable compleja II, repetida en Variable compleja). Los pasos propios de la ruta se muestran siempre.
- **Resumen de cada ruta:** dos listas en lugar de una lista de rutas, cada una partida en lo que pide (fuerte) y lo que solo consulta (puntual).
  - `base`: las materias que pide, cuántas piezas y cuántas horas.
  - `rutas`: las rutas de las que pide piezas propias, es decir, tramos o lecturas cuya casa es esa ruta.
  - Agregado el 10 de diciembre: cuántas horas trae de cada ruta que pide y del resto de la base, cada página una vez. Con las horas propias suman las horas desde cero, y la cabecera de la ruta lo dice así.
- **Cada materia:** su costo, qué rutas la piden (calculado), sus problemas de examen (los `control` de sus piezas) y sus alternativas con su costo.
  - Agregado el 10 de diciembre: lo que su camino pide fuera de los caminos de la base (`fuera`: piezas con casa en una ruta, u opcionales de otra materia) y su costo real con eso (`costo_real`). La ficha de la materia muestra los dos; «Mi plan» y la cabecera de la base cuentan lo que falta del núcleo con lo que piden antes.
- **Dónde una ruta completa una materia** (agregado el 10 de diciembre, `completa`): el paso de la ruta después del cual uno de los caminos de una materia de la base está entero, si ese camino tiene alguna pieza propia de la ruta, con las horas hasta ahí. La página lo muestra como un separador en la lista de pasos («Hasta acá: queda completa la materia…»). Reemplaza a las «paradas» escritas a mano que proponían los informes, y evita partir Funcional o Diferencial.
- **Arranque, saltos, recorridos sugeridos de la base y `req`** («Mi plan»): las mismas reglas de hoy, aplicadas al grafo único.
- **Una sola regla para la unidad 0.** La materia «Lenguaje y demostración» entra en los cálculos solo si la respuesta a «¿Ya escribiste demostraciones?» es «no» o «algunas». Sin respuesta no entra, porque en las rutas es opcional. Hoy «Mi plan» sigue esa regla, pero la base y «¿Qué me falta?» la cuentan cuando no hay respuesta.

**Lo que se corrige de paso** (lo encontró el análisis externo):
- Los recorridos de la base encadenan un tramo con el anterior aunque sea de otro libro. La regla de los tramos anteriores del mismo libro vive en el grafo y vale igual para todo.
- En el cálculo del costo quedó código muerto.
- La expresión regular de etiquetas de rutas no ordena los nombres por largo, así que «Medida» puede tapar a «Medida geométrica». Desaparece con los enlaces simbólicos.
- `nueva_ruta.py` y `catalogo.py` se reescriben para el formato nuevo. Hoy ponen como valor por defecto el plan de la UAI en `carrera` y «Las páginas son del PDF» en la nota al pie, y descartan `primera_vuelta` y `trata`.
- `pesos_heuristica.py` se retira: los pesos viven en cada `requiere`.

**Lo que se borra:**
- leer `upto` de la prosa (`_unit_numbers`);
- los pasos agrupados que quedaban;
- `site/migracion-v1.json` y la migración del progreso v1;
- `progtool/partidos.json` y su manejo en la página;
- el campo `shared` (las lecturas iguales ya no existen);
- el cálculo de cierres en tres lugares. Generador, «¿Qué me falta?» y «Mi plan» usan el mismo grafo: el generador lo publica y la página solo lo recorre con el progreso.

## 4. La página

### 4.1 Rutas

- **«Antes de empezar»** en cada unidad y cada tramo, en tres bloques:
  - **De la base:** las materias, con su estado; se despliegan en piezas.
  - **De otras rutas:** tramos y lecturas propias de otras rutas.
  - **De esta ruta.**
  - Cada requisito se nombra por su pieza («Grupos y acciones») y su materia. El enlace lleva a su casa: la materia en la base, o la unidad o el tramo en su ruta.
- **«El camino desde cero»:** un interruptor que intercala en la ruta los pasos de la base que faltan, en orden y tildados si ya se hicieron en cualquier lado.
- **Tarjetas y cabecera:** dicen «Pide de la base: Grupos y anillos, Módulos, Galois» y «Se apoya en: Lógica (Kunen)». Desaparecen las dependencias falsas, como Lógica que «usa Geometría algebraica».
- **Una lectura de la base vista desde una ruta:** se ve la pieza, con la nota de esa ruta si la tiene y un enlace a su materia.

### 4.2 La base de posgrado, rediseñada

La base pasa a ser la casa de los fundamentos, no una lista de materias.

1. **Cada materia tiene su página** (`#base/<materia>`) con:
   - **qué es:** una nota corta;
   - **el camino:** sus piezas en orden, con su estado, la primera vuelta guiada y las opcionales;
   - **«Vale igual»:** las alternativas, cada una con su costo y su ruta. Hoy están escritas en la nota;
   - **«La piden»:** las rutas que la necesitan, calculadas;
   - **«La toman»:** los exámenes que la piden, en etiquetas;
   - **«¿Ya la tenés?»:** tres problemas de examen de sus piezas y sus resultados clave, antes de marcar «la cubrió mi carrera». Así esa casilla se marca con evidencia y no a ciegas;
   - **el progreso:** compartido con las rutas, como hoy.
2. **Tres grupos en la lista:** el núcleo del examen, según el área y, nuevo, las materias compartidas de la carrera que hoy no tienen casa, como Fourier, EDO, teoría de conjuntos y formas diferenciales en ℝⁿ. Las cifras de la cabecera siguen contando solo el núcleo.
3. **Las mismas áreas y colores que las rutas.**
4. **Notas cortas:** las alternativas y los exámenes salen de la nota y pasan a los campos de la sección 2.2.
5. **Se va «Verla en Topología algebraica, unidad 2».** En su lugar, la pieza se despliega ahí mismo, y abajo dice qué rutas la leen.
   - **Una sola vista de pieza** en las rutas, la base y la búsqueda, sea lectura o tramo: «Comprobá», los tres estados, las lecturas al lado, las notas y el enlace directo.
   - Hoy un tramo desplegado en la base no tiene «Comprobá» ni los tres estados, y la casilla de una lectura no toma en cuenta si ya se hizo en otra ruta. Con una vista única, las dos cosas desaparecen.
6. **Los recorridos sugeridos se quedan,** calculados sobre el grafo único, y también la vista por recorrido.

### 4.3 «Mi plan», búsqueda y mapa

- **«Mi plan»:** los bloques puente se nombran por materia («Puente: grupos y módulos»), no por la ruta anfitriona. El turno del núcleo de la base no cambia.
  - Si algún día aparece un ciclo fuerte entre dos rutas del plan, el orden lo avisa en lugar de romperlo en silencio, como hoy. Con este diseño no debería haber ninguno, y el chequeo de la sección 6 lo exige.
  - El resumen de un bloque nombra cada libro con sus tramos. Hoy puede mezclar dos libros: la línea de base encontró «Tent y Ziegler 1–I», donde «I» es de Kunen.
- **Búsqueda:** cada resultado lleva a la casa de la pieza.
- **Mapa de dependencias:** ya junta en un nodo las lecturas iguales. Ahora cada nodo es una pieza, y las piezas de la base se ven como tales.

## 5. Decisiones de contenido (paso 2)

Son la parte con más riesgo, y van antes que la migración. Propongo yo cada decisión y te paso la lista para revisar, como en la reconciliación del 4 de diciembre.

### 5.1 Los solapamientos

| Hoy | Propuesta |
|---|---|
| `fourier-basico` (Medida 14) y `fourier-primera-vuelta` (Análisis armónico 1): Stein–Shakarchi, *Fourier Analysis*, caps. 1–5, las mismas 174 páginas | Una sola lectura, en la materia nueva Análisis de Fourier |
| `algebra-lineal-ii` (Medida 9: Axler, caps. 5–9) contiene a `autovalores-y-producto-interno` (Geometría algebraica 2: Axler, caps. 5–7), y `algebra-multilineal` (Geometría algebraica 8: Axler, cap. 9, y Roman, caps. 11 y 14) repite el cap. 9 | Cuatro lecturas: Axler 5–7, Axler 8, Axler 9 y Roman 11 y 14. Álgebra lineal II pasa a ser las tres primeras; la avanzada, Axler 9 y Roman |
| `cuerpos-trascendencia-galois` (Geometría algebraica 7) es `cuerpos-y-galois-artin` (Álgebra 7: Artin, caps. 15–16) más Roman, *Field Theory*, cap. 4 | Galois es Artin 15–16, y nace `trascendencia` (Roman, cap. 4). Geometría algebraica y Lógica piden las dos |
| `anillos-modulos-grupos-abelianos` (Topología algebraica 3: Artin, caps. 11–12 y 14) repite `anillos-factorizacion-polinomios` (Artin, caps. 11–12) y la mitad de `modulos` (Artin, cap. 14, y Atiyah–Macdonald, cap. 2) | Tres lecturas: anillos (Artin 11–12), módulos sobre un anillo (Artin 14), y sucesiones exactas, Nakayama y tensor (Atiyah–Macdonald 2). Topología algebraica pide las dos primeras |
| `categorias-y-tensores` (Geometría algebraica 12 y Topología algebraica 6: Aluffi, caps. I, III y VIII) contiene a `categorias-primera-vuelta` (Orden y categorías 2: Aluffi, cap. I) | Dos lecturas: categorías (Aluffi I), y anillos, módulos y álgebra lineal en Aluffi (III y VIII) |
| `distribuciones-y-espectral` (Análisis funcional 6: Folland §§5.4, 8.1–8.4 y 9.1–9.2, y Kreyszig, cap. 9) contiene a `distribuciones-y-fourier` (Análisis armónico 2: lo de Folland) | Dos lecturas: distribuciones (Folland), y teoría espectral de operadores acotados (Kreyszig 9) |

Cada lectura que se parte reparte sus temas, resultados clave, objetivos y problemas de control. Cada una que se une conserva la versión más completa.

### 5.2 Una lectura principal por materia y nivel

La regla del README, «una materia, al mismo nivel, se lee con el mismo libro en todas las rutas», se aplica a dos casos que hoy no la cumplen.

- **Galois:**
  - principal, Artin, caps. 15–16;
  - primera vuelta guiada, la de Álgebra;
  - alternativa, Stewart.
  - Aritmética deja de pedir el Galois de Geometría algebraica antes que el suyo. Pide Galois, y le sirve cualquiera de las tres versiones.
  - Lo que Aritmética necesita y Artin no trae va en una lectura propia de Aritmética. Según la nota de hoy, son los cuerpos abstractos en característica p (Stewart, cap. 17); se confirma en el paso 2.
- **Álgebra lineal:** el camino es Axler 1–4, 5–7, 8 y 9, y el nivel avanzado es Roman. «Autovalores, producto interno y operadores» deja de ser una lectura aparte de Álgebra lineal II.

### 5.3 Los 4 conflictos de requisitos

| Lectura | Hoy | Propuesta |
|---|---|---|
| Topología conjuntista con cocientes (Lee, caps. 2–4) | En Topología algebraica pide grupos; en las otras dos rutas, nada | Grupos como puntual, por la sección de acciones de grupos. Se confirma en el texto |
| Álgebra conmutativa II | En Geometría algebraica pide Galois; en Álgebra conmutativa, no | Se decide leyendo Atiyah–Macdonald, caps. 8–11 |
| Funciones elípticas y formas modulares | En Superficies de Riemann pide continuación analítica; en Formas modulares, no | Se decide leyendo el texto |
| Categorías, módulos y producto tensorial | Cada ruta pide una versión distinta de anillos y módulos | Desaparece con la sección 5.1: pide anillos y módulos |

### 5.4 Los 81 requisitos internos de las rutas

Cada `pre` se clasifica en una de dos clases:
- **«La pieza lo usa».** Pasa al `requiere` de la pieza, con su peso, y con `por` cuando hay que justificarlo.
- **«Solo es el orden de la ruta».** Pasa a `orden` en la ruta.

Si no está claro, se lee el texto. Lo mismo se hace con los 134 `pre_ext`: la mayoría ya tiene peso y pasa directo, pero se revisa que el requisito sea de la pieza y no de la ruta.

### 5.5 Materias nuevas y casas

Hay 35 lecturas compartidas o citadas desde otra ruta que no tienen materia. La propuesta:

- **Materias compartidas nuevas:**
  - Análisis de Fourier;
  - Formas diferenciales en ℝⁿ (`formas-y-stokes`);
  - Ecuaciones diferenciales ordinarias;
  - Teoría de conjuntos;
  - Lógica de primer orden;
  - Probabilidad elemental.
- **Lecturas que se suman a una materia que ya existe, como opcionales:**
  - el álgebra local, a Álgebra conmutativa básica;
  - la topología diferencial, a Variedades diferenciables;
  - los anillos no conmutativos, a Representaciones;
  - el álgebra homológica básica, a Categorías y álgebra homológica básica;
  - la avanzada de Roman, a Álgebra lineal.
- **Casa en una ruta, porque son propias de ella:**
  - en Aritmética: las de aritmética elemental, cuerpos finitos, ecuaciones sobre cuerpos finitos, teoría algebraica de números, p-ádicos y cuerpos de clases;
  - en Teoría analítica de números: funciones aritméticas, caracteres y Dirichlet, y series de Dirichlet;
  - en Geometría algebraica: curvas y variedades afines;
  - en Combinatoria: grafos, combinatoria infinita y enumeración;
  - en Cuerpos de clases: Galois infinita;
  - en Lógica: computabilidad;
  - en Grupos de Lie: grupos lineales, grupos compactos y álgebras semisimples;
  - en Formas modulares: funciones elípticas;
  - en Análisis funcional: EDP con modelos;
  - en Medida: «Después de *MIRA*».

### 5.6 Los textos

Las 1.604 menciones de «unidad N» pasan a enlaces simbólicos con un script, que reutiliza el reconocedor de `check/refs.py`.

- **Cuando la mención es una referencia sola** («ver Geometría algebraica, unidad 7»), se reemplaza directamente.
- **Cuando la frase depende de la ruta** («Quien hizo Geometría algebraica, unidad 7, que lee la versión compacta…»), va a un informe y se reescribe a mano.
- **Rangos** («Medida, unidades 1–7»): se reemplazan por la materia cuando la cubren entera, y por la lista de piezas si no.

## 6. Chequeos

Nuevos o cambiados:
- **Destinos:** cada `requiere` y cada enlace simbólico apunta a una pieza, materia o ruta que existe. No queda ninguna «Ruta, unidad N» escrita.
- **Ciclos:** los requisitos no forman ciclos, y el orden de cada ruta los respeta, `orden` incluido.
- **Páginas:** dos lecturas del catálogo no comparten páginas, y toda lectura que comparte páginas con tramos de otra meta lo declara en `lee_tramos`. Reemplaza a «ninguna lectura copiada».
- **Casas:** toda pieza tiene exactamente una casa. Si la casa es una ruta, la pieza está entre las unidades o los tramos de esa ruta.
- **Materias:** cada materia tiene camino; sus alternativas existen; ninguna pieza está en el camino de dos materias.
- **Pesos:** todo `requiere` lleva `w`, como hoy.
- **Requisitos entre libros meta** (agregado el 10 de diciembre, `check/aristas.py`): lo que el `needs` de un tramo usa de otro libro meta, sea de su ruta o de otra, con un enlace `[[t:…]]` o por el autor y el lugar («Neukirch II.4–II.6»), está en su `requiere`, con cualquier peso, o en su cierre (la regla del libro y los requisitos fuertes). Un requisito a una lectura que lee tramos de una meta (`lee_tramos`) o a una materia cuenta por esos tramos. Lo que no es un requisito (una comparación, una prueba que el libro rehace, un ejercicio, otra referencia de lo que da una lectura que el tramo ya pide, un lugar más adelante en la ruta) se declara como excepción, con su motivo, en el chequeo. Lo encontró el veredicto sobre los informes de estructura: once de las doce rutas con dos libros meta no tenían requisitos entre ellos.
- **Rutas sin ciclos fuertes:** el grafo de rutas que sale de las piezas no tiene ciclos fuertes.
- **Lecturas al lado (`lado`):** se verifican igual que las demás, con las páginas contra el texto y la ubicación contra la etiqueta. Hoy ningún chequeo las mira, y el análisis externo encontró 9 ubicaciones mal leídas.
- **Sin silencios:** ningún chequeo descarta sus propias alertas, como hace hoy `refs.py` con las unidades que no están en la grilla de fases.
- **Estilo, nuevo:** voseo y «el lector» en los textos de rutas y lecturas, «sólo» con tilde, menciones de PDF o Drive, los límites de `lado` y de `aprender`, y que cada ruta tenga dibujo y nombre corto. Los límites valían al principio solo para lo nuevo, y lo que marcaban sobre los textos viejos se corrigió después de la migración de textos, para no revisarlos dos veces; desde el 7 de diciembre valen para todos (sección 9).
- **La página:** `node --check` y la prueba en navegador del paso 0, en el flujo de GitHub.
- **Los que ya existen, adaptados:**
  - `needs.py`: lo que el `uses` de una lectura nombra como tramo tiene que estar en el cierre de ese tramo;
  - `phases.py`, `saltos.py` y `refs.py`.

## 7. Orden de trabajo

Cada paso va con su commit y su verificación.

0. **Preparación,** en commits chicos, para trabajar con red de seguridad:
   - **`site/programs.json` deja de versionarse.** Pesa 3,6 MB, la página no lo usa, se guarda entero en cada commit y el refactor lo va a regenerar muchas veces.
     - Los chequeos lo leen de una carpeta ignorada (`.build/`), y el flujo de GitHub lo genera.
     - GitHub Pages copia solo los archivos que usan las dos páginas.
   - **Higiene del repositorio:** `reports/` y `research_notes/` en `.gitignore`, y el repositorio local compactado (`git gc`), porque hoy son 104 MiB de objetos sueltos.
   - **Un servidor local con el mismo envoltorio que el despliegue** (doctype y viewport), para que la prueba local sea igual a la publicada. El README lo usa.
   - **Una prueba automática en Chrome sin ventana:**
     - abre todas las rutas con todo desplegado, la portada, Rutas, «Mi plan», la base, el glosario y «Acerca de»;
     - falla con un error de consola, con «undefined», «NaN» o «[object», o con desborde a 375 px.
     - Corre en local y, junto con `node --check`, en el flujo de GitHub.
   - **De paso,** porque el repositorio es público y son cambios mínimos:
     - la expresión regular de `pipeline/select_books.py` que nombra sitios de descarga no autorizada;
     - los nombres de archivo de los PDF que muestra `biblioteca.html`;
     - Edwards, que figura como incompleto en `para_conseguir_extra.json` aunque se consiguió entero el 5 de diciembre.
1. **Línea de base.** Un informe con el costo, el cierre y el camino de cada ruta y de cada materia tal como están hoy. Es la referencia para explicar cada diferencia después.
   - Incluye las 294 lecturas al lado, que la red de seguridad actual (`rangos.py`) no guarda.
   - Antes de tomarla se revisa si algún rango en uso depende de un índice con defectos: Davidson tiene diez «Exercises for Chapter k» en la p. 37, hay páginas vacías en dos libros y caracteres nulos en otro. Si algún rango depende de eso, se corrige primero; si no, queda para después.
2. **Decisiones de contenido** (sección 5), con la lista para que la revises. Lo que haga falta leer en los libros lo leen lectores con instrucciones fijas, como los tramos.
3. **Migración automática** (`progtool/migrar_v3.py`): requisitos, casas, materias y textos, con un informe de lo que no pudo convertir solo.
4. **Generador y chequeos.** Se compara con la línea de base, y toda diferencia de costo tiene que estar explicada. Las esperadas son las horas de más que desaparecen y los solapamientos resueltos.
5. **Página:** rutas, base, «Mi plan», búsqueda y mapa.
6. **Documentación:** README, CHEQUEOS, «Acerca de» y el glosario, que suma «materia» y «casa» y cambia «unidad».
   - Corrige también lo desactualizado que encontró el análisis externo: el README dice «veintiséis» rutas y «cuatro chequeos», usa otro puerto y ubica `AREAS` en dos lugares distintos; la línea de estado de la hoja de ruta quedó en la fase 1; el comentario del flujo de GitHub habla de tres chequeos.

Con el paso 3 hecho, los pasos 4 y 5 pueden ir en dos sesiones en paralelo, porque tocan archivos distintos.

## 8. Lo que no se hace

- **No se parte el catálogo en capítulos.** Solo se separan las partes que se pisan.
- **No cambian los identificadores** de las piezas que no se parten ni se unen.
- **No cambia el formato del progreso.** Solo se borra la migración vieja.
- **No cambian los pesos,** salvo los que revise el paso 2.

## 9. Para después del refactor

Lo que el análisis externo encontró y el refactor no toca. Hacerlo antes sería trabajo doble o ensuciaría la comparación con la línea de base:
- **Rendimiento:** marcar una casilla tardaría unos 470 ms porque se redibujan los dibujos de las rutas aunque estén ocultos. Hecho el 6 de diciembre (hoja de ruta, fase 4).
- **Guardado:** si se cierra la página antes de 600 ms, lo último no se guarda. Hay que arreglarlo antes de difundir el sitio. Hecho el 6 de diciembre.
- **Biblioteca:** `biblioteca.html#100%` rompe esa página (arreglado el 6 de diciembre). Además, la biblioteca no tiene enlace desde el sitio.
- **La página:** errores de red que no se avisan, CSS muerto heredado de la biblioteca, estructura para accesibilidad (`<main>`, un pie común) y un botón para elegir el tema claro u oscuro.
- **Índices de libros** con defectos que no afecten rangos en uso, y su causa en `tools/tocx.swift`. Hecho el 6 de diciembre (hoja de ruta): `check/libros.py` impide que vuelvan.
- **Modularizar `index.html`** en archivos fuente con un paso de armado y sumar pruebas unitarias. Conviene con el modelo nuevo ya estable. Hecho el 6 de diciembre (hoja de ruta, fase 4): las fuentes están en `site/src/`, `tools/armar_pagina.py` arma la página y `site/src/pruebas/` tiene las pruebas.
- **Un requisito que se cumple con cualquiera de dos lecturas.** Hecho el 6 de diciembre: el requisito a una materia (sección 2). Hatcher §2.A y §3.3 piden «Grupo fundamental y recubrimientos», y la base ya no lee π₁ dos veces; Lee, *Riemannian Manifolds*, r10–r11 dejó de pedir también Hatcher 1.3. Los 13 tramos que piden explícitamente la lectura de Lee (Lee, *Smooth Manifolds*, Bump, Fulton–Harris, Forster) no pasan a la materia: desde que la materia suma Seifert–van Kampen, siete rutas sumarían van Kampen sin usarlo. Haría falta un requisito a una lectura con su equivalente («la lectura de Lee o Hatcher 1.1–1.3»); por lo que gana (74 h en Clases características y el puente de Lee en los planes con Topología algebraica), queda para más adelante.
- **Contenido:**
  - «Comprobá» en las 16 rutas que no tienen problemas de examen;
  - el 80 % de los libros sin soluciones;
  - los textos que marque el chequeo de estilo. Hecho el 7 de diciembre: los 53 textos viejos fuera de los límites (`aprender` de 3, 7 u 8 oraciones y tramos con más de 2 lecturas al lado) quedaron dentro en dos lotes, de 39 y de 14, y `check/estilo.py` dejó de tolerarlos: los límites (de 4 a 6 oraciones en `aprender`, cada una empezando con un infinitivo, y a lo sumo 2 lecturas en `lado`) valen para todos los textos. Al volverse estricta, la regla del infinitivo marcó un solo texto viejo más, que se corrigió. Las oraciones de `aprender` conservaron su posición y su sentido, porque la página guarda sus casillas por posición.

## 10. Decisiones que necesito

1. ¿Los requisitos son de la pieza, y la ruta solo puede pedir un orden? Recomiendo que sí: es lo que elimina la dependencia de la ruta anfitriona.
2. ¿Las materias son la casa de los fundamentos, con la base rediseñada como en la sección 4.2 y el nivel nuevo de materias compartidas? Recomiendo que sí.
3. ¿Medida, Topología algebraica y Geometría algebraica pierden sus lecturas de la carrera como propias? Sus páginas quedan más cortas y «el camino desde cero» muestra todo. Recomiendo que sí, porque es lo que hace que todas las rutas se lean igual.
4. ¿Los textos pasan a enlaces simbólicos, reescribiendo a mano las frases que dependían de la ruta? Recomiendo que sí.
5. ¿Te parece bien que proponga yo las decisiones de contenido de la sección 5 y te pase la lista para revisar?
