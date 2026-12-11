# Decisiones de contenido del modelo v3

Paso 2 del [diseño v3](DISENO-MODELO-V3.md). Aprobado el 6 de diciembre de 2026, con el cambio al diseño de la sección 2 y las casas y primeras vueltas propuestas en la sección 7; se aplica en el paso 3. Los datos que va a usar la migración están en [`progtool/v3/decisiones.json`](progtool/v3/decisiones.json); esta lista explica cada decisión y su fundamento.

Las preguntas que dependían de los libros las resolvieron dos lectores, leyendo el texto extraído de cada uno. Lam es un escaneo sin texto, así que se leyó con OCR.

## Resumen

- **Requisitos internos de las rutas (81):** 72 quedan como requisitos de la lectura, con peso fuerte, como hoy. 4 cambian de peso y 5 pasan a ser solo el orden de su ruta (sección 4).
- **Requisitos hacia otras rutas (134):** cambian 3, y los que apuntan a lecturas que se parten pasan a sus piezas (sección 5).
- **Requisitos nuevos (4):** son cosas que hoy no estaban anotadas (sección 6).
- **Solapamientos entre lecturas del catálogo:** se resuelven los 7. Se retiran 8 lecturas y nacen 8, con las mismas páginas, más una nueva de Galois con contenido que faltaba (secciones 1 y 3).
- **Lecturas que leen tramos de la meta de otra ruta (8):** se declaran, sin fusionarlas (sección 2).
- **Materias:** son 26, de las cuales 6 son nuevas, y las 100 lecturas tienen casa: 56 en una materia y 44 en su ruta (sección 7).
- **Costo:** con estas decisiones, 24 rutas quedan igual y 12 cambian, todas por razones esperadas (sección 8).

Al armarla aparecieron tres errores de los documentos anteriores, que ya corregí o corrijo acá:
- **Una comprobación mía mal hecha.** Busqué lecturas que se pisan con tramos comparando el nombre del libro con su clave, así que no podía encontrar nada; la rehice con la línea de base y aparecieron las de la sección 2.
- **Una lista equivocada del diseño.** Las rutas que cuentan grupos de más no incluyen Análisis estocástico, que nunca los tuvo, pero sí Superficies de Riemann. Lo corregí en el diseño y en la línea de base.
- **Un solapamiento que se me había pasado:** «Después de MIRA» y las distribuciones leen las dos Folland, §5.4 (7 páginas).

## 1. Solapamientos entre lecturas del catálogo

| Hoy | Queda |
|---|---|
| Medida 14 y Análisis armónico 1 leen las mismas 174 páginas de Stein–Shakarchi, *Fourier Analysis*, caps. 1–5 | Una sola lectura, `fourier-basico` (se retira `fourier-primera-vuelta`), en la materia nueva Análisis de Fourier. Junta los temas y resultados de las dos |
| Álgebra lineal II (Medida 9: Axler, caps. 5–9) contiene «Autovalores, producto interno y operadores» (Geometría algebraica 2: Axler, caps. 5–7); la «avanzada» (Geometría algebraica 8) repite el cap. 9 | Cuatro piezas en el orden del libro: Axler 5–7 (`autovalores-y-producto-interno`), Axler 8 (`operadores-espacios-complejos`, nueva), Axler 9 (`multilineal-y-determinantes`, nueva) y Roman 11 y 14 (`formas-bilineales-y-tensores`, nueva). Se retiran `algebra-lineal-ii` y `algebra-multilineal` |
| Galois de Geometría algebraica = Galois de Álgebra (Artin 15–16) + Roman, *Field Theory*, cap. 4 | `cuerpos-y-galois-artin` y `trascendencia` (nueva). Se retira `cuerpos-trascendencia-galois` |
| Topología algebraica 3 (Artin 11–12 y 14) repite anillos (Artin 11–12) y la mitad de módulos (Artin 14 + Atiyah–Macdonald 2) | Tres piezas: `anillos-factorizacion-polinomios`, `modulos-sobre-un-anillo` (Artin 14, nueva) y `exactas-nakayama-tensor` (Atiyah–Macdonald 2, nueva). Se retiran `anillos-modulos-grupos-abelianos` y `modulos` |
| Categorías, módulos y producto tensorial (Geometría algebraica 12, Topología algebraica 6: Aluffi I, III y VIII) contiene Categorías, primera vuelta (Orden y categorías 2: Aluffi I) | `categorias-primera-vuelta` y `anillos-modulos-tensor-aluffi` (Aluffi III y VIII, nueva). Se retira `categorias-y-tensores` |
| Distribuciones y teorema espectral (Análisis funcional 6) contiene las distribuciones de Análisis armónico 2 y suma Kreyszig, cap. 9 | `distribuciones-y-fourier` y `espectral-acotados` (Kreyszig 9, nueva). Se retira `distribuciones-y-espectral` |
| «Después de MIRA» (Medida 15) y las distribuciones leen las dos Folland, §5.4 | §5.4 queda en «Después de MIRA», y las distribuciones la piden (sección 6) |

Cada lectura que se parte reparte sus temas, resultados clave, objetivos y problemas de control entre sus piezas; eso lo hace la migración, con un informe. Una referencia a una lectura retirada pasa a todas sus piezas, que son las mismas páginas. Hay dos excepciones:
- lo que pedía «Distribuciones y teorema espectral» pasa a las distribuciones, porque es lo que usan los tramos de Evans; Álgebras de operadores, que usa el cap. 9 de Kreyszig, pasa a la teoría espectral;
- lo que pedían las lecturas retiradas lo hereda la pieza que lo usa, y las otras lo reciben por el orden del libro.

## 2. Lecturas que leen tramos de la meta de otra ruta

| Lectura (ruta) | Tramos que lee | Cómo |
|---|---|---|
| Categorías, primera vuelta (Orden y categorías) | Álgebra I.1–I.5 | los mismos, enteros |
| Aluffi III y VIII (Geometría algebraica, Topología algebraica) | Álgebra III.1–III.7 | su parte de Aluffi III |
| Topología general: Tychonoff (Análisis funcional) | Topología general §§30–38 | los mismos, enteros |
| Variable compleja II (Teoría analítica de números) | Variable compleja 3.1–3.9 y 5 | los mismos, enteros |
| Yoneda y límites (Esquemas) | Orden y categorías L4–L5 | los mismos, enteros |
| Series de Dirichlet (Teoría analítica de números) | Variable compleja 6–7 | su parte de Stein–Shakarchi |
| Homotopía y Hurewicz (Clases características) | Homotopía 4.2, y casi todo 4.1 | casi los mismos |
| Cuerpos de clases: los enunciados (Aritmética) | Cuerpos de clases VI.1, VI.5–VI.7 | solo los enunciados de VI.5 |

**Propuesta: no fusionarlas con los tramos.** Leer una pieza dentro de la meta de su ruta no es lo mismo que leerla desde otra ruta. Variable compleja II pide la variable compleja básica, y no los caps. 1–2 de Stein–Shakarchi que pediría el tramo por la regla del orden de la meta. Además, una lectura que lee solo enunciados no equivale al tramo entero.

Por eso este punto corrige el diseño:
- **Piezas separadas:** siguen siendo piezas distintas, cada una con sus requisitos.
- **Declaradas:** se declaran (`lee_tramos`), para que el solapamiento sea a propósito y lo controle un chequeo.
- **El progreso:** lo decide la regla de páginas que ya tiene el sitio: una pieza cuenta como hecha si todas sus páginas están en piezas hechas. Esa regla, que hoy vale para las unidades, pasa a valer también para los tramos.
- **La excepción:** «Cuerpos de clases: los enunciados» no cubre sus tramos (`cubre: false`).
- **El chequeo de que dos piezas no compartan páginas** queda para las lecturas del catálogo entre sí.

## 3. Galois y álgebra lineal: una lectura principal

**Galois.** Los lectores encontraron que hay que separar dos cosas.
- **Artin, caps. 15–16,** trabaja en característica 0 desde §16.4, y su separabilidad en característica p es una proposición y una observación.
- **Stewart, caps. 8–15** (lo que lee hoy Aritmética), trabaja con subcuerpos de ℂ.
- **A Aritmética le falta algo que hoy no tiene:** lo que Neukirch y Silverman usan de cuerpos abstractos. Son la normalidad, la separabilidad y el morfismo de Frobenius, la teoría de Galois para cuerpos abstractos (Stewart §§17.4–17.6) y los ciclotómicos generales (§§21.5–21.6).

La propuesta para la materia «Cuerpos y teoría de Galois»:
- **principal:** Artin 15–16;
- **primera vuelta guiada:** la de Álgebra;
- **opcionales:** el grado de trascendencia (Roman 4) y la pieza nueva `galois-abstracto` (Stewart §§17.4–17.6 y 21.5–21.6, unas 10 páginas);
- **vale igual:** Stewart 8–15.

Qué cambia para quienes la piden:
- Aritmética deja de pedir el Galois de Geometría algebraica antes que el suyo, y su unidad de Galois pasa a ser la versión principal más `galois-abstracto`. Stewart queda como «vale igual» de la materia, al alcance de quien lo prefiera.
- Lo que pedía «Teoría de Galois» (Stewart) pide ahora Galois, en cualquier versión, más `galois-abstracto`. Así pasa con las unidades 3 y 6 de Aritmética, sus tramos y la unidad 1 de Cuerpos de clases.
- `galois-abstracto` queda como opcional de la materia, y no como lectura propia de Aritmética, porque también la usa Cuerpos de clases.

**Álgebra lineal.** El camino es Axler 1–4, 5–7, 8 y 9, y Roman 11 y 14 queda como nivel avanzado opcional. Las referencias a la vieja Álgebra lineal II piden las tres piezas de Axler, así que las páginas quedan iguales. Afinar cuáles necesita cada una queda para más adelante.

## 4. Requisitos revisados en los libros

| Lectura | Pedía (por la ruta) | Queda | Fundamento |
|---|---|---|---|
| Topología con cocientes (Lee, caps. 2–4) | Grupos, fuerte (en Topología algebraica) | Grupos, puntual | Lee usa grupos solo en la última sección del cap. 3 y en algunos problemas; alcanza con subgrupos y coclases |
| Álgebra conmutativa II (Atiyah–Macdonald 8–11, Matsumura §§25–26) | Galois con trascendencia, fuerte (en Geometría algebraica) | Galois, opcional; trascendencia, puntual | No usa grupos de Galois: el Teorema 9.5 cita la separabilidad en característica 0 como ejemplo; el cap. 11 define la dimensión por el grado de trascendencia |
| Representaciones de grupos finitos (Artin 10) | Grupos lineales, fuerte | Grupos lineales, puntual | Solo §10.9, sobre SU₂, usa el cap. 9 |
| Grupos compactos (Kowalski 5) | Grupos lineales, fuerte (en Grupos de Lie) | Grupos lineales, puntual | Haar y Peter–Weyl no los usan; SU₂ y SO₃ aparecen en ejemplos y en §5.6 |
| Topología diferencial (Guillemin–Pollack) | Formas diferenciales y Stokes | Solo el orden de Geometría diferencial | No usa formas ni integración: el análisis entra solo por el teorema de la función inversa |
| Funciones elípticas (Freitag–Busam V–VI) | Continuación analítica (en Superficies de Riemann) | Solo el orden de esa ruta | Trabaja con inversas locales y ramas principales |
| Anillos no conmutativos (Lam) | Representaciones de grupos finitos | Solo el orden de Representaciones | Las álgebras de grupo aparecen como ejemplos; Lam deja las representaciones para su cap. 3, que la lectura no incluye |
| Distribuciones (Folland 8–9) | Topología general: Tychonoff (Munkres 4–5) | Folland, cap. 4 (en «Después de MIRA»), fuerte | Usa redes, espacios localmente compactos, Tychonoff y Stone–Weierstrass de su cap. 4, que Munkres no trae; §5.4 está casi entera montada en eso |
| Distribuciones (Folland 8–9) | La primera vuelta de Fourier con Stein–Shakarchi (en Análisis armónico) | Solo el orden de esa ruta | Folland, cap. 8, desarrolla Fourier desde el principio |
| Teoría de modelos, primera vuelta (Kirby) | Galois con trascendencia, fuerte | Galois, puntual; trascendencia, puntual | Kirby enumera lo básico de cuerpos sin usar grupos de Galois y desarrolla las bases de trascendencia que usa |

## 5. Requisitos hacia otras rutas

De los 134, cambian tres:
- **Teoría de Galois (Aritmética 2):** pedía el Galois de Geometría algebraica. Ya no lo pide, porque es otra versión de lo mismo; pide anillos, que hoy recibía por ahí.
- **Teoría de modelos, primera vuelta (Lógica 3):** queda como en la sección 4.
- **Galois infinita (Cuerpos de clases 1):** pedía Stewart; pide Galois, en cualquier versión, y `galois-abstracto`.

