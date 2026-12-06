# Línea de base del modelo v3

Paso 1 del [diseño v3](../DISENO-MODELO-V3.md): lo que el sitio calcula hoy, tomado el 6 de diciembre de 2026 sobre el commit `8478340`, antes de tocar el modelo. Sirve para explicar, después del refactor, cada diferencia que aparezca: toda diferencia tiene que estar en la lista de las esperadas o tener su explicación.

El detalle está en [`linea-base.json`](linea-base.json), que escribe `python3 progtool/linea_base.py --plan` desde `mapa-del-analisis/`. Usa un vocabulario que no depende del modelo: lecturas y tramos por su identificador, y páginas como libro y página. Así se puede comparar aunque algunas lecturas se partan o se unan.

## Qué guarda

- **Rangos:** los 1.251 rangos de todo lo que se lee, por identificador estable.
  - Lecturas (99): lectura principal, complementos, opcionales y alternativas.
  - Tramos (491).
  - Lecturas al lado (294). `progtool/rangos.py`, la red de seguridad anterior, no las guardaba.
- **Por ruta:**
  - su costo (propio, desde cero y tras Medida, en páginas y horas);
  - lo que pide desde cero, con sus páginas;
  - sus pasos en orden, su arranque y su etapa;
  - sus 1.637 referencias a otras rutas tal como están escritas;
  - las rutas en las que dice apoyarse.
- **Por pieza:** lo que «¿Qué me falta?» pide antes de cada una de las 611 (120 unidades y 491 tramos), con la misma regla que la página. Las lecturas que están en varias rutas se guardan una vez por ruta, porque hoy lo que piden antes depende de la ruta (problema 2 del diseño).
- **La base:** las 20 materias y los cuatro recorridos sugeridos.
- **«Mi plan»:** los totales y todos los bloques de cinco planes de ejemplo, leídos de la página en Chrome sin ventana, a 10 h por semana y sin progreso.
- **Índices de libros con defectos,** y si alguno cambia un rango en uso.

## Comprobaciones

- **Las páginas que se reconstruyen coinciden con el costo del generador** en las 36 rutas, desde cero y propias. Es la prueba de que la línea de base cuenta lo mismo que el sitio.
- **Los índices con defectos no tocan ningún rango en uso.**
  - Son 13 libros: entradas sin página, títulos con caracteres nulos o páginas que retroceden. Davidson tiene 34 entradas así, entre ellas los «Exercises for Chapter k» en la p. 37.
  - Esos libros tienen 79 rangos en uso. Se resolvieron otra vez con las entradas defectuosas quitadas o limpiadas, y ninguno cambió.
  - Por eso no se corrigen antes del refactor: quedan en la lista de «después» (sección 9 del diseño).

## Rutas

