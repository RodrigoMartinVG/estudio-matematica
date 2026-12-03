"""Fine-grained subtopic taxonomy (~100) and TOC/index attribution."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topics import norm, NEUTRAL, BACK, CHAPTER_WORDS

CATS = {
 "A": "Fundamentos", "B": "Números reales", "C": "Sucesiones y series numéricas", "D": "Límites y continuidad",
 "E": "Derivada", "F": "Integral de Riemann", "G": "Funciones elementales", "H": "Sucesiones y series de funciones",
 "I": "Topología de ℝ y ℝⁿ", "J": "Espacios métricos y normados", "K": "Cálculo diferencial en ℝⁿ",
 "L": "Integración múltiple", "M": "Cálculo vectorial", "N": "Formas diferenciales y variedades",
 "O": "Ecuaciones diferenciales", "P": "Análisis de Fourier", "Q": "Medida e integral de Lebesgue", "R": "Complementos",
}
# id, name, category
SUBS = [
 ("logica", "Lógica y cuantificadores", "A"), ("demostracion", "Métodos de demostración e inducción", "A"),
 ("conjuntos", "Conjuntos, funciones y relaciones", "A"), ("cardinalidad", "Cardinalidad y numerabilidad", "A"),
 ("naturales", "Naturales, enteros y racionales", "A"),
 ("axiomas", "Axiomas de cuerpo ordenado", "B"), ("supremo", "Supremo, ínfimo y completitud", "B"),
 ("arquimediana", "Propiedad arquimediana y densidad", "B"), ("construccion", "Construcción de ℝ (Dedekind, Cauchy)", "B"),
 ("desigualdades", "Valor absoluto y desigualdades", "B"), ("decimales", "Raíces, irracionales y decimales", "B"),
 ("complejos", "Números complejos", "B"),
 ("lim_suc", "Límite de sucesiones", "C"), ("monotonas", "Sucesiones monótonas y el número e", "C"),
 ("bolzano", "Subsucesiones y Bolzano–Weierstrass", "C"), ("cauchy_suc", "Sucesiones de Cauchy", "C"),
 ("limsup", "Límite superior e inferior", "C"), ("series_def", "Series: definición y convergencia", "C"),
 ("criterios", "Criterios de convergencia", "C"), ("abs_cond", "Convergencia absoluta y reordenamientos", "C"),
 ("productos", "Productos de series y productos infinitos", "C"),
 ("lim_func", "Límite de funciones (ε–δ)", "D"), ("continuas", "Funciones continuas", "D"),
 ("tvi", "Teorema del valor intermedio", "D"), ("weierstrass_ext", "Extremos en compactos (Weierstrass)", "D"),
 ("unif_cont", "Continuidad uniforme y Lipschitz", "D"), ("monot_inv", "Funciones monótonas e inversas", "D"),
 ("derivada_def", "Derivada y reglas de derivación", "E"), ("tvm", "Rolle y valor medio", "E"),
 ("lhopital", "Regla de L'Hôpital", "E"), ("taylor", "Fórmula de Taylor y restos", "E"),
 ("extremos1", "Extremos, monotonía y convexidad", "E"), ("aplic_deriv", "Aplicaciones de la derivada", "E"),
 ("darboux", "Sumas de Darboux/Riemann y definición", "F"), ("integrabilidad", "Criterios de integrabilidad", "F"),
 ("prop_int", "Propiedades y valor medio integral", "F"), ("tfc", "Teorema fundamental del cálculo", "F"),
 ("tecnicas", "Técnicas de integración", "F"), ("aplic_int", "Aplicaciones de la integral", "F"),
 ("impropias", "Integrales impropias", "F"), ("stieltjes", "Integral de Riemann–Stieltjes", "F"),
 ("var_acotada", "Variación acotada y curvas rectificables", "F"), ("numerica", "Integración numérica", "F"),
 ("exp_log", "Exponencial y logaritmo", "G"), ("trig", "Funciones trigonométricas", "G"),
 ("hiperbolicas", "Funciones hiperbólicas", "G"), ("gamma", "Funciones gamma y beta", "G"),
 ("puntual_unif", "Convergencia puntual y uniforme", "H"), ("intercambio", "Uniforme vs. continuidad, integral y derivada", "H"),
 ("mtest", "Series de funciones y criterio M", "H"), ("potencias", "Series de potencias y radio", "H"),
 ("taylor_series", "Series de Taylor y funciones analíticas", "H"), ("patologicas", "Funciones patológicas (no derivables, Cantor)", "H"),
 ("aproximacion", "Aproximación de Weierstrass y Stone–Weierstrass", "H"), ("arzela", "Equicontinuidad y Arzelà–Ascoli", "H"),
 ("abiertos", "Abiertos, cerrados, interior y clausura", "I"), ("acumulacion", "Puntos de acumulación", "I"),
 ("compactos", "Compacidad y Heine–Borel", "I"), ("conexos", "Conexidad", "I"), ("cantor_baire", "Conjunto de Cantor, perfectos y Baire", "I"),
 ("metricos", "Espacios métricos", "J"), ("completos", "Completitud y completación", "J"),
 ("contraccion", "Contracción y punto fijo", "J"), ("cont_met", "Continuidad entre espacios métricos", "J"),
 ("normados", "Espacios normados y de Banach", "J"), ("prod_interno", "Producto interno y Hilbert", "J"),
 ("func_espacios", "Espacios de funciones y operadores lineales", "J"),
 ("vectores", "Vectores, rectas y planos", "K"), ("curvas", "Curvas, longitud y curvatura", "K"),
 ("lim_cont_rn", "Funciones de varias variables: límites y continuidad", "K"), ("parciales", "Derivadas parciales y direccionales", "K"),
 ("diferencial", "Diferencial y regla de la cadena", "K"), ("taylor_rn", "Orden superior y Taylor en ℝⁿ", "K"),
 ("inversa", "Teorema de la función inversa", "K"), ("implicita", "Teorema de la función implícita", "K"),
 ("extremos_rn", "Extremos libres y condicionados (Lagrange)", "K"), ("subvariedades", "Superficies, planos tangentes y subvariedades", "K"),
 ("int_multiple", "Integral sobre rectángulos y regiones", "L"), ("jordan", "Contenido de Jordan y conjuntos medibles", "L"),
 ("fubini", "Teorema de Fubini", "L"), ("cambio_var", "Cambio de variables", "L"), ("param_int", "Integrales impropias múltiples y con parámetros", "L"),
 ("campos", "Campos vectoriales, divergencia y rotor", "M"), ("int_linea", "Integrales de línea", "M"), ("green", "Teorema de Green", "M"),
 ("int_superficie", "Superficies e integrales de superficie", "M"), ("stokes", "Teorema de Stokes clásico", "M"), ("gauss", "Teorema de la divergencia", "M"),
 ("multilineal", "Álgebra multilineal y tensores", "N"), ("formas", "Formas diferenciales y derivada exterior", "N"),
 ("variedades", "Variedades y orientación", "N"), ("stokes_gen", "Integración de formas y Stokes general", "N"),
 ("edo_exist", "EDO: existencia y unicidad", "O"), ("edo_metodos", "EDO lineales y métodos", "O"),
 ("fourier_series", "Series de Fourier", "P"), ("fourier_conv", "Convergencia de Fourier (Dirichlet, Fejér, Parseval)", "P"),
 ("fourier_transf", "Transformada e integral de Fourier", "P"),
 ("medida", "Medida de Lebesgue", "Q"), ("lebesgue_int", "Integral de Lebesgue y convergencia", "Q"),
 ("compleja", "Variable compleja (introducción)", "R"), ("variaciones", "Cálculo de variaciones", "R"),
]
SUB_IDS = [s[0] for s in SUBS]
SUB_CAT = {s[0]: s[2] for s in SUBS}
R = re.compile
# (subtopic, tier, regex) tier 1 = named theorem/very specific, 2 = normal, 3 = generic fallback
RULES = [
 # A
 ("logica", 2, R(r"\blogic\b|\blogica\b|quantifier|cuantificador|propositional|proposicional|connectives|conectivos|truth tables?|tablas? de verdad|statements and|mathematical language|lenguaje matematico")),
 ("demostracion", 2, R(r"\bproofs?\b|demostracion(es)?\b|metodos de prueba|methods of proof|induction|induccion|well.ordering|buen orden|contradiction|contradiccion|contrapositi|proof strateg")),
 ("conjuntos", 2, R(r"set theory|teoria de conjuntos|sets and functions|conjuntos y funciones|algebra of sets|algebra de conjuntos|^\s*sets\s*$|^\s*conjuntos\s*$|relations|relaciones|equivalence relations?|relaciones de equivalencia|functions and mappings|^\s*functions\s*$|^\s*funciones\s*$|^\s*mappings\s*$|cartesian products?|producto cartesiano|families of sets|power set|axiom of choice|axioma de eleccion|zorn")),
 ("cardinalidad", 1, R(r"countab|numerab|cardinal|uncountab|no numerable|\bdiagonal\b|schroder|bernstein|equipoten|infinite sets|conjuntos infinitos|finite and infinite|finitos e infinitos")),
 ("naturales", 2, R(r"natural numbers|numeros naturales|\bnaturales\b|peano|integers|numeros enteros|\benteros\b|rational numbers|\brationals\b|numeros racionales|\bracionales\b|number systems?|sistemas? numericos?")),
 # B
 ("axiomas", 2, R(r"field axioms|axiomas de cuerpo|ordered fields?|cuerpos? ordenados?|axioms? (of|for) (the )?real|axiomas? de (los )?(numeros )?reales|algebraic properties(?!.*(integral|limit|deriv|series|continu|sequence))|propiedades algebraicas(?!.*(integral|limite|deriv|serie|continu|sucesion))|order properties(?!.*(integral|limit))|propiedades de orden(?!.*(integral|limite))|the real field|real number (field|system)|sistema de (los )?numeros reales|el cuerpo de los reales|^\s*fields?\s*$|^\s*cuerpos?\s*$|basic properties of numbers")),
 ("supremo", 1, R(r"supremum|supremo|infimum|infimo|least upper bound|upper bounds?|\bcotas?\b|completeness|completitud|completez|axiom of continuity|axioma de continuidad|extremo superior|sup and inf|\blub\b")),
 ("arquimediana", 1, R(r"archimed|arquimed|density of (the )?(rational|q|irrational)|densidad de (los )?(racionales|irracionales)|rationals are dense|racionales son densos|q is dense|q es denso")),
 ("construccion", 1, R(r"defi?nition of the reals?|definicion de los (numeros )?reales|dedekind|cortadura|\bcuts\b|construction of (the )?(real|r\b)|construccion de (los )?(numeros )?reales|construccion de r\b|uniqueness of the real|unicidad de los reales|existence of (the )?real")),
 ("desigualdades", 2, R(r"^\s*intervals?\s*$|intervalos|absolute value|valor absoluto|inequalit|desigualdad|bernoulli.?s inequality|am.gm|arithmetic.geometric mean|media aritmetica")),
 ("decimales", 2, R(r"decimal|n-?th roots?|square roots?|raices|\broots\b|irrational|irracional|sqrt|existence of roots")),
 ("complejos", 2, R(r"complex numbers|numeros complejos|\bcomplex\b(?! (analysis|function|variable|integration|plane))")),
 # C
 ("lim_suc", 2, R(r"limits? of (a )?sequences?|limites? de (una )?sucesion|convergent sequences|sucesiones convergentes|convergence of (a )?sequences?|convergencia de sucesiones|limit theorems for sequences|algebraic and order limit|teoremas de limites")),
 ("lim_suc", 3, R(r"\bsequences?\b|\bsucesion(es)?\b|successions?")),
 ("monotonas", 1, R(r"monoton\w* (sequences?|convergence theorem)|sucesiones monotonas|monotone convergence theorem|teorema de (la )?convergencia monotona|nested intervals?|intervalos encajados|the number e\b|el numero e\b")),
 ("bolzano", 1, R(r"subsequence|subsucesion|bolzano")),
 ("cauchy_suc", 1, R(r"cauchy sequences?|cauchy criterion|criterio de cauchy|sucesiones de cauchy|cauchy.?s criterion|condicion de cauchy")),
 ("limsup", 1, R(r"limsup|lim sup|liminf|lim inf|limit (superior|inferior)|limites? (superior|inferior)|upper and lower limits|cluster points? of sequences")),
 ("series_def", 2, R(r"infinite series|series infinitas|series of (real )?(numbers|constants)|series numericas|series de (numeros|terminos)|convergence of series|convergencia de series|properties of infinite series|geometric series|serie geometrica|telescop")),
 ("series_def", 3, R(r"\bseries\b|\bserie\b")),
 ("criterios", 1, R(r"tests? (for|of) convergence|convergence tests|criterios? de convergencia|ratio test|root test|comparison tests?|integral test|criterio (de la|del) (razon|raiz|cociente|comparacion|integral)|d.alembert|condensation|condensacion|raabe|dirichlet.?s test|abel.?s test|criterios? de (dirichlet|abel|leibniz)|series with (positive|nonnegative) terms|series de terminos positivos")),
 ("abs_cond", 1, R(r"absolute(ly)? conver|convergencia absoluta|absolutamente convergente|conditional(ly)? conver|convergencia condicional|rearrang|reordenac|alternating|alternada|leibniz.?s (test|criterion)|riemann.?s rearrangement")),
 ("productos", 1, R(r"products? of series|productos? de series|cauchy product|producto de cauchy|double (series|sums|summations)|series dobles|infinite products?|productos? infinitos?")),
 # D
 ("lim_func", 2, R(r"limits? of functions?|limites? de (una )?funcion|functional limits|limit of a function|epsilon|delta|one.sided|laterales|limits? at infinity|limites? (al|en el) infinito|infinite limits|limites infinitos|asymptot|asintot|squeeze|sandwich")),
 ("lim_func", 3, R(r"\blimits?\b|\blimites?\b")),
 ("continuas", 2, R(r"continuous functions|funciones continuas|continuity|continuidad|discontinu|continuous\b")),
 ("tvi", 1, R(r"intermediate value|valor intermedio|bolzano.?s theorem|teorema de bolzano|darboux.?s theorem|propiedad de darboux|three hard theorems")),
 ("weierstrass_ext", 1, R(r"extreme value theorem|teorema de(l)? (valor extremo|weierstrass)|continuous functions on (compact|closed)|funciones continuas (en|sobre) (compactos|intervalos cerrados)|boundedness theorem|max.min theorem")),
 ("unif_cont", 1, R(r"uniform(ly)? continu|continuidad uniforme|uniformemente continua|lipschitz|\bholder\b")),
 ("monot_inv", 2, R(r"monoton\w* functions|funciones monotonas|inverse functions?|funcion(es)? inversas?|continuity of (the )?inverse|discontinuities of monotone")),
 # E
 ("derivada_def", 2, R(r"product rule|quotient rule|power rule|regla del (producto|cociente)|definition of (the )?derivative|definicion de (la )?derivada|the derivative|la derivada|rules of differentiation|reglas de derivacion|chain rule|regla de la cadena|differentiation rules|derivatives of|derivadas de|differentiab|diferenciab")),
 ("derivada_def", 3, R(r"derivative|derivada|differentiat|diferenciac|derivacion")),
 ("tvm", 1, R(r"mean value|valor medio|rolle|cauchy.?s mean|teorema de lagrange|significance of the derivative")),
 ("lhopital", 1, R(r"l.?hopital|l.?hospital|indeterminate forms?|formas? indeterminadas?|indeterminacion")),
 ("taylor", 1, R(r"taylor.?s (theorem|formula)|taylor polynomials?|polinomios? de taylor|formula de taylor|teorema de taylor|approximation by polynomial|aproximacion (por|mediante) polinomios|remainder|resto de|^\s*taylor")),
 ("extremos1", 2, R(r"maxim|minim|extrem|optimi[sz]|concav|convex|inflection|inflexion|curve sketching|graphing|trazado de (curvas|graficas)|representacion grafica|increasing and decreasing|crecimiento y decrecimiento")),
 ("aplic_deriv", 2, R(r"related rates|razones (de cambio )?relacionadas|newton.?s method|metodo de newton|linear approximation|aproximacion lineal|differentials|diferenciales\b|rates? of change|razon(es)? de cambio|velocity|velocidad|acceleration|tangent lines?|rectas? tangentes?|implicit differentiation|derivacion implicita|applications of (the )?(derivative|differentiation)|aplicaciones de la derivada")),
 # F
 ("darboux", 1, R(r"darboux|upper and lower (sums|integrals)|sumas (superiores|inferiores)|riemann sums|sumas de riemann|definition of the integral|definicion de (la )?integral|riemann integral|integral de riemann|partitions|particiones|definite integral|integral definida|area problem|problema del area")),
 ("darboux", 3, R(r"\bthe integral\b|\bla integral\b|\bintegrals?\b|\bintegrales?\b|\bintegration\b|\bintegracion\b")),
 ("integrabilidad", 1, R(r"integrab|lebesgue.?s criterion|criterio de lebesgue|measure zero|medida (nula|cero)|contenido (nulo|cero)|riemann.?s criterion|criterio de riemann|existence of the integral|existencia de la integral")),
 ("prop_int", 2, R(r"properties of (the )?(definite )?integral|propiedades de la integral|mean value theorems? for integrals|valor medio (para|del calculo) integral|integral inequalities")),
 ("tfc", 1, R(r"fundamental theorem|teorema fundamental|antiderivative|antiderivada|primitiva|indefinite integral|integral indefinida|barrow")),
 ("tecnicas", 1, R(r"techniques? of integration|tecnicas de integracion|methods of integration|metodos de integracion|integration by parts|por partes|integration by substitution|substitution|sustitucion|cambio de variable en (la )?integral(?! multiple)|partial fractions|fracciones (parciales|simples)|trigonometric (integrals|substitutions?)|integrales trigonometricas|integration tables|tablas de integrales|integration in elementary terms|rational functions? integration|integracion de (funciones )?racionales")),
 ("aplic_int", 2, R(r"applications? of (the )?(definite )?integra|aplicaciones de la integral|\barea\b|\bareas\b|volumes?|volumen(es)?|arc length|longitud de arco|surface area|area de superficie|\bwork\b|\btrabajo\b|centroid|centroide|center of mass|centro de masa|moments?\b|momentos|fluid|surfaces? of revolution|superficies? de revolucion|solids? of revolution|solidos? de revolucion")),
 ("impropias", 1, R(r"improper|impropi")),
 ("stieltjes", 1, R(r"stieltjes")),
 ("var_acotada", 1, R(r"bounded variation|variacion acotada|rectifiab|rectificab|total variation|variacion total")),
 ("numerica", 1, R(r"numerical integration|integracion numerica|simpson|trapez|approximate integration|integracion aproximada")),
 # G
 ("exp_log", 2, R(r"exponential|exponencial|logarithm|logaritm")),
 ("trig", 2, R(r"periodic functions|funciones periodicas|trigonometric functions|funciones trigonometricas|sine and cosine|seno y coseno|\bpi\b|inverse trigonometric|trigonometricas inversas|circular functions|funciones circulares")),
 ("hiperbolicas", 1, R(r"hyperbolic|hiperbolic")),
 ("gamma", 1, R(r"gamma function|funcion gamma|beta function|funcion beta|stirling")),
 ("elem_gen", 3, R(r"elementary functions|funciones elementales|transcendental functions|funciones trascendentes")),
 # H
 ("puntual_unif", 1, R(r"pointwise|puntual|uniform convergence|convergencia uniforme|uniformly convergent|uniformemente convergente|sequences of functions|sucesion(es)? de funciones")),
 ("intercambio", 1, R(r"uniform convergence and (continuity|integration|differentiation)|convergencia uniforme y (continuidad|integracion|derivacion)|interchang|intercambio|term.by.term|termino a termino|integration and differentiation of (power )?series|integracion y derivacion de series")),
 ("mtest", 1, R(r"series of functions|series de funciones|weierstrass m|m.test|criterio m\b|criterio de weierstrass|dirichlet and abel tests")),
 ("potencias", 1, R(r"power series|series de potencias|radius of convergence|radio de convergencia|abel.?s theorem|teorema de abel")),
 ("taylor_series", 1, R(r"taylor series|series de taylor|maclaurin|analytic functions|funciones analiticas|real analytic|binomial series|serie binomial")),
 ("patologicas", 1, R(r"nowhere differentiable|continuous nowhere|no derivable|weierstrass.s? function|funcion de weierstrass|space.filling|peano curve|curva de peano|cantor function|funcion de cantor|devil|thomae|dirichlet.?s function|counterexample")),
 ("aproximacion", 1, R(r"weierstrass approximation|aproximacion de weierstrass|stone.weierstrass|bernstein polynomials|polinomios de bernstein|approximation theorem|teorema de aproximacion")),
 ("arzela", 1, R(r"equicontinu|arzela|ascoli")),
 # I
 ("abiertos", 2, R(r"open sets?|conjuntos? abiertos?|\babiertos\b|closed sets?|conjuntos? cerrados?|\bcerrados\b|interior|closure|clausura|adherencia|boundary|frontera|neighbo|entornos?|vecindad(es)?")),
 ("acumulacion", 1, R(r"accumulation|acumulacion|limit points?|cluster points?|isolated points?|puntos? aislados?|derived set|conjunto derivado")),
 ("compactos", 1, R(r"compact|compacid|heine|borel|finite subcover|subcubrimiento|sequential(ly)? compact")),
 ("conexos", 1, R(r"connected|conexo|conexid|path.connected|arco.?conexo|conexo por caminos")),
 ("cantor_baire", 1, R(r"cantor set|conjunto de cantor|perfect sets?|conjuntos? perfectos?|baire|nowhere dense|denso en ninguna parte")),
 ("topologia_gen", 3, R(r"topolog")),
 # J
 ("metricos", 2, R(r"metric spaces?|espacios? metricos?|\bmetrics?\b|\bmetricas?\b|distance function|funcion distancia")),
 ("completos", 1, R(r"complete metric|complete spaces?|espacios? completos?|completion|completacion|completitud de (los )?espacios")),
 ("contraccion", 1, R(r"contraction|contraccion|fixed.point|punto fijo|banach.?s fixed")),
 ("cont_met", 1, R(r"tietze|extension theorems?|teoremas? de extension|continuous (maps|mappings|functions) (on|between|of) metric|continuidad en espacios metricos|continuous mappings|aplicaciones continuas|homeomorph|homeomorf")),
 ("normados", 1, R(r"normed|normado|banach spaces?|espacios? de banach|\bnorms?\b|\bnormas?\b|equivalent norms|normas equivalentes")),
 ("prod_interno", 1, R(r"inner product|producto (interno|interior)|hilbert|orthonormal|ortonormal|cauchy.schwarz|schwarz inequality|desigualdad de (cauchy.)?schwarz")),
 ("func_espacios", 1, R(r"function spaces?|espacios? de funciones|space c\(|espacio c\(|linear operators?|operadores? lineales?|bounded linear|lineales acotad|dual spaces?|espacio dual|the space of continuous functions")),
 # K
 ("vectores", 2, R(r"\bvectors?\b|\bvectores\b|vector algebra|dot product|cross product|producto (punto|vectorial|cruz|escalar)|lines and planes|rectas y planos|euclidean space|espacio euclid|r\^?3|three.dimensional|tridimensional|quadric|cuadric|analytic geometry|geometria analitica|conic|conica|parabola|ellipse|elipse|hyperbola|hiperbola|linear transformations?|transformaciones lineales|matri(x|ces)")),
 ("curvas", 2, R(r"\bcurves?\b|\bcurvas?\b|curvature|curvatura|frenet|torsion|vector.valued functions?|funciones vectoriales|parametri[sz]ed curves?|parametric|parametrica|polar coordinates|coordenadas polares|motion in space|movimiento en el espacio")),
 ("lim_cont_rn", 2, R(r"functions of (two|several|many) (real )?variables|funciones de (dos|varias) variables|several variables|varias variables|multivariable functions|limits? and continuity (in|of functions of)|limites y continuidad en")),
 ("parciales", 1, R(r"partial derivatives?|derivadas? parcial|directional derivatives?|derivadas? direccional|gradient|gradiente")),
 ("diferencial", 1, R(r"total derivative|derivada total|differentiab\w* (in|on|of) (r ?n|euclidean|several|vector|maps)|diferenciabilidad en|the derivative as a linear|frechet|jacobian|jacobiano|differentiable (maps|mappings)|aplicaciones diferenciables|chain rule (in|for) (several|multiv)|regla de la cadena (en|para) (varias|r)|linear transformations? and derivatives|the differential")),
 ("taylor_rn", 1, R(r"higher.order (partial )?derivatives|derivadas (parciales )?de orden superior|hessian|hessiana|taylor.?s (theorem|formula) (in|for) (several|r)|taylor (en|para) (varias|r)|clairaut|schwarz.?s theorem|mixed partials|derivadas cruzadas|teorema de schwarz")),
 ("inversa", 1, R(r"inverse function theorem|teorema de la funcion inversa|inverse mapping theorem|diffeomorph|difeomorf")),
 ("implicita", 1, R(r"implicit function|funcion(es)? implicitas?|implicit mapping|rank theorem|teorema del rango|implicit and inverse|inverse and implicit|inversa e implicita|implicita e inversa")),
 ("extremos_rn", 1, R(r"lagrange multipliers?|multiplicadores de lagrange|lagrange|constrained|ligad|condicionad|extrema of functions of (two|several)|extremos de funciones de (dos|varias)|maxima and minima of functions of (two|several)|maximos y minimos de funciones de (dos|varias)|saddle|silla")),
 ("subvariedades", 1, R(r"submanifolds?|subvariedad|surfaces in r|superficies en r|level sets|conjuntos de nivel|tangent spaces?|espacios? tangentes?|plano tangente|tangent planes?")),
 # L
 ("int_multiple", 1, R(r"multiple integrals?|integrales? multiples?|double integrals?|integrales? dobles?|triple integrals?|integrales? triples?|integral over a (rectangle|bounded set)|integral sobre (rectangulos|regiones)|integration in r ?n|integracion en r ?n|integration of functions of several|integrales en varias")),
 ("jordan", 1, R(r"jordan (content|measur)|contenido de jordan|rectifiable sets|jordan measurable|volume of (a )?sets?|conjuntos medibles jordan")),
 ("fubini", 1, R(r"fubini|iterated integrals?|integrales? iteradas?")),
 ("cambio_var", 1, R(r"change of variables?|cambio de variables?|cylindrical coordinates|coordenadas cilindricas|spherical coordinates|coordenadas esfericas|partitions? of unity|particion(es)? de la unidad")),
 ("param_int", 1, R(r"improper (multiple|double)|integrales impropias multiples|integrals? depending on (a )?parameters?|integrales? (dependientes de|parametricas|con) parametro|differentiation under the integral|derivacion bajo el signo|leibniz.?s rule|regla de leibniz")),
 # M
 ("campos", 1, R(r"vector fields?|campos? vectoriales?|divergence and curl|divergencia y rot|\bcurl\b|rotacional|\brotor\b|conservative|conservativ|potential functions?|funcion potencial|gradient fields|campos gradientes")),
 ("int_linea", 1, R(r"line integrals?|integrales? de linea|integrales? curvilineas?|path integrals?|circulation|circulacion")),
 ("green", 1, R(r"green")),
 ("int_superficie", 1, R(r"surface integrals?|integrales? de superficie|parametri[sz]ed surfaces?|superficies parametri|\bflux\b|\bflujo\b|oriented surfaces|superficies orientadas|area of (a )?surface")),
 ("stokes", 1, R(r"stokes")),
 ("gauss", 1, R(r"gauss|divergence theorem|teorema de la divergencia|ostrogradsk")),
 ("vectorial_gen", 3, R(r"vector analysis|analisis vectorial|vector calculus|calculo vectorial|integral theorems|teoremas integrales")),
 # N
 ("multilineal", 1, R(r"multilinear|multilineal|tensors?\b|alternating (tensors|forms|maps)|exterior algebra|algebra exterior|wedge|determinants?\b|determinantes?\b")),
 ("formas", 1, R(r"differential forms?|formas? diferencial|exterior derivative|derivada exterior|k-forms?|closed and exact|cerradas y exactas|poincare.?s lemma|lema de poincare")),
 ("variedades", 1, R(r"manifolds?|\bvariedad(es)?\b|orientation|orientacion")),
 ("stokes_gen", 1, R(r"integration (of|on) (differential )?(forms|manifolds|chains)|integracion (de formas|sobre variedades)|stokes.? theorem (on|for) manifolds|general stokes|generalized stokes|stokes general|\bchains\b|\bcadenas\b|de rham")),
 # O
 ("edo_exist", 1, R(r"existence and uniqueness|existencia y unicidad|picard|cauchy.lipschitz|initial value problems?|problemas? de valor(es)? inicial")),
 ("edo_metodos", 2, R(r"differential equations?|ecuacion(es)? diferencial|\bode\b|\bedo\b|separable|exact equations|ecuaciones exactas|linear (systems of )?differential")),
 # P
 ("fourier_series", 1, R(r"fourier series|series de fourier|fourier coefficients|coeficientes de fourier|trigonometric (series|polynomials)|series trigonometricas|\bfourier\b|orthogonal (functions|systems|series)")),
 ("fourier_conv", 1, R(r"dirichlet kernel|nucleo de dirichlet|fejer|parseval|bessel.?s inequality|desigualdad de bessel|convergence of fourier|convergencia de (las )?series de fourier|gibbs|summability|sumabilidad|cesaro")),
 ("fourier_transf", 1, R(r"fourier (transform|integral)|transformada de fourier|integral de fourier")),
 # Q
 ("medida", 1, R(r"lebesgue measure|medida de lebesgue|outer measure|medida exterior|measurable sets|conjuntos medibles|sigma.algebra|\bmeasure\b|\bmedida\b|measure spaces|espacios de medida")),
 ("lebesgue_int", 1, R(r"lebesgue integra|integral de lebesgue|measurable functions?|funciones medibles|dominated convergence|convergencia dominada|beppo levi|fatou|\blp\b|l\^p|\blebesgue\b")),
 # R
 ("compleja", 1, R(r"complex (analysis|functions?|variables?|integration|plane|power series)|variable compleja|funciones? complejas?|holomorph|holomorf|cauchy.?s integral|integral de cauchy|residue|residuo|conformal|conforme")),
 ("variaciones", 1, R(r"calculus of variations|calculo de variaciones|euler.lagrange|variational")),
]
# pseudo-subtopics (generic catch-alls) map to a real subtopic
PSEUDO = {"elem_gen": "exp_log", "topologia_gen": "abiertos", "vectorial_gen": "campos"}
PRE = R(r"^\s*graphs\s*$|equations of lines|ecuaciones de (la )?recta|functions and (models|graphs)|funciones y (modelos|graficas)|precalculus|precalculo|review of (algebra|trigonometry|precalculus)|repaso de|preparation for calculus|preparacion para el calculo")

MULTIVAR_CATS = {"K", "L", "M", "N"}
REALWORDS = R(r"real|reales|\br\b|axiom|supremum|supremo|least upper|upper bound|\bcotas?\b|order|orden|dedekind|archimed|arquimed")
# context remap: inside a parent of category X, generic (tier>=2) matches of these subtopics become ...
REMAP = {
 "K": {"derivada_def": "diferencial", "tvm": "diferencial", "taylor": "taylor_rn", "extremos1": "extremos_rn", "continuas": "lim_cont_rn", "lim_func": "lim_cont_rn",
       "lim_suc": "lim_cont_rn", "darboux": "int_multiple", "prop_int": "int_multiple", "tfc": "int_multiple", "aplic_deriv": "diferencial"},
 "L": {"darboux": "int_multiple", "prop_int": "int_multiple", "integrabilidad": "jordan", "var_acotada": "jordan", "impropias": "param_int", "tecnicas": "cambio_var", "aplic_int": "int_multiple"},
 "M": {"darboux": "int_linea", "aplic_int": "int_superficie", "tfc": "int_linea"},
 "N": {"darboux": "stokes_gen", "stokes": "stokes_gen", "tfc": "stokes_gen"},
 "H": {"series_def": "mtest", "continuas": "intercambio", "derivada_def": "intercambio", "darboux": "intercambio", "lim_suc": "puntual_unif", "criterios": "mtest"},
 "J": {"lim_suc": "metricos", "cauchy_suc": "completos", "continuas": "cont_met", "lim_func": "cont_met", "series_def": "normados"},
 "Q": {"monotonas": "lebesgue_int", "darboux": "lebesgue_int", "integrabilidad": "lebesgue_int", "conjuntos": "medida", "puntual_unif": "lebesgue_int"},
 "P": {"series_def": "fourier_series", "puntual_unif": "fourier_conv", "lim_suc": "fourier_conv"},
 "O": {"derivada_def": "edo_metodos", "lim_suc": "edo_exist"},
}
SUPPRESS_CAT = {  # if a specific subtopic of these categories matched, drop tier-2/3 matches of these other categories
 "K": {"E", "D"}, "L": {"F"}, "M": {"F", "K"}, "N": {"F", "M"}, "H": {"C", "D", "E", "F"}, "Q": {"F", "C"}, "P": {"C", "H"}, "J": {"C", "D"},
}

def match(title):
    """Return (list of subtopics, tier) for a title, or None (neutral, inherit) / [] (unknown)."""
    t = norm(CHAPTER_WORDS.sub("", norm(title)))
    st = t.strip()
    if not st or NEUTRAL.match(st):
        return None, 0
    if PRE.search(t):
        return ["_pre"], 0
    hits = {}
    for sid, tier, rx in RULES:
        if rx.search(t):
            sid = PSEUDO.get(sid, sid)
            hits[sid] = min(hits.get(sid, 9), tier)
    if not hits:
        if BACK.match(st):
            return ["_back"], 0
        return [], 0
    best = min(hits.values())
    if best == 1:
        sel = [s for s, tr in hits.items() if tr == 1]
        cats = {SUB_CAT[s] for s in sel}
        # keep tier-2 hits that are not suppressed by a tier-1 category
        sup = set().union(*[SUPPRESS_CAT.get(c, set()) for c in cats])
        sel += [s for s, tr in hits.items() if tr == 2 and SUB_CAT[s] not in sup and SUB_CAT[s] not in cats]
        strong = [s for s in sel if SUB_CAT[s] not in sup] or sel
        if "integrabilidad" in strong and "lebesgue_int" in strong: strong.remove("lebesgue_int")
        return strong, 1
    if best == 2:
        return [s for s, tr in hits.items() if tr == 2], 2
    return [s for s, tr in hits.items() if tr == 3], 3

def attribute(entries, page_count, multivar=False):
    """Returns per subtopic: pages (float), sections [(title, start, end)], plus per entry resolved subtopics."""
    es = [e for e in entries if e.get("page") is not None]
    n = len(es)
    stack, resolved = [], []
    seen_metric = False
    for e in es:
        lv = e["level"]
        while stack and stack[-1][0] >= lv:
            stack.pop()
        parent = stack[-1][1] if stack else (["lim_cont_rn"] if multivar else [])
        own, tier = match(e["title"])
        if own and "supremo" in own and seen_metric and not REALWORDS.search(norm(e["title"])):
            own = ["completos" if x == "supremo" else x for x in own]
        if not own:
            tops = parent
        elif own[0] in ("_back", "_pre"):
            tops = own
        else:
            pcats = {SUB_CAT[p] for p in parent if p in SUB_CAT}
            tops = []
            for o in own:
                new = o
                if tier >= 2 or SUB_CAT[o] in ("C", "D", "E", "F"):
                    for pc in pcats:
                        if o in REMAP.get(pc, {}):
                            new = REMAP[pc][o]; break
                tops.append(new)
            tops = list(dict.fromkeys(tops))
        if "metricos" in tops: seen_metric = True
        resolved.append(tops)
        stack.append((lv, tops))
    pages, sections = {}, {}
    have = [i for i in range(n) if es[i]["page"] >= 0]
    if len(have) >= 3:
        order = sorted(have, key=lambda i: (es[i]["page"], i))
        last = page_count or (es[order[-1]]["page"] + 10)
        for k, i in enumerate(order):
            p0 = es[i]["page"]
            if k + 1 < len(order) and es[order[k + 1]]["page"] == p0:
                p1 = p0  # shares start page with a deeper/later entry
            else:
                p1 = next((es[j]["page"] for j in order[k + 1:] if es[j]["page"] > p0), last)
            p1 = min(p1, last)
            tops = resolved[i]
            if not tops or tops[0] in ("_back", "_pre"): continue
            span = max(0, p1 - p0)
            for t in tops:
                pages[t] = pages.get(t, 0) + span / len(tops)
                sections.setdefault(t, []).append((es[i]["title"].strip()[:90], p0, max(p0, p1 - 1), es[i]["level"]))
    elif n >= 5 and page_count:
        leaves = [i for i in range(n) if i == n - 1 or es[i + 1]["level"] <= es[i]["level"]]
        per = page_count / max(1, len(leaves))
        for i in range(n):
            tops = resolved[i]
            if not tops or tops[0] in ("_back", "_pre"): continue
            for t in tops:
                if i in leaves: pages[t] = pages.get(t, 0) + per / len(tops)
                sections.setdefault(t, []).append((es[i]["title"].strip()[:90], -1, -1, es[i]["level"]))
    return pages, sections, resolved

# Final, data-informed categories (from chapter co-occurrence clustering, see cluster.py) -- order computed from consensus positions
FINAL_CATS = [
 ("fund", "Fundamentos", ["logica", "conjuntos", "cardinalidad", "demostracion", "naturales"]),
 ("reales", "Números reales", ["axiomas", "supremo", "arquimediana", "desigualdades", "decimales", "construccion", "complejos"]),
 ("sucesiones", "Sucesiones y series numéricas", ["lim_suc", "monotonas", "bolzano", "cauchy_suc", "limsup", "series_def", "criterios", "abs_cond", "productos"]),
 ("topologia", "Topología y espacios métricos", ["metricos", "abiertos", "acumulacion", "compactos", "conexos", "completos", "contraccion", "cont_met", "cantor_baire"]),
 ("continuidad", "Límites y continuidad", ["lim_func", "continuas", "tvi", "weierstrass_ext", "unif_cont", "monot_inv"]),
 ("derivada", "Derivada y funciones elementales", ["derivada_def", "tvm", "extremos1", "aplic_deriv", "lhopital", "taylor", "exp_log", "trig", "hiperbolicas"]),
 ("integral", "Integral de Riemann", ["darboux", "integrabilidad", "prop_int", "tfc", "tecnicas", "aplic_int", "numerica"]),
 ("extint", "Impropias, Stieltjes y variación acotada", ["impropias", "gamma", "stieltjes", "var_acotada"]),
 ("funciones", "Sucesiones y series de funciones", ["puntual_unif", "intercambio", "mtest", "potencias", "taylor_series", "patologicas"]),
 ("espfun", "Espacios normados y de funciones", ["normados", "prod_interno", "func_espacios", "aproximacion", "arzela"]),
 ("difrn", "Cálculo diferencial en ℝⁿ", ["vectores", "curvas", "lim_cont_rn", "parciales", "diferencial", "taylor_rn", "extremos_rn", "inversa", "implicita", "subvariedades"]),
 ("intrn", "Integración múltiple", ["int_multiple", "jordan", "fubini", "cambio_var", "param_int"]),
 ("vectorial", "Cálculo vectorial y formas diferenciales", ["campos", "int_linea", "green", "int_superficie", "stokes", "gauss", "multilineal", "formas", "variedades", "stokes_gen"]),
 ("edo", "Ecuaciones diferenciales", ["edo_metodos", "edo_exist"]),
 ("fourier", "Análisis de Fourier", ["fourier_series", "fourier_conv", "fourier_transf"]),
 ("lebesgue", "Medida e integral de Lebesgue", ["medida", "lebesgue_int"]),
 ("comp", "Complementos", ["compleja", "variaciones"]),
]
assert sorted(x for c in FINAL_CATS for x in c[2]) == sorted(SUB_IDS), set(SUB_IDS) ^ set(x for c in FINAL_CATS for x in c[2])