El resto pasa igual, con las lecturas retiradas reemplazadas por sus piezas. Los 1.503 requisitos de los tramos siguen esta misma regla. Los requisitos hacia «Lenguaje, demostración y conjuntos» se quedan, y en los cálculos rige la regla única del diseño: cuenta solo si la persona dice que todavía no escribe demostraciones.

## 6. Requisitos nuevos

- **Teoría espectral (Kreyszig 9) pide Brezis B5 (fuerte) y B6 (puntual).** Trabaja con operadores autoadjuntos en espacios de Hilbert y toma el espectro de su cap. 7. Hoy ese requisito no está anotado: Análisis funcional la lee después de Brezis 1–6 solo por el orden de la ruta.
- **Distribuciones pide «Después de MIRA»** (Folland, cap. 4, y §5.4), según la sección 4.
- **Teoría de Galois (Stewart) pide anillos,** porque construye las extensiones con anillos de polinomios.
- **`galois-abstracto` pide Galois,** porque rehace en general las pruebas para subcuerpos de ℂ.

## 7. Materias y casas

| Materia | Área | Grupo | Camino | Primera vuelta | Opcionales | Vale igual |
|---|---|---|---|---|---|---|
| Lenguaje y demostración | Fundamentos y lógica | núcleo | Lenguaje, demostración y conjuntos | — | — | — |
| Análisis real de una variable | Análisis | núcleo | Números reales · Sucesiones y series · Topología de ℝ y estructura fina · Límites y continuidad · Derivada · Sucesiones y series de funciones · Integral de Riemann y sus límites | — | — | — |
| Espacios métricos y cálculo en ℝⁿ | Análisis | núcleo | Espacios métricos · Espacios de funciones y espacios normados · Cálculo en ℝⁿ | — | — | — |
| Teoría de la medida e integración | Análisis | núcleo | Medida en ℝⁿ: lo que MIRA deja en una dimensión · Medidas de Radon y el teorema de representación de Riesz, con Folland · 8 tramos | — | — | — |
| Espacios de Banach y de Hilbert | Análisis | núcleo | 4 tramos | Análisis funcional, primera vuelta | — | 4 tramos |
| Variable compleja | Análisis | núcleo | Variable compleja básica · Variable compleja II: residuos, principio del argumento y funciones enteras · 1 tramos | — | — | Variable compleja básica; 4 tramos / 7 tramos |
| Álgebra lineal | Álgebra y geometría algebraica | núcleo | Álgebra lineal I: espacios vectoriales y aplicaciones lineales · Autovalores, producto interno y operadores · Operadores en espacios vectoriales complejos · Álgebra multilineal y determinantes | — | Formas bilineales, métricas y producto tensorial | — |
| Grupos y anillos | Álgebra y geometría algebraica | núcleo | Grupos y acciones · Anillos, factorización y polinomios · 2 tramos | Grupos, primera vuelta guiada · Anillos y polinomios, primera vuelta guiada | — | — |
| Módulos | Álgebra y geometría algebraica | núcleo | Módulos sobre un anillo · Sucesiones exactas, lema de Nakayama y producto tensorial | — | — | — |
| Cuerpos y teoría de Galois | Álgebra y geometría algebraica | núcleo | Cuerpos y teoría de Galois | Cuerpos y teoría de Galois, primera vuelta guiada | Independencia algebraica y grado de trascendencia · Teoría de Galois para cuerpos abstractos y cuerpos ciclotómicos | Teoría de Galois |
| Representaciones de grupos finitos | Álgebra y geometría algebraica | núcleo | Representaciones de grupos finitos · 1 tramos | — | Anillos no conmutativos: Wedderburn–Artin, radical de Jacobson y anillos de división | — |
| Topología general | Topología | núcleo | Topología conjuntista con cocientes · Topología general: separación, Tychonoff y espacios de funciones | — | Después de MIRA: topología general y topologías débiles, con Folland | Topología conjuntista con cocientes; 3 tramos / 8 tramos |
| Grupo fundamental y recubrimientos | Topología | núcleo | Grupo fundamental y recubrimientos | — | — | 3 tramos |
| Homología y cohomología | Topología | núcleo | Complejos celulares y superficies · 9 tramos | — | — | — |
| Variedades diferenciables | Geometría diferencial y compleja | núcleo | 12 tramos | — | Topología diferencial: transversalidad e intersección | — |
| Distribuciones, Sobolev y EDP | Análisis | según el área | Distribuciones y transformada de Fourier · 6 tramos | — | — | — |
| Álgebra conmutativa básica | Álgebra y geometría algebraica | según el área | Álgebra conmutativa I: espectro, localización y finitud | — | Álgebra conmutativa II: álgebra local | — |
| Categorías y álgebra homológica básica | Álgebra y geometría algebraica | según el área | Categorías, primera vuelta · Anillos, módulos y álgebra lineal con Aluffi · Álgebra homológica para la topología · 3 tramos | — | Álgebra homológica básica | — |
| Geometría proyectiva | Álgebra y geometría algebraica | según el área | Geometría proyectiva | — | — | — |
| Probabilidad con teoría de la medida | Probabilidad y dinámica | según el área | Martingalas y probabilidad con medida · 1 tramos | Probabilidad con medida, una entrada más gradual | — | 3 tramos |
| Análisis de Fourier | Análisis | compartida (nueva) | Análisis de Fourier | — | — | — |
| Formas diferenciales en ℝⁿ | Geometría diferencial y compleja | compartida (nueva) | Formas diferenciales y teorema de Stokes en ℝⁿ | — | — | — |
| Ecuaciones diferenciales ordinarias | Análisis | compartida (nueva) | Ecuaciones diferenciales ordinarias y sistemas dinámicos | — | — | — |
| Teoría de conjuntos | Fundamentos y lógica | compartida (nueva) | Teoría de conjuntos: ordinales, cardinales y axioma de elección | — | — | — |
| Lógica de primer orden | Fundamentos y lógica | compartida (nueva) | Lógica matemática: completitud, compacidad e incompletitud | — | — | — |
| Probabilidad elemental | Probabilidad y dinámica | compartida (nueva) | Probabilidad elemental | — | — | — |

Notas sobre las materias:
- **Casa en una materia, propuesta:** «Después de MIRA» (Folland, cap. 4, y §§5.3–5.4) pasa a la materia Topología general como opcional, porque ahora la piden las distribuciones además de Análisis armónico y Álgebras de operadores.
- **Primera vuelta guiada, propuesta:** la primera vuelta de análisis funcional (Kreyszig 2–4) lo es de Espacios de Banach y de Hilbert, y la probabilidad gradual, de Probabilidad con teoría de la medida.

**Lecturas con casa en su ruta (44):**

- **Geometría algebraica:** Primer contacto: curvas y variedades afines; Geometría afín.
- **Aritmética:** Aritmética elemental: congruencias, raíces primitivas y reciprocidad cuadrática; Cuerpos de clases: los enunciados, y Chebotarev; Cuerpos finitos, sumas de Gauss y de Jacobi y leyes de reciprocidad superiores; Ecuaciones sobre cuerpos finitos y función zeta; Números p-ádicos; Primeros pasos en aritmética; Teoría algebraica de números de grado.
- **Teoría analítica de números:** Congruencias, caracteres y teorema de Dirichlet; Funciones aritméticas y distribución de los primos; Series de Dirichlet, funciones ζ y L y teorema de los números primos.
- **Diferencial:** Geometría diferencial de curvas y superficies.
- **Funcional:** Ecuaciones en derivadas parciales con modelos; Teoría espectral de operadores autoadjuntos acotados.
- **Superficies:** Funciones analíticas globales: continuación analítica y funciones algebraicas; Funciones elípticas y formas modulares; Funciones multivaluadas, la esfera de Riemann y la continuación analítica: primera idea.
- **Representaciones:** Grupos compactos: medida de Haar y teorema de Peter–Weyl; Grupos lineales: SU₂, SO₃ y el álgebra de Lie de un grupo de matrices; Álgebras de Lie semisimples: estructura, raíces y clasificación.
- **Lógica:** Computabilidad: funciones recursivas, enumerabilidad y grados; Teoría de modelos, primera vuelta.
- **Topología general:** Conjuntos y lógica.
- **Variable compleja:** Funciones armónicas, familias normales y problema de Dirichlet; Geometría de las funciones analíticas.
- **Combinatoria:** Combinatoria infinita; Enumeración; Grafos.
- **Orden y categorías:** Álgebras de Boole a fondo.
- **Análisis armónico:** Lp en análisis armónico, primera vuelta.
- **Dinámica:** Teoría ergódica, primera vuelta.
- **Geometría compleja:** Varias variables complejas y funciones abelianas.
- **Álgebras de operadores:** Convexidad y topologías débiles: Krein–Milman y Krein–Smulian; Espectro, resolvente y álgebras de Banach, primera vuelta.
- **Teoría descriptiva:** Espacios polacos y jerarquía de Borel.
- **Clases características:** Fibrados vectoriales y clases de Stiefel–Whitney y de Chern: primera vuelta; Teoría de homotopía: Hurewicz, fibrados y clases de Serre.
- **Esquemas:** Functores representables, el lema de Yoneda y los límites.
- **Cuerpos de clases:** Teoría de Galois para extensiones infinitas; Cuerpos ciclotómicos y la ley de reciprocidad de Eisenstein.
- **Homotopía:** Grupos de homotopía, lazos y suspensiones: primera vuelta en castellano.
- **Baja dimensión:** Nudos: primera vuelta.
- **Cardinales grandes:** Cardinales grandes: primera vuelta.

## 8. Efecto en el costo

Estimación con las mismas reglas que el generador, sin contar «Lenguaje y demostración» (la regla única del diseño). 24 rutas quedan igual.

| Ruta | Desde cero hoy | Con las decisiones | Diferencia | Por qué |
|---|---:|---:|---:|---|
| Aritmética | 3.265 pág. · 2.033 h | 3.204 pág. · 2.009 h | −61 pág. · −24 h | Galois deja de contarse dos veces (−71 pág.), y suma la teoría de Galois para cuerpos abstractos y los ciclotómicos (Stewart §§17.4–17.6 y 21.5–21.6), que le faltaba (+10 pág.) |
| Teoría analítica de números | 3.413 pág. · 2.155 h | 3.335 pág. · 2.119 h | -78 pág. · -36 h | Galois deja de contarse dos veces |
| Funcional | 2.735 pág. · 1.402 h | 2.654 pág. · 1.359 h | -81 pág. · -43 h | salen los grupos; entra Folland, cap. 4, que piden sus distribuciones |
| Superficies | 1.640 pág. · 865 h | 1.524 pág. · 787 h | -116 pág. · -78 h | salen los grupos |
| Dinámica | 2.495 pág. · 1.314 h | 2.379 pág. · 1.237 h | -116 pág. · -77 h | salen los grupos |
| Álgebras de operadores | 2.314 pág. · 1.178 h | 2.107 pág. · 1.035 h | -207 pág. · -143 h | salen los grupos |
| Formas modulares | 4.567 pág. · 2.828 h | 4.506 pág. · 2.804 h | -61 pág. · -24 h | Galois deja de contarse dos veces |
| Cuerpos de clases | 1.581 pág. · 1.112 h | 1.503 pág. · 1.076 h | -78 pág. · -36 h | Galois deja de contarse dos veces |
| Álgebra homológica | 1.682 pág. · 1.154 h | 1.604 pág. · 1.118 h | -78 pág. · -36 h | Galois deja de contarse dos veces |
| EDP no lineales | 2.677 pág. · 1.363 h | 2.532 pág. · 1.295 h | -145 pág. · -68 h | salen los grupos; las distribuciones piden Folland, cap. 4, en lugar de Munkres, caps. 4–5 |
| Medida geométrica | 2.578 pág. · 1.297 h | 2.433 pág. · 1.229 h | -145 pág. · -68 h | salen los grupos; las distribuciones piden Folland, cap. 4, en lugar de Munkres, caps. 4–5 |
| Cardinales grandes | 1.306 pág. · 844 h | 1.059 pág. · 714 h | -247 pág. · -130 h | salen los grupos y Álgebra lineal I |

La comparación del paso 4 va a repetir esta cuenta con el generador nuevo, y toda diferencia con esta tabla tiene que tener su explicación.