| Ruta | Propias | Desde cero | Tras Medida | Pide desde cero | Se apoya en (fuerte) |
|---|---:|---:|---:|---|---|
| Medida | 1.395 pág. · 558 h | 1.395 · 558 h | 0 · 0 h | 13 lecturas, 12 tramos | Topología general |
| Topología algebraica | 976 pág. · 624 h | 1.154 · 695 h | 845 · 572 h | 12 lecturas, 13 tramos | Medida |
| Geometría algebraica | 1.973 pág. · 1.269 h | 2.333 · 1.413 h | 1.842 · 1.216 h | 21 lecturas, 11 tramos | Medida |
| Aritmética | 864 pág. · 618 h | 3.265 · 2.033 h | 2.613 · 1.772 h | 28 lecturas, 29 tramos | Geometría algebraica, Medida, Teoría analítica de números |
| Teoría analítica de números | 1.061 pág. · 828 h | 3.413 · 2.155 h | 2.633 · 1.843 h | 31 lecturas, 25 tramos | Aritmética, Medida |
| Diferencial | 1.397 pág. · 931 h | 2.904 · 1.690 h | 2.413 · 1.494 h | 19 lecturas, 25 tramos | Funcional, Geometría algebraica, Medida, Topología algebraica |
| Funcional | 1.136 pág. · 702 h | 2.735 · 1.402 h | 1.360 · 852 h | 18 lecturas, 30 tramos | Medida, Topología algebraica |
| Probabilidad | 564 pág. · 507 h | 1.599 · 921 h | 564 · 507 h | 12 lecturas, 19 tramos | Medida |
| Superficies | 315 pág. · 213 h | 1.640 · 865 h | 772 · 518 h | 18 lecturas, 11 tramos | Diferencial, Medida, Teoría analítica de números, Topología algebraica |
| Representaciones | 508 pág. · 339 h | 2.270 · 1.325 h | 1.779 · 1.128 h | 21 lecturas, 14 tramos | Álgebra, Geometría algebraica, Diferencial, Medida, Topología algebraica |
| Lógica | 748 pág. · 560 h | 1.819 · 1.088 h | 1.510 · 964 h | 13 lecturas, 16 tramos | Geometría algebraica, Medida, Topología algebraica |
| Topología general | 316 pág. · 211 h | 494 · 282 h | 316 · 211 h | 6 lecturas, 11 tramos | Medida |
| Variable compleja | 360 pág. · 273 h | 1.530 · 788 h | 534 · 389 h | 15 lecturas, 11 tramos | Medida |
| Álgebra | 778 pág. · 525 h | 1.550 · 834 h | 1.168 · 681 h | 7 lecturas, 16 tramos | Medida |
| Combinatoria | 709 pág. · 471 h | 2.091 · 1.024 h | 1.465 · 773 h | 13 lecturas, 20 tramos | Medida, Probabilidad |
| Orden y categorías | 465 pág. · 264 h | 1.032 · 538 h | 1.032 · 538 h | 3 lecturas, 15 tramos | Lógica, Medida |
| Análisis armónico | 644 pág. · 448 h | 2.162 · 1.105 h | 787 · 555 h | 17 lecturas, 26 tramos | Medida |
| Dinámica | 896 pág. · 615 h | 2.495 · 1.314 h | 1.120 · 764 h | 17 lecturas, 35 tramos | Medida, Topología algebraica |
| Grupos de Lie | 490 pág. · 254 h | 2.249 · 1.071 h | 1.080 · 603 h | 21 lecturas, 28 tramos | Geometría algebraica, Diferencial, Medida, Representaciones, Topología algebraica |
| Geometría compleja | 342 pág. · 228 h | 3.733 · 2.211 h | 3.081 · 1.951 h | 26 lecturas, 40 tramos | Diferencial, Medida, Superficies, Topología algebraica |
| Análisis estocástico | 494 pág. · 329 h | 2.414 · 1.359 h | 1.255 · 896 h | 15 lecturas, 25 tramos | Funcional, Medida, Probabilidad |
| Álgebras de operadores | 328 pág. · 207 h | 2.314 · 1.178 h | 939 · 628 h | 20 lecturas, 27 tramos | Funcional, Medida |
| Teoría descriptiva | 453 pág. · 397 h | 1.281 · 797 h | 1.103 · 726 h | 10 lecturas, 12 tramos | Lógica, Medida |
| Formas modulares | 528 pág. · 352 h | 4.567 · 2.828 h | 3.787 · 2.516 h | 39 lecturas, 44 tramos | Aritmética, Geometría algebraica, Medida, Teoría analítica de números, Superficies |
| Clases características | 411 pág. · 377 h | 3.293 · 2.061 h | 2.802 · 1.865 h | 23 lecturas, 34 tramos | Diferencial, Topología algebraica |
| Simpléctica | 376 pág. · 311 h | 3.107 · 1.886 h | 2.616 · 1.689 h | 20 lecturas, 34 tramos | Funcional, Diferencial, Medida, Representaciones, Topología algebraica |
| Esquemas | 760 pág. · 679 h | 1.793 · 1.331 h | 1.484 · 1.207 h | 16 lecturas, 21 tramos | Geometría algebraica |
| Cuerpos de clases | 233 pág. · 208 h | 1.581 · 1.112 h | 1.272 · 988 h | 19 lecturas, 20 tramos | Aritmética, Geometría algebraica |
| Homotopía | 246 pág. · 164 h | 1.349 · 825 h | 1.040 · 702 h | 13 lecturas, 20 tramos | Topología algebraica |
| Álgebra homológica | 403 pág. · 356 h | 1.682 · 1.154 h | 1.373 · 1.030 h | 18 lecturas, 15 tramos | Aritmética, Geometría algebraica, Topología algebraica |
| EDP no lineales | 226 pág. · 151 h | 2.677 · 1.363 h | 1.302 · 813 h | 18 lecturas, 30 tramos | Funcional |
| Medida geométrica | 316 pág. · 211 h | 2.578 · 1.297 h | 1.203 · 747 h | 18 lecturas, 30 tramos | Funcional, Medida |
| Baja dimensión | 308 pág. · 190 h | 1.132 · 657 h | 823 · 534 h | 11 lecturas, 17 tramos | Topología algebraica |
| Álgebra conmutativa | 218 pág. · 218 h | 1.174 · 889 h | 1.043 · 837 h | 9 lecturas, 11 tramos | Álgebra homológica, Geometría algebraica |
| Combinatoria probabilística | 218 pág. · 145 h | 2.118 · 978 h | 1.492 · 727 h | 13 lecturas, 16 tramos | Combinatoria, Medida, Probabilidad |
| Cardinales grandes | 209 pág. · 195 h | 1.696 · 1.000 h | 1.387 · 876 h | 12 lecturas, 16 tramos | Lógica |

