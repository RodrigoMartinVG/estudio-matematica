"""Migración del modelo v3, reescrituras a mano. Corre después de textos.py, desde mapa-del-analisis/:

    python3 progtool/v3/reescrituras.py

Corrige lo que la migración automática no puede escribir sola:
1. las notas que en el modelo viejo decían que dos unidades eran la misma lectura («si se hizo allí, queda hecha»):
   ahora son la misma pieza, el progreso es uno y el sitio muestra dónde más se lee;
2. lo que decían las unidades partidas, que migrar.py deja entero en la primera pieza (la nota, el uso, el objetivo);
3. la unidad de Galois de Aritmética (Stewart pasó a ser la alternativa de la materia);
4. las menciones de Folland §5.4, que pasó a «Después de MIRA»;
5. algunos enlaces que el texto no alcanza a decidir (textos.py, informe-textos.md);
6. dos cambios aprobados después del paso 3: la forma de Jordan como requisito puntual de dos tramos de
   Representaciones y un problema de examen para «Galois para cuerpos abstractos»;
7. la celda de Galois de Aritmética; 8. las frases que le hablaban al lector («si es tu primer contacto»); y 9. tres
   listas de «aprender» que el reparto llevó a 7 oraciones.

Cada cambio nombra el texto exacto que reemplaza y falla si no lo encuentra una sola vez, para que una corrida nueva de
la migración no aplique un cambio a un texto distinto del que se revisó.
"""
import glob, json, os, sys
from collections import OrderedDict

UNIT_ORDER = ['lectura', 'opt', 'nota', 'uses', 'obj', 'carrera', 'trata', 'primera_vuelta']
problems = []


def U(route, lectura, field, old, new):
    """In the unit of `route` that reads `lectura`: replace `old` (None: the whole field) by `new` (None: remove)."""
    return ('unit', route, lectura, field, old, new)


def R(route, row, lectura, w, por):
    """Add a requirement to the tramo `row` of `route` (approved by hand)."""
    return ('req', route, row, lectura, w, por)


def C(src, dst, title):
    """Copy the exam problem titled `title` from the reading `src` to the reading `dst` (approved by hand)."""
    return ('control', src, dst, title)


def CELL(route, lectura, field, old, new):
    """In the phase cell of `route` whose readings (`l`) include `lectura`: replace `old` (None: the whole field)."""
    return ('cell', route, lectura, field, old, new)


def ITEM(lectura, field, old, new):
    """In the list `field` of a reading: replace the item that is exactly `old` by `new` (None: remove it)."""
    return ('item', lectura, field, old, new)


def T(file_id, old, new):
    """Anywhere in the texts of a route ('ruta:<id>') or a reading ('lectura:<id>'): replace one exact occurrence."""
    return ('text', file_id, old, new)