**Corrección del paso 3.** La primera versión de esta tabla daba a Aritmética +10 páginas y +4 h. La estimación había dejado a Stewart como unidad propia de Aritmética y, a la vez, le hacía pedir la versión principal de Galois, así que dentro de Aritmética Galois seguía contado dos veces. Con lo aprobado en la sección 3 (Stewart pasa a «vale igual» y la ruta pide Galois en cualquier versión), Aritmética baja 61 páginas. Lo encontró la verificación de la migración, que calcula el costo leyendo solo el formato nuevo; las otras 35 rutas coincidieron.

## 9. Lo que hace la migración (paso 3), y no esta lista

- **Repartir el contenido** de las lecturas que se parten (temas, resultados clave, objetivos y problemas de control) y escribir los títulos y las notas de las piezas nuevas.
- **Pasar a enlaces simbólicos** las 1.604 menciones de «unidad N».
- **Las notas cortas de las materias y los exámenes que las toman** (`piden`), sacados de las notas de hoy.

## 10. Lo que necesito que decidas

1. ¿Aprobás las decisiones de las secciones 1 a 7 como están?
2. ¿Te parece bien el cambio al diseño de la sección 2? Las lecturas que leen tramos de otra meta quedan como piezas distintas y declaradas, y la regla de páginas pasa a valer también para los tramos.
3. ¿Las dos casas y las dos primeras vueltas propuestas en las notas de la sección 7?

## 11. Agregado en el paso 5: la regla del libro en la base

Aprobado el 6 de diciembre de 2026, al revisar «Mi plan». Un tramo pide el anterior de su libro, porque la meta se lee en orden. Cuando una materia de la base toma un tramo del medio de un libro meta, la regla arrastra capítulos que otras lecturas de la base ya dan. La excepción es `sin_anterior`, con el motivo (diseño, sección 2): la regla deja de aplicarse a ese tramo, y lo que use de verdad de los capítulos anteriores se escribe en su `requiere`. Cuatro lectores leyeron los tres casos en el texto extraído de cada libro.

| Tramo (materia) | La regla pedía | Queda | Fundamento |
|---|---|---|---|
| Aluffi IV.1–IV.3 (Grupos y anillos) | Aluffi I–III | II.8–II.10, puntual; cap. I de Aluffi (`categorias-primera-vuelta`), puntual | Cita I–III con su numeración, pero siempre alcanza con los enunciados, y casi todos están en Artin. La excepción son el segundo y el tercer teorema de isomorfía, que en Artin son ejercicios. Del cap. I usa el vocabulario (el abelianizado como objeto inicial). II.10 no se usa nunca |
| Aluffi IV.4–IV.6 | IV.1–IV.3 (se queda) | Además: III.5–III.7, opcional; cap. I de Aluffi, puntual | La escisión de sucesiones exactas aparece solo en dos comentarios y un ejercicio. El producto en Grp, como propiedad universal |
| Stein–Shakarchi 8.1–8.3 (Variable compleja) | Stein–Shakarchi 1–7 | Variable compleja II (Stein–Shakarchi 3 y 5), fuerte; §§2.5–2.7, puntual | Rouché, el principio del argumento, el módulo máximo y el logaritmo en simplemente conexos son del cap. 3. Lo demás lo dan Sasane 1–5 y Ahlfors 1–3, salvo el teorema de Weierstrass sobre límites uniformes (§2.5). Los caps. 4, 6 y 7 no se usan |
| Hatcher 2.1 (Homología y cohomología) | Hatcher 0–1.3 | Hatcher 0, fuerte; 1.1, puntual | Usa de modo sostenido la homotopía, las equivalencias y los retractos por deformación del cap. 0, que Lee 5–6 no trae. Del cap. 1 usa solo un argumento; §§1.2–1.3 aparecen en dos ejercicios |
| Hatcher §§2.A–2.B, 3.3 | (por 2.1) | 1.1, fuerte, en §2.A; 1.3, fuerte, en §3.3; de pasada, 1.3 en 2.2 y 3.2 y 1.2 en §2.B | π₁ en §2.A (H₁ como abelianizado de π₁) y recubrimientos en §3.3 (el recubrimiento doble orientable) |

Efecto:
- Grupos y anillos deja de arrastrar Aluffi I–III (126 h), y Variable compleja, Stein–Shakarchi 1–7. Ninguna ruta cambia de costo por estos dos casos: las que leen esos tramos ya los tienen.
- En Homología, la base sigue necesitando Hatcher 0–1.3, por §2.A y §3.3.
- Geometría compleja, Simpléctica y Álgebra homológica piden solo §§2.1–2.2: bajan 62 páginas y 41 h desde cero.
- El núcleo de la base en «Mi plan» baja unas 260 h. En el plan de Medida pasa de 2.233 a 1.970 h.

Queda abierto, y viene de antes: la base lee π₁ y recubrimientos dos veces, en Lee (su materia, «Grupo fundamental y recubrimientos») y en Hatcher 0–1.3 (lo que Homología usa de Hatcher). Resolverlo pide un requisito que se cumpla con cualquiera de dos lecturas: es un cambio del modelo.

## 12. Agregado después del refactor: el requisito a una materia

Aprobado el 6 de diciembre de 2026. Resuelve lo que la sección 11 dejó abierto: la base leía π₁ y recubrimientos dos veces, en Lee (su materia) y en Hatcher 0–1.3, porque §2.A y §3.3 de Homología pedían tramos de Hatcher. Un requisito podía nombrar solo una pieza concreta.

**El modelo.** Un requisito puede nombrar una materia de la base: `{"m": "grupo-fundamental", "w": "fuerte", "por": …}`. Se cumple con el camino de la materia o con cualquiera de sus «vale igual», que ya están en `materias.json`. Para contar se aplica una regla, la misma en el generador y en la página:
- si una forma ya está completa (en el cierre, en lo que trajo un paso anterior, en el plan o en lo hecho), no suma nada;
- si la ruta lee una forma como propia, esa;
- si ninguna está empezada, el camino de la materia;
- si alguna está empezada, la que agrega menos páginas.

**Los requisitos que cambian** (los tres leídos en el libro, sección 11; dos pasan a pedir la materia):

| Tramo | Pedía | Pide | Por qué |
|---|---|---|---|
| Hatcher §§2.A–2.B | Hatcher 1.1, fuerte | Grupo fundamental y recubrimientos, fuerte | Usa π₁ de forma sostenida pero elemental: Lee 7 lo da entero |
| Hatcher §3.3 | Hatcher 1.3, fuerte | Grupo fundamental y recubrimientos, fuerte | Usa recubrimientos (el doble orientable): con Lee 11–12 alcanza conocer los resultados |
| Lee, *Riemannian Manifolds*, r10–r11 | la lectura de Lee y Hatcher 1.3, las dos fuertes | solo la lectura de Lee, fuerte | Pedía dos veces lo mismo; para los recubrimientos, Lee cita a Massey. No pide la materia entera: desde que la materia suma Seifert–van Kampen (el mismo día, en la corrección de la bibliografía), pedirla traería también van Kampen, que r10–r11 no usa |

Lickorish, las notas de Hatcher sobre 3-variedades y la lectura de Homotopía siguen pidiendo Hatcher: esas rutas leen a Hatcher, y pasarlas a la materia les sumaría a Lee (unas 33 h más).

**Efecto:**
- Geometría diferencial baja 62 páginas y 41 h desde cero (de 2.904 a 2.842 pág., de 1.690 a 1.649 h).
- Ninguna otra ruta cambia de costo. Clases características sigue pidiendo Hatcher 1 por Hatcher 4.1, que lo usa como parte de su propio libro.
- El núcleo de la base en «Mi plan» baja unas 41 h: Homología ya no trae a Hatcher 1.1–1.3 como puente. Medido con Seifert–van Kampen ya en el camino de la materia: en el plan de Medida, de 1.999 a 1.958 h; en el de Aritmética, de 1.696 a 1.654 h; en el de Lógica y Cardinales grandes, de 2.189 a 2.148 h.
- En Topología algebraica, «Antes de empezar» de §3.3 lista Hatcher 1.1–1.3 como de la ruta, y «¿Qué me falta?» los incluye.

**Candidatos para después, sin aplicar:** 13 tramos de Lee, *Smooth Manifolds*, Bump, Fulton–Harris y Forster piden explícitamente la lectura de Lee sobre grupo fundamental. Pasarlos a la materia ya no conviene: desde que la materia suma Seifert–van Kampen, siete rutas sumarían van Kampen sin usarlo (44 páginas y unas 29 h cada una: Geometría diferencial, Superficies, Representaciones, Grupos de Lie, Geometría compleja, Formas modulares y Simpléctica), y solo bajaría Clases características (112 páginas y 74 h). Haría falta una herramienta más fina, un requisito a una lectura con su equivalente («la lectura de Lee o Hatcher 1.1–1.3»), y por lo que gana queda para más adelante. Lee, *Riemannian Manifolds*, se revisa al migrar a su 2ª edición.

## 13. Agregado el 10 de diciembre: Galois pide la materia

Etapa 2 del plan de acción del 10 de diciembre ([HOJA-DE-RUTA.md](HOJA-DE-RUTA.md)). Los 29 requisitos fuertes a la lectura de la materia Galois (Artin, caps. 15–16) pasan a pedir la materia: `{"m": "galois", "w": "fuerte"}`, con el mismo `por`. Son 23 tramos (Álgebra, Aritmética, Cuerpos de clases, Geometría algebraica, Lógica, Álgebra conmutativa y Álgebra homológica) y 6 lecturas (cuerpos finitos y sumas de Gauss, curvas y variedades afines, Galois para cuerpos abstractos, Galois infinita, teoría algebraica de números y trascendencia). Los puntuales y opcionales siguen pidiendo la lectura: consultan esas páginas.

**Por qué es seguro.** El camino de la materia es una sola pieza, la misma lectura, así que la regla de la sección 12 cuenta lo mismo que antes, salvo que alguien haya hecho la versión de Stewart, que ahora vale igual. No es el caso de la sección 12 con Seifert–van Kampen (una materia de dos piezas, que sumaría lo que no se usa), ni el de la variable compleja básica o las martingalas, que forman ciclos.

**Efecto, medido con el generador.** Ninguna hora cambia: costos de las 36 rutas, costo y costo real de las 26 materias, cierres, pasos, caminos desde cero, marcas de «queda completa» y la base, iguales; también lo que falta del núcleo en «Mi plan». Cambia solo cómo se nombra el requisito en «Antes de empezar» (la materia, con lo que vale igual) y la clave del arranque de Cuerpos de clases (`m:galois`, que la página nombra igual). El mapa de dependencias usaba solo el camino de una materia y no dibujaba la flecha cuando la ruta lee una forma como propia; ahora la dibuja desde esa forma (en Álgebra, Aritmética y Geometría algebraica, la lectura de Galois que listan como unidad), y el mapa queda idéntico al de antes.

## 14. Agregado el 10 de diciembre: la etapa A del modelo v4

Decidida el 10 de diciembre («Sí, etapa A»; [HOJA-DE-RUTA.md](HOJA-DE-RUTA.md), «Modelo v4»). Trabaja sobre el modelo de hoy: no cambia ninguna clave del progreso guardado, ni las materias, ni las rutas, ni el lugar de nada en sus listas. No hay piezas nuevas, recortadas ni fusionadas: eso es la etapa B.

**Cada requisito tiene un tipo** (`tipo` en `requiere`), además de su peso:
- `usa` (el de siempre, que no se escribe): la pieza necesita resultados de la otra;
- `madurez`: conviene leer la otra antes, pero la pieza desarrolla lo que usa; lleva su `por`;
- `consulta`: el libro dice que se tenga a mano, no que se lea antes; es siempre `puntual` y lleva su `por`.

Hoy son 2.533 requisitos: 2.458 `usa`, 69 `madurez` y 6 `consulta` (los cuenta `check/tipos.py`). Las madureces salen de lo que dicen los propios libros: Durrett trae su propia teoría de la medida (Williams queda como puente); Brezis prueba desde cero Hahn–Banach y Baire, los espacios Lᵖ, los de Hilbert y Fredholm (*MIRA* 6, 7, 8 y 10 son una primera vuelta); Hatcher define el producto tensorial, las categorías, Ext y Tor que usa; Aluffi empieza «desde cero» (introducción, p. xvii), así que Artin y Atiyah–Macdonald 2 son primeras pasadas; Shafarevich pide ideales y cocientes y usa el lenguaje de categorías en pocas líneas; Leinster es autocontenido; Vakil desarrolla las categorías, Yoneda y los límites en 1.1–1.4; Weibel 1–3 es la versión densa del álgebra homológica básica; Stein–Shakarchi 1 empieza desde cero (Sasane es el puente). Las consultas son las de Vakil, §0.3.2 (prefacio, p. xx): Aluffi y Weibel son para tenerlos a mano.

