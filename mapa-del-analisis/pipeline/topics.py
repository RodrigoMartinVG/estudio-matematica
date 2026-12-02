"""Topic taxonomy + attribution of book pages to topics from a TOC (list of entries with level/title/page)."""
import re, unicodedata

# (id, short name, group, weight, theory?)  theory topics are capped for standard-calculus books
TOPICS = [
 ("logica",     "Lógica, conjuntos y demostración",        "Fundamentos",      0.6, True),
 ("reales",     "Números reales y completitud",            "Fundamentos",      1.0, True),
 ("sucesiones", "Sucesiones y límites",                    "Una variable",     1.0, True),
 ("series",     "Series numéricas",                        "Una variable",     1.0, True),
 ("continuidad","Límites de funciones y continuidad",       "Una variable",     1.0, True),
 ("derivada",   "Derivada y teoremas del valor medio",     "Una variable",     1.0, True),
 ("riemann",    "Integral de Riemann (teoría)",            "Una variable",     1.0, True),
 ("stieltjes",  "Riemann–Stieltjes y variación acotada",   "Una variable",     0.6, True),
 ("tecnicas",   "Técnicas y aplicaciones de la integral",  "Una variable",     0.6, False),
 ("impropias",  "Integrales impropias",                    "Una variable",     0.6, False),
 ("elementales","Funciones elementales (exp, log, trig)",  "Una variable",     0.6, False),
 ("uniforme",   "Sucesiones y series de funciones",        "Una variable",     1.0, True),
 ("potencias",  "Series de potencias y de Taylor",         "Una variable",     0.8, False),
 ("topologia",  "Topología de ℝ y ℝⁿ",                     "Topología",        1.0, True),
 ("metricos",   "Espacios métricos",                       "Topología",        1.0, True),
 ("normados",   "Espacios normados y de funciones",        "Topología",        0.7, True),
 ("geometria",  "Vectores, curvas y geometría de ℝⁿ",      "Varias variables", 0.6, False),
 ("diferencial","Diferenciabilidad en ℝⁿ",                 "Varias variables", 1.0, True),
 ("inversa",    "Función inversa e implícita",             "Varias variables", 1.0, True),
 ("extremos",   "Extremos y multiplicadores de Lagrange",  "Varias variables", 0.6, False),
 ("multiple",   "Integración múltiple",                    "Varias variables", 1.0, True),
 ("vectorial",  "Cálculo vectorial (Green, Stokes, Gauss)", "Varias variables", 1.0, False),
 ("formas",     "Formas diferenciales y variedades",       "Varias variables", 0.8, True),
 ("edo",        "Ecuaciones diferenciales",                "Extensiones",      0.5, False),
 ("fourier",    "Series de Fourier",                       "Extensiones",      0.5, False),
 ("lebesgue",   "Medida e integral de Lebesgue",           "Extensiones",      0.5, True),
 ("compleja",   "Variable compleja (introducción)",        "Extensiones",      0.3, False),
]
TOPIC_IDS = [t[0] for t in TOPICS]

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = s.replace("ℝ", "r")
    return " " + re.sub(r"\s+", " ", s) + " "