«Se apoya en» cuenta todas las referencias fuertes de la ruta, también las de sus unidades opcionales: por eso Medida se apoya en Topología general, por su unidad opcional de medidas de Radon.

## Materias de la base

| Materia | Grupo | Páginas | Lecturas | Tramos |
|---|---|---:|---:|---:|
| Lenguaje y demostración | núcleo | 390 | 1 | 0 |
| Análisis real de una variable | núcleo | 244 | 7 | 0 |
| Espacios métricos y cálculo en ℝⁿ | núcleo | 254 | 3 | 0 |
| Teoría de la medida e integración | núcleo | 280 | 2 | 8 |
| Espacios de Banach y de Hilbert | núcleo | 183 | 0 | 4 |
| Variable compleja | núcleo | 208 | 2 | 1 |
| Álgebra lineal | núcleo | 382 | 2 | 0 |
| Grupos y anillos | núcleo | 233 | 2 | 2 |
| Módulos | núcleo | 49 | 1 | 0 |
| Cuerpos y teoría de Galois | núcleo | 71 | 1 | 0 |
| Representaciones de grupos finitos | núcleo | 76 | 1 | 1 |
| Topología general | núcleo | 162 | 2 | 0 |
| Grupo fundamental y recubrimientos | núcleo | 112 | 1 | 0 |
| Homología y cohomología | núcleo | 240 | 1 | 9 |
| Variedades diferenciables | núcleo | 489 | 0 | 12 |
| Distribuciones, Sobolev y EDP | según el área | 321 | 1 | 6 |
| Álgebra conmutativa básica | según el área | 69 | 1 | 0 |
| Categorías y álgebra homológica básica | según el área | 297 | 2 | 3 |
| Geometría proyectiva | según el área | 308 | 1 | 0 |
| Probabilidad con teoría de la medida | según el área | 214 | 1 | 1 |

## «Mi plan»

| Plan (10 h por semana) | Páginas | Horas de las rutas | Más el núcleo de la base | Años | Bloques |
|---|---:|---:|---:|---:|---:|
| Aritmética | 3.273 | 2.040 | 1.787 | 7,4 | 43 |
| Medida, Álgebra, Topología general, Variable compleja, Topología algebraica | 3.570 | 2.056 | 1.052 | 6,0 | 35 |
| Lógica, Cardinales grandes | 1.640 | 1.128 | 2.112 | 6,2 | 41 |
| Medida | 1.395 | 558 | 2.078 | 5,1 | 33 |
| Medida, Topología algebraica, Geometría algebraica | 3.369 | 1.915 | 1.388 | 6,4 | 32 |

## Lo que la línea de base ya muestra

Diferencias que el refactor tiene que corregir, y que la comparación del paso 4 va a ver:
- **Los puentes se nombran por la ruta que aloja la lectura.** En el plan de Aritmética, el segundo bloque es «Geometría algebraica puente, unidades 1, 4–5»: álgebra lineal, grupos y anillos.
- **El resumen de un bloque mezcla libros.** En el plan de Lógica y Cardinales grandes, un bloque dice «Tent y Ziegler 1–I»: el «I» es el primer tramo de Kunen, otro libro.
- **El plan y el costo cuentan distinto la unidad 0.**
  - El costo de Lógica y el de Cardinales grandes incluyen «Lenguaje, demostración y conjuntos» (390 páginas), porque Lógica la pide como fuerte.
  - «Mi plan», sin respuesta a «¿Ya escribiste demostraciones?», la deja afuera de las rutas, pero el turno de la base la pone primera (156 h).
  - Por eso el plan de Lógica y Cardinales grandes da 1.640 páginas, menos que el costo de Lógica sola (1.819).
  - El diseño fija una sola regla (sección 3).
- **El plan de Aritmética da 8 páginas más que su costo** (3.273 contra 3.265). La diferencia no tiene explicación todavía, y la comparación del paso 4 la tiene que aclarar.

Diferencias esperadas en los costos, según el diseño:
- **Grupos de más.** Siete rutas cuentan unas 77 h de «Grupos y acciones» que no necesitan, porque reciben la topología conjuntista por Topología algebraica: Análisis funcional, Dinámica, Superficies de Riemann, Álgebras de operadores, EDP no lineales, Medida geométrica y Cardinales grandes. Cardinales grandes cuenta además Álgebra lineal I, unas 52 h. (Corregido en el paso 2: decía Análisis estocástico en lugar de Superficies de Riemann.)
- **Galois dos veces.** Aritmética pide el Galois de Geometría algebraica antes que el suyo.
- **Lecturas que se pisan.** Al resolver los solapamientos, las páginas quedan iguales pero cambian los identificadores. Por eso se compara por páginas.