**Las cinco aristas dudosas, releídas en los libros:**

| Arista | Queda | Fuente |
|---|---|---|
| Lee 2–4 → espacios métricos | `usa` | El prefacio de Lee supone los espacios métricos (p. viii); el cap. 2 construye la topología métrica sobre la Proposición B.5, y el cap. 4 usa la compacidad secuencial y la completitud |
| Stein–Shakarchi 3.1–3.4 → Ahlfors 1–2 | `madurez` | §3.3 presenta el plano extendido y la esfera de Riemann, y el Teorema 3.4 prueba que las meromorfas en el plano extendido son las racionales restando las partes principales |
| Shafarevich, t. 2 (y t. 1, 1.2–1.3) → categorías | `madurez` | El cap. 5 nombra el isomorfismo de categorías y define el producto fibrado por su propiedad universal; el cap. 6 define functor y functor representable (§4.1); no usa Yoneda ni adjuntos. El t. 1 solo nombra una equivalencia (p. 30) y un functor (p. 154) |
| Munkres → Munkres 1 | `madurez` en §§12–25 y 33–36; `usa` en el resto | §§12–25 usan solo el lenguaje de §§1–7, y 33–36, la recursión y la numerabilidad de ℚ, que da Velleman. Sí usan Munkres 1: §28 (S_Ω y el Teorema 10.3, puntual), el Teorema 32.4 (§10), el Lema 37.1 (Zorn) y el Lema 39.2 (buen orden) |
| Reid y la geometría proyectiva, rampas de Shafarevich | Reid, `madurez` en 1.1 y 2.4–2.6; la proyectiva, `usa` | Shafarevich no supone geometría algebraica previa (prefacio, p. viii) y define él mismo la explosión (Definición 2.6). En cambio, §1.6 usa el plano proyectivo como algo que se recuerda (pp. 17–21), §1.4 da por sabido el criterio de la cónica degenerada (p. 60) y 2.4 usa el grupo proyectivo de la cuádrica (p. 122) |

**El diagrama del autor o el `needs`, en lugar del tramo anterior** (`sin_anterior`, con el requisito real): *MIRA* 10, 11 y 12 (prefacio de *MIRA*: el 10 y el 11 van después del 8; el 12, después del 7); Stein–Shakarchi 5 (pide 3.5–3.9; del cap. 4, solo un ejercicio) y 3.1–3.4 (pide la variable compleja básica en cualquiera de sus formas); Brezis 8 (pide B3–B6, no Hille–Yosida); Durrett 4 (pide 3.1–3.4); Munkres 30–32 y Aluffi III.1–III.4 (piden la topología general y los grupos básicos en cualquiera de sus formas). **Requisitos `usa` que faltaban:** el producto tensorial de Atiyah–Macdonald 2 en Hatcher 3.2 y en Vakil 1.1–1.4 y 14, y B3, B4 y B5 en Brezis 8.

**Equivalencias** (`progtool/equivalencias.json`): ocho temas con dos formas que ya existen, cada una con su título y un `por` común:

| Tema | Una forma | La otra |
|---|---|---|
| Topología general básica | Lee, caps. 2–4 | Munkres, §§12–29 |
| El grupo fundamental y los recubrimientos | Lee, caps. 7–8 y 11–12 | Hatcher, §§1.1–1.3 |
| Baire, Hahn–Banach y sus consecuencias | *MIRA*, cap. 6 | Brezis, caps. 1–2 |
| Álgebra homológica básica | Aluffi, cap. IX | Weibel, caps. 1–3 |
| Teoría básica de grupos | Artin, caps. 2 y 6–7 | Aluffi, cap. II |
| La ecuación del calor | Evans, §§2.1–2.6 | Salsa–Verzini, caps. 1–5 |
| Espacios de Sobolev y problemas elípticos | Evans, caps. 5–6 | Brezis, caps. 8–9 |
| Variable compleja básica | Sasane, caps. 1–5 | Stein–Shakarchi, cap. 1 y §§2.1–2.4 |

Un requisito puede nombrar una equivalencia (`{"e": …}`) y se cumple con cualquier forma, con la regla de la sección 12. Los 26 requisitos fuertes a Lee 2–4 y los 17 al grupo fundamental de Lee pasan a pedir su equivalencia; Pascucci pide la probabilidad con medida como materia y la ecuación del calor como equivalencia. Una equivalencia cumplida cuenta para requisitos y costos y se muestra «cubierta por …», sin tildar sola la unidad (decisión del 10 de diciembre).

**Dos costos.** El **mínimo** sigue los requisitos fuertes `usa` desde el objetivo de la ruta (los tramos de su meta y las unidades obligatorias que ninguna pieza propia pide). El **aconsejado** suma lo que piden con `madurez` las piezas del mínimo y lo que eso usa. Lo que repite otra forma de algo que ya está, sea una equivalencia o un camino de una materia, es **repaso**: va aparte, no suma y no trae sus requisitos; dentro de una ruta, de las dos formas de una equivalencia queda la propia o la que se completa primero. Lo consultado no entra en ninguno. La página muestra el mínimo como cifra principal y el aconsejado siempre al lado, en la cabecera de cada ruta, las tarjetas, «Hasta acá», «Mi plan» y la portada; el orden por costo usa el mínimo.

**Efecto, medido con el generador** (horas desde cero; el detalle por ruta está en el informe de la etapa, en `reports/etapa-a/`): bajan, en el mínimo, Topología algebraica (695 → 567 h), Geometría algebraica (1.312 → 1.057), Funcional (1.359 → 1.233, con 92 h de repaso: Evans 5–6 y *MIRA* 6), Probabilidad (921 → 549, Williams pasa al aconsejado), Variable compleja (788 → 741, Sasane es repaso), Álgebra (678 → 474), Análisis estocástico (1.359 → 968), Esquemas (1.249 → 1.010), Formas modulares (2.769 → 2.573), Clases características (1.736 → 1.532), Homotopía (825 → 697) y otras ocho. El aconsejado es igual al costo de antes o menor, salvo en Topología algebraica (695 → 714 h) y Homotopía (825 → 844 h): Hatcher 3.2 usa ahora Atiyah–Macdonald 2, que es lo único nuevo, y la lectura de Aluffi que pedía antes queda como madurez, así que el aconsejado suma las dos hasta que la etapa B parta Aluffi III. Ningún rango de páginas cambia.

**Queda para la etapa B**, porque necesita piezas nuevas, recortadas o fusionadas, o reapuntar requisitos que hoy piden una pieza concreta: partir Aluffi III; los papeles de repaso de una materia (tom Dieck 11, Munkres 1); Aluffi VII como forma de Galois; Folland en ℝⁿ como raíz; las equivalencias que dependen de piezas nuevas (`e:debiles`); y reapuntar a una equivalencia los requisitos que hoy piden una de sus formas (Evans 8–9 a Sobolev, Matsumura a Weibel).

## 15. Agregado el 10 de diciembre: la etapa B del modelo v4

Decidida el 10 de diciembre («si, continua»; [HOJA-DE-RUTA.md](HOJA-DE-RUTA.md), «Decisiones para la etapa B»). Cambia piezas: algunas lecturas se funden en tramos, otras se parten y entran piezas nuevas. **No se conserva el progreso guardado** (nadie usa el sistema todavía), así que las claves cambian sin tabla de traducción y se retira la migración del progreso viejo: las tablas de `progtool/renombres/`, `applyRenames` y la lectura de la versión 1. Los identificadores retirados siguen en `progtool/lecturas_retiradas.json`, con las piezas que tienen ahora su material, y no se vuelven a usar. Ninguna pieza sale de las listas de una ruta sin que otra con su material quede en su lugar, y los problemas, ejercicios, complementos y alternativas de cada lectura retirada pasan a la pieza que tiene ahora su tema.

**Cuatro fusiones.** Una lectura que leía exactamente las páginas de unos tramos se retira, y lo que la pedía pide esos tramos, cada requisito el que usa:

| Lectura retirada | Tramos | Nota |
|---|---|---|
| Categorías, primera vuelta | Aluffi I.1–I.5 (Álgebra) | Conserva su madurez hacia los grupos de Artin, con un motivo verificado: el cap. I solo usa conjuntos, pero Aluffi escribe para quien ya tuvo algún contacto con el álgebra (introducción, p. xviii) y nombra los grupos como ejemplo de lo que vendrá (pp. 18, 24 y 29). En Orden y categorías eso suma al aconsejado los grupos y el álgebra lineal, que Leinster también da por sabidos (nota al lector, p. vii: lo de una licenciatura) |
| Variable compleja II | Stein–Shakarchi 3.1–3.4, 3.5–3.9 y 5 (Variable compleja) | Entran en el camino de la materia Variable compleja; Forster, Neukirch y Vakil 16 piden uno solo |
| Topología general con Tychonoff | Munkres §§30–32, 33–36 y 37–38 (Topología general) | Piden Munkres 1 como puntual: usan el Teorema 10.3, la recursión y el enunciado del lema de Zorn. Evans 5 ya no pide Munkres: lo usaba solo por Arzelà–Ascoli, que está en Espacios de funciones |
| Functores representables, Yoneda y límites | Leinster 4 y 5 (Orden y categorías) | Vakil 1.1–1.4 los aconseja (madurez), así que Esquemas los nombra como puente (abajo) |

**Seis recortes.** Cada lectura que cruzaba un borde de tema se parte, con los bordes verificados en el índice y en el texto:
- Ahlfors 1–3 → Ahlfors 1–3.1 (opcional, la parte que el diseño llama repaso) y Ahlfors 3.2–3.4, las aplicaciones conformes elementales, obligatoria en Variable compleja; Stein–Shakarchi 3.1–3.4 la pide como opcional, porque presenta él mismo la esfera de Riemann y las fracciones simples.
- Series de Dirichlet → Apostol 11–13, más Stein–Shakarchi 6 y 7, que ya eran tramos de Variable compleja: Γ y la vía theta usan el cap. 6; el 7 queda opcional en Davenport 13–16.
- Aluffi III y VIII → los tramos de Aluffi III de Álgebra, que entran en el camino de Categorías y álgebra homológica básica, y Aluffi VIII como pieza propia, «Functores, producto tensorial, Hom y Ext».
- Hurewicz → Hatcher 4.1 y 4.2, tramos de Homotopía, y las páginas de tom Dieck como pieza propia, opcional en Clases características; Hatcher 4.1 aconseja Aguilar, Gitler y Prieto 1–3 (es la primera pasada).
- «Después de *MIRA*» → Folland, cap. 4 (opcional de Topología general), y Folland, §§5.3–5.4, que es una alternativa en Espacios de Banach y de Hilbert y una forma de la equivalencia nueva de las topologías débiles. Donde una parte ya no hace falta, queda como unidad opcional, sin costo: Folland 4 en Funcional y en EDP no lineales (las lecturas de Folland citan de él solo resultados sueltos, como 4.35, 4.39 y 4.41, y la topología que pide Brezis 3 la da Munkres) y Folland 5.3–5.4 en Álgebras de operadores, Funcional y EDP no lineales (Brezis 3 vale igual).
- «Distribuciones y transformada de Fourier» → Folland, §§8.1–8.4, y Folland, §§9.1–9.2, en el camino de Distribuciones, Sobolev y EDP. En Funcional, la medida en ℝⁿ pasa a obligatoria: la transformada de Fourier en ℝⁿ usa el cambio lineal de variables (2.44), la densidad de las funciones simples con soporte compacto (2.52) y el conjunto de Lebesgue en todo el cap. 8.