# Ordered rules: first matching rule with stop=True ends evaluation; non-stop rules accumulate.
R = lambda pat: re.compile(pat)
RULES = [
 ("_pre", R(r"functions and (models|graphs)|funciones y (modelos|graficas)|precalculus|precalculo|review of (algebra|trigonometry|precalculus)|repaso de|preparation for calculus|preparacion para el calculo|^\s*functions\s*$|^\s*funciones\s*$"), True),
 # very specific first
 ("formas",     R(r"differential forms?|formas? diferencial|manifold|variedad(es)? (diferenciable|de)|\bvariedades\b|exterior (derivative|algebra)|derivada exterior|wedge product|k-forms?|de rham|tensor|integration on manifolds|chains? and|cadenas"), True),
 ("lebesgue",   R(r"lebesgue|measure|\bmedida|measurable|medible|sigma.algebra|dominated convergence|convergencia dominada|fatou|outer measure|\blp\b|l\^p"), True),
 ("fourier",    R(r"fourier|trigonometric series|series trigonometric|parseval|fejer|dirichlet kernel|nucleo de dirichlet|orthogonal (functions|systems|series)|ortogonal"), True),
 ("compleja",   R(r"complex (analysis|function|variable|integration|plane)|variable compleja|funciones? complejas?|holomorph|holomorf|residue|residuo|conformal|conforme|cauchy.s integral|integral de cauchy|analytic functions of a complex"), True),
 ("edo",        R(r"differential equation|ecuacion(es)? diferencial|\bode\b|\bedo\b|picard|existence and uniqueness|existencia y unicidad|initial value problem|problema de valor(es)? inicial"), True),
 ("stieltjes",  R(r"stieltjes|bounded variation|variacion acotada|rectifiab|rectificab|functions of bounded"), True),
 ("inversa",    R(r"inverse function theorem|teorema de la funcion inversa|implicit function|funcion(es)? implicita|implicit and inverse|inverse and implicit|inversa e implicita|implicita e inversa|rank theorem|teorema del rango|constant rank|submanifold|subvariedad"), True),
 ("normados",   R(r"normed|normado|banach|hilbert|inner product space|espacios? con producto interno|function spaces?|espacios? de funciones|arzela|ascoli|stone.weierstrass|equicontinu|linear operators?|operadores? lineal|weierstrass approximation|aproximacion de weierstrass|space c\(|espacio c\("), True),
 ("uniforme",   R(r"uniform convergence|convergencia uniforme|uniformly convergent|sequences? of functions|sucesion(es)? de funciones|series of functions|series de funciones|pointwise|convergencia puntual|weierstrass m|m-test|interchang\w* (of )?limit|intercambio de limites|limits? of functions? sequences"), True),
 ("potencias",  R(r"power series|series de potencias|taylor series|series de taylor|maclaurin series|series de maclaurin|radius of convergence|radio de convergencia|binomial series|serie binomial|analytic functions|funciones analiticas|real analytic"), True),
 ("multiple",   R(r"change of variables?( theorem| formula)?\s*$|cambio de variables?( teorema| formula)?\s*$|change of variables? (theorem|formula)|partitions? of unity|particion(es)? de la unidad|multiple integra|integra(l|ls|les)? multiples?|double integra|integra(l|ls|les)? dobles?|triple integra|integra(l|ls|les)? triples?|fubini|change of variables? (in|for) (multiple|integra)|cambio de variables? en (integrales|la integral)|iterated integra|integra(l|ls|les)? iterad|integration in r ?n|integracion en r ?n|integration (in|on) (several|euclidean|higher)|integral(es)? (en|sobre) (regiones|r\^?n|rectangulos)|jordan (content|measure)|contenido de jordan|riemann integral in r|integration of functions of several"), True),
 ("vectorial",  R(r"line integra|integra(l|ls|les)? de linea|integra(l|ls|les)? curvilinea|path integral|surface integra|integra(l|ls|les)? de superficie|green|stokes|gauss|divergence theorem|teorema de la divergencia|vector fields?|campos? vectoriales?|\bcurl\b|rotacional|divergen(ce|cia) and|conservative|conservativ|flux|flujo|vector analysis|analisis vectorial|vector calculus|calculo vectorial|integral theorems|teoremas integrales|parametri[sz]ed surfaces|superficies parametri"), True),
 ("extremos",   R(r"lagrange|constrained|ligad|condicionad|extrema of functions of several|extrem\w* (of|de) (functions of several|funciones de varias)|maxima and minima of functions of (two|several)|maximos y minimos de funciones de (dos|varias)|optimization in (several|r ?n)|optimizacion en varias|second derivative test for|criterio de la segunda derivada para funciones de"), True),
 ("diferencial",R(r"differentiable (maps|mappings)|aplicaciones diferenciables|partial derivative|derivadas? parcial|directional derivative|derivadas? direccional|gradient|gradiente|jacobian|jacobiano|total derivative|derivada total|frechet|differentiab\w* (in|on|of) (r ?n|euclidean|several|vector|maps|mappings|functions of several)|diferenciab\w* en r|functions of (two|several|many) (real )?variables|funciones de (dos|varias) variables|several variables|varias variables|multivariable|tangent plane|plano tangente|hessian|hessiana|chain rule (in|for) (several|multiv)|differential calculus in|calculo diferencial en (r|varias|espacios)|derivatives? of (maps|mappings|vector)|the derivative as a linear|linear approximation in"), True),
 ("metricos",   R(r"metric spaces?|espacios? metricos?|\bmetrics?\b|\bmetricas?\b|contraction|contraccion|fixed.point|punto fijo|complete spaces?|espacios? completos?|completion"), True),
 ("topologia",  R(r"topolog|open sets?|conjuntos? abiertos?|closed sets?|conjuntos? cerrados?|compact|compacid|connected|conexo|conexid|heine|borel|cantor set|conjunto de cantor|perfect sets?|baire|accumulation point|puntos? de acumulacion|interior points?|closure|clausura|adherencia|neighbo|entornos?|vecindades?|limit points?"), True),
 ("geometria",  R(r"\bvectors?\b|\bvectores\b|vector algebra|dot product|cross product|producto (escalar|punto|vectorial|cruz|interior)|lines and planes|rectas y planos|quadric|cuadric|vector.valued|funciones vectoriales|valued functions|curves? in (space|r)|curvas en|space curves|curvas|curvature|curvatura|frenet|torsion|parametric (equations|curves)|ecuaciones parametricas|polar coordinates|coordenadas polares|cylindrical|cilindric|spherical coord|coordenadas esfericas|conic|conica|analytic geometry|geometria analitica|euclidean space|espacio euclid|three.dimensional space|espacio tridimensional|r\^?3|r\^?n\b"), True),
 ("impropias",  R(r"improper|impropi|gamma function|funcion gamma|beta function|funcion beta"), True),
 ("tecnicas",   R(r"techniques? of integration|tecnicas de integracion|methods? of integration|metodos de integracion|integration by parts|integracion por partes|por partes|substitution|sustitucion|partial fractions|fracciones (parciales|simples)|trigonometric (integrals|substitution)|integrales trigonometricas|applications? of (the )?(definite )?integra|aplicaciones de la integral|\barea|volume|volumen|arc length|longitud de arco|surface area|area de superficie|\bwork\b|\btrabajo\b|centroid|centroide|center of mass|centro de masa|moments?|momentos|fluid|fluido|surfaces? of revolution|superficies? de revolucion|solids? of revolution|solidos? de revolucion|numerical integration|integracion numerica|simpson|trapez|integration tables|tablas de integrales|probability|probabilidad|economics|economia|biology|biologia|hydrostatic"), True),
 ("elementales",R(r"exponential|exponencial|logarithm|logaritm|trigonometric functions|funciones trigonometricas|inverse trigonometric|trigonometricas inversas|hyperbolic|hiperbolic|elementary functions|funciones elementales|transcendental functions|funciones trascendentes|inverse functions|funciones inversas|\bpi\b|the number e|el numero e"), True),
 ("riemann",    R(r"riemann|darboux|integrab|upper and lower sums|sumas? (superiores|inferiores)|fundamental theorem|teorema fundamental|definite integral|integral definida|antiderivative|antiderivada|primitiva|indefinite integral|integral indefinida|\bthe integral\b|\bla integral\b|\bintegration\b|\bintegracion\b|\bintegral\b|\bintegrales\b|mean value theorems? for integrals|valor medio para integrales"), True),
 ("series",     R(r"\bseries\b|\bserie\b|convergence tests|criterios de convergencia|ratio test|root test|comparison test|criterio de (la razon|la raiz|comparacion|cociente)|alternating|alternada|absolute(ly)? conver|convergencia absoluta|condicional|rearrang|reordenac|infinite products?|productos? infinitos?|summation|sumacion"), True),
 ("sucesiones", R(r"sequences?|sucesion|successions?|bolzano|cauchy sequences?|sucesiones de cauchy|limsup|lim sup|limit (superior|inferior)|limite (superior|inferior)|subsequence|subsucesion|monotone|monoton|nested intervals|intervalos encajados|limits of sequences"), True),
 ("derivada",   R(r"derivative|derivada|differentiat|differentiab|diferenciac|diferenciab|mean value|valor medio|rolle|l.hopital|l.hospital|taylor|chain rule|regla de la cadena|implicit differentiation|derivacion implicita|related rates|razones (de cambio )?relacionadas|tangent lines?|rectas? tangentes?|extreme values?|valores extremos|maxim|minim|optimi[sz]|concav|convex|inflection|inflexion|curve sketching|graphing|trazado|representacion grafica|newton.s method|metodo de newton|linear approximation|aproximacion lineal|differentials|diferenciales|rates of change|razon de cambio|velocity|velocidad|monotonic functions|funciones monotonas|darboux.s theorem"), True),
 ("continuidad",R(r"\blimits?\b|\blimites?\b|continu|intermediate value|valor intermedio|epsilon|delta|asymptot|asintot|discontinu|squeeze|sandwich|uniform(ly)? continu|continuidad uniforme|funciones continuas|bounded functions|funciones acotadas|one-sided|laterales"), True),
 ("reales",     R(r"real numbers?|numeros reales|\breales\b|the reals|real line|recta real|completeness|completitud|completez|supremum|supremo|infimum|infimo|least upper bound|cota superior|extremo superior|dedekind|archimed|arquimed|ordered fields?|cuerpos? ordenados?|\bfields?\b|\bcuerpos?\b|irrational|irracional|decimal|natural numbers|numeros naturales|\bnaturales\b|rational numbers|numeros racionales|\bracionales\b|integers|numeros enteros|\benteros\b|peano|number systems?|sistemas? numericos?|axioms? (for|of) (the )?real|axiomas? de (los )?(numeros )?reales|absolute value|valor absoluto|inequalit|desigualdad|intervals|intervalos|construction of r|construccion de r"), True),
 ("logica",     R(r"\blogic\b|\blogica\b|set theory|teoria de conjuntos|sets and functions|conjuntos y funciones|algebra of sets|algebra de conjuntos|naive set|^\s*sets\s*$|^\s*conjuntos\s*$|proofs?\b|demostracion|metodos de prueba|induction|induccion|cardinal|countab|numerab|relations|relaciones|functions and relations|quantifiers|cuantificadores|mathematical reasoning|razonamiento|axiom of choice|axioma de eleccion|equivalence relations|relaciones de equivalencia"), True),
]
# entries that carry no topic of their own (inherit parent)
NEUTRAL = R(r"^\s*([\d.]+\s*)?(exercises?|solved problems|supplementary problems|ejercicios (propuestos|resueltos|de autocomprobacion)|problemas (propuestos|resueltos)|review exercises|practice (exercises|questions)\w*|additional and advanced exercises|problems plus|technology|quiz|revision del capitulo|new terms|theorem|definition|images?( \d+)?|titles|tables|python code snippet|p\.?s\.? problem solving|questions to guide|introduction|introduccion|[a-z]|problems?|ejercicios?|problemas?|review|repaso|summary|resumen|notes?|notas|remarks?|observaciones|historical notes?|notas historicas|examples?|ejemplos?|supplementary|complementos?|challenge|projects?|proyectos?|questions?|preguntas|chapter (review|summary)|key (terms|concepts)|discussion|comentarios?|miscellaneous|miscelanea|epilogue|epilogo|appendix|apendice|section \d|seccion \d|part [ivx\d]+|parte [ivx\d]+|\d+(\.\d+)*)\s*$")
BACK = R(r"^\s*([\d.]+\s*)?(index|bibliografia|indice( alfabetico| analitico| tematico)?|bibliograph\w*|references|referencias|answers?( to)?|respuestas|solutions?( to)?|soluciones|hints?|sugerencias|preface|prefacio|prologo|foreword|contents|contenidos?|table of contents|acknowledg\w*|agradecimientos?|notation|notacion|glossary|glosario|copyright|cover|portada|title page|half title|dedication|dedicatoria|about the authors?|sobre (el|los) autor\w*|to the (student|instructor)|al (estudiante|profesor)|list of symbols|lista de simbolos|symbols|simbolos|errata|front matter|back matter|credits|creditos|table|tabla de)\b")
CHAPTER_WORDS = R(r"^\s*(chapter|capitulo|cap\.)\s*\w+[:.]?\s*")