EDITS = [
    # ---------- 1. «Es la misma lectura que …: si se hizo allí, queda hecha» ----------
    U('algebra-conmutativa', 'conmutativa-ii', 'nota', 'Es la misma lectura que [[l:conmutativa-ii]]: si se hizo allí, queda hecha. ', ''),
    T('ruta:algebra-conmutativa', ', es la misma lectura que [[l:conmutativa-ii]]: si se hizo allí, queda hecha; es la primera vuelta', ', es la primera vuelta'),
    U('algebra-homologica', 'homologica-basica', 'nota', 'Es la misma lectura que [[l:homologica-basica]]: si se hizo allí, queda hecha. ', ''),
    T('ruta:algebra-homologica', ', es la misma lectura que [[l:homologica-basica]]: si se hizo allí, queda hecha; es la primera vuelta', ', es la primera vuelta'),
    U('algebra', 'grupos-acciones', 'nota', None, None),
    U('algebra', 'anillos-factorizacion-polinomios', 'nota', None, None),
    T('ruta:algebra', ' [[l:grupos-acciones]], [[l:anillos-factorizacion-polinomios]], [[l:modulos-sobre-un-anillo]], [[l:exactas-nakayama-tensor]] y [[l:cuerpos-y-galois-artin]] son las mismas lecturas de Artin que [[l:grupos-acciones]], [[l:anillos-factorizacion-polinomios]], [[l:modulos-sobre-un-anillo]], [[l:exactas-nakayama-tensor]], [[l:cuerpos-y-galois-artin]] y [[l:trascendencia]]: si se hicieron, quedan hechas.', ''),
    T('ruta:algebra', '[[l:anillos-modulos-tensor-aluffi]], leen sus caps. I, III y VIII, así que si se hicieron esas unidades', '[[l:anillos-modulos-tensor-aluffi]] leen sus caps. I, III y VIII, así que si se hicieron esas lecturas'),
    T('ruta:analisis-armonico', 'Esta ruta retoma esas lecturas como primera vuelta ([[l:fourier-basico]] y [[l:distribuciones-y-fourier]] son las mismas, y si se hicieron, quedan hechas) y sigue', 'Esta ruta retoma esas lecturas como primera vuelta y sigue'),
    U('analisis-armonico', 'fourier-basico', 'nota', 'Lee las mismas páginas que [[l:fourier-basico]] (Stein y Shakarchi, caps. 1–5): quien la hizo ahí pasa directamente a [[l:distribuciones-y-fourier]]. ', ''),
    U('analisis-armonico', 'distribuciones-y-fourier', 'nota', 'Es la misma lectura de Folland que [[l:espectral-acotados]] (§5.4, §§8.1–8.4 y 9.1–9.2), sin el cap. 9 de Kreyszig: quien la hizo ahí la tiene hecha. ', ''),
    T('ruta:analisis-estocastico', 'La unidad es Williams, la misma lectura que [[l:martingalas]]: si se hizo, queda hecha.', 'La unidad es Williams ([[l:martingalas]]).'),
    T('ruta:descriptiva', ', la misma lectura que [[l:computabilidad]]: si se hizo, queda hecha;', ':'),
    T('ruta:descriptiva', ', la misma lectura que [[l:computabilidad]]. De Moschovakis', '. De Moschovakis'),
    U('descriptiva', 'computabilidad', 'nota', 'Es la misma lectura que [[l:computabilidad]], que allí es opcional y aquí es la base de la teoría efectiva.', 'En [[r:logica]] es opcional; acá es la base de la teoría efectiva.'),
    U('descriptiva', 'computabilidad', 'nota', ' Quien ya hizo [[l:computabilidad]], puede pasar directamente a la meta.', ''),
    T('ruta:dinamica', '(la misma lectura que [[l:edo-y-sistemas-dinamicos]]: si se hizo, queda hecha)', '([[l:edo-y-sistemas-dinamicos]])'),
    U('dinamica', 'edo-y-sistemas-dinamicos', 'nota', 'Es la misma lectura que [[l:edo-y-sistemas-dinamicos]]: si ya se hizo allí, no hace falta repetirla. ', ''),
    T('ruta:esquemas', ', álgebra homológica, es la misma lectura que [[l:homologica-basica]]: si se hizo allí, queda hecha; acá no es opcional, porque', ', álgebra homológica, es opcional en [[r:geometria-algebraica]], pero acá no, porque'),
    U('esquemas', 'homologica-basica', 'nota', 'Es la misma lectura que [[l:homologica-basica]], opcional allí: si se hizo, queda hecha. Acá no es opcional:', 'En [[r:geometria-algebraica]] es opcional; acá no:'),
    T('ruta:formas-modulares', 'La unidad es la misma lectura que [[l:funciones-elipticas]] (Freitag–Busam, caps. V–VI): si se hizo, queda hecha.', 'La unidad es [[l:funciones-elipticas]] (Freitag–Busam, caps. V–VI), opcional en [[r:superficies-riemann]].'),
    U('formas-modulares', 'funciones-elipticas', 'nota', 'Es la misma lectura que [[l:funciones-elipticas]]: si se hizo allí, queda hecha. ', ''),
    U('geometria-algebraica', 'lenguaje-y-demostracion', 'nota', None, None),
    U('geometria-algebraica', 'topologia-con-cocientes', 'nota', ' Esta misma lectura es su unidad 2 (opcional).', ''),
    U('topologia-algebraica', 'topologia-con-cocientes', 'nota', ' Esta misma lectura es su unidad 2 (opcional).', ''),
    T('ruta:lie', ' Las tres unidades son las mismas lecturas que [[l:grupos-lineales]], [[l:grupos-compactos]] y [[l:lie-semisimples]], en ese orden.', ' Las tres unidades son lecturas de [[r:representaciones]].'),
    U('lie', 'grupos-lineales', 'nota', 'Es la misma lectura que [[l:grupos-lineales]]: si se hizo allí, acá queda hecha. ', ''),
    U('lie', 'grupos-compactos', 'nota', 'Es la misma lectura que [[l:grupos-compactos]]: si se hizo allí, acá queda hecha. ', ''),
    U('lie', 'lie-semisimples', 'nota', 'Es la misma lectura que [[l:lie-semisimples]], opcional. ', ''),
    T('ruta:logica', ' (Velleman, caps. 1–6 y 8, la misma lectura que [[l:lenguaje-y-demostracion]])', ' (Velleman, caps. 1–6 y 8)'),
    U('orden-categorias', 'categorias-primera-vuelta', 'nota', 'Es el cap. I de Aluffi, que también leen [[l:categorias-primera-vuelta]] (que suman los caps. III y VIII): si se hizo alguna de ellas, acá queda hecha. También es el primer tramo de la meta de la ruta de Álgebra.', 'Es el cap. I de Aluffi, que también es el primer tramo de la meta de la ruta de Álgebra.'),
    U('topologia-general', 'topologia-con-cocientes', 'nota', 'Es la misma lectura que [[l:topologia-con-cocientes]]: si se hizo en esas rutas, queda hecha acá. ', ''),

    # ---------- 2. Unidades partidas: cada pieza con lo suyo ----------
    # Álgebra, unidad 5 (módulos): Artin, cap. 14, y Atiyah–Macdonald, cap. 2
    U('algebra', 'modulos-sobre-un-anillo', 'nota', None, None),
    U('algebra', 'exactas-nakayama-tensor', 'nota', None, 'Atiyah–Macdonald, cap. 2, prepara las sucesiones exactas de Aluffi III.7.'),
    U('algebra', 'exactas-nakayama-tensor', 'uses', None, 'Las sucesiones exactas de Aluffi III.7.'),
    # Álgebra, unidad 8 (Galois)
    U('algebra', 'cuerpos-y-galois-artin', 'nota', 'Son los caps. 15 y 16 de Artin, como en [[l:cuerpos-y-galois-artin]] y [[l:trascendencia]] (que suma el grado de trascendencia, con Roman): la teoría', 'Son los caps. 15 y 16 de Artin: la teoría'),
    # Análisis funcional, unidad 6: Folland (distribuciones) y Kreyszig (teorema espectral)
    U('analisis-funcional', 'distribuciones-y-fourier', 'nota', ', y el examen de análisis de la UNAM pide los operadores autoadjuntos no acotados y el espectro, el terreno del teorema espectral.', '.'),
    U('analisis-funcional', 'distribuciones-y-fourier', 'nota', 'por eso la unidad empieza ahí; si se hizo [[l:folland-despues-de-mira]], esa sección ya está hecha.', 'que se leen en [[l:folland-despues-de-mira]].'),
    U('analisis-funcional', 'distribuciones-y-fourier', 'uses', '; los operadores autoadjuntos no acotados y su espectro los pide el examen de análisis de la UNAM y Brezis solo llega a los operadores compactos (B6)', ''),
    U('analisis-funcional', 'distribuciones-y-fourier', 'obj', ', y enunciar y usar el teorema espectral para operadores autoadjuntos.', '.'),
    U('analisis-funcional', 'espectral-acotados', 'nota', None, 'Brezis llega hasta los operadores compactos (B6), y el examen de análisis de la UNAM pide los operadores autoadjuntos no acotados y su espectro: el terreno del teorema espectral.'),
    U('analisis-funcional', 'espectral-acotados', 'uses', None, 'Los operadores autoadjuntos y su espectro, que pide el examen de análisis de la UNAM.'),
    U('analisis-funcional', 'espectral-acotados', 'obj', None, 'Enunciar y usar el teorema espectral para operadores autoadjuntos.'),
    # Geometría algebraica, unidad 7: cuerpos y Galois (Artin) y trascendencia (Roman)
    U('geometria-algebraica', 'cuerpos-y-galois-artin', 'nota', 'la versión completa, con Stewart, es [[l:galois-stewart]], que la necesita en todas partes.', 'la versión completa, con Stewart, es [[l:galois-stewart]], y queda como alternativa.'),
    U('geometria-algebraica', 'cuerpos-y-galois-artin', 'uses', None, '1.3 (elemento primitivo), 2.6 y 3.3 (separabilidad); Shafarevich pide cuerpos «pero no teoría de Galois», que aparece solo en 3.3'),
    U('geometria-algebraica', 'cuerpos-y-galois-artin', 'obj', ', calcular el grado de trascendencia de un cuerpo de funciones', ''),
    U('geometria-algebraica', 'trascendencia', 'uses', None, '1.1 y 1.6 (grado de trascendencia)'),
    U('geometria-algebraica', 'trascendencia', 'obj', None, 'Calcular el grado de trascendencia de un cuerpo de funciones.'),
    # Geometría algebraica, unidad 8: Axler, cap. 9, y Roman, caps. 11 y 14
    U('geometria-algebraica', 'multilineal-y-determinantes', 'nota', None, 'Lo nuevo para Shafarevich son los tensores y el álgebra exterior, que usa para las grassmannianas: *LADR*, 9D, y Roman, cap. 14 ([[l:formas-bilineales-y-tensores]]). Las formas bilineales y cuadráticas (*LADR*, 9A) retoman la Geometría de la carrera: si están frescas, van como repaso.'),
    U('geometria-algebraica', 'multilineal-y-determinantes', 'obj', None, 'Trabajar con formas bilineales y cuadráticas y con formas multilineales alternadas, y calcular con productos tensoriales.'),
    U('geometria-algebraica', 'formas-bilineales-y-tensores', 'uses', None, '1.4 (álgebra exterior: grassmannianas), 2.1 (formas cuadráticas)'),
    U('geometria-algebraica', 'formas-bilineales-y-tensores', 'obj', None, 'Calcular con productos tensoriales y exteriores, clasificar formas bilineales simétricas y entender un functor en ejemplos de álgebra lineal.'),
    # Geometría algebraica, unidad 12: Aluffi, cap. I, y Aluffi, caps. III y VIII
    U('geometria-algebraica', 'categorias-primera-vuelta', 'uses', None, None),
    U('geometria-algebraica', 'categorias-primera-vuelta', 'obj', None, 'Definir objetos por su propiedad universal.'),
    U('geometria-algebraica', 'categorias-primera-vuelta', 'trata', None, None),
    U('geometria-algebraica', 'anillos-modulos-tensor-aluffi', 'uses', None, '1.2 (producto tensorial de álgebras), tomo 2, caps. 5–6 (functores, haces de módulos)'),
    U('geometria-algebraica', 'anillos-modulos-tensor-aluffi', 'obj', None, 'Calcular productos tensoriales y reconocer functores adjuntos.'),
    U('geometria-algebraica', 'anillos-modulos-tensor-aluffi', 'trata', None, 'Anillos y módulos desde las propiedades universales, y una segunda vuelta del álgebra lineal con functores, producto tensorial, Hom, adjunción, álgebra multilineal y dualidad. Shafarevich usa el producto tensorial de álgebras en el cap. 1, §2, y el tomo 2, caps. 5–6, se escribe con functores y haces de módulos.'),
    # Medida (MIRA), unidad 9: Axler, caps. 5–7, 8 y 9
    U('mira', 'autovalores-y-producto-interno', 'uses', '; los determinantes del cap. 9 los usa el cambio de variables de Terrell ([[l:calculo-en-rn]]) y Folland 2; el cap. 8 (forma de Jordan) no lo usa la meta: lo piden los exámenes de álgebra lineal', ''),
    U('mira', 'autovalores-y-producto-interno', 'obj', 'Demostrar el teorema espectral, calcular la descomposición en valores singulares y la forma de Jordan en dimensión finita.', 'Demostrar el teorema espectral y calcular la descomposición en valores singulares en dimensión finita.'),
    U('mira', 'autovalores-y-producto-interno', 'carrera', '; las formas bilineales también en Geometría (2º año, 1º cuat.)', ''),
    U('mira', 'operadores-espacios-complejos', 'uses', None, 'la meta no lo usa: lo piden los exámenes de álgebra lineal'),
    U('mira', 'operadores-espacios-complejos', 'obj', None, 'Calcular la forma de Jordan en dimensión finita.'),
    U('mira', 'operadores-espacios-complejos', 'carrera', None, 'Álgebra II (1º año, 2º cuat.)'),
    U('mira', 'multilineal-y-determinantes', 'uses', None, 'los determinantes los usan el cambio de variables de Terrell ([[l:calculo-en-rn]]) y Folland 2'),
    U('mira', 'multilineal-y-determinantes', 'carrera', None, 'Álgebra II (1º año, 2º cuat.); las formas bilineales también en Geometría (2º año, 1º cuat.)'),
    # Topología algebraica, unidad 3: anillos (Artin, caps. 11–12) y módulos (Artin, cap. 14)
    U('topologia-algebraica', 'anillos-factorizacion-polinomios', 'uses', None, '3.2 (anillos)'),
    U('topologia-algebraica', 'anillos-factorizacion-polinomios', 'obj', None, None),
    U('topologia-algebraica', 'modulos-sobre-un-anillo', 'uses', None, '2.1–2.2 (grupos abelianos y su torsión), 3.1 (módulos sobre un dominio principal)'),
    U('topologia-algebraica', 'modulos-sobre-un-anillo', 'obj', None, 'Descomponer un grupo abeliano finitamente generado en parte libre y torsión, y calcularla a partir de una matriz entera.'),
    U('topologia-algebraica', 'modulos-sobre-un-anillo', 'carrera', None, 'Estructuras Algebraicas (3º año, 1º cuat.)'),
    # Topología algebraica, unidad 6: Aluffi, cap. I, y Aluffi, caps. III y VIII
    U('topologia-algebraica', 'categorias-primera-vuelta', 'nota', None, None),
    U('topologia-algebraica', 'categorias-primera-vuelta', 'uses', None, None),
    U('topologia-algebraica', 'categorias-primera-vuelta', 'obj', None, None),
    U('topologia-algebraica', 'categorias-primera-vuelta', 'trata', None, None),
    U('topologia-algebraica', 'anillos-modulos-tensor-aluffi', 'nota', None, 'Lo que Hatcher usa directamente es producto tensorial, Hom y Ext: Aluffi §§VIII.2, VIII.5 y VIII.6. Los caps. I y III (categorías, anillos y módulos) son la base para leerlos.'),
    U('topologia-algebraica', 'anillos-modulos-tensor-aluffi', 'uses', None, '2.3 (homología como functor), 3.2 (producto tensorial y anillos graduados), 3.A–3.B (coeficientes universales para la homología y Künneth)'),
    U('topologia-algebraica', 'anillos-modulos-tensor-aluffi', 'obj', None, 'Reconocer un functor, calcular productos tensoriales de grupos abelianos y entender por qué la homología es un functor.'),
    U('topologia-algebraica', 'anillos-modulos-tensor-aluffi', 'trata', None, 'Álgebra de módulos: anillos y módulos, complejos y homología, y luego functores, producto tensorial, Hom, adjunciones, álgebras graduadas, módulos proyectivos e inyectivos y los functores Tor y Ext. Hatcher 2.3 presenta la homología como un functor, 3.2 usa el producto tensorial y los anillos graduados para el producto cup, y 3.A–3.B (coeficientes universales para la homología y Künneth) descansan sobre ⊗ y Tor.'),

    # ---------- 3. Aritmética: Galois con Artin y, para la característica p, Stewart, caps. 17 y 21 ----------
    U('aritmetica', 'cuerpos-y-galois-artin', 'nota', None, 'Es el corazón del álgebra de grado. Shafarevich casi no la usa, pero esta ruta la necesita en todas partes. Los grupos resolubles están en el complemento de [[l:grupos-acciones]] (Aluffi, *Notes*, §12.7); Artin, caps. 6–7, solo trae los grupos simples. La correspondencia de Galois tiene un gemelo en topología: la clasificación de los recubrimientos ([[l:grupo-fundamental-recubrimientos]], con Lee, *Topological Manifolds*, caps. 11–12). Stewart, *Galois Theory*, caps. 8–15, cuenta lo mismo con más detalle, con subcuerpos de ℂ: es la alternativa ([[l:galois-stewart]]).'),
    U('aritmetica', 'galois-abstracto', 'nota', None, 'Artin supone característica cero desde §16.4. Como Neukirch trabaja también con cuerpos finitos y cuerpos de funciones, esta ruta necesita la teoría sobre un cuerpo cualquiera, que Stewart rehace en el cap. 17; los §§21.5–21.6 agregan los cuerpos ciclotómicos sobre ℚ.'),
    U('aritmetica', 'galois-abstracto', 'uses', None, 'Neukirch, que trabaja también con cuerpos finitos y cuerpos de funciones, en característica p, y con los cuerpos ciclotómicos (I.10)'),
    U('aritmetica', 'galois-abstracto', 'obj', None, 'Probar el teorema fundamental para extensiones finitas, normales y separables de un cuerpo cualquiera, y calcular el grupo de Galois de ℚ(ζₙ) : ℚ.'),

    # ---------- 4. Folland §5.4 está en «Después de MIRA» ----------
    U('analisis-armonico', 'distribuciones-y-fourier', 'nota', 'hace falta por la topología (los espacios definidos por seminormas y la topología débil* de §5.4 ya están en esta unidad): exhaustiones', 'hace falta por la topología: los espacios definidos por seminormas y la topología débil* (§5.4), las exhaustiones'),

    # ---------- 5. Enlaces que el texto no decide ----------
    T('ruta:dinamica', 'álgebra lineal de matrices 2 × 2 ([[l:autovalores-y-producto-interno]], [[l:operadores-espacios-complejos]] y [[l:multilineal-y-determinantes]])', 'álgebra lineal de matrices 2 × 2 ([[l:autovalores-y-producto-interno]])'),
    T('ruta:algebra', '*Algebra: Notes from the Underground*, caps. 9–10 ([[m:modulos]])', '*Algebra: Notes from the Underground*, caps. 9–10 ([[l:modulos-sobre-un-anillo]])'),
    # la forma de Jordan era la lectura opcional de la unidad 8 de Geometría algebraica (Axler, cap. 8): ahora es su propia pieza
    T('ruta:representaciones', '[[l:multilineal-y-determinantes]] y [[l:formas-bilineales-y-tensores]]: forma de Jordan (lecturas opcionales: *LADR*, cap. 8, o Romo II, cap. 5)', '[[l:operadores-espacios-complejos]]: forma de Jordan (*LADR*, cap. 8, o Romo II, cap. 5)'),
    T('ruta:representaciones', '([[l:multilineal-y-determinantes]] y [[l:formas-bilineales-y-tensores]]: *LADR*, cap. 8, o Romo II, cap. 5, lecturas opcionales)', '([[l:operadores-espacios-complejos]]: *LADR*, cap. 8, o Romo II, cap. 5)'),
    T('ruta:logica', 'la teoría de Galois infinita, que [[l:cuerpos-y-galois-artin]] y [[l:galois-abstracto]], solo roza,', 'la teoría de Galois infinita ([[l:galois-infinita]]),'),
    # «Superficies, unidad 3, y Riemann, unidad 1, leen…»: la coma cerraba la aposición, que ya no está
    T('ruta:variable-compleja', '[[l:variable-compleja-ii]] y [[l:series-de-dirichlet]], leen', '[[l:variable-compleja-ii]] y [[l:series-de-dirichlet]] leen'),

    # ---------- 6. Aprobado el 6 de diciembre, después del paso 3 ----------
    # (abajo, después de las celdas y el estilo)

    # ---------- 7. Celdas de las fases ----------
    CELL('aritmetica', 'cuerpos-y-galois-artin', 'm', 'Stewart', 'Artin · Stewart, caps. 17 y 21'),
    CELL('aritmetica', 'cuerpos-y-galois-artin', 's', 'Alternativa: Artin 16', 'Alternativa: Stewart, caps. 8–15'),

    # las celdas que decían que la unidad era la misma lectura que otra (ahora lo es, y la página lo muestra)
    CELL('algebra-conmutativa', 'conmutativa-ii', 's', None, None),
    CELL('algebra-homologica', 'homologica-basica', 's', None, None),
    CELL('analisis-armonico', 'fourier-basico', 's', None, None),
    CELL('analisis-estocastico', 'martingalas', 's', None, None),
    CELL('descriptiva', 'computabilidad', 's', None, None),
    CELL('dinamica', 'edo-y-sistemas-dinamicos', 's', 'La misma lectura de [[l:edo-y-sistemas-dinamicos]] · ', ''),
    CELL('esquemas', 'homologica-basica', 's', None, None),
    CELL('formas-modulares', 'funciones-elipticas', 's', None, None),
    CELL('lie', 'grupos-lineales', 's', None, None),
    CELL('lie', 'grupos-compactos', 's', None, None),
    CELL('orden-categorias', 'categorias-primera-vuelta', 's', 'Es el cap. I que leen [[l:categorias-primera-vuelta]] y [[l:anillos-modulos-tensor-aluffi]]', 'También es el primer tramo de la meta de Álgebra'),
    CELL('combinatoria', 'combinatoria-infinita', 's', '[[l:teoria-de-conjuntos]], la amplía', '[[l:teoria-de-conjuntos]] la amplía'),

    # ---------- 9. «aprender» de entre 4 y 6 oraciones: el reparto sumó una a tres lecturas ----------
    ITEM('autovalores-y-producto-interno', 'aprender', 'Diagonalizar una matriz simétrica real en una base ortonormal.', 'Demostrar los teoremas espectrales complejo y real, y diagonalizar una matriz simétrica real en una base ortonormal.'),
    ITEM('autovalores-y-producto-interno', 'aprender', 'Demostrar los teoremas espectrales complejo y real.', None),
    ITEM('distribuciones-y-fourier', 'aprender', 'Calcular derivadas y transformadas de Fourier de distribuciones como δ₀ y sus derivadas, vp(1/x), sgn y |x|^(−a).', 'Calcular derivadas y transformadas de Fourier de distribuciones como δ₀ y sus derivadas, vp(1/x), sgn y |x|^(−a), y mostrar que la solución fundamental del laplaciano cumple −ΔΦ = δ₀ (ejercicio 14 de §9.1).'),
    ITEM('distribuciones-y-fourier', 'aprender', 'Mostrar que la solución fundamental del laplaciano cumple −ΔΦ = δ₀ en el sentido de las distribuciones (ejercicio 14 de §9.1).', None),
    ITEM('fourier-basico', 'aprender', 'Calcular transformadas de Fourier de funciones del espacio de Schwartz, como la gaussiana, y probar la inversión y la fórmula de Plancherel.', 'Calcular transformadas de Fourier de funciones del espacio de Schwartz, como la gaussiana, probar la inversión y la fórmula de Plancherel, y aplicar la sumación de Poisson a la función theta y a la periodización de los núcleos del calor y de Poisson.'),
    ITEM('fourier-basico', 'aprender', 'Aplicar la fórmula de sumación de Poisson a la ecuación funcional de la función theta y a la periodización de los núcleos del calor y de Poisson.', None),

    # ---------- 8. Estilo: los textos de las rutas no le hablan al lector ----------
    U('geometria-algebraica', 'grupos-acciones', 'nota', 'Si es tu primer contacto con', 'Para un primer contacto con'),
    U('geometria-algebraica', 'anillos-factorizacion-polinomios', 'nota', 'Si es tu primer contacto con', 'Para un primer contacto con'),
    U('geometria-algebraica', 'cuerpos-y-galois-artin', 'nota', 'Si es tu primer contacto con', 'Para un primer contacto con'),
    U('topologia-algebraica', 'grupos-acciones', 'nota', 'Si es tu primer contacto con', 'Para un primer contacto con'),
    U('topologia-algebraica', 'anillos-factorizacion-polinomios', 'nota', 'Si es tu primer contacto con', 'Para un primer contacto con'),
    T('ruta:mira', 'continuidad uniforme: para vos es casi todo repaso de', 'continuidad uniforme: es casi todo repaso de'),

    # La forma de Jordan era una lectura opcional de la unidad 8 de Geometría algebraica; ahora es su propia pieza.
    # Las lecciones 11 y 14–15 citan el Teorema 9.20, que les llega por la lección 9 (un tramo pide los anteriores de su libro).
    R('representaciones', 'fh:6', 'operadores-espacios-complejos', 'puntual', 'la forma de Jordan'),
    R('representaciones', 'fh:9-10', 'operadores-espacios-complejos', 'puntual', 'la descomposición de Jordan X = Xₛ + Xₙ de la lección 9 y la forma de Jordan de §10.3'),
    # «Galois para cuerpos abstractos» no tenía problemas de examen; este es de su §21.5 (y queda también en Stewart)
    C('galois-stewart', 'galois-abstracto', 'UCLA, álgebra, Spring 2019, problema 5'),
]