**Equivalencias y requisitos.**
- Nueva, `e:debiles`: Folland, §§5.3–5.4, o Brezis, cap. 3 (Folland 5.18, p. 169; Brezis, Teorema 3.16, p. 66). La piden la convexidad y las topologías débiles y las distribuciones (fuerte), y las medidas de Radon y Einsiedler–Ward 11.4–11.7 (puntual). Las distribuciones consultan además del §5.4 lo que Brezis 3 no trae: las topologías definidas por seminormas, los espacios de Fréchet y las Proposiciones 5.15 y 5.16 (pp. 165–168), que usan en C∞(U), S y los espacios periódicos.
- Evans 8–9 pide los espacios de Sobolev (`e:sobolev`: Evans 5–6 o Brezis 8–9). Lo que Brezis solo enuncia queda como requisito puntual de Evans: la continuidad en el tiempo (§5.9.2) en Evans 9.1–9.3, y el lema de Hopf y la autofunción principal (§§6.4.2 y 6.5) en Evans 9.4–9.8 (Brezis, comentarios del cap. 9, p. 320).
- Evans 12 pide también los espacios de Sobolev (`e:sobolev`), con Evans 5 puntual por la desigualdad de Hardy con |x| (§5.8.4) y la de Poincaré en bolas (§5.8.1), que Brezis enuncia solo en otras formas en los comentarios del cap. 9 (pp. 312–313). Evans–Gariepy 4.1–4.6 sigue pidiendo Evans 5: la equivalencia traería también los problemas elípticos (Evans 6 o Brezis 9), que no usa.
- Matsumura 7–9, 16–18 y 22–24 piden el álgebra homológica básica (`e:homologica`: Aluffi IX o Weibel 1–3) en lugar de Weibel 3, con el mismo peso.
- Aluffi VII es una alternativa de la materia Galois. Sus tramos ya no piden la materia (sería un ciclo): piden a Artin como primera pasada, como los demás capítulos de Aluffi.
- Las 17 reglas `reapunta` del catálogo del diseño son las de los recortes, y cada requisito apunta a la parte que usa (Davidson pide solo Folland 4; Grafakos 2.1–2.2 y 3.1–3.3, la transformada de Fourier; Evans 4.1–4.3, la transformada y las distribuciones como madurez, porque prueba Plancherel él mismo, pp. 177–178, y deja fuera las distribuciones, §1.4, p. 10).

**Piezas nuevas.**
- Folland, §§1.4–1.5 (medidas exteriores, Carathéodory, Lebesgue–Stieltjes; 13 h), obligatoria en Teoría de la medida y en Medida: la medida en ℝⁿ y las medidas de Radon usan el teorema de Carathéodory.
- Folland, §9.3 (los espacios Hˢ y el lema de Sobolev; 10 h), en el camino de Distribuciones, Sobolev y EDP, obligatoria en Funcional y opcional en Análisis armónico, porque Grafakos no usa los espacios de Sobolev.
- Vakil, caps. 22–29, en siete tramos (22, 23, 24.1–24.4, 24.5–24.8, 25–26, 27–28 y 29; 143 h): la meta de Esquemas pasa a ser *The Rising Sea* entero y sale de «Después». Llevan `needs`, requisitos, Hartshorne o Matsumura al lado y 14 problemas de examen; sin ejercicios elegidos, que esperan con el resto de la especialidad. Dos son finales de Columbia que reproduce el Stacks Project, solo en 24.5–24.8 y 25–26, donde ningún examen de calificación ni de la Part III trata el tema; la lista de exámenes de la ruta nombra esos dieciséis finales de Columbia (2007–2025).

**Lo que cambia en el modelo.**
- `arranque.puente`: una ruta que entra directo por la meta nombra lo que su primer tramo aconseja leer antes, aunque sea de otra ruta (Leinster 4–5 en Esquemas; la variable compleja básica en Variable compleja). `check/saltos.py` lo acepta como puente.
- La nota de una ruta para profundizar nombra los tramos suyos que otras rutas piden en su mínimo (Stein–Shakarchi 3, 5 y 6; Munkres §§30–38; Aluffi I y III) y después las lecturas de `covered_by`.
- `check/solapes.py` acepta una página de frontera entre dos lecturas, donde una termina y la otra empieza, y las lista (Folland, p. 301, entre las distribuciones y Sobolev L²).
- `lee_tramos` se queda: lo usa la lectura de los enunciados de cuerpos de clases, que lee Neukirch VI con `cubre: false`.
- Hoy son 2.635 requisitos: 2.550 `usa`, 77 `madurez` y 8 `consulta`, y 9 equivalencias.

**Efecto, medido con el generador** (horas desde cero, mínimo / aconsejado, contra `e06889a`; las 21 rutas que no se nombran no cambian; el detalle está en el informe de la etapa, en `reports/etapa-b/`):

| Ruta | Mínimo | Aconsejado | Por qué |
|---|---|---|---|
| Medida | 585 → 598 | 585 → 598 | Folland 1.4–1.5 |
| Funcional | 1.233 → 1.250 | 1.257 → 1.274 | Fourier, distribuciones y Sobolev L² en lugar de las dos lecturas largas, la medida en ℝⁿ obligatoria; Folland 5.3–5.4 queda como unidad opcional, porque las distribuciones consultan del §5.4 solo las topologías por seminormas (repaso, 92 h, sin cambio) |
| Esquemas | 1.010 → 1.152 | 1.155 → 1.234 | Vakil 22–29 (+142); Leinster 4–5 pesan menos que la lectura de Yoneda, que pedía Aluffi III y VIII |
| Variable compleja | 741 → 675 | 741 → 675 | Ahlfors 1–3.1 opcional |
| Teoría analítica de números | 1.849 → 1.833 | 1.849 → 1.833 | Stein–Shakarchi 7 sale del mínimo (opcional en Davenport) |
| Formas modulares | 2.573 → 2.557 | 2.769 → 2.683 | Lo mismo; del aconsejado salen Aluffi III.5–III.7 y VIII, porque Shafarevich aconseja solo los anillos e ideales de Aluffi III.1–III.4 (los módulos y el producto tensorial siguen en el mínimo, con Artin y Atiyah–Macdonald) |
| Análisis armónico | 1.072 → 1.050 | 1.072 → 1.122 | Folland partido; la topología de Lee 2–4 pasa al aconsejado (Folland 4.1 define todo desde cero, p. 113) |
| Álgebras de operadores | 989 → 978 | 989 → 978 | Folland 4 en lugar de la lectura de 42 h; Brezis 3 cumple las topologías débiles y Folland 5.3–5.4 queda como unidad opcional |
| EDP no lineales | 1.250 → 1.158 | 1.250 → 1.258 | Evans 4 aconseja (madurez) la transformada y las distribuciones de Folland |
| Medida geométrica | 1.195 → 995 | 1.195 → 1.209 | Lo mismo; Evans 5 ya no pide Munkres |
| Homotopía | 697 → 654 | 844 → 844 | Aguilar–Gitler–Prieto pasa a madurez de Hatcher 4.1 |
| Clases características | 1.532 → 1.519 | 1.680 → 1.710 | tom Dieck opcional; Aguilar–Gitler–Prieto aconsejado |
| Álgebra | 474 → 474 | 600 → 553 | Artin 15–16 es repaso del aconsejado: Aluffi VII es otra forma de Galois |
| Orden y categorías | 355 → 355 | 382 → 512 | Aluffi I.1–I.5 aconseja los grupos de Artin, que la lectura vieja no pedía |
| Geometría compleja | 1.893 → 1.893 | 1.893 → 1.912 | Aluffi III.5–III.7 aconseja los módulos de Atiyah–Macdonald |

En las materias, Teoría de la medida pasa de 143 a 156 h (costo real, 185 → 187), Distribuciones, Sobolev y EDP de 226 a 235 (373 con lo de fuera) y el costo real de Variable compleja de 208 a 142 h, porque de Ahlfors pide solo las aplicaciones conformes (34 h). De los 1.398 rangos de páginas, cambian 82: los de las lecturas retiradas y nuevas (cada rango que desaparece está en otra pieza; las partes nuevas toman exactamente las páginas de las viejas), los siete tramos de Vakil con sus lecturas al lado, y dos que pasan a su valor correcto con las páginas nuevas de Folland donde una sección empieza a media página (Folland §6.5, complemento de los espacios Lᵖ, y §§1.4–1.5, al lado de Evans–Gariepy 1.1–1.4).

**Queda para la etapa C:** el papel de repaso de una materia (Munkres 1, tom Dieck 11, Durrett 1) y los catálogos de las materias; Folland en ℝⁿ como raíz.

## 16. Agregado el 11 de diciembre: la etapa C del modelo v4

Decidida el 10 de diciembre («Sí, etapa C»; [HOJA-DE-RUTA.md](HOJA-DE-RUTA.md), «Decisiones para la etapa C»). Las materias pasan a ser un dato, con su nivel medido y una página propia, y el examen de calificación pasa a ser un destino. **No se conserva el progreso guardado:** las claves de las materias cambian sin traducción.

**Las materias, una por archivo.** Son 105, en `progtool/materias/<id>.json`, del catálogo del diseño puesto al día con las piezas de la etapa B. Cada pieza, lectura o tramo, está en exactamente una, con un papel: camino (529), alternativa (39), primera vuelta (20), opcional (13) o repaso (5). La casa «ruta» de las lecturas desaparece, y `progtool/base.json` guarda el orden de la base y sus textos.
- Fulton–Harris se parte en dos materias: las lecciones 6–13 (sl₂ y sl₃) y las 14–26 (los grupos clásicos).
- Categorías II (Riehl 5–6) y Topología algebraica II (McCleary, Bott–Tu 2) esperan sus piezas, que son nuevas (etapa E); también Conway IX–X y Kreyszig 10 en Teoría espectral.
- Folland 4 pasa al camino de Espacios de Banach, Lᵖ y Hilbert, antes de Folland 5.3–5.4: así se corta el ciclo entre esa materia y las medidas de Radon.

**Temario, «al terminar» y nota, escritos a mano.** Cada materia tiene de 3 a 8 temas en el orden de su camino, cada uno con los programas de examen que lo toman. Todo programa con marca numérica en la materia aparece en algún tema, y ninguno sin marca. Tiene también de 4 a 6 destrezas que se pueden verificar con un problema, salidas de lo que el camino enseña y prueba, y una nota que dice qué es y para qué sirve. Los escribieron tres agentes por área, contra las lecturas, los tramos y los temarios de `examenes.json`; ninguna quedó provisoria.

**El papel de repaso.** Munkres, conjuntos y lógica; Durrett 1; la lectura de álgebra homológica para topología; Ahlfors 1–3.1 y las páginas de tom Dieck sobre Hurewicz. Si algo las aconseja por madurez, se muestran como repaso y no suman; si algo las usa, entran en el mínimo. **Una pieza de repaso trae lo que su forma necesita:** sus requisitos (`usa`) que no están en el paso y son otra forma de algo completo en el mínimo son repaso también. Así, Aluffi III.1–III.4, que solo pedía Aluffi III.5–III.7, vuelve a las listas de Topología algebraica, Clases características y Homotopía.

**Folland en ℝⁿ.** Las medidas de Radon (Proposición 7.19), las distribuciones (Teorema 2.44 en §9.1) y Sobolev L² (Corolario 2.52) piden la medida en ℝⁿ como puntual. Ningún costo cambia.

**El nivel se mide.** `progtool/examenes.json` tiene:
- los cinco temarios generales (Harvard, Stanford, UCLA por áreas, Princeton y la UNAM) y los dos de grado (el prelim de Berkeley y el Basic de UCLA), con una marca por materia (1, ½ o «supone»), su fuente y una cita breve;
- los cuatro bloques del examen;
- la clase de cada examen de «Comprobá», por el prefijo más largo de su título: calificación general, de área, prelim de grado, Part III o final de curso.

El generador aplica la regla de la sección 4.1 del diseño (calificación desde 2,5 de 5), escribe por qué en `nivel_por` y falla si el nivel guardado no es el medido. Hoy son 20 de calificación, 34 de área, 12 de grado y 39 de especialidad. El borde son las de calificación con menos de 3: la página dice que algunos programas no las toman.
- Una materia tiene examen de área si su camino tiene problemas de clase A. Solo dos se escriben a mano, con su fuente, porque no tienen ninguno: Lógica (UCLA) y Procesos (Texas en Austin).
- Se cargaron 14 problemas de las calificaciones de Harvard, con solución oficial, para que cada materia de calificación tenga al menos uno de un examen general en su camino.

**Lo que los exámenes piden fuera del camino.** Una marca puede llevar `fuera`: los temas que ese programa pide bajo esa materia y su camino no trae, cada uno con la pieza del sitio que lo enseña, o sin pieza. Son 54 temas en 38 marcas: 41 con pieza y 13 sin pieza, que quedan para la etapa E. Siete temas pasaron a la marca de la materia que de verdad los enseña. Por ejemplo, el primer autovalor de Dirichlet de Princeton pasa a Sobolev, con una marca nueva de ½; su puntaje sube a 1 y sigue siendo de área. El examen como destino suma esas piezas a sus horas, y la ficha de la materia dice «También pide: …».

**Lo que se publica.**
- `site/data/materias.json`, la ficha de cada materia: nivel y por qué, los programas que la toman, temario, «al terminar», textos con exigencia y soluciones, con qué corregirse, lo que pide de otras materias, los problemas de su camino por clase de examen, las horas desde cero y, en las de especialidad, su ruta meta.
- `site/data/examenes.json`: los bloques y los programas con sus marcas y lo que piden fuera, y los simulacros, que son los problemas de un mismo examen con sus piezas.