SUPPRESS = {
 "diferencial": {"derivada", "continuidad"}, "inversa": {"derivada"}, "extremos": {"derivada"},
 "multiple": {"riemann", "tecnicas"}, "vectorial": {"riemann", "tecnicas", "geometria"},
 "formas": {"riemann", "topologia", "geometria"}, "lebesgue": {"riemann", "series", "sucesiones", "continuidad", "derivada"},
 "fourier": {"series", "uniforme"}, "uniforme": {"sucesiones", "series", "continuidad", "riemann", "derivada"},
 "potencias": {"series", "derivada"}, "impropias": {"riemann"}, "tecnicas": {"riemann"},
 "metricos": {"sucesiones", "continuidad"}, "edo": {"derivada"}, "compleja": {"series", "potencias", "derivada", "riemann"},
 "sucesiones": {"continuidad"},
}

def topics_of(title):
    t = norm(CHAPTER_WORDS.sub("", norm(title)))
    if NEUTRAL.match(t.strip()) or not t.strip():
        return None  # inherit
    found = []
    for tid, rx, stop in RULES:
        if rx.search(t):
            if tid == "_pre":
                return ["_pre"]
            if tid not in found:
                found.append(tid)
    if found:
        sup = set()
        for f in found:
            sup |= SUPPRESS.get(f, set())
        found = [f for f in found if f not in sup] or found[:1]
        return found
    if BACK.match(t.strip()):
        return ["_back"]
    return []  # unknown -> inherit parent topic if any

