# Informe de la migración del modelo v3

Lo escribe `progtool/v3/migrar.py`: lo que la migración no pudo resolver sola, para revisar a mano.

## Unidades partidas

- Álgebra, unidad 5 (modulos) → modulos-sobre-un-anillo, exactas-nakayama-tensor: la nota, el uso y la primera vuelta quedan en la primera pieza
- Funcional, unidad 6 (distribuciones-y-espectral) → distribuciones-y-fourier, espectral-acotados: la nota, el uso y la primera vuelta quedan en la primera pieza
- Aritmética, unidad 2 (galois-stewart) → cuerpos-y-galois-artin, galois-abstracto: la nota, el uso y la primera vuelta quedan en la primera pieza
- Geometría algebraica, unidad 6 (modulos) → modulos-sobre-un-anillo, exactas-nakayama-tensor: la nota, el uso y la primera vuelta quedan en la primera pieza
- Geometría algebraica, unidad 7 (cuerpos-trascendencia-galois) → cuerpos-y-galois-artin, trascendencia: la nota, el uso y la primera vuelta quedan en la primera pieza
- Geometría algebraica, unidad 8 (algebra-multilineal) → multilineal-y-determinantes, formas-bilineales-y-tensores: la nota, el uso y la primera vuelta quedan en la primera pieza
- Geometría algebraica, unidad 12 (categorias-y-tensores) → categorias-primera-vuelta, anillos-modulos-tensor-aluffi: la nota, el uso y la primera vuelta quedan en la primera pieza
- Medida, unidad 9 (algebra-lineal-ii) → autovalores-y-producto-interno, operadores-espacios-complejos, multilineal-y-determinantes: la nota, el uso y la primera vuelta quedan en la primera pieza
- Topología algebraica, unidad 3 (anillos-modulos-grupos-abelianos) → anillos-factorizacion-polinomios, modulos-sobre-un-anillo: la nota, el uso y la primera vuelta quedan en la primera pieza
- Topología algebraica, unidad 6 (categorias-y-tensores) → categorias-primera-vuelta, anillos-modulos-tensor-aluffi: la nota, el uso y la primera vuelta quedan en la primera pieza

## Notas

- Aritmética, unidad 2 (Stewart): queda como «Cuerpos y teoría de Galois» (la versión principal, con la nota y el uso de la unidad vieja, que hablan de Stewart y hay que reescribir) y «Teoría de Galois para cuerpos abstractos»; Stewart pasa a «vale igual» de la materia

## Reescrituras a mano

`progtool/v3/reescrituras.py` aplica 113 cambios en 23 archivos: saca las notas que decían que dos unidades eran la misma lectura, reparte entre las piezas lo que decían las unidades partidas (la nota, el uso, el objetivo), reescribe la unidad de Galois de Aritmética, corrige las menciones de Folland §5.4 y decide algunos enlaces que el texto no alcanza a decidir. Las celdas de las fases quedan para la página (paso 5), que las rotula con sus lecturas.