**La página.**
- **`#materias`:** 66 materias a la vista por nivel (grado, calificación, área) y, dentro, por área; las 39 de especialidad se pliegan por ruta meta. Cada tarjeta da las horas del camino y las de desde cero, mínimo y aconsejado.
- **`#materia/<id>`:** arriba, nivel, temario, «al terminar», textos, «Pide» y horas; después, las piezas (primera vuelta, camino, opcionales, repaso y «Vale igual»); al final, «La piden», «Abre», las rutas, la verificación, «¿Ya la tenés?» (tres problemas de exámenes distintos, primero de calificación general) y con qué corregirse. El párrafo viejo «Pide además, fuera de los caminos de la base» se retira: «Pide» y «Horas» lo dicen con las cifras del modelo v4.
- **`#examen/<bloque>`:** un selector de programas, lo que piden todos y lo que piden algunos, las piezas fuera de las materias del bloque, las horas desde cero y con lo marcado, y un simulacro ordenado por lo que ya podés hacer, con las instituciones alternadas.
- La dirección vieja `#base` lleva al catálogo.

**Dos costos cerrados.** Al revisar el examen apareció un fallo del cálculo, que venía de la etapa A. Una forma marcada como repaso contaba como hecha y cumplía los requisitos a su materia o equivalencia, y la forma elegida podía salir del mínimo. Así, el bloque Topología y geometría quedaba sin el grupo fundamental. Ahora el repaso no se recorre, no suma y no cumple nada, en el generador y en la página, y el generador falla si el mínimo o el aconsejado de una ruta, una materia, un bloque o un programa no es cerrado. Además, «todo lo que piden» del examen parte de las formas que eligió «lo común», para no costar nunca menos. Las rutas no cambian. Cambian los destinos que pedían dos formas de una misma equivalencia: por ejemplo, la ficha de Fibrados y clases características pasa de 1.255 a 1.359 h desde cero, y Harvard entero, de 2.930 a 3.034 h.

**Datos corregidos de paso.**
- Las soluciones de Hartshorne pasan a «seleccionadas»: el texto de Egbert deja fuera los ejercicios con asterisco y los de §II.9, y muchas soluciones son esbozos.
- Los exámenes de la UNAM de 2024 y 2025 se enlazan a sus copias en Wayback, porque desde diciembre el servidor del posgrado devuelve error 500 en todo lo subido después de octubre de 2023. Los de 2026, que no tienen copia, conservan su dirección oficial.
- El problema de UCLA sobre grupos divisibles queda solo en la lectura del producto tensorial de Aluffi, donde se prueba.

**Chequeos.** `check/materias.py` reemplaza a `casas.py` y `ciclos.py`: una materia por pieza, sin ciclos entre materias, ninguna alternativa falsa, ningún camino con P1 y P2, y temarios coherentes con las marcas. `check/examenes.py` revisa las marcas y su fuente, que todo problema tenga clase, que cada materia de calificación tenga un problema de un examen general y los temas fuera del camino. Las pruebas de la página (142) comparan sus cifras con las del generador y comprueban el cierre y la monotonía de los dos costos.

**Efecto en las rutas** (horas desde cero, contra `a33827f`): el mínimo no cambia en ninguna. Lo que repite otra forma pasa a repaso, que va aparte:

| Ruta | Aconsejado | Repaso del aconsejado | Repaso del mínimo |
|---|---|---|---|
| Topología algebraica | 714 → 593 | 0 → 121 | — |
| Clases características | 1.710 → 1.589 | 0 → 121 | — |
| Homotopía | 844 → 723 | 0 → 121 | — |
| Geometría algebraica | 1.312 → 1.241 | 0 → 71 | — |
| Análisis funcional | 1.274 → 1.274 | 92 → 92 | 92 → 116 (*MIRA* 10, que usa Evans 6) |

**Queda para la etapa D:** los destinos como unidad principal y los planes sugeridos (sección «Para la etapa D» de la hoja de ruta), los contratos de entrada de los libros y las aristas que los contradicen.

## 17. Agregado el 11 de diciembre: la etapa D del modelo v4

Decidida el 11 de diciembre («sí, hagamos ese cambio, pero pensemos bien en cuáles serán esos planes»; [HOJA-DE-RUTA.md](HOJA-DE-RUTA.md), «Para la etapa D»). Las rutas dejan de ser la unidad principal: el sitio se ordena por destinos (un libro de posgrado, un bloque del examen o una materia) y por planes sugeridos que los encadenan, y «Mi plan» pasa a ser una lista de destinos. **No se conserva el progreso guardado de «Mi plan»:** los planes por rutas no se traducen; el progreso por pieza sigue igual.

**Los contratos de entrada.** Cada uno de los 46 libros meta, y cada destino nuevo, tiene en `progtool/destinos.json` lo que el propio libro dice que supone, leído en su prefacio, su introducción o su guía de lectura:
- `supone`: el texto, dónde lo dice (la página del libro y la impresa), una cita de 15 palabras o menos y dos listas, `usa` (lo que usa sin probar) y `conviene` (lo que aconseja, repasa o vuelve a desarrollar). Si el libro no lo dice, `supone` es nulo y una `nota` dice dónde se buscó; son 10;
- `saltear` (lo que el libro deja saltear), `en_orden` (si pide leerse en orden), `conviene_antes` y `nota`;
- como destino: `paradas` (dónde conviene cortar, cada una en una pieza), `objetivo` (las piezas que el sitio lee del libro), `t` y `parte_de` (el segundo tomo de Shafarevich y Bump son parte de otro destino).

**Las listas nombran lo más chico que cubre lo que el libro pide.** Una materia entera («m:<id>») solo si el texto pide toda la materia; si nombra un tema, una pieza; si nombra lo básico de una materia, el comienzo de su camino hasta una pieza ({"m", "hasta"}). `check/contratos.py` busca cada ítem de `usa` en el mínimo desde cero del libro y cada uno de `conviene` en su aconsejado, y la cita, en el texto del libro (82 citas). Un ítem que falla se arregla en el requisito de la pieza que de verdad lo usa, con su página, nunca sacándolo de la lista: así entraron 28 requisitos nuevos o cambiados. Por ejemplo, Variable compleja pasa de 207 a 305 h de mínimo (el análisis que supone Stein–Shakarchi II) y Análisis armónico, de 561 a 758 h (la variable compleja de Grafakos).

**La relectura de las aristas.** Se releyeron en el libro las aristas que el contrato contradecía. Cambian 124 requisitos, cada uno con su motivo y su página, y ninguno se quita: 89 pasan de `usa` a `madurez`, 8 de `usa` fuerte a consulta puntual, 8 de fuerte a puntual y 19 siguen como `usa` fuerte con un `por` nuevo. **La regla:** el mínimo baja donde el libro desarrolla lo que pedía; el aconsejado no cambia (salvo Álgebra conmutativa, +3 h). Las notas de 27 rutas pasan a decir lo que supone cada libro, con su página, y aparte lo que agrega la ruta.

**Datos corregidos de paso.**
- **Fulton–Harris, §11.3, como madurez:** la introducción de la lección 11 dice que el §11.3 se puede hojear o saltar sin la geometría algebraica (p. 146), así que su requisito a Curvas y variedades afines deja de ser `usa` fuerte. Primero pasó a puntual, y eso sacaba tres lecturas (Galois de Artin, Curvas y variedades afines y Trascendencia) de las listas calculadas de Representaciones; pasó a `madurez`, y vuelven a su aconsejado sin sumar al mínimo. Las lecciones 18–19 aconsejan la geometría proyectiva (p. 267), y las 1–3, los anillos (p. 36). Representaciones baja 190 h: Fulton–Harris da 998 / 1.275 h desde cero.
- **Artin y ℝⁿ:** en los grupos lineales (cap. 9) el cálculo en ℝⁿ pasa a `madurez` (p. xii) y la derivada queda como `usa` (§§9.5–9.6). Son 64 h menos en el mínimo de Fundamentos de álgebra y de todo lo que lo continúa.
- **Cannas da Silva 18–20** llevan `sin_anterior`: no usan las lecciones 12–17 (estructuras casi complejas y Kähler), y el mínimo de McDuff–Salamon baja 25 h.

**Cinco destinos nuevos,** con su contrato, para libros que ya eran piezas: Atiyah–Macdonald, Artin, Lee *Topological*, Folland y Humphreys. Con ellos hay 45 libros destino y 4 libros que se leen como materia (Davey–Priestley, Leinster, Munkres y Stein–Shakarchi II).

**Los 42 planes sugeridos,** en `progtool/planes.json`, calculados por `progtool/planes.py`. El número no se fijó antes: sale de los criterios de la propuesta aprobada («Propuesta de planes 2», en `reports/`). Un plan por área reconocible (con un destino que sirva de meta y una sección de la MSC o un curso o examen de área citado), más los troncos que comparten dos pasos o más al comienzo, los planes entre áreas y el examen:

| Grupo | Planes |
|---|--:|
| Fundamentos (troncos de entrada) | 6 |
| Troncos de área | 3 |
| De área | 29 |
| Entre áreas | 3 |
| El examen | 1 |

Cada plan tiene un motivo para su orden (el libro, la tradición con programas citados o el cálculo), «Te conviene si…» y «Tené en cuenta…», escritos como hechos neutros, y paradas. Las horas no se escriben: las calcula el generador.

**`extiende`.** Un plan declara los planes que continúa y, si hace falta, hasta qué paso (`hasta`). Su cadena es la de cada plan extendido, en orden y sin repetir pasos, más los propios. Es un grafo sin ciclos, no un árbol: Geometría compleja continúa Geometría riemanniana, Superficies de Riemann y Topología algebraica. B continúa A si sus pasos usan al menos 15 h de los de A en el aconsejado, o si una tradición citada pone A antes; `hasta` es el último paso de A que se usa así. Por eso Probabilidad y Dinámica paran en *MIRA*. `extiende` es curaduría y presentación: el costo de cada paso lo da la clausura, y no puede contradecirla.

**«Uno de» y «en paralelo».** Un paso puede ser un libro hasta una parada, una materia, un bloque del examen, «uno de» varios caminos del mismo nivel (el plan elige uno, que es el que cuentan las cifras, y muestra lo que costaría cada uno) o dos o más cosas «en paralelo», que se leen turnándose. **La coherencia:** ningún paso trae más de 15 h de fuera de sus piezas sin declararlo en `incluye`, y lo declarado se dice en «Tené en cuenta…». Un paso que completaría una materia ajena hace de esa materia un paso: así entraron EDO en Variedades, EDP y Dinámica, y Probabilidad elemental en Grafos.

**Los pasos de la etapa E** (libros que todavía no son piezas, como Gilbarg–Trudinger o Hartshorne) se muestran como «próximamente» y no suman horas, en el plan sugerido y en «Mi plan».

**La regla del plan del examen.** El examen no se escribe: se genera desde el selector de programas. Con los cinco programas por defecto (Harvard, Stanford, UCLA, Princeton y la UNAM), sus pasos son los bloques de a dos en paralelo, cada uno en «lo común», que es lo que piden todos los programas elegidos que evalúan el bloque, la misma regla que la página del examen. Da 2.106 / 2.133 h; «todo lo que piden» es su continuación. El paso de examen de Fundamentos de análisis sigue la misma regla: Series e integrales de Fourier, que piden cuatro de cinco, ya no es común (−29 h).

**Los destinos, al frente.** La portada pregunta «¿Adónde querés llegar?» (un examen, un libro de posgrado o una materia) y su carrusel muestra los planes. `#destinos` agrupa los libros por área; `#destino/<libro>` da lo que supone el libro, las cifras desde cero y con lo hecho, las paradas, la lista en orden en el mínimo o en el aconsejado, el repaso aparte, los planes que pasan por ahí, «Comprobá» y los textos de sus rutas. `#planes` es el árbol, y `#plan/<id>`, la cadena paso a paso. El título del sitio y la tarjeta para compartir hablan de destinos y planes.

**Los textos de las rutas, y sus direcciones.** Cada texto visible de las 36 rutas tiene su lugar en `progtool/rutas_destino.json`: 719 textos, cada uno copiado una vez (579 a un destino, 107 a un plan y 33 a una materia). Cada ruta lleva (`lleva_a`) a un plan, salvo Orden y categorías, que lleva a la materia Órdenes. `#ruta/<id>` va ahí, y `#ruta/<id>/<unidad o tramo>` abre esa pieza en su lugar nuevo; `#rutas` lleva a `#planes`, y `#plan`, a `#mi-plan`. Se borraron la página de las rutas, el mapa de dependencias y las cuentas de «Mi plan» por rutas.