GENERIC = {"logica", "reales", "sucesiones", "series", "continuidad", "derivada", "riemann", "tecnicas", "elementales", "topologia", "geometria"}
SPECIFIC = {"lebesgue", "formas", "fourier", "compleja", "edo", "metricos", "normados", "uniforme", "multiple", "vectorial", "diferencial", "inversa", "extremos"}
MULTIVAR = {"diferencial", "inversa", "extremos", "multiple", "vectorial", "geometria"}

def outline_is_junk(entries, page_count):
    if len(entries) < 10: return True
    if page_count and len(entries) > 0.6 * page_count: return True
    from collections import Counter
    c = Counter(e["title"][:14] for e in entries)
    if c.most_common(1)[0][1] > 0.4 * len(entries): return True
    matched = sum(1 for e in entries if topics_of(e["title"]))
    return matched < 0.25 * len(entries)

def attribute(entries, page_count, multivar=False):
    """entries: list of dicts (level,title,page) in reading order. Returns (pages_by_topic, mentions_by_topic, unmatched_titles)."""
    es = [e for e in entries if e.get("page", -1) is not None]
    n = len(es)
    pages = {}
    mentions = {}
    unmatched = []
    # topic per entry (with inheritance)
    stack = []  # (level, topics)
    resolved = []
    for e in es:
        lv = e["level"]
        while stack and stack[-1][0] >= lv:
            stack.pop()
        own = topics_of(e["title"])
        parent = stack[-1][1] if stack else (["diferencial"] if multivar else [])
        if own is None or own == []:
            if own == []:
                unmatched.append(e["title"])
            tops = parent
        else:
            tops = own
            if len(parent) == 1 and parent[0] in SPECIFIC:
                mapped = []
                for o in own:
                    if parent[0] in MULTIVAR and o == "stieltjes": mapped.append("multiple")
                    elif o not in GENERIC: mapped.append(o)
                    elif parent[0] in MULTIVAR and o in ("riemann", "tecnicas"): mapped.append("multiple")
                    elif parent[0] in MULTIVAR and o in ("derivada", "continuidad"): mapped.append("diferencial")
                    elif parent[0] in MULTIVAR and o in ("sucesiones", "topologia", "reales"): mapped.append("topologia")
                    elif parent[0] in MULTIVAR and o == "geometria": mapped.append("geometria")
                    else: mapped.append(parent[0])
                tops = list(dict.fromkeys(mapped))
            for tp in tops:
                if tp not in ("_back", "_pre"):
                    mentions[tp] = mentions.get(tp, 0) + 1
        resolved.append(tops)
        stack.append((lv, tops))
    # page spans: an entry covers [page, next entry page) -- deepest entry wins for each page
    have_pages = [e for e in es if e["page"] >= 0]
    if len(have_pages) < 3 and n >= 5 and page_count:
        # TOC without page numbers: spread the book's pages evenly over the leaf entries
        leaves = [i for i in range(n) if i == n - 1 or es[i + 1]["level"] <= es[i]["level"]]
        per = page_count / max(1, len(leaves))
        for i in leaves:
            tops = resolved[i]
            if not tops or tops[0] in ("_back", "_pre"): continue
            for t in tops:
                pages[t] = pages.get(t, 0) + per / len(tops)
    if len(have_pages) >= 3:
        ordered = sorted(range(n), key=lambda i: (es[i]["page"] if es[i]["page"] >= 0 else 10**9, i))
        last_page = page_count if page_count else max(e["page"] for e in have_pages) + 10
        # find last content page: start of trailing back-matter
        for idx, i in enumerate(ordered):
            p0 = es[i]["page"]
            if p0 < 0: continue
            # entries sharing a start page: only the last one (deepest) takes the span
            if idx + 1 < len(ordered) and es[ordered[idx + 1]]["page"] == p0:
                continue
            p1 = last_page
            for j in ordered[idx + 1:]:
                if es[j]["page"] > p0:
                    p1 = es[j]["page"]; break
            span = max(0, min(p1, last_page) - p0)
            if span == 0: continue
            tops = resolved[i]
            if not tops or tops[0] in ("_back", "_pre"): continue
            # only count the page span once: if a later entry starts on same page, it will take over from there
            for t in tops:
                pages[t] = pages.get(t, 0) + span / len(tops)
    return pages, mentions, unmatched