def path_of(file_id):
    kind, i = file_id.split(':', 1)
    return f'progtool/programs/{i}.json' if kind == 'ruta' else f'progtool/lecturas/{i}.json'


def strings(o, setter):
    """Yield (text, set_fn) for every text of a route or reading, outside the book references."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('main', 'comp', 'alt', 'optr', 'control', 'requiere', 'lee_tramos', 'id', 'lectura', 'book', 'first', 'last', 'url'): continue
            if isinstance(v, str): yield v, (lambda x, o=o, k=k: o.__setitem__(k, x))
            else: yield from strings(v, None)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, str): yield v, (lambda x, o=o, i=i: o.__setitem__(i, x))
            else: yield from strings(v, None)


docs = {}
def doc(file_id):
    if file_id not in docs:
        docs[file_id] = json.load(open(path_of(file_id)), object_pairs_hook=OrderedDict)
    return docs[file_id]


for e in EDITS:
    if e[0] == 'unit':
        _, route, L, field, old, new = e
        s = doc('ruta:' + route)
        us = [u for u in s['units'] if u['lectura'] == L]
        if len(us) != 1:
            problems.append(f'{route}: {len(us)} unidades leen {L}'); continue
        u = us[0]
        if old is None:
            if new is None: u.pop(field, None)
            else: u[field] = new
        else:
            cur = u.get(field)
            if not isinstance(cur, str) or cur.count(old) != 1:
                problems.append(f'{route}/{L}.{field}: no encuentro una sola vez «{old[:70]}»'); continue
            cur = cur.replace(old, new).strip()
            if cur: u[field] = cur
            else: u.pop(field)
        s['units'] = [OrderedDict(sorted(x.items(), key=lambda kv: UNIT_ORDER.index(kv[0]) if kv[0] in UNIT_ORDER else 99)) if x is u else x for x in s['units']]
    elif e[0] == 'item':
        _, L, field, old, new = e
        xs = doc('lectura:' + L).get(field, [])
        if xs.count(old) != 1: problems.append(f'{L}.{field}: no encuentro una sola vez «{old[:60]}»'); continue
        i = xs.index(old)
        if new is None: xs.pop(i)
        else: xs[i] = new
    elif e[0] == 'cell':
        _, route, L, field, old, new = e
        cells = [c for lane in doc('ruta:' + route)['phases']['lanes'] for c in lane['cells'] if c and L in c.get('l', [])]
        if len(cells) != 1 or (old is not None and cells[0].get(field, '').count(old) != 1):
            problems.append(f'{route}: la celda de {L} no está una sola vez, o su {field} no tiene «{old}»'); continue
        v = new if old is None else cells[0][field].replace(old, new).strip()
        if v: cells[0][field] = v
        else: cells[0].pop(field, None)
    elif e[0] == 'req':
        _, route, row, L, w, por = e
        rows = [r for r in doc('ruta:' + route)['next']['rows'] if isinstance(r, dict) and r['id'] == row]
        if len(rows) != 1 or any(o.get('l') == L for o in rows[0].get('requiere', [])):
            problems.append(f'{route}/{row}: no existe o ya pide {L}'); continue
        rows[0].setdefault('requiere', []).append(OrderedDict([('l', L), ('w', w), ('por', por)]))
    elif e[0] == 'control':
        _, src, dst, title = e
        cs = [c for c in doc('lectura:' + src).get('control', []) if c['t'] == title]
        if len(cs) != 1 or any(c['t'] == title for c in doc('lectura:' + dst).get('control', [])):
            problems.append(f'{src} → {dst}: no encuentro una sola vez «{title}», o {dst} ya lo tiene'); continue
        doc('lectura:' + dst).setdefault('control', []).append(cs[0])
    else:
        _, file_id, old, new = e
        hits = [(t, put) for t, put in strings(doc(file_id), None) if old in t]
        n = sum(t.count(old) for t, _ in hits)
        if n != 1:
            problems.append(f'{file_id}: «{old[:70]}» aparece {n} veces'); continue
        t, put = hits[0]
        put(t.replace(old, new))

if problems:
    for p in problems: print('problema:', p)
    sys.exit(1)
for file_id, d in docs.items():
    with open(path_of(file_id), 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1); fh.write('\n')
with open('progtool/v3/informe-migracion.md', 'a', encoding='utf-8') as fh:
    fh.write(f'\n## Reescrituras a mano\n\n`progtool/v3/reescrituras.py` aplica {len(EDITS)} cambios en {len(docs)} archivos: saca las notas '
             'que decían que dos unidades eran la misma lectura, reparte entre las piezas lo que decían las unidades '
             'partidas (la nota, el uso, el objetivo), reescribe la unidad de Galois de Aritmética, corrige las menciones '
             'de Folland §5.4 y decide algunos enlaces que el texto no alcanza a decidir. Las celdas de las fases quedan '
             'para la página (paso 5), que las rotula con sus lecturas.\n')
print(f'reescrituras: {len(EDITS)} cambios en {len(docs)} archivos')