**«Mi plan», una lista de destinos** (`#mi-plan`).
- **Copia plana con aviso.** «Copiar a Mi plan» trae la cadena entera del plan sugerido, con lo que continúa y sus paradas, sin repetir lo que ya está. Guarda el origen y una huella de cada paso: si el plan sugerido cambia, un aviso dice qué agrega, qué saca y qué cambia, y nunca se cambia solo.
- **Planes guardados y ediciones.** Varios planes, uno activo; se crean, renombran, duplican y borran (con confirmación en la página). Cada paso se mueve con botones, cambia su parada, elige su «uno de» y se lee en paralelo con el siguiente; «+ a mi plan» suma un libro con su parada, una materia o un bloque del examen.
- **Primeras vueltas** (Pinter antes de Artin): van aparte, con sus horas, y no cumplen ningún requisito.
- **El repaso, aparte,** en su columna, y no suma.
- **«Libros enteros»:** además del camino sin repeticiones, leer cada libro completo; da las dos cifras, y lo que repite otro libro del plan queda como repaso, con «Esto ya lo viste en …».
- **Los bloques cortan en las paradas.** Lo anterior a una parada se termina antes de seguir; entre parada y parada, los pasos van uno por vez o se turnan, y cada página cuenta una vez. Ya no hay turno del núcleo de la base: el plan tiene lo que lee.
- Con el plan del usuario (apéndice A de la propuesta) da 2.366 / 2.652 h, más 132 h de Pinter, igual que el generador.

**El cierre de la etapa** (este agregado): el generador ya no escribe el mapa (`mapa`) ni las rutas pendientes (`pending`), que la página no leía; se borró `progtool/pendientes.json`. La página pierde las funciones de las rutas que solo usaban las pruebas (`planStep`, `hoursSplit`, `compMarks`, `usedRoutes`, `baseNeeds`), y las pruebas que comprobaban algo vigente pasan a los destinos y los planes. Cada plan publica las materias de la base que leen sus pasos propios (`materias`, en `site/data/planes.json`), y con eso la ficha de una materia dice «Planes que pasan por acá» y el catálogo, en cuántos planes está, en lugar de las rutas. «Cómo estudiar», el glosario y «Acerca de» hablan de destinos, planes y lecturas; las entradas del glosario que eran solo de las rutas quedan como historia. También hablan de destinos y planes el buscador (una lectura dice en qué planes está), el tamaño del sitio en «Acerca de» (libros de destino y planes sugeridos, cuando llegan los índices), la presentación del catálogo de materias y «Cómo funcionan los doctorados». La tarjeta de cada área, en la portada, nombra también los planes a los que no lleva ninguna ruta, por su familia (Teoría de grafos, Combinatoria enumerativa, Fundamentos de lógica y conjuntos), y un paso que suma menos en el aconsejado que en el mínimo da sus dos cifras, no una sola. Tres textos se arreglaron por estilo: «Libre y legal», en el glosario, ya no nombra un formato de archivo; la nota sobre la carrera de los textos de las rutas dice «la carrera» y no «tu licenciatura», y el aviso de «Mi plan» cuando cambia un plan sugerido lo nombra entre comillas, no en cursiva.

**Queda para la etapa E** (lista completa en la hoja de ruta):
- las equivalencias entre materias distintas: Hall, p. 317, remite a Lee 14 y 16 para las formas, e Iwaniec–Kowalski 25 usa el Fourier que desarrolla Grafakos, pero cada par de formas está en dos materias. Hoy quedan declaradas en sus planes (135 y 116 h), y `check/tipos.py` rechaza una equivalencia entre materias;
- Milnor–Stasheff §§1–16 piden la homología solo como puntual: hasta esa parada, 190 h de mínimo contra 1.514 de aconsejado. Hay que releer esos requisitos;
- el camino analítico a la geometría algebraica: Shafarevich t. 2, caps. 8–9, con Forster, como plan entre Superficies de Riemann y Geometría algebraica;
- partir `m:galois`, releer las aristas de las piezas opcionales, decidir si la madurez se sigue de pieza en pieza, y hacer piezas de los libros que los planes ya nombran como pasos de la etapa E.

**Chequeos.**
- `check/contratos.py`: cada libro meta tiene su contrato, con sus campos, y lo que dice suponer está en su mínimo o en su aconsejado desde cero.
- `check/planes.py`: los planes, `extiende` sin ciclos, cada referencia, la coherencia de cada paso (15 h), la cobertura de los libros y de los textos de las rutas, y el estilo de sus textos.
- `check/tipos.py`: las formas de una equivalencia están en una sola materia.
- El generador falla si el mínimo o el aconsejado de un paso de un plan no es cerrado.
- Las pruebas de la página (149) comparan las cifras de cada destino y cada plan con las del generador, cada paso de cada plan copiado a «Mi plan», el cierre en cada destino y en cada paso, y el plan del usuario; la prueba del navegador recorre los destinos, los planes y «Mi plan», en escritorio y a 375 px.

## 18. Agregado el 11 de diciembre: la etapa E1 del modelo v4, cifras honestas

Primera subetapa de la etapa E (plan en `reports/etapa-e/Plan de la etapa E.md`, §6). Corrige el cálculo y relee contra el texto las aristas que la etapa D dejó anotadas: no entra ningún libro nuevo como pieza, y la casa de los tramos de los libros sin ruta queda lista y vacía. La hicieron cinco trabajos en paralelo, cada uno dueño de sus archivos, y una integración. **La regla de toda la etapa: ninguna pieza sale de ninguna lista.** Lo que deja de ser requisito queda como madurez, consulta u opcional, con su página; la integración lo comprobó contra la línea de base: ninguna de las 3.102 aristas del grafo, ninguna pieza de una materia, de un destino o de una ruta y nada de lo que nombran los planes se pierde. La única salida es de un contrato, y es a propósito: Durrett ya no dice que pide la probabilidad de grado (B5), y la arista sigue, como puntual.

### El motor (E1a)

- **El comienzo del camino de una materia** (`{"m": <id>, "hasta": <pieza>}`, A8): un requisito puede pedir el camino de una materia hasta una pieza, con cualquiera de sus formas (cortada después de esa pieza, o entera si no la tiene). El generador lo llama `m:<id>@<pieza>`; lo leen la página, `check/materias.py`, `check/needs.py`, `check/aristas.py` y `check/tipos.py`, que valida la pieza.
- **Equivalencias entre materias distintas** (A1), en `progtool/equivalencias.json`: las formas diferenciales (Munkres, *Analysis on Manifolds* 5–8, o Lee, *Smooth Manifolds* 14–16; Hall, p. 317, remite a Lee) y el Fourier (Stein–Shakarchi, *Fourier Analysis* 1–5, o Grafakos §§2.1–2.2 y 3.1–3.3, que lo desarrolla desde cero, pp. 94 y 161). Las dos van «de menos a más»: la forma mayor cubre a la menor y no al revés. Salen los arrastres que los planes Grupos de Lie y Armónico y números declaraban (135 y 116 h): ahora es repaso.
- **El aconsejado se comprueba con el mínimo presente,** como lo calcula `aconsejado()`; sin eso el generador fallaba desde que Matsumura §§16–18 aconsejan el álgebra homológica.
- **Un tramo opcional en su materia no suma al destino de su libro,** como ya no sumaba a la materia: queda en las piezas solo si otra pieza lo usa (Fulton–Harris 4–5, por la lección 6); si no, va a `opcionales`, que la página del destino muestra aparte, en «Opcionales», sin horas. Forster 28–31 y Weibel §10.9 son los dos casos. Una parada o un paso que termina en un opcional falla.
- **La monotonía del repaso** (A4): adentro de un paso, si dos formas de una materia están enteras, queda una (con la misma clave que una equivalencia) y lo de la otra es repaso. Antes se contaban las dos: «todo» de Álgebra leía Módulos por Artin y por Aluffi. `site/src/pruebas/monotonia.js` prueba todos los pares de 57 metas (los 45 destinos de libro, los 4 libros que se leen como materia y los cuatro bloques del examen, cada uno hasta lo común y hasta todo), en cadena y en paralelo, y acepta solo dos clases de casos, con tope.
- **La madurez de pieza en pieza** (A3) queda como la definió la etapa A: la ficha dice la cadena entera, y una prueba recorre cada pieza aconsejada de cada destino.
- **Bajo el umbral** (A5): `check/planes.py` avisa, sin fallar, si un paso trae de 4 a 15 h de una materia o pieza que no declara y que «Tené en cuenta…» no nombra por su título o su nombre corto.
- **«Todo» del examen en dos partes** (A6): sus materias solas (`materias`) y lo que les agregan las piezas pedidas fuera de ellas (`fuera`), que suman «todo». La tarjeta del plan y «Sigue con» lo muestran así: con los cinco programas por defecto, 5.008 / 5.142 h en sus materias y 831 / 945 h fuera de ellas.

### Álgebra y números (E1b)

- **Galois, partido** (A2): la lectura de Artin 15–16 se retira y nacen `cuerpos-artin` (cap. 15, «Extensiones de cuerpos») y `galois-artin` (cap. 16, «Teoría de Galois, versión compacta»), con las mismas páginas. La materia Galois es las dos, y la forma de Stewart pide `cuerpos-artin` (sus caps. 9 y 11 usan los caps. 5–6). Cada requisito directo a la lectura vieja va a la mitad que se usa, con su página.
- **Nueve requisitos piden solo la mitad de cuerpos** (`{"m": "galois", "hasta": "l:cuerpos-artin"}`): Shafarevich (el prefacio supone extensiones finitas y trascendentes, «but not Galois theory», p. viii), Trascendencia, Curvas y variedades afines, Ireland–Rosen 6–9 (los cuerpos finitos «sin la teoría de Galois», p. 86) y Matsumura §§25–27. Neukirch, Silverman, Weibel 6.7–6.11 y Tent–Ziegler 3 siguen pidiendo la materia entera, porque usan la teoría de Galois.
- **Matsumura** (B4): §§16–18 piden el álgebra homológica como madurez; el apéndice B da lo que usan y avisa que alcanza para leer el libro (p. 282). Su destino pasa de 770 / 799 a 530 / 730 h.
- **Diamond–Shurman 7** (B6) consulta Shafarevich 3.1–3.4 (puntual): enuncia sin prueba lo que también enuncia Silverman II, que el tramo ya pide. Su destino pasa de 1.798 / 2.683 a 1.609 / 2.263 h.
- **Weibel §10.9** (B7) es un tramo aparte, opcional en Álgebra homológica II: pide la topología general (p. xiii). **Iwaniec–Kowalski §§5.13–5.14** dicen en su `needs` lo que consultan y piden como puntuales Neukirch I.8–I.9, Curvas elípticas y Silverman VIII.

### Análisis y topología (E1c)

- **Milnor–Stasheff §§4–16** (B1) piden la cohomología singular como fuerte donde la usan (los axiomas en H*(B; ℤ/2) con producto cup, p. 45; el apéndice A la supone, p. 261). Hasta la parada de §§15–16, el mínimo pasa de 190 a 743 h y el aconsejado de 1.514 a 1.376.
- **Variable compleja básica** (B3): el cálculo en ℝⁿ y las series de funciones pasan a madurez (Sasane pide solo definiciones y enunciados, p. 6, y los recuerda en su apéndice); la integral de Riemann entra como `usa` fuerte (la integral de contorno se define con ella, p. 49) y el álgebra lineal I como puntual. La materia pasa de 347 / 347 a 144 / 361 h, y con ella todo lo que la usa: Grafakos 758 → 608 h de mínimo, Neukirch 1.360 → 1.223, Silverman 1.270 → 1.119, Davenport 1.133 → 969.
- **Grafakos** dice con sus páginas lo que usa de la variable compleja (el lema de las tres rectas, p. 36; la extensión holomorfa, pp. 118–119), y lee el cálculo en ℝⁿ como madurez.
- **Las aristas de las piezas opcionales** (B2): Lee, *Smooth Manifolds* 17–18 lee Hatcher 2.1 como madurez (el cap. 18 resume la homología singular con bosquejos de prueba, pp. 467–473); Lickorish, la primera vuelta de nudos (empieza desde las definiciones, pp. 1–3); Diestel, los grafos, el conteo y la probabilidad elemental (el §1.1 es autocontenido, p. 1; el prefacio, p. viii); Pascucci 14–15, la ecuación del calor. Lee 7–8 (los grupos) y Pascucci 3–5 (Durrett §§3.5–3.10) siguen como `usa`, con un motivo nuevo. El aconsejado de los cuatro libros no cambia; el mínimo de Diestel pasa de 576 a 181 h.

### Contratos y la casa de los tramos (E1d)

