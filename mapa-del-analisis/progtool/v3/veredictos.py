# Hand decisions for proponer.py, with the reading that supports each one (lectores_v3/*.json and the OCR of Lam).

# ---------- the 81 internal `pre`: what is not «fuerte, la pieza lo usa» ----------
VERDICT.update({
    ('topologia-algebraica', '4', '2'): ('puntual', 'Lee usa grupos solo en la última sección del cap. 3 (grupos topológicos y acciones) y en algunos problemas; alcanza con subgrupos y coclases'),
    ('geometria-algebraica', '15', '7'): [
        ('l:cuerpos-y-galois-artin', 'opt', 'Atiyah–Macdonald, caps. 8–11, no usa grupos de Galois: el Teorema 9.5 cita la separabilidad en característica 0 como ejemplo'),
        ('l:trascendencia', 'puntual', 'Atiyah–Macdonald, cap. 11, define la dimensión de una variedad por el grado de trascendencia (Teorema 11.25)')],
    ('geometria-diferencial', '4', '1'): ('orden', 'Guillemin–Pollack, cap. 1 §§4–8 y caps. 2–3, no usa formas ni integración: el análisis entra solo por el teorema de la función inversa'),
    ('superficies-riemann', '3', '2'): ('orden', 'Freitag–Busam, caps. V–VI, no usa continuación analítica: trabaja con inversas locales y ramas principales'),
    ('representaciones', '2', '1'): ('puntual', 'Artin, cap. 10, usa el cap. 9 solo en §10.9, las representaciones de SU₂'),
    ('representaciones', '5', '2'): ('orden', 'Lam no usa representaciones en las secciones que se leen: las álgebras de grupo aparecen como ejemplos y deja las representaciones para su cap. 3'),
    ('lie', '2', '1'): ('puntual', 'Kowalski, cap. 5: Haar y Peter–Weyl no usan los grupos lineales; SU₂ y SO₃ aparecen en ejemplos y en la clasificación de §5.6'),
    ('analisis-funcional', '6', '4'): ('orden', 'las distribuciones de Folland usan su propio cap. 4 (redes, espacios localmente compactos, Stone–Weierstrass), que Munkres, caps. 4–5, no trae; Kreyszig, cap. 9, usa solo espacios métricos y normados'),
})

# ---------- pre_ext overrides ----------
EXT.update({
    ('aritmetica', '2', 'l:cuerpos-trascendencia-galois'): None,  # Galois before Galois: Stewart is another version of the same subject
    ('logica', '3', 'l:cuerpos-trascendencia-galois'): [
        ('l:cuerpos-y-galois-artin', 'puntual', 'Kirby, cap. 28, enumera sin prueba lo básico de cuerpos y no usa grupos de Galois'),
        ('l:trascendencia', 'puntual', 'Kirby, §30.1, desarrolla las bases de trascendencia que usa, salvo su existencia')],
    ('cuerpos-de-clases', '1', 'l:galois-stewart'): [
        ('l:cuerpos-y-galois-artin', 'fuerte', 'teoría de Galois, en cualquiera de sus versiones'),
        ('l:galois-abstracto', 'fuerte', 'la teoría de Galois infinita trabaja con cuerpos abstractos, también en característica p')],
})

# Stewart, chs. 8–15, becomes the alternative of the Galois subject: what asked for it asks for Galois (any version)
# and, where characteristic p or general cyclotomic fields enter, for the new piece with Stewart §§17.4–17.6, 21.5–21.6.
REDIRECT.update({'galois-stewart': ['cuerpos-y-galois-artin', 'galois-abstracto']})

EXTRA_REQ['galois-stewart'] += [('l:anillos-factorizacion-polinomios', 'fuerte', 'Stewart construye las extensiones con anillos de polinomios')]
EXTRA_REQ['galois-abstracto'] += [('l:cuerpos-y-galois-artin', 'fuerte', 'Stewart, §17.6, rehace en general las pruebas de la teoría de Galois para subcuerpos de ℂ')]
EXTRA_REQ['distribuciones-y-fourier'] += [('l:folland-despues-de-mira', 'fuerte', 'Folland, §5.4 y caps. 8–9, se apoya en su cap. 4 (redes, Tychonoff, espacios localmente compactos, Stone–Weierstrass); §5.4 queda en esa lectura')]
EXTRA_REQ['espectral-acotados'] += [('t:brezis:b5', 'fuerte', 'Kreyszig, cap. 9: operadores autoadjuntos acotados en espacios de Hilbert'),
                                    ('t:brezis:b6', 'puntual', 'el espectro y la resolvente, que Kreyszig toma de su cap. 7')]

# Found by the cost estimate: two requirements that a shared reading inherited from one route's order.
VERDICT[('analisis-armonico', '2', '1')] = ('orden', 'Folland, cap. 8, desarrolla la serie y la transformada de Fourier desde el principio: la primera vuelta con Stein–Shakarchi es el orden de la ruta')
DROP_REQ[('anillos-modulos-tensor-aluffi', 'l:exactas-nakayama-tensor')] = 'Aluffi desarrolla el producto tensorial en su cap. VIII; de los módulos alcanza Artin, cap. 14'