- **`supone` parcial** (C1): Brin–Stuck, Jech y Bump dicen qué suponen solo al empezar un capítulo; ahora es su `supone`, con `parcial: true`, cita y página, y la página dice «Lo dice para una parte del libro, no para todo».
- **`en_orden` sin cita** (C2): Lee, *Topological Manifolds* tiene cita del prefacio; los otros doce llevan `inferido: true`, y la página dice que el orden se deduce de cómo está armado el libro.
- **Munkres** (C3) tiene contrato, leído en el prólogo de la traducción castellana (`ed`: la página dice en qué edición).
- **Durrett** (B5): la probabilidad de grado aparece solo en ejemplos que el libro desarrolla (p. 2), así que el contrato ya no la pide, y la arista de Durrett 1 pasa a puntual. Su aconsejado baja de 1.080 a 934 h, y con él Probabilidad y Análisis estocástico (−146 h de aconsejado).
- **El cálculo en ℝⁿ → Operadores en espacios complejos**, de fuerte a `opt` (Terrell usa solo Cayley–Hamilton, pp. 340–341): no mueve cifras, porque los determinantes siguen trayendo Axler 8.
- **La casa de los tramos** (A7): un libro que es destino sin ser meta de ninguna ruta tiene sus tramos en `progtool/tramos/<libro>.json`, con la forma de la meta de una ruta, y se arma con `progtool/nuevo_destino.py` desde lo que escriben los lectores. Un libro vive en un solo archivo (`check/ids.py`). La leen el generador, los chequeos que recorren tramos, `progtool/planes.py`, `check/planes.py`, `progtool/para_conseguir.py`, la página (`data/sin_ruta/<libro>.json`) y sus pruebas. El nombre del libro en `check/aristas.py` sale de su registro. Hoy está vacía; la integración la probó con un libro temporal, ya borrado, como paso de un plan y como continuación.
- **Un aviso nuevo** en `check/contratos.py`, sin fallar: una parada o un destino cuyo aconsejado pasa de tres veces su mínimo, o cuyo mínimo es casi solo el libro cuando el contrato nombra lo que usa. Hoy avisa de Aluffi I, Diestel (por B2) y Durrett 1–4.

### La integración

- **Marcus no pide Galois para cuerpos abstractos:** el grupo de Galois de un cuerpo finito lo da su apéndice C (pp. 191–192), al que remiten las pp. 54, 70 y 76, y la irreducibilidad del ciclotómico, el Teorema 3 (p. 13). Es el mismo caso que Ireland–Rosen. En los dos, la lectura queda como ayuda optativa (`opt`, con su motivo): E1b la había sacado de Ireland–Rosen, y la regla pide que ninguna pieza salga de los requisitos. Davenport baja 4 h (965 / 1.129).
- **Milnor–Stasheff** pasa la homología hasta Hatcher 3.3 de `conviene` a `usa`, como ya la piden sus tramos; la nota de Matsumura dice que su apéndice B alcanza para leer el libro (p. 282).
- **`planes.json`:** salen los `incluye` que los cambios de madurez dejaron vacíos (Variedades, Análisis estocástico y Baja dimensión); Simpléctica declara lo que su paso McDuff–Salamon trae (la homología singular, con Hatcher 0, los anillos y los módulos), y se reescriben los textos que quedaron viejos (Variedades, Simpléctica, Análisis estocástico, Baja dimensión, Grafos, Fundamentos de compleja, Álgebra conmutativa, Formas modulares, Geometría aritmética, Teoría algebraica de números y Álgebra homológica). El de Geometría aritmética decía que Diamond–Shurman usa Vakil, y no lo pide desde antes de E1.
- **No se aplicó** la declaración de la topología general en el último paso de Álgebra homológica (§10.9 es opcional y no suma).
- **Cabos sueltos:** el resumen de la celda de Geometría algebraica ya no nombra a Rojo II; `check/pages.py` pierde la entrada de `rojo1`; el README y CHEQUEOS documentan `libro` y `no_se_consigue` de la lista para conseguir.

### Las cifras

Cambian 712 cifras (horas y páginas) de 23 destinos, 32 planes y 39 materias, y cada una la explica un trabajo: E1c interviene en 282, E1a en 209, E1b en 194, E1d en 51 y la integración (Marcus) en 16; 40 cambian por dos trabajos a la vez. E1e no cambia ninguna: las alternativas no suman horas. El plan del usuario (apéndice A de la propuesta 2) sigue en 2.366 / 2.652 h, más 132 h de Pinter. El examen, con los cinco programas por defecto: lo común sigue en 2.106 / 2.133 h y «todo» pasa de 6.051 / 6.561 a 5.839 / 6.087 h. La lista completa, con el trabajo que explica cada cifra, está en el informe de la integración (`reports/etapa-e/`).

### Los libros que reemplazan a Rojo (E1e)

Decidido por el usuario el 11 de diciembre: las copias de Rojo, *Álgebra I* y *Álgebra II*, que hay en la biblioteca son las únicas (la de *Álgebra I* tiene dos páginas impresas por hoja y la derecha cortada; a la de *Álgebra II* le faltan páginas de los caps. 3–4), así que Rojo sale de las dos lecturas donde era la alternativa en castellano y lo reemplazan libros de la biblioteca. Los candidatos se eligieron leyendo el prefacio y el índice de cada uno, con cuatro criterios: el mismo temario que la pieza de Rojo, un texto de demostraciones al nivel de la lectura principal (Velleman; Axler), una copia completa y legible, y el castellano si está a la altura.

**«Lenguaje, demostración y conjuntos»: Hammack, *Book of Proof* (3ª ed., versión 3.2, 2018), caps. 1–2, 4–12 y 14, como alternativa.**
- Tiene el temario de la lectura: conjuntos y lógica (caps. 1–2), demostración directa, por el contrarrecíproco y por el absurdo (4–6), enunciados no condicionales, pruebas con conjuntos y contraejemplos (7–9), inducción (10), relaciones y particiones (11), funciones, imagen y preimagen (12), y cardinalidad hasta Cantor–Schröder–Bernstein (14).
- Es un libro para aprender a demostrar, como Velleman: «This is a book about how to prove theorems» (introducción, p. viii).
- Los caps. 3 (conteo) y 13 (pruebas de cálculo) quedan afuera: la introducción dice que se pueden omitir sin perder continuidad (p. x), y no son del temario.
- Lo ofrece gratis el autor (licencia CC BY-NC-ND 4.0), y trae las pruebas completas de los ejercicios impares (p. 126; soluciones en las pp. 292–364). Hay una versión 3.4 (2025), que según el autor corrige erratas y conserva los ISBN.
- No tiene traducción al castellano: la página del autor dice que una está en preparación. El castellano lo sigue cubriendo Krick, caps. 1–2, como complemento.
- **Los descartados.**
  - López Mateos, *Conjuntos, lógica y funciones* (2ª ed., 2019): es de la colección «Matemáticas para Todo», que expone lo básico para quien usa la matemática en cualquier disciplina (introducción, pp. viii–xii), y su índice no tiene inducción ni cardinalidad.
  - Solow, *Cómo entender y hacer demostraciones en matemáticas*: es un escaneo sin capa de texto, y su índice son las técnicas de prueba (con la inducción), sin relaciones, funciones ni cardinalidad.

**«Álgebra lineal I»: Castellet–Llerena, *Álgebra lineal y geometría*, caps. IV–V, como alternativa.**
- Tiene el temario de la pieza de Rojo y algo más: espacios y subespacios, bases y dimensión, la fórmula de Grassmann, sumas directas, el cociente y las coordenadas (cap. IV); aplicaciones lineales y su matriz, el teorema de isomorfismo, el espacio de las aplicaciones lineales, el espacio dual y los ortogonales (cap. V).
- Como Axler, hace los espacios vectoriales y las aplicaciones lineales antes que los determinantes (cap. VI), con pruebas completas y ejercicios de demostración al final de cada capítulo.
- Está «especialmente pensado para estudiantes de primer curso de las Facultades de Matemáticas» (introducción, p. 8).
- Ya estaba registrado, y es el libro en castellano de Grupos (cap. III), de Anillos (caps. I–II) y de Geometría afín (caps. IX–XIII). La copia está completa: pp. 67–114, sin saltos.
- **Los descartados.**
  - Friedberg–Insel–Spence en castellano: es un escaneo sin capa de texto.
  - Hernández, Vázquez y Zurro, *Álgebra lineal y geometría* (3ª ed., 2012): la copia está completa y tiene texto, pero empieza por los sistemas, las matrices y los determinantes. Las pruebas de los caps. 4–5 se apoyan en el teorema de Rouché–Frobenius y en los determinantes de los caps. 1–2 (por ejemplo, la Proposición 4.3.1, p. 157), y sus soluciones son resultados numéricos.

**El efecto.** Las alternativas no suman horas: no cambia ninguna cifra de destinos, planes ni materias, y `rangos.py comparar` da solo los cuatro rangos de estas alternativas. Cambia «Con qué corregirte»:
- en Lenguaje y demostración, Rojo, *Álgebra I* (soluciones completas), da lugar a Hammack (las de los ejercicios impares);
- en Álgebra lineal, sale Rojo, *Álgebra II* (completas), y queda solo Hoffman–Kunze, con su solucionario no oficial.

`rojo1` y `rojo2` siguen registrados, sin uso, por la línea de base.

**La lista de libros para conseguir** (`progtool/para_conseguir_extra.json`, que ahora acepta `libro` y `no_se_consigue`):
- salen Rojo I y II, y Revuz–Yor. La copia de Revuz–Yor sigue siendo la única, y el libro sigue como destino entero. Las cuatro páginas que le faltan (pp. 222–223 y 240–241, cap. VI) son la fórmula de Tanaka con la definición del tiempo local y el teorema de Lévy sobre |B| y el tiempo local. Le Gall los desarrolla en §9.1 (Proposición 9.2, p. 237) y §9.4 (Teorema 9.14, p. 252);
- los tres libros de Pablos Romo pasan a una sección propia, «Por ahora no se consiguen». Las lecturas los siguen usando con las páginas de su índice impreso.

### Queda para después

- **Para la E5 (la página):** en un paso, el mínimo puede quedar mayor que el aconsejado, porque el aconsejado ya trajo algo en un paso anterior. El caso nuevo es Simpléctica, paso McDuff–Salamon, 278 / 180 h (Lee 17–18 trae Hatcher 2.1 al aconsejado antes), y su «después», 409 / 359. Pasa en 22 pasos, «después» y continuaciones (26 en la línea de base), como Geometría compleja, paso de Lee, *Complex Manifolds*, 330 / 304 h, o Álgebra conmutativa, paso Atiyah–Macdonald, 138 / 119. La página tiene que explicarlo o mostrar las cifras acumuladas.
- **El motor:** el mínimo elige la forma de una materia por la meta, no por el costo («todo» de Álgebra elige Aluffi VII, y con Artin 2 en la meta bajaría 44 h); queda para decidir, porque cambiaría muchas cifras. Hall 11.x e Iwaniec–Kowalski 25 podrían pedir `e:formas-diferenciales` y `e:fourier` en vez de una de sus formas (hoy da lo mismo, por el repaso). A5 nombra por el título o el nombre corto, que es frágil.
- **Los datos:** Jech pide la lógica como `usa`, aunque lee los caps. 17–21; Bump y su teorema de la función inversa; la arista de madurez de Diestel; del cálculo en ℝⁿ a los determinantes. Las dudas de E1b que quedaron como están (los textos de `galois-artin` siguen en Shafarevich, y las de los pesos de Galois).
- **La lista de libros:** Hernández, Vázquez y Zurro no entra como práctica de Álgebra lineal (pone los determinantes primero); los libros de Pablos Romo se siguen mostrando con sus páginas como «para conseguir».

### Chequeos

- `check/tipos.py`: una equivalencia puede tener formas en materias distintas, y `{"m", "hasta"}` nombra una pieza del camino o de una forma de la materia.
- `check/contratos.py`: `parcial`, `inferido` y `ed`, y el aviso de las paradas desproporcionadas.
- `check/ids.py`: identificadores únicos entre las rutas y `progtool/tramos/`, y cada libro en un solo archivo.
- `check/planes.py`: «todo» del examen suma sus dos partes; el aviso de 4 a 15 h; la cobertura recorre también los libros sin ruta.
- `check/aristas.py`: los nombres de los libros meta salen del registro, y falla si uno encuentra otro libro meta.
- El generador falla si un destino tiene solo tramos opcionales, y si lo de fuera del examen restara horas.
- Las pruebas de la página (158) agregan `monotonia.js`, las equivalencias entre materias, `hasta`, la cadena de la madurez, los opcionales del destino y las dos partes de «todo»; recorren también el detalle de los libros sin ruta.
