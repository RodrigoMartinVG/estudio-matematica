"""Registry of books usable in study programs: where each table of contents lives and how to map pages to the PDF.

Each book is a list of TOC entries {level, title, page} with page = 0-based physical PDF page (after offset).
To add a book: extract its TOC (tools/tocx for PDF bookmarks, or a parsed printed TOC) and register it below.
"""
import json, os, re

SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # scratchpad root with toc/, grad/, toc_parsed/
BOOKS = {}

def _load(path, key="outline"):
    """Prefer the outline-only copy in outlines/ (what the public repository ships); fall back to the full extraction."""
    mirror = os.path.join(SP, "outlines", os.path.relpath(path, SP))
    d = json.load(open(mirror if os.path.exists(mirror) else path))
    return d[key], d.get("pageCount", 0)

def register(key, name, entries, npages, off=0, printed=False, buy=False):
    """printed=True: pages are the book's printed page numbers (no PDF in the Drive); buy=True: not in the Drive."""
    es = []
    for e in entries:
        p = e.get("page")
        p = None if (p is None or p < 0) else p + off
        es.append({"level": int(e.get("level", 0)), "title": str(e.get("title", "")).strip(), "page": p})
    BOOKS[key] = {"name": name, "es": es, "n": npages, "printed": printed, "buy": buy}

def _outline(key, name, rel, **kw):
    o, n = _load(os.path.join(SP, rel)); register(key, name, o, n, **kw)

# --- PDF bookmarks (physical pages)
_outline("abbott", "Abbott, *Understanding Analysis*", "toc/abbott__0.json")
_outline("lind", "Lindstrøm, *Spaces*", "toc/lindstrom__0.json")
_outline("terrell", "Terrell, *A Passage to Modern Analysis*", "toc/terrell__0.json")
_outline("tao2", "Tao, *Analysis II*", "toc/tao__1.json")
_outline("pugh", "Pugh, *Real Mathematical Analysis*", "toc/pugh__0.json")
_outline("ladr", "Axler, *Linear Algebra Done Right*", "grad/toc/ladr4.json")
_outline("vell", "Velleman, *How to Prove It*", "grad/toc/velleman.json")
_outline("sasane", "Sasane y Sasane, *A Friendly Approach to Complex Analysis*", "grad/toc/sasane_c.json")
_outline("needham", "Needham, *Visual Complex Analysis*", "grad/toc/needham.json")
_outline("stewart_tall", "Stewart y Tall, *Complex Analysis* (2ª ed.)", "grad/toc/stewart_tall.json")
_outline("howie", "Howie, *Complex Analysis*", "grad/toc/howie.json")
_outline("mira", "Axler, *MIRA*", "grad/toc/axler_mira.json")
# Optional units that round out areas the goals don't need (ODEs, probability, logic, number theory).
_outline("hsd", "Hirsch–Smale–Devaney, *Differential Equations, Dynamical Systems, and an Introduction to Chaos*", "grad/toc/hsd.json")
_outline("robinson_ode", "Robinson, *An Introduction to Ordinary Differential Equations*", "grad/toc/robinson_ode.json")
_outline("rosenthal", "Rosenthal, *A First Look at Rigorous Probability Theory*", "grad/toc/rosenthal.json")
_outline("blitzstein", "Blitzstein–Hwang, *Introduction to Probability*", "grad/toc/blitzstein.json")
_outline("eft", "Ebbinghaus–Flum–Thomas, *Mathematical Logic*", "grad/toc/eft.json")
_outline("silverman_nt", "Silverman, *A Friendly Introduction to Number Theory*", "grad/toc/silverman_nt.json")
# Number theory routes (Aritmética, Riemann)
_outline("neukirch", "Neukirch, *Algebraic Number Theory*", "grad/toc/neukirch.json")
_outline("apostol_ant", "Apostol, *Introduction to Analytic Number Theory*", "grad/toc/apostol_ant.json")
_outline("ik", "Iwaniec–Kowalski, *Analytic Number Theory*", "grad/toc/ik.json")
_outline("alaca", "Alaca–Williams, *Introductory Algebraic Number Theory*", "grad/toc/alaca.json")
_outline("lang_ant", "Lang, *Algebraic Number Theory*", "grad/toc/lang_ant.json")
_outline("hardy_wright", "Hardy–Wright, *An Introduction to the Theory of Numbers*", "grad/toc/hardy_wright.json")
_outline("marcus", "Marcus, *Number Fields*", "grad/toc/marcus.json")
_outline("gouvea", "Gouvêa, *p-adic Numbers*", "grad/toc/gouvea.json")
_outline("lozano", "Lozano-Robledo, *Number Theory and Geometry*", "grad/toc/lozano.json")
# Ireland–Rosen has no PDF bookmarks: chapter starts found in its text (0-based PDF pages).
register("ireland_rosen", "Ireland y Rosen, *A Classical Introduction to Modern Number Theory*", [{"level": 0, "title": t, "page": pg} for t, pg in [
    ("Chapter 1 Unique Factorization", 14), ("Chapter 2 Applications of Unique Factorization", 30), ("Chapter 3 Congruence", 41),
    ("Chapter 4 The Structure of U(Z/nZ)", 52), ("Chapter 5 Quadratic Reciprocity", 63), ("Chapter 6 Quadratic Gauss Sums", 79), ("Chapter 7 Finite Fields", 92),
    ("Chapter 8 Gauss and Jacobi Sums", 101), ("Chapter 9 Cubic and Biquadratic Reciprocity", 121), ("Chapter 10 Equations over Finite Fields", 151),
    ("Chapter 11 The Zeta Function", 164), ("Chapter 12 Algebraic Number Theory", 185), ("Chapter 13 Quadratic and Cyclotomic Fields", 201),
    ("Chapter 14 The Stickelberger Relation and the Eisenstein Reciprocity Law", 216), ("Chapter 15 Bernoulli Numbers", 241), ("Chapter 16 Dirichlet L-functions", 262),
    ("Chapter 17 Diophantine Equations", 282), ("Chapter 18 Elliptic Curves", 310), ("Chapter 19 The Mordell-Weil Theorem", 332),
    ("Chapter 20 New Progress in Arithmetic Geometry", 352), ("Selected Hints for the Exercises", 379), ("Bibliography", 387), ("Index", 397)]], 406)
# Silverman's PDF bookmarks are named fulltext_N: chapter titles put back, appendices found in the text (0-based PDF pages).
register("aec", "Silverman, *The Arithmetic of Elliptic Curves*", [{"level": 0, "title": t, "page": pg} for t, pg in [
    ("I Algebraic Varieties", 18), ("II Algebraic Curves", 34), ("III The Geometry of Elliptic Curves", 58), ("IV The Formal Group of an Elliptic Curve", 132),
    ("V Elliptic Curves over Finite Fields", 153), ("VI Elliptic Curves over C", 173), ("VII Elliptic Curves over Local Fields", 200),
    ("VIII Elliptic Curves over Global Fields", 221), ("IX Integral Points on Elliptic Curves", 282), ("X Computing the Mordell-Weil Group", 321),
    ("XI Algorithmic Aspects of Elliptic Curves", 374), ("Appendix A Elliptic Curves in Characteristics 2 and 3", 420), ("Appendix B Group Cohomology", 426),
    ("Appendix C Further Topics: An Overview", 435), ("Notes on Exercises", 471), ("List of Notation", 477), ("References", 482), ("Index", 497)]], 522)
# Differential geometry route
_outline("lee_sm", "Lee, *Introduction to Smooth Manifolds* (2ª ed.)", "grad/toc/lee_sm.json")
_outline("munkres_aom", "Munkres, *Analysis on Manifolds*", "grad/toc/munkres_aom.json")
_outline("hubbard", "Hubbard y Hubbard, *Vector Calculus, Linear Algebra, and Differential Forms*", "grad/toc/hubbard.json")
_outline("edwards_ac", "Edwards, *Advanced Calculus: A Differential Forms Approach*", "grad/toc/edwards_ac.json")
_outline("smith_godel", "Smith, *An Introduction to Gödel's Theorems* (2ª ed.)", "grad/toc/smith_godel.json")
# Lee's *Riemannian Manifolds* in the Drive is the 1st edition (1997), without bookmarks: chapter starts found in its text (0-based PDF pages).
register("lee_rm", "Lee, *Riemannian Manifolds: An Introduction to Curvature* (1ª ed.)", [{"level": 0, "title": t, "page": pg} for t, pg in [
    ("1 What Is Curvature?", 10), ("2 Review of Tensors, Manifolds, and Vector Bundles", 20), ("3 Definitions and Examples of Riemannian Metrics", 31),
    ("4 Connections", 55), ("5 Riemannian Geodesics", 73), ("6 Geodesics and Distance", 98), ("7 Curvature", 121), ("8 Riemannian Submanifolds", 136),
    ("9 The Gauss-Bonnet Theorem", 159), ("10 Jacobi Fields", 177), ("11 Curvature and Topology", 196), ("References", 212), ("Index", 215)]], 229)
# Functional analysis and PDE route
_outline("evans_pde", "Evans, *Partial Differential Equations* (2ª ed.)", "grad/toc/evans_pde.json")
_outline("kreyszig_fa", "Kreyszig, *Introductory Functional Analysis with Applications*", "grad/toc/kreyszig_fa.json")
_outline("salsa", "Salsa y Verzini, *Partial Differential Equations in Action*", "grad/toc/salsa.json")
_outline("folland", "Folland, *Real Analysis* (2ª ed.)", "grad/toc/folland.json")
# Judson: open textbook, used as a gentler alternative in the algebra units
_outline("judson", "Judson, *Abstract Algebra: Theory and Applications*", "grad/toc/judson.json")
# Riemann surfaces route
_outline("freitag2", "Freitag, *Complex Analysis 2: Riemann Surfaces, Several Complex Variables*", "grad/toc/freitag2.json")
# Ahlfors and Freitag–Busam have text but no bookmarks: chapter starts found in the text (0-based PDF pages).
register("ahlfors", "Ahlfors, *Complex Analysis* (3ª ed.)", [{"level": 0, "title": t, "page": pg} for t, pg in [
    ("6 Conformal Mapping. Dirichlet's Problem", 248), ("7 Elliptic Functions", 282), ("8 Global Analytic Functions", 302), ("Index", 342)]], 360)
register("freitag1", "Freitag y Busam, *Complex Analysis*", [{"level": 0, "title": t, "page": pg} for t, pg in [
    ("V Elliptic Functions", 260), ("VI Elliptic Modular Forms", 329), ("VII Analytic Number Theory", 393), ("VIII Solutions to the Exercises", 461),
    ("References", 524), ("Index", 535)]], 552)
# Representation theory route. Fulton–Harris has text but no bookmarks: lecture and appendix starts (0-based PDF pages) found in check/text/fh.json.
register("fh", "Fulton y Harris, *Representation Theory: A First Course*", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Part I Finite Groups', 15, 0), ('Lecture 1 Representations of Finite Groups', 17, 0), ('Lecture 2 Characters', 26, 0), ('Lecture 3 Examples; Induced Representations; Group Algebras; Real Representations', 40, 0), ("Lecture 4 Representations of S_d: Young Diagrams and Frobenius's Character Formula", 58, 0), ('Lecture 5 Representations of A_d and GL2(F_q)', 77, 0), ("Lecture 6 Weyl's Construction", 89, 0), ('Part II Lie Groups and Lie Algebras', 103, 0), ('Lecture 7 Lie Groups', 106, 0), ('Lecture 8 Lie Algebras and Lie Groups', 117, 0), ('Lecture 9 Initial Classification of Lie Algebras', 134, 0), ('Lecture 10 Lie Algebras in Dimensions One, Two, and Three', 146, 0), ('Lecture 11 Representations of sl2C', 159, 0), ('Lecture 12 Representations of sl3C, Part I', 174, 0), ('Lecture 13 Representations of sl3C, Part II: Mainly Lots of Examples', 188, 0), ('Part III The Classical Lie Algebras and Their Representations', 207, 0), ('Lecture 14 The General Set-up: Analyzing the Structure and Representations of an Arbitrary Semisimple Lie Algebra', 208, 0), ('Lecture 15 sl4C and slnC', 222, 0), ('Lecture 16 Symplectic Lie Algebras', 249, 0), ('Lecture 17 sp6C and sp2nC', 264, 0), ('Lecture 18 Orthogonal Lie Algebras', 278, 0), ('Lecture 19 so6C, so7C, and somC', 293, 0), ('Lecture 20 Spin Representations of somC', 310, 0), ('Part IV Lie Theory', 327, 0), ('Lecture 21 The Classification of Complex Simple Lie Algebras', 329, 0), ('Lecture 22 g2 and Other Exceptional Lie Algebras', 349, 0), ('Lecture 23 Complex Lie Groups; Characters', 376, 0), ('Lecture 24 Weyl Character Formula', 409, 0), ('Lecture 25 More Character Formulas', 425, 0), ('Lecture 26 Real Lie Algebras and Lie Groups', 440, 0), ('Appendix A On Symmetric Functions', 461, 0), ('Appendix B On Multilinear Algebra', 479, 0), ('Appendix C On Semisimplicity', 486, 0), ('Appendix D Cartan Subalgebras', 495, 0), ("Appendix E Ado's and Levi's Theorems", 507, 0), ('Appendix F Invariant Theory for the Classical Groups', 512, 0), ('Hints, Answers, and References', 524, 0), ('Bibliography', 544, 0), ('Index of Symbols', 550, 0), ('Index', 554, 0)]], 559)
_outline("kowalski_rt", "Kowalski, *An Introduction to the Representation Theory of Groups*", "grad/toc/kowalski_rt.json")
_outline("lal4", "Lal, *Algebra 4: Lie Algebras, Chevalley Groups, and their Representations*", "grad/toc/lal4.json")

# Logic route. Hrbacek–Jech (3rd ed.) is scanned: printed pages from its OCR'd contents; printed page p is PDF index p + 16 (checked on several pages).
register("hrbacek_jech", "Hrbacek y Jech, *Introduction to Set Theory* (3ª ed.)", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Chapter 1 Sets', 1, 0), ('Chapter 2 Relations, Functions, and Orderings', 17, 0), ('Chapter 3 Natural Numbers', 39, 0), ('Chapter 4 Finite, Countable, and Uncountable Sets', 65, 0), ('Chapter 5 Cardinal Numbers', 93, 0), ('Chapter 6 Ordinal Numbers', 103, 0), ('Chapter 7 Alephs', 129, 0), ('Chapter 8 The Axiom of Choice', 137, 0), ('Chapter 9 Arithmetic of Cardinal Numbers', 155, 0), ('Chapter 10 Sets of Real Numbers', 171, 0), ('Chapter 11 Filters and Ultrafilters', 201, 0), ('11.1 Filters and Ideals', 201, 1), ('11.2 Ultrafilters', 205, 1), ('11.3 Closed Unbounded and Stationary Sets', 208, 1), ("11.4 Silver's Theorem", 212, 1), ('Chapter 12 Combinatorial Set Theory', 217, 0), ("12.1 Ramsey's Theorems", 217, 1), ('12.2 Partition Calculus for Uncountable Cardinals', 221, 1), ('12.3 Trees', 225, 1), ("12.4 Suslin's Problem", 230, 1), ('12.5 Combinatorial Principles', 233, 1), ('Chapter 13 Large Cardinals', 241, 0), ('Chapter 14 The Axiom of Foundation', 251, 0), ('Chapter 15 The Axiomatic Set Theory', 267, 0), ('Bibliography', 285, 0), ('Index', 287, 0)]], 308, off=16)
_outline("tent_ziegler", "Tent y Ziegler, *A Course in Model Theory*", "grad/toc/tent_ziegler.json")
_outline("kirby_mt", "Kirby, *An Invitation to Model Theory*", "grad/toc/kirby_mt.json")

# Kunen 1980: the Drive copy that came with an OCR text layer; chapter and section starts (0-based PDF pages) found in check/text/kunen80.json.
register("kunen80", "Kunen, *Set Theory: An Introduction to Independence Proofs*", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Chapter I The Foundations of Set Theory', 20, 0), ('Chapter II Infinitary Combinatorics', 66, 0), ('Chapter III The Well-Founded Sets', 113, 0), ('Chapter IV Easy Consistency Proofs', 129, 0), ('Chapter V Defining Definability', 171, 0), ('Chapter VI The Constructible Sets', 184, 0), ('Chapter VII Forcing', 203, 0), ('VII.1 General remarks', 203, 1), ('VII.2 Generic extensions', 205, 1), ('VII.3 Forcing', 211, 1), ('VII.4 ZFC in M[G]', 220, 1), ('VII.5 Forcing with finite partial functions', 223, 1), ('VII.6 Forcing with partial functions of larger cardinality', 230, 1), ('VII.7 Embeddings, isomorphisms, and Boolean-valued models', 236, 1), ('VII.8 Further results', 245, 1), ('VII.9 Appendix: Other approaches and historical remarks', 251, 1), ('Chapter VIII Iterated Forcing', 270, 0), ('VIII.1 Products', 271, 1), ('VIII.2 More on the Cohen model', 274, 1), ("VIII.3 The independence of Kurepa's Hypothesis", 278, 1), ('VIII.4 Easton forcing', 281, 1), ('VIII.5 General iterated forcing', 287, 1), ('VIII.6 The consistency of MA + not CH', 297, 1), ('VIII.7 Countable support iterations', 300, 1), ('Bibliography', 324, 0), ('Index of Special Symbols', 328, 0)]], 340)

# Improvements after comparing the routes with university programs (2026-12-03)
_outline("shastri", "Shastri, *Elements of Differential Topology*", "grad/toc/shastri.json")
# Guillemin–Pollack has text but no bookmarks: chapter and section starts (0-based PDF pages) found in check/text/gp.json.
register("gp", "Guillemin y Pollack, *Differential Topology*", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Chapter 1 Manifolds and Smooth Maps', 14, 0), ('1.1 Definitions', 14, 1), ('1.2 Derivatives and Tangents', 21, 1), ('1.3 The Inverse Function Theorem and Immersions', 26, 1), ('1.4 Submersions', 33, 1), ('1.5 Transversality', 40, 1), ('1.6 Homotopy and Stability', 46, 1), ("1.7 Sard's Theorem and Morse Functions", 52, 1), ('1.8 Embedding Manifolds in Euclidean Space', 61, 1), ('Chapter 2 Transversality and Intersection', 70, 0), ('2.1 Manifolds with Boundary', 70, 1), ('2.2 One-Manifolds and Some Consequences', 77, 1), ('2.3 Transversality', 80, 1), ('2.4 Intersection Theory Mod 2', 90, 1), ('2.5 Winding Numbers and the Jordan-Brouwer Separation Theorem', 98, 1), ('2.6 The Borsuk-Ulam Theorem', 104, 1), ('Chapter 3 Oriented Intersection Theory', 107, 0), ('3.1 Motivation', 107, 1), ('3.2 Orientation', 108, 1), ('3.3 Oriented Intersection Number', 120, 1), ('3.4 Lefschetz Fixed-Point Theory', 132, 1), ('3.5 Vector Fields and the Poincare-Hopf Theorem', 145, 1), ('3.6 The Hopf Degree Theorem', 154, 1), ('3.7 The Euler Characteristic and Triangulations', 161, 1), ('Chapter 4 Integration on Manifolds', 164, 0), ('4.1 Introduction', 164, 1), ('4.2 Exterior Algebra', 166, 1), ('4.3 Differential Forms', 175, 1), ('4.4 Integration on Manifolds', 178, 1), ('4.5 Exterior Derivative', 187, 1), ('4.6 Cohomology with Forms', 191, 1), ('4.7 Stokes Theorem', 195, 1), ('4.8 Integration and Mappings', 201, 1), ('4.9 The Gauss-Bonnet Theorem', 207, 1), ("Appendix 1 Measure Zero and Sard's Theorem", 215, 0), ('Appendix 2 Classification of Compact One-Manifolds', 221, 0), ('Bibliography', 225, 0), ('Index', 229, 0)]], 236)
# Analysis route extras. Bressoud (Lebesgue) has bookmarks; Bass, version 5.0, has none: chapter starts are printed pages, PDF = printed + 17.
_outline("bressoud_leb", "Bressoud, *A Radical Approach to Lebesgue's Theory of Integration*", "grad/toc/bressoud_leb.json")
register("bass5", "Bass, *Real Analysis for Graduate Students* (versión 5.0)", [{"level": 0, "title": t, "page": pg} for t, pg in [('Chapter 1 Preliminaries', 1), ('Chapter 2 Families of sets', 11), ('Chapter 3 Measures', 17), ('Chapter 4 Construction of measures', 23), ('Chapter 5 Measurable functions', 43), ('Chapter 6 The Lebesgue integral', 53), ('Chapter 7 Limit theorems', 57), ('Chapter 8 Properties of Lebesgue integrals', 71), ('Chapter 9 Riemann integrals', 77), ('Chapter 10 Types of convergence', 83), ('Chapter 11 Product measures', 89), ('Chapter 12 Signed measures', 103), ('Chapter 13 The Radon-Nikodym theorem', 111), ('Chapter 14 Differentiation', 121), ('Chapter 15 Lp spaces', 141), ('Chapter 16 Fourier transforms', 161), ('Chapter 17 Riesz representation', 171), ('Chapter 18 Banach spaces', 185), ('Chapter 19 Hilbert spaces', 197), ('Chapter 20 Topology', 217), ('Chapter 21 Probability', 267), ('Chapter 22 Harmonic functions', 323), ('Chapter 23 Sobolev spaces', 337), ('Chapter 24 Singular integrals', 345), ('Chapter 25 Spectral theory', 369), ('Chapter 26 Distributions', 401), ('Chapter 27 Hints on exercises', 415)]], 480, off=17)
_outline("enderton_ct", "Enderton, *Computability Theory: An Introduction to Recursion Theory*", "grad/toc/enderton_ct.json")
_outline("cooper_ct", "Cooper, *Computability Theory*", "grad/toc/cooper_ct.json")

# Forster is scanned: chapter and section starts (0-based PDF pages) found in its OCR text, check/text/forster.json.
register("forster", "Forster, *Lectures on Riemann Surfaces*", [{"level": l, "title": t, "page": pg} for t, pg, l in [
    ("Preface", 4, 0), ("Chapter 1 Covering Spaces", 6, 0), ("§1 The Definition of Riemann Surfaces", 6, 1), ("§2 Elementary Properties of Holomorphic Mappings", 15, 1),
    ("§3 Homotopy of Curves. The Fundamental Group", 18, 1), ("§4 Branched and Unbranched Coverings", 25, 1), ("§5 The Universal Covering and Covering Transformations", 36, 1),
    ("§6 Sheaves", 45, 1), ("§7 Analytic Continuation", 49, 1), ("§8 Algebraic Functions", 53, 1), ("§9 Differential Forms", 64, 1),
    ("§10 The Integration of Differential Forms", 73, 1), ("§11 Linear Differential Equations", 86, 1),
    ("Chapter 2 Compact Riemann Surfaces", 101, 0), ("§12 Cohomology Groups", 101, 1), ("§13 Dolbeault's Lemma", 109, 1), ("§14 A Finiteness Theorem", 114, 1),
    ("§15 The Exact Cohomology Sequence", 123, 1), ("§16 The Riemann-Roch Theorem", 131, 1), ("§17 The Serre Duality Theorem", 137, 1),
    ("§18 Functions and Differential Forms with Prescribed Principal Parts", 151, 1), ("§19 Harmonic Differential Forms", 158, 1), ("§20 Abel's Theorem", 164, 1),
    ("§21 The Jacobi Inversion Problem", 171, 1),
    ("Chapter 3 Non-compact Riemann Surfaces", 180, 0), ("§22 The Dirichlet Boundary Value Problem", 180, 1), ("§23 Countable Topology", 190, 1), ("§24 Weyl's Lemma", 195, 1),
    ("§25 The Runge Approximation Theorem", 201, 1), ("§26 The Theorems of Mittag-Leffler and Weierstrass", 206, 1), ("§27 The Riemann Mapping Theorem", 211, 1),
    ("§28 Functions with Prescribed Summands of Automorphy", 219, 1), ("§29 Line and Vector Bundles", 224, 1), ("§30 The Triviality of Vector Bundles", 233, 1),
    ("§31 The Riemann-Hilbert Problem", 236, 1),
    ("Appendix", 242, 0), ("A. Partitions of Unity", 242, 1), ("B. Topological Vector Spaces", 243, 1), ("References", 248, 0), ("Symbol Index", 252, 0),
    ("Author and Subject Index", 254, 0)]], 261)

# Probability route
_outline("durrett", "Durrett, *Probability: Theory and Examples* (5ª ed.)", "grad/toc/durrett.json")
_outline("williams", "Williams, *Probability with Martingales*", "grad/toc/williams.json")
# Brezis's bookmarks only number the chapters: titles put back from the text (0-based PDF pages).
register("brezis", "Brezis, *Functional Analysis, Sobolev Spaces and Partial Differential Equations*", [{"level": 0, "title": t, "page": pg} for t, pg in [
    ("1 The Hahn-Banach Theorems. Introduction to the Theory of Conjugate Convex Functions", 11), ("2 The Uniform Boundedness Principle and the Closed Graph Theorem", 40),
    ("3 Weak Topologies. Reflexive Spaces. Separable Spaces. Uniform Convexity", 64), ("4 Lp Spaces", 97), ("5 Hilbert Spaces", 139),
    ("6 Compact Operators. Spectral Decomposition of Self-Adjoint Compact Operators", 165), ("7 The Hille-Yosida Theorem", 188),
    ("8 Sobolev Spaces and the Variational Formulation of Boundary Value Problems in One Dimension", 207),
    ("9 Sobolev Spaces and the Variational Formulation of Elliptic Boundary Value Problems in N Dimensions", 268),
    ("10 Evolution Problems: The Heat Equation and the Wave Equation", 329), ("11 Miscellaneous Complements", 352), ("Solutions of Some Exercises", 374)]], 603)
# Davenport is a scan without text: chapter starts found in its OCR (0-based PDF pages).
register("davenport", "Davenport, *Multiplicative Number Theory*", [{"level": 0, "title": t, "page": pg} for t, pg in [
    ("1 Primes in Arithmetic Progression", 9), ("2 Gauss' Sum", 20), ("3 Cyclotomy", 25), ("4 Primes in Arithmetic Progression: The General Modulus", 35),
    ("5 Primitive Characters", 43), ("6 Dirichlet's Class Number Formula", 51), ("7 The Distribution of the Primes", 62), ("8 Riemann's Memoir", 67),
    ("9 The Functional Equation of the L Functions", 73), ("10 Properties of the Gamma Function", 81), ("11 Integral Functions of Order 1", 82),
    ("12 The Infinite Products for xi(s) and xi(s, chi)", 87), ("13 A Zero-Free Region for zeta(s)", 92), ("14 Zero-Free Regions for L(s, chi)", 96),
    ("15 The Number N(T)", 105), ("16 The Number N(T, chi)", 109), ("17 The Explicit Formula for psi(x)", 112), ("18 The Prime Number Theorem", 119),
    ("19 The Explicit Formula for psi(x, chi)", 123), ("20 The Prime Number Theorem for Arithmetic Progressions (I)", 129), ("21 Siegel's Theorem", 134),
    ("22 The Prime Number Theorem for Arithmetic Progressions (II)", 140), ("23 The Polya-Vinogradov Inequality", 143), ("24 Further Prime Number Sums", 146),
    ("25 An Exponential Sum Formed with Primes", 151), ("26 Sums of Three Primes", 153), ("27 The Large Sieve", 159), ("28 Bombieri's Theorem", 169),
    ("29 An Average Result", 177), ("30 References to Other Work", 180), ("Index", 183)]], 188)
# The Edwards PDF in the Drive stops at p. 121 (inside 6.5): printed pages from its contents (p. v–viii), for the whole book.
register("edwards", "Edwards, *Riemann's Zeta Function*", [{"level": 0, "title": t, "page": pg} for t, pg in [
    ("1 Riemann's Paper", 1), ("2 The Product Formula for xi", 39), ("3 Riemann's Main Formula", 48), ("4 The Prime Number Theorem", 68),
    ("5 de la Vallee Poussin's Theorem", 78), ("6 Numerical Analysis of the Roots by Euler-Maclaurin Summation", 96), ("7 The Riemann-Siegel Formula", 136),
    ("8 Large-Scale Computations", 171), ("9 The Growth of Zeta as t to infinity and the Location of Its Zeros", 182), ("10 Fourier Analysis", 203),
    ("11 Zeros on the Line", 226), ("12 Miscellany", 260), ("Appendix On the Number of Primes Less Than a Given Magnitude (Riemann)", 299),
    ("References", 306), ("Index", 311)]], 315, off=-1, printed=True)
# --- printed TOCs (page offset measured from the PDF's page numbers)
register("tb", "Thomson–Bruckner, *Elementary Real Analysis*", json.load(open(os.path.join(SP, "toc_parsed/thomson_bruckner__0.json")))["entries"], 683, off=15)
register("halmos", "Halmos, *Naive Set Theory*", [{"level": 0, "title": f"Section {i}" if i <= 25 else "Index", "page": p} for i, p in
         [(1,1),(2,4),(3,7),(4,10),(5,14),(6,18),(7,22),(8,25),(9,28),(10,31),(11,35),(12,39),(13,42),(14,46),(15,50),(16,53),(17,56),(18,59),(19,62),(20,65),(21,68),(22,72),(23,75),(24,78),(25,82),(26,85)]], 96, off=5)
register("stein2", "Stein–Shakarchi, *Complex Analysis*", [{"level": 0, "title": f"Chapter {i}", "page": p} for i, p in [(1,1),(2,32),(3,71),(4,111),(5,134)]], 398, off=18)
# do Carmo's PDF bookmarks only list chapters; sections come from the printed contents (p. ix–x), printed page 1 = PDF p. 17.
register("docarmo", "do Carmo, *Differential Geometry of Curves and Surfaces*", [{"level": l, "title": t, "page": p} for l, t, p in [
    (0, "1. Curves", 1), (1, "1-1 Introduction", 1), (1, "1-2 Parametrized Curves", 2), (1, "1-3 Regular Curves; Arc Length", 6),
    (1, "1-4 The Vector Product in R3", 12), (1, "1-5 The Local Theory of Curves Parametrized by Arc Length", 17), (1, "1-6 The Local Canonical Form", 28),
    (1, "1-7 Global Properties of Plane Curves", 31),
    (0, "2. Regular Surfaces", 53), (1, "2-1 Introduction", 53), (1, "2-2 Regular Surfaces; Inverse Images of Regular Values", 54),
    (1, "2-3 Change of Parameters; Differentiable Functions on Surface", 72), (1, "2-4 The Tangent Plane; The Differential of a Map", 85),
    (1, "2-5 The First Fundamental Form; Area", 94), (1, "2-6 Orientation of Surfaces", 105), (1, "2-7 A Characterization of Compact Orientable Surfaces", 112),
    (1, "2-8 A Geometric Definition of Area", 116), (1, "Appendix: A Brief Review of Continuity and Differentiability", 120),
    (0, "3. The Geometry of the Gauss Map", 136), (1, "3-1 Introduction", 136), (1, "3-2 The Definition of the Gauss Map and Its Fundamental Properties", 137),
    (1, "3-3 The Gauss Map in Local Coordinates", 155), (1, "3-4 Vector Fields", 178), (1, "3-5 Ruled Surfaces and Minimal Surfaces", 191),
    (1, "Appendix: Self-Adjoint Linear Maps and Quadratic Forms", 217),
    (0, "4. The Intrinsic Geometry of Surfaces", 220), (1, "4-1 Introduction", 220), (1, "4-2 Isometries; Conformal Maps", 221),
    (1, "4-3 The Gauss Theorem and the Equations of Compatibility", 235), (1, "4-4 Parallel Transport. Geodesics.", 241),
    (1, "4-5 The Gauss-Bonnet Theorem and Its Applications", 267), (1, "4-6 The Exponential Map. Geodesic Polar Coordinates", 287),
    (1, "4-7 Further Properties of Geodesics; Convex Neighborhoods", 302), (1, "Appendix: Proofs of the Fundamental Theorems of the Local Theory of Curves and Surfaces", 315),
    (0, "5. Global Differential Geometry", 321), (0, "Bibliography and Comments", 475), (0, "Hints and Answers", 478), (0, "Index", 503)]], 529, off=15)

# --- algebra / algebraic geometry (alg/toc, extracted by alg/run.py)
for _k, _n, _f in [
    ("artin2", "Artin, *Algebra* (2ª ed.)", "artin2"), ("aluffi0", "Aluffi, *Algebra: Chapter 0*", "aluffi0"),
    ("aluffi_nu", "Aluffi, *Algebra: Notes from the Underground*", "aluffi_nu"), ("am", "Atiyah–Macdonald, *Introduction to Commutative Algebra*", "am"),
    ("reid", "Reid, *Undergraduate Algebraic Geometry*", "reid"), ("bag1", "Shafarevich, *Basic Algebraic Geometry 1*", "bag1"),
    ("bag2", "Shafarevich, *Basic Algebraic Geometry 2*", "bag2"), ("vakil", "Vakil, *The Rising Sea*", "vakil"),
    ("casas", "Casas-Alvero, *Analytic Projective Geometry*", "casas"), ("fortuna", "Fortuna–Frigerio–Pardini, *Projective Geometry*", "fortuna"),
    ("richter", "Richter-Gebert, *Perspectives on Projective Geometry*", "richter"), ("shaf_la", "Shafarevich–Remizov, *Linear Algebra and Geometry*", "shaf_la"),
    ("cox_iva", "Cox–Little–O'Shea, *Ideals, Varieties, and Algorithms*", "cox_iva"), ("stewart_galois", "Stewart, *Galois Theory*", "stewart_galois"),
    ("gw1", "Görtz–Wedhorn, *Algebraic Geometry I*", "gw1"), ("rowen_c", "Rowen, *Graduate Algebra: Commutative View*", "rowen_c"),
    ("roman_ala", "Roman, *Advanced Linear Algebra*", "roman_ala"), ("munkres", "Munkres, *Topology*", "munkres"),
    ("sancho", "Sancho y Sancho, *Geometría algebraica*", "sancho_ga"), ("garrity", "Garrity et al., *Algebraic Geometry: A Problem Solving Approach*", "garrity"),
]:
    _outline(_k, _n, f"alg/toc/{_f}.json")
_C = lambda pairs: [{"level": 0, "title": t, "page": p} for t, p in pairs]
register("ferretti", "Ferretti, *Commutative Algebra*", _C([("1 Basics", 1), ("2 Finiteness Conditions", 45), ("3 Factorization", 67),
         ("4 Computational Methods", 101), ("5 Integral Dependence", 127), ("6 Lattice Methods", 147), ("7 Metric and Topological Methods", 183),
         ("8 Geometric Dictionary", 229), ("9 Dimension Theory", 257), ("10 Local Structure", 279), ("A Fields", 317), ("Bibliography", 359)]), 392, off=16)
# The PDF lacks printed pp. 110–112, so chapter 5 (printed 113) is PDF p. 119: registered as 110 + off 8.
register("roman_field", "Roman, *Field Theory*", _C([("3 Embeddings and Separability", 72), ("4 Algebraic Independence", 93), ("5 Galois Theory I", 110)]), 330, off=8)
register("castellet", "Castellet–Llerena, *Álgebra lineal y geometría*", _C([("I Divisibilidad en los números enteros", 12), ("III Grupos", 44), ("IV Espacios vectoriales", 70),
         ("IX Espacios afines", 185), ("Índice alfabético", 333)]), 338)
# --- Fernando Pablos Romo (Universidad de Salamanca): not in the Drive; printed pages from the tables of contents in Downloads
register("romo1", "Pablos Romo, *Álgebra Lineal y Geometría I*", _C([("1 Nociones Preliminares", 17), ("2 Espacios Vectoriales", 39),
         ("3 Aplicaciones Lineales", 93), ("4 Diagonalización de Endomorfismos", 139), ("5 Espacio Dual", 155), ("6 Geometría Afín", 179),
         ("7 Espacios Vectoriales Euclídeos", 255), ("8 Geometría Euclídea", 313), ("Bibliografía", 397)]), 400, off=-1, printed=True, buy=True)
register("romo2", "Pablos Romo, *Álgebra Lineal y Geometría II*", _C([("1 Estructuras Algebraicas", 17), ("2 Álgebra Lineal Básica", 81),
         ("3 Aplicaciones Multilineales y Tensores", 123), ("4 Espacio Vectorial Cociente", 199), ("5 Clasificación de Endomorfismos", 235),
         ("6 Clasificación de Métricas", 303), ("7 Clasificación de Formas Cuadráticas, Cónicas y Cuádricas", 359), ("A Teoría de Retículos", 417),
         ("B Productos y Límites en Álgebra Lineal", 427), ("C Categorías y Functores en Álgebra Lineal", 449), ("Bibliografía", 481)]), 484, off=-1, printed=True, buy=True)
register("romo_ac", "Pablos Romo, *Álgebra Conmutativa y Geometría Algebraica Local*", _C([("1 Espectro de un anillo", 19), ("2 Localización", 39),
         ("3 Geometría de los módulos sobre el espectro", 63), ("4 Complementos de teoría de módulos", 81), ("5 Condiciones de finitud", 93),
         ("6 Diferenciales y derivaciones", 115), ("7 Descomposición primaria", 131), ("8 Filtraciones y completaciones", 153), ("9 Teoría de la dimensión", 181),
         ("10 Anillos regulares y puntos no singulares", 203), ("11 Morfismos finitos y enteros", 221), ("12 Valoraciones. Anillos de valoración", 237),
         ("13 Puntos singulares de las curvas algebraicas", 269), ("14 Revestimientos de variedades afines", 307), ("A Módulos", 339)]), 362, off=-1, printed=True, buy=True)

# --- algebraic topology (top/toc, extracted by top/run.py)
_outline("munkres_eat", "Munkres, *Elements of Algebraic Topology*", "top/toc/munkres_eat.json")
_outline("tomdieck", "tom Dieck, *Algebraic Topology*", "top/toc/tomdieck.json")
_H = [("Chapter 0. Some Underlying Geometric Notions", 1, 0), ("Chapter 1. The Fundamental Group", 21, 0), ("1.1 Basic Constructions", 25, 1),
      ("1.2 Van Kampen's Theorem", 40, 1), ("1.3 Covering Spaces", 56, 1), ("1.A Graphs and Free Groups", 83, 1), ("1.B K(G,1) Spaces and Graphs of Groups", 87, 1),
      ("Chapter 2. Homology", 97, 0), ("2.1 Simplicial and Singular Homology", 102, 1), ("2.2 Computations and Applications", 134, 1), ("2.3 The Formal Viewpoint", 160, 1),
      ("2.A Homology and Fundamental Group", 166, 1), ("2.B Classical Applications", 169, 1), ("2.C Simplicial Approximation", 177, 1),
      ("Chapter 3. Cohomology", 185, 0), ("3.1 Cohomology Groups", 190, 1), ("3.2 Cup Product", 206, 1), ("3.3 Poincaré Duality", 230, 1),
      ("3.A Universal Coefficients for Homology", 261, 1), ("3.B The General Künneth Formula", 268, 1), ("3.C H-Spaces and Hopf Algebras", 281, 1),
      ("3.D The Cohomology of SO(n)", 292, 1), ("3.E Bockstein Homomorphisms", 303, 1), ("3.F Limits and Ext", 311, 1), ("3.G Transfer Homomorphisms", 321, 1),
      ("3.H Local Coefficients", 327, 1), ("Chapter 4. Homotopy Theory", 337, 0), ("4.1 Homotopy Groups", 340, 1), ("4.2 Elementary Methods of Calculation", 360, 1),
      ("4.3 Connections with Cohomology", 393, 1), ("4.A Basepoints and Homotopy", 421, 1), ("Appendix. Topology of Cell Complexes", 519, 0), ("A.1 Topology of Cell Complexes", 519, 1), ("A.2 The Compact-Open Topology", 529, 1), ("Bibliography", 533, 0)]
register("hatcher", "Hatcher, *Algebraic Topology*", [{"level": l, "title": t, "page": p} for t, p, l in _H], 553, off=8)
# Lee, Introduction to Topological Manifolds, 2nd ed.: the Drive copy with text is a reflowed ebook without page numbers, so printed pages are used
register("lee_tm", "Lee, *Introduction to Topological Manifolds* (2ª ed.)", _C([("1 Introduction", 1), ("2 Topological Spaces", 19), ("3 New Spaces from Old", 49),
         ("4 Connectedness and Compactness", 85), ("5 Cell Complexes", 127), ("6 Compact Surfaces", 159), ("7 Homotopy and the Fundamental Group", 183),
         ("8 The Circle", 217), ("9 Some Group Theory", 233), ("10 The Seifert-Van Kampen Theorem", 251), ("11 Covering Maps", 277),
         ("12 Group Actions and Covering Maps", 307), ("13 Homology", 339), ("A Review of Set Theory", 381), ("B Review of Metric Spaces", 395), ("References", 407)]), 430, off=-1, printed=True)

# --- Combinatoria route: graph theory and enumeration (bookmarks in grad/toc, mirrored in outlines/; sections found in the text, 0-based PDF pages)
_outline("diestel", "Diestel, *Graph Theory* (5ª ed.)", "grad/toc/diestel.json")
_outline("stanley1", "Stanley, *Enumerative Combinatorics*, vol. 1 (2ª ed.)", "grad/toc/stanley1.json")
_outline("loehr", "Loehr, *Combinatorics* (2ª ed.)", "grad/toc/loehr.json")
_outline("aigner", "Aigner y Ziegler, *Proofs from THE BOOK* (6ª ed.)", "grad/toc/aigner.json")
register("hhm", "Harris, Hirst y Mossinghoff, *Combinatorics and Graph Theory* (2ª ed.)", [{"level": l, "title": t, "page": pg} for t, pg, l in [('1 Graph Theory', 12, 0), ('1.1 Introductory Concepts', 13, 1), ('1.2 Distance in Graphs', 28, 1), ('1.3 Trees', 41, 1), ('1.4 Trails, Circuits, Paths, and Cycles', 62, 1), ('1.5 Planarity', 84, 1), ('1.6 Colorings', 96, 1), ('1.7 Matchings', 112, 1), ('1.8 Ramsey Theory', 127, 1), ('1.9 References', 137, 1), ('2 Combinatorics', 139, 0), ('2.1 Some Essential Problems', 140, 1), ('2.2 Binomial Coefficients', 147, 1), ('2.3 Multinomial Coefficients', 154, 1), ('2.4 The Pigeonhole Principle', 160, 1), ('2.5 The Principle of Inclusion and Exclusion', 166, 1), ('2.6 Generating Functions', 174, 1), ("2.7 Pólya's Theory of Counting", 200, 1), ('2.8 More Numbers', 227, 1), ('2.9 Stable Marriage', 258, 1), ('2.10 Combinatorial Geometry', 274, 1), ('2.11 References', 287, 1), ('3 Infinite Combinatorics and Graphs', 291, 0), ('3.1 Pigeons and Trees', 292, 1), ('3.2 Ramsey Revisited', 295, 1), ('3.3 ZFC', 300, 1), ('3.4 The Return of der König', 311, 1), ('3.5 Ordinals, Cardinals, and Many Pigeons', 314, 1), ('3.6 Incompleteness and Cardinals', 328, 1), ('3.7 Weakly Compact Cardinals', 334, 1), ('3.8 Infinite Marriage Problems', 337, 1), ('3.9 Finite Combinatorics with Infinite Consequences', 354, 1), ('3.10 k-critical Linear Orderings', 357, 1), ('3.11 Points of Departure', 358, 1), ('3.12 References', 362, 1), ('References', 364, 0), ('Index', 378, 0)]], 391)
# West: the PDF has no bookmarks; chapter starts (and §§8.1–8.6) found in the text.
register("west_gt", "West, *Introduction to Graph Theory* (2ª ed.)", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Chapter 1 Fundamental Concepts', 22, 0), ('Chapter 2 Trees and Distance', 88, 0), ('Chapter 3 Matchings and Factors', 128, 0), ('Chapter 4 Connectivity and Paths', 170, 0), ('Chapter 5 Coloring of Graphs', 212, 0), ('Chapter 6 Planar Graphs', 254, 0), ('Chapter 7 Edges and Cycles', 294, 0), ('Chapter 8 Additional Topics', 340, 0), ('8.1 Perfect Graphs', 340, 1), ('8.2 Matroids', 370, 1), ('8.3 Ramsey Theory', 399, 1), ('8.4 More Extremal Problems', 417, 1), ('8.5 Random Graphs', 446, 1), ('8.6 Eigenvalues of Graphs', 473, 1), ('Appendix A Mathematical Background', 492, 0), ('Appendix B Optimization and Complexity', 514, 0), ('Appendix C Hints for Selected Exercises', 528, 0), ('Appendix D Glossary of Terms', 536, 0), ('Appendix E Supplemental Reading', 554, 0), ('Appendix F References', 558, 0), ('Author Index', 590, 0), ('Subject Index', 596, 0)]], 611)

# --- Orden y categorías route: Davey–Priestley and Leinster (bookmarks); Givant–Halmos chapters read from the text (each starts on a new page)
_outline("davey", "Davey y Priestley, *Introduction to Lattices and Order* (2ª ed.)", "grad/toc/davey.json")
_outline("leinster", "Leinster, *Basic Category Theory*", "grad/toc/leinster.json")
register("gh", "Givant y Halmos, *Introduction to Boolean Algebras*", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Chapter 1 Boolean Rings', 15, 0), ('Chapter 2 Boolean Algebras', 22, 0), ('Chapter 3 Boolean Algebras Versus Rings', 28, 0), ('Chapter 4 The Principle of Duality', 34, 0), ('Chapter 5 Fields of Sets', 38, 0), ('Chapter 6 Elementary Relations', 45, 0), ('Chapter 7 Order', 52, 0), ('Chapter 8 Infinite Operations', 59, 0), ('Chapter 9 Topology', 67, 0), ('Chapter 10 Regular Open Sets', 80, 0), ('Chapter 11 Subalgebras', 88, 0), ('Chapter 12 Homomorphisms', 103, 0), ('Chapter 13 Extensions of Homomorphisms', 119, 0), ('Chapter 14 Atoms', 131, 0), ('Chapter 15 Finite Boolean Algebras', 141, 0), ('Chapter 16 Atomless Boolean Algebras', 148, 0), ('Chapter 17 Congruences and Quotients', 156, 0), ('Chapter 18 Ideals and Filters', 163, 0), ('Chapter 19 Lattices of Ideals', 178, 0), ('Chapter 20 Maximal Ideals', 185, 0), ('Chapter 21 Homomorphism and Isomorphism Theorems', 192, 0), ('Chapter 22 The Representation Theorem', 202, 0), ('Chapter 23 Canonical Extensions', 207, 0), ('Chapter 24 Complete Homomorphisms and Complete Ideals', 214, 0), ('Chapter 25 Completions', 228, 0), ('Chapter 26 Products of Algebras', 235, 0), ('Chapter 27 Isomorphisms of Factors', 257, 0), ('Chapter 28 Free Algebras', 270, 0), ('Chapter 29 Boolean σ-algebras', 282, 0), ('Chapter 30 The Countable Chain Condition', 296, 0), ('Chapter 31 Measure Algebras', 302, 0), ('Chapter 32 Boolean Spaces', 314, 0), ('Chapter 33 Continuous Functions', 326, 0), ('Chapter 34 Boolean Algebras and Boolean Spaces', 340, 0), ('Chapter 35 Duality for Ideals', 352, 0), ('Chapter 36 Duality for Homomorphisms', 361, 0), ('Chapter 37 Duality for Subalgebras', 373, 0), ('Chapter 38 Duality for Completeness', 382, 0), ('Chapter 39 Boolean σ-spaces', 387, 0), ('Chapter 40 The Representation of σ-algebras', 392, 0), ('Chapter 41 Boolean Measure Spaces', 398, 0), ('Chapter 42 Incomplete Algebras', 404, 0), ('Chapter 43 Duality for Products', 410, 0), ('Chapter 44 Sums of Algebras', 436, 0), ('Chapter 45 Isomorphisms of Countable Factors', 453, 0), ('Back matter', 461, 0)]], 589)

# --- Análisis armónico route: Stein–Shakarchi I (sections found in the text; printed page + 16 = 0-based PDF page) and IV (bookmarks)
register("stein1", "Stein–Shakarchi, *Fourier Analysis*", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Chapter 1 The Genesis of Fourier Analysis', 17, 0), ('1.1 The vibrating string', 18, 1), ('1.2 The heat equation', 34, 1), ('Exercises (cap. 1)', 39, 1), ('Problem (cap. 1)', 44, 1), ('Chapter 2 Basic Properties of Fourier Series', 45, 0), ('2.1 Examples and formulation of the problem', 46, 1), ('2.2 Uniqueness of Fourier series', 55, 1), ('2.3 Convolutions', 60, 1), ('2.4 Good kernels', 64, 1), ('2.5 Cesàro and Abel summability: applications to Fourier series', 67, 1), ('Exercises (cap. 2)', 74, 1), ('Problems (cap. 2)', 81, 1), ('Chapter 3 Convergence of Fourier Series', 85, 0), ('3.1 Mean-square convergence of Fourier series', 86, 1), ('3.2 Return to pointwise convergence', 97, 1), ('Exercises (cap. 3)', 103, 1), ('Problems (cap. 3)', 111, 1), ('Chapter 4 Some Applications of Fourier Series', 116, 0), ('4.1 The isoperimetric inequality', 117, 1), ("4.2 Weyl's equidistribution theorem", 121, 1), ('4.3 A continuous but nowhere differentiable function', 129, 1), ('4.4 The heat equation on the circle', 134, 1), ('Exercises (cap. 4)', 136, 1), ('Problems (cap. 4)', 141, 1), ('Chapter 5 The Fourier Transform on R', 145, 0), ('5.1 Elementary theory of the Fourier transform', 147, 1), ('5.2 Applications to some partial differential equations', 161, 1), ('5.3 The Poisson summation formula', 169, 1), ('5.4 The Heisenberg uncertainty principle', 174, 1), ('Exercises (cap. 5)', 177, 1), ('Problems (cap. 5)', 185, 1), ('Chapter 6 The Fourier Transform on Rd', 191, 0), ('Chapter 7 Finite Fourier Analysis', 234, 0), ("Chapter 8 Dirichlet's Theorem", 257, 0), ('Appendix: Integration', 297, 0), ('Notes and References', 314, 0), ('Bibliography', 316, 0), ('Symbol Glossary', 319, 0), ('Index', 321, 0)]], 326)
_outline("stein4", "Stein–Shakarchi, *Functional Analysis*", "grad/toc/stein4.json")
# Grafakos: chapters, sections and each chapter's Historical Notes, found in the text (the bookmarks only mark chapters).
register("grafakos1", "Grafakos, *Classical Fourier Analysis* (2ª ed.)", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Chapter 1 Lp Spaces and Interpolation', 14, 0), ('1.1 Lp and Weak Lp', 14, 1), ('1.2 Convolution and Approximate Identities', 29, 1), ('1.3 Interpolation', 43, 1), ('1.4 Lorentz Spaces', 57, 1), ('Historical Notes (cap. 1)', 87, 1), ('Chapter 2 Maximal Functions, Fourier Transform, and Distributions', 89, 0), ('2.1 Maximal Functions', 90, 1), ('2.2 The Schwartz Class and the Fourier Transform', 106, 1), ('2.3 The Class of Tempered Distributions', 121, 1), ('2.4 More About Distributions and the Fourier Transform', 136, 1), ('2.5 Convolution Operators on Lp Spaces and Multipliers', 147, 1), ('2.6 Oscillatory Integrals', 160, 1), ('Historical Notes (cap. 2)', 170, 1), ('Chapter 3 Fourier Analysis on the Torus', 172, 0), ('3.1 Fourier Coefficients', 172, 1), ('3.2 Decay of Fourier Coefficients', 187, 1), ('3.3 Pointwise Convergence of Fourier Series', 197, 1), ('3.4 Divergence of Fourier Series and Bochner–Riesz Summability', 206, 1), ('3.5 The Conjugate Function and Convergence in Norm', 222, 1), ('3.6 Multipliers, Transference, and Almost Everywhere Convergence', 231, 1), ('3.7 Lacunary Series', 248, 1), ('Historical Notes (cap. 3)', 257, 1), ('Chapter 4 Singular Integrals of Convolution Type', 260, 0), ('4.1 The Hilbert Transform and the Riesz Transforms', 260, 1), ('4.2 Homogeneous Singular Integrals and the Method of Rotations', 278, 1), ('4.3 The Calderón–Zygmund Decomposition and Singular Integrals', 297, 1), ('4.4 Sufficient Conditions for Lp Boundedness', 316, 1), ('4.5 Vector-Valued Inequalities', 326, 1), ('4.6 Vector-Valued Singular Integrals', 340, 1), ('Historical Notes (cap. 4)', 350, 1), ('Chapter 5 Littlewood–Paley Theory and Multipliers', 352, 0), ('5.1 Littlewood–Paley Theory', 352, 1), ('5.2 Two Multiplier Theorems', 370, 1), ('5.3 Applications of Littlewood–Paley Theory', 384, 1), ('5.4 The Haar System, Conditional Expectation, and Martingales', 394, 1), ('5.5 The Spherical Maximal Function', 406, 1), ('5.6 Wavelets', 413, 1), ('Historical Notes (cap. 5)', 424, 1), ('Appendix A Gamma and Beta Functions', 427, 0)]], 493)

# --- Dinámica route (bookmarks): Brin–Stuck, Einsiedler–Ward, Dajani–Kalle, Petersen, Coudène, Meiss; Grupos de Lie: Bump
_outline("brin_stuck", "Brin y Stuck, *Introduction to Dynamical Systems*", "grad/toc/brin_stuck.json")
_outline("ew_ergodic", "Einsiedler y Ward, *Ergodic Theory with a view towards Number Theory*", "grad/toc/ew_ergodic.json")
_outline("dajani_kalle", "Dajani y Kalle, *A First Course in Ergodic Theory*", "grad/toc/dajani_kalle.json")
_outline("petersen_erg", "Petersen, *Ergodic Theory*", "grad/toc/petersen_erg.json")
_outline("coudene", "Coudène, *Ergodic Theory and Dynamical Systems*", "grad/toc/coudene.json")
_outline("meiss", "Meiss, *Differential Dynamical Systems*", "grad/toc/meiss.json")
_outline("bump_lie", "Bump, *Lie Groups* (2ª ed.)", "grad/toc/bump_lie.json")
# Hall, 1st ed.: a scan without bookmarks; chapters and sections found in its OCR text (printed page + 16 = 0-based PDF page).
register("hall_lie", "Hall, *Lie Groups, Lie Algebras, and Representations* (1ª ed.)", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Chapter 1 Matrix Lie Groups', 19, 0), ('1.1 Definition of a Matrix Lie Group', 19, 1), ('1.2 Examples of Matrix Lie Groups', 20, 1), ('1.3 Compactness', 27, 1), ('1.4 Connectedness', 28, 1), ('1.5 Simple Connectedness', 31, 1), ('1.6 Homomorphisms and Isomorphisms', 33, 1), ('1.7 The Polar Decomposition for SL(n; R) and SL(n; C)', 35, 1), ('1.8 Lie Groups', 36, 1), ('1.9 Exercises', 39, 1), ('Chapter 2 Lie Algebras and the Exponential Mapping', 43, 0), ('2.1 The Matrix Exponential', 43, 1), ('2.2 Computing the Exponential of a Matrix', 46, 1), ('2.3 The Matrix Logarithm', 48, 1), ('2.4 Further Properties of the Matrix Exponential', 51, 1), ('2.5 The Lie Algebra of a Matrix Lie Group', 54, 1), ('2.6 Properties of the Lie Algebra', 59, 1), ('2.7 The Exponential Mapping', 64, 1), ('2.8 Lie Algebras', 69, 1), ('2.9 The Complexification of a Real Lie Algebra', 72, 1), ('2.10 Exercises', 74, 1), ('Chapter 3 The Baker-Campbell-Hausdorff Formula', 79, 0), ('3.1 The Baker-Campbell-Hausdorff Formula for the Heisenberg Group', 79, 1), ('3.2 The General Baker-Campbell-Hausdorff Formula', 83, 1), ('3.3 The Derivative of the Exponential Mapping', 86, 1), ('3.4 Proof of the Baker-Campbell-Hausdorff Formula', 89, 1), ('3.5 The Series Form of the Baker-Campbell-Hausdorff Formula', 90, 1), ('3.6 Group Versus Lie Algebra Homomorphisms', 92, 1), ('3.7 Covering Groups', 96, 1), ('3.8 Subgroups and Subalgebras', 98, 1), ('3.9 Exercises', 104, 1), ('Chapter 4 Basic Representation Theory', 107, 0), ('4.1 Representations', 107, 1), ('4.2 Why Study Representations?', 110, 1), ('4.3 Examples of Representations', 111, 1), ('4.4 The Irreducible Representations of su(2)', 117, 1), ('4.5 Direct Sums of Representations', 122, 1), ('4.6 Tensor Products of Representations', 123, 1), ('4.7 Dual Representations', 128, 1), ("4.8 Schur's Lemma", 129, 1), ('4.9 Group Versus Lie Algebra Representations', 131, 1), ('4.10 Complete Reducibility', 134, 1), ('4.11 Exercises', 137, 1), ('Part II Semisimple Theory', 141, 0), ('Chapter 5 The Representations of SU(3)', 143, 0), ('5.1 Introduction', 143, 1), ('5.2 Weights and Roots', 145, 1), ('5.3 The Theorem of the Highest Weight', 148, 1), ('5.4 Proof of the Theorem', 151, 1), ('5.5 An Example: Highest Weight (1, 1)', 156, 1), ('5.6 The Weyl Group', 158, 1), ('5.7 Weight Diagrams', 165, 1), ('5.8 Exercises', 168, 1), ('Chapter 6 Semisimple Lie Algebras', 171, 0), ('6.1 Complete Reducibility and Semisimple Lie Algebras', 172, 1), ('6.2 Examples of Reductive and Semisimple Lie Algebras', 177, 1), ('6.3 Cartan Subalgebras', 178, 1), ('6.4 Roots and Root Spaces', 180, 1), ('6.5 Inner Products of Roots and Co-roots', 186, 1), ('6.6 The Weyl Group', 189, 1), ('6.7 Root Systems', 196, 1), ('6.8 Positive Roots', 197, 1), ('6.9 The sl(n; C) Case', 198, 1), ('6.10 Uniqueness Results', 200, 1), ('6.11 Exercises', 201, 1), ('Chapter 7 Representations of Complex Semisimple Lie Algebras', 207, 0), ('7.1 Integral and Dominant Integral Elements', 208, 1), ('7.2 The Theorem of the Highest Weight', 210, 1), ('7.3 Constructing the Representations I: Verma Modules', 216, 1), ('7.4 Constructing the Representations II: The Peter-Weyl Theorem', 225, 1), ('7.5 Constructing the Representations III: The Borel-Weil Construction', 234, 1), ('7.6 Further Results', 246, 1), ('7.7 Exercises', 256, 1), ('Chapter 8 More on Roots and Weights', 259, 0), ('8.1 Abstract Root Systems', 259, 1), ('8.2 Duality', 264, 1), ('8.3 Bases and Weyl Chambers', 265, 1), ('8.4 Integral and Dominant Integral Elements', 270, 1), ('8.5 Examples in Rank Two', 272, 1), ('8.6 Examples in Rank Three', 278, 1), ('8.7 Additional Properties', 279, 1), ('8.8 The Root Systems of the Classical Lie Algebras', 281, 1), ('8.9 Dynkin Diagrams and the Classification', 285, 1), ('8.10 The Root Lattice and the Weight Lattice', 289, 1), ('8.11 Exercises', 292, 1), ('Appendix A A Quick Introduction to Groups', 295, 0), ('Appendix B Linear Algebra Review', 307, 0), ('Appendix C More on Lie Groups', 319, 0), ('Appendix D Clebsch-Gordan Theory for SU(2) and the Wigner-Eckart Theorem', 337, 0), ('Appendix E Computing Fundamental Groups of Matrix Lie Groups', 347, 0), ('References', 361, 0), ('Index', 363, 0)]], 372)

# --- Segunda etapa: Geometría compleja (Lee), Análisis estocástico (Pascucci), Álgebras de operadores (Davidson)
_outline("lee_cm", "Lee, *Introduction to Complex Manifolds*", "grad/toc/lee_cm.json")
# Lee doesn't number his sections; number them by position in each chapter («6.1 Definitions», «6 Problems»), as the
# Geometría compleja route does, so the repeated titles («Definitions», «Problems») stay unique.
def _number_sections(key):
    ch = None; i = 0
    for e in BOOKS[key]["es"]:
        if e["level"] == 0:
            m = re.match(r"Chapter (\d+)\.", e["title"]); ch = m.group(1) if m else None; i = 0
        elif ch is not None:
            if e["title"] == "Problems": e["title"] = f"{ch} Problems"
            else: i += 1; e["title"] = f"{ch}.{i} {e['title']}"
_number_sections("lee_cm")
_outline("taylor_scv", "Taylor, *Several Complex Variables with Connections to Algebraic Geometry and Lie Groups*", "grad/toc/taylor_scv.json")
_outline("pascucci2", "Pascucci, *Probability Theory II: Stochastic Calculus*", "grad/toc/pascucci2.json")
_outline("davidson_oa", "Davidson, *Functional Analysis and Operator Algebras*", "grad/toc/davidson_oa.json")
# Moschovakis (2nd ed.): no bookmarks; chapters and sections found in the text (book page + 9 = 0-based PDF page).
register("moschovakis", "Moschovakis, *Descriptive Set Theory* (2ª ed.)", [{"level": l, "title": t, "page": pg} for t, pg, l in [('Preface to the second edition', 4, 0), ('Preface to the first edition', 6, 0), ('About this book', 8, 0), ('Introduction', 10, 0), ('Chapter 1. The basic classical notions', 18, 0), ('1A Perfect Polish spaces', 18, 1), ('1B The Borel pointclasses of finite order', 22, 1), ('1C Computing with relations; closure properties', 27, 1), ('1D Parametrization and hierarchy theorems', 35, 1), ('1E The projective sets', 38, 1), ('1F Countable operations and the transfinite Borel pointclasses', 42, 1), ('1G Borel functions and isomorphisms', 46, 1), ('1H Historical and other remarks', 55, 1), ('Chapter 2. κ-Suslin and λ-Borel', 58, 0), ('2A The Cantor-Bendixson Theorem', 59, 1), ('2B κ-Suslin sets', 60, 1), ('2C Trees and the Perfect Set Theorem', 66, 1), ('2D Wellfounded trees', 71, 1), ('2E The Suslin Theorem', 74, 1), ('2F Inductive analysis of projections of trees', 79, 1), ('2G The Kunen-Martin Theorem', 83, 1), ('2H Category and measure', 88, 1), ('2I Historical remarks', 94, 1), ('Chapter 3. Basic notions of the effective theory', 96, 0), ('3A Recursive functions on the integers', 98, 1), ('3B Recursive presentations', 105, 1), ('3C Semirecursive pointsets', 110, 1), ('3D Recursive and Γ-recursive functions', 119, 1), ('3E The Kleene pointclasses', 127, 1), ('3F Universal sets for the Kleene pointclasses', 134, 1), ('3G Partial functions and the substitution property', 139, 1), ('3H Codings, uniformity and good parametrizations', 144, 1), ('3I Effective theory on arbitrary (perfect) Polish spaces', 150, 1), ('3J Historical remarks', 151, 1), ('Chapter 4. Structure theory for pointclasses', 154, 0), ('4A The basic representation theorem for Π¹₁ sets', 154, 1), ('4B The prewellordering property', 161, 1), ('4C Spector pointclasses', 167, 1), ('4D The parametrization theorem for ∆ ∩ X', 174, 1), ('4E The uniformization theorem for Π¹₁, Σ¹₂', 182, 1), ('4F Additional results about Π¹₁', 193, 1), ('4G Historical remarks', 211, 1), ('Chapter 5. The constructible universe', 216, 0), ('5A Descriptive set theory in L', 217, 1), ('5B Independence results obtained by the method of forcing', 223, 1), ('5C Historical remarks', 224, 1), ('Chapter 6. The playful universe', 226, 0), ('6A Infinite games of perfect information', 227, 1), ('6B The First Periodicity Theorem', 238, 1), ('6C The Second Periodicity Theorem; uniformization', 244, 1), ('6D The game quantifier', 253, 1), ('6E The Third Periodicity Theorem; definable winning strategies', 263, 1), ('6F The determinacy of Borel sets', 281, 1), ('6G Measurable cardinals', 289, 1), ('6H Historical remarks', 299, 1), ('Chapter 7. The recursion theorem', 302, 0), ('7A Recursion in a Σ*-pointclass', 302, 1), ('7B The Suslin-Kleene Theorem', 307, 1), ('7C Inductive definability', 318, 1), ('7D The completely playful universe', 332, 1), ('7E Historical remarks', 348, 1), ('7F Appendix; a list of results which depend on the Axiom of Choice', 350, 1), ('Chapter 8. Metamathematics', 362, 0), ('8A Structures and languages', 364, 1), ('8B Elementary definability', 374, 1), ('8C Definability in the universe of sets', 380, 1), ("8D Gödel's universe of constructible sets", 390, 1), ('8E Absoluteness', 399, 1), ('8F The basic facts about L', 410, 1), ('8G Regularity results and inner models', 425, 1), ('8H On the theory of indiscernibles', 455, 1), ('8I Some remarks about strong hypotheses', 477, 1), ('8J Historical remarks', 482, 1), ('The axiomatics of pointclasses', 484, 0), ('References', 486, 0), ('Index', 500, 0)]], 512)

def _add(key, entries, off=0):
    """Add entries (title, printed page, level) to a registered book and keep its TOC sorted by page."""
    es = BOOKS[key]["es"] + [{"level": l, "title": t, "page": p + off} for t, p, l in entries]
    BOOKS[key]["es"] = sorted(es, key=lambda e: (e["page"] if e["page"] is not None else -1, e["level"]))
_add("aluffi0", [("VI.4 Presentations and resolutions", 340, 1), ("VI.5 Classification of finitely generated modules over PIDs", 349, 1),
                 ("VI.6 Linear transformations of a free module", 359, 1), ("VIII.6 Projective and injective modules and the Ext functors", 545, 1)], off=22)
# Munkres' outline only has chapters; the nets exercises at the end of ch. 3 start on PDF p. 189.
_add("munkres", [("Supplementary Exercises: Nets", 188, 1)])
# §§10–11 (well-ordered sets, maximum principle and Zorn's lemma) start mid-page on PDF p. 64 and 70; Tychonoff's proof (§37) uses them.
_add("munkres", [("§10 Well-Ordered Sets", 63, 1), ("§11 The Maximum Principle", 69, 1)])
# Iwaniec–Kowalski: the sections where the Riemann route splits chapters 5 and 11 (0-based PDF pages, found in the text).
_add("ik", [("5.1 Definitions and preliminaries", 105, 1), ("5.8 Simple consequences of GRH", 129, 1), ("5.9 The Riemann zeta function and Dirichlet L-functions", 131, 1),
            ("5.A Appendix: complex analysis", 161, 1), ("11.1 Introduction", 281, 1), ("11.7 Proof of Weil's bound for Kloosterman sums", 299, 1),
            ("11.8 The Riemann Hypothesis for elliptic curves over finite fields", 302, 1), ("11.12 Comments", 325, 1)])
# Stein–Shakarchi II, chapters after 5 (printed pages), for the second complex analysis unit.
_add("stein2", [("Chapter 6", 159, 0), ("Chapter 7", 181, 0), ("Chapter 8", 205, 0), ("Chapter 9", 261, 0), ("Chapter 10", 283, 0)], off=18)

# Optional routes «para profundizar» (Topología general, Variable compleja): section starts the readers found in the text (0-based PDF pages).
_add('munkres', [('§1 Fundamental Concepts', 5, 1), ('§2 Functions', 16, 1), ('§3 Relations', 22, 1), ('§4 The Integers and the Real Numbers', 31, 1), ('§5 Cartesian Products', 37, 1), ('§6 Finite Sets', 40, 1), ('§7 Countable and Uncountable Sets', 45, 1), ('§8 The Principle of Recursive Definition', 53, 1), ('§9 Infinite Sets and the Axiom of Choice', 58, 1), ('Supplementary Exercises: Well-Ordering', 73, 1), ('§12 Topological Spaces', 76, 1), ('§13 Basis for a Topology', 79, 1), ('§14 The Order Topology', 85, 1), ('§15 The Product Topology on X × Y', 87, 1), ('§16 The Subspace Topology', 89, 1), ('§17 Closed Sets and Limit Points', 93, 1), ('§18 Continuous Functions', 103, 1), ('§19 The Product Topology', 113, 1), ('§20 The Metric Topology', 120, 1), ('§21 The Metric Topology (continued)', 130, 1), ('§22 The Quotient Topology', 137, 1), ('Supplementary Exercises: Topological Groups', 146, 1), ('§23 Connected Spaces', 149, 1), ('§24 Connected Subspaces of the Real Line', 154, 1), ('§25 Components and Local Connectedness', 160, 1), ('§26 Compact Spaces', 164, 1), ('§27 Compact Subspaces of the Real Line', 173, 1), ('§28 Limit Point Compactness', 179, 1), ('§29 Local Compactness', 183, 1), ('§30 The Countability Axioms', 191, 1), ('§31 The Separation Axioms', 196, 1), ('§32 Normal Spaces', 201, 1), ('§33 The Urysohn Lemma', 208, 1), ('§34 The Urysohn Metrization Theorem', 215, 1), ('§35 The Tietze Extension Theorem', 220, 1), ('§36 Imbeddings of Manifolds', 225, 1), ('Supplementary Exercises: Review of the Basics', 229, 1), ('§37 The Tychonoff Theorem', 231, 1), ('§38 The Stone-Čech Compactification', 238, 1), ('§39 Local Finiteness', 245, 1), ('§40 The Nagata-Smirnov Metrization Theorem', 249, 1), ('§41 Paracompactness', 253, 1), ('§42 The Smirnov Metrization Theorem', 262, 1), ('§43 Complete Metric Spaces', 265, 1), ('§44 A Space-Filling Curve', 272, 1), ('§45 Compactness in Metric Spaces', 276, 1), ('§46 Pointwise and Compact Convergence', 282, 1), ("§47 Ascoli's Theorem", 291, 1), ('§48 Baire Spaces', 296, 1), ('§49 A Nowhere-Differentiable Function', 301, 1), ('§50 Introduction to Dimension Theory', 305, 1), ('Supplementary Exercises: Locally Euclidean Spaces', 317, 1), ('§51 Homotopy of Paths', 321, 1)])
_add('stein2', [('1 Preliminaries to Complex Analysis', 19, 0), ('1.1 Complex numbers and the complex plane', 19, 1), ('1.2 Functions on the complex plane', 26, 1), ('1.3 Integration along curves', 36, 1), ('1.4 Exercises', 42, 1), ("2 Cauchy's Theorem and Its Applications", 50, 0), ("2.1 Goursat's theorem", 52, 1), ("2.2 Local existence of primitives and Cauchy's theorem in a disc", 55, 1), ('2.3 Evaluation of some integrals', 59, 1), ("2.4 Cauchy's integral formulas", 63, 1), ('2.5 Further applications', 71, 1), ('2.6 Exercises', 82, 1), ('2.7 Problems', 85, 1), ('3 Meromorphic Functions and the Logarithm', 89, 0), ('3.1 Zeros and poles', 90, 1), ('3.2 The residue formula', 94, 1), ('3.3 Singularities and meromorphic functions', 101, 1), ('3.4 The argument principle and applications', 107, 1), ('3.5 Homotopies and simply connected domains', 111, 1), ('3.6 The complex logarithm', 115, 1), ('3.7 Fourier series and harmonic functions', 119, 1), ('3.8 Exercises', 121, 1), ('3.9 Problems', 126, 1), ('4 The Fourier Transform', 129, 0), ('4.1 The class F', 131, 1), ('4.2 Action of the Fourier transform on F', 132, 1), ('4.3 Paley-Wiener theorem', 139, 1), ('4.4 Exercises', 145, 1), ('4.5 Problems', 149, 1), ('5 Entire Functions', 152, 0), ("5.1 Jensen's formula", 153, 1), ('5.2 Functions of finite order', 156, 1), ('5.3 Infinite products', 158, 1), ('5.4 Weierstrass infinite products', 163, 1), ("5.5 Hadamard's factorization theorem", 165, 1), ('5.6 Exercises', 171, 1), ('5.7 Problems', 174, 1), ('6 The Gamma and Zeta Functions', 177, 0), ('6.1 The gamma function', 178, 1), ('6.2 The zeta function', 186, 1), ('6.3 Exercises', 192, 1), ('6.4 Problems', 197, 1), ('7 The Zeta Function and Prime Number Theorem', 199, 0), ('7.1 Zeros of the zeta function', 200, 1), ('7.2 Reduction to the functions ψ and ψ1', 206, 1), ('7.3 Exercises', 217, 1), ('7.4 Problems', 221, 1), ('8 Conformal Mappings', 223, 0), ('8.1 Conformal equivalence and examples', 224, 1), ('8.2 The Schwarz lemma; automorphisms of the disc and upper half-plane', 236, 1), ('8.3 The Riemann mapping theorem', 242, 1), ('8.4 Conformal mappings onto polygons', 249, 1), ('8.5 Exercises', 266, 1), ('8.6 Problems', 272, 1), ('9 An Introduction to Elliptic Functions', 279, 0)])
_add('ahlfors', [('1 Complex Numbers', 20, 0), ('1.1 The Algebra of Complex Numbers', 20, 1), ('1.2 The Geometric Representation of Complex Numbers', 31, 1), ('2 Complex Functions', 40, 0), ('2.1 Introduction to the Concept of Analytic Function', 40, 1), ('2.2 Elementary Theory of Power Series', 52, 1), ('2.3 The Exponential and Trigonometric Functions', 61, 1), ('3 Analytic Functions as Mappings', 68, 0), ('3.1 Elementary Point Set Topology', 69, 1), ('3.2 Conformality', 86, 1), ('3.3 Linear Transformations', 95, 1), ('3.4 Elementary Conformal Mappings', 108, 1), ('4 Complex Integration', 120, 0), ('4.1 Fundamental Theorems', 120, 1), ("4.2 Cauchy's Integral Formula", 133, 1), ('4.3 Local Properties of Analytic Functions', 143, 1), ("4.4 The General Form of Cauchy's Theorem", 156, 1), ('4.5 The Calculus of Residues', 167, 1), ('4.6 Harmonic Functions', 181, 1), ('5 Series and Product Developments', 194, 0), ('5.1 Power Series Expansions', 194, 1), ('5.2 Partial Fractions and Factorization', 206, 1), ('5.3 Entire Functions', 225, 1), ('5.4 The Riemann Zeta Function', 231, 1), ('5.5 Normal Families', 238, 1), ('6.1 The Riemann Mapping Theorem', 248, 1), ('6.2 Conformal Mapping of Polygons', 254, 1), ('6.3 A Closer Look at Harmonic Functions', 260, 1), ('6.4 The Dirichlet Problem', 264, 1), ('6.5 Canonical Mappings of Multiply Connected Regions', 270, 1)])

# Álgebra route: Aluffi's sections I.1–VIII.1 that the reader found in the text (0-based PDF pages); VI.4–VI.6 are registered above.
_add('aluffi0', [('I.1 Naive set theory', 23, 1), ('I.2 Functions between sets', 30, 1), ('I.3 Categories', 40, 1), ('I.4 Morphisms', 49, 1), ('I.5 Universal properties', 53, 1), ('II.1 Definition of group', 63, 1), ('II.2 Examples of groups', 71, 1), ('II.3 The category Grp', 80, 1), ('II.4 Group homomorphisms', 86, 1), ('II.5 Free groups', 92, 1), ('II.6 Subgroups', 101, 1), ('II.7 Quotient groups', 110, 1), ('II.8 Canonical decomposition and Lagrange’s theorem', 118, 1), ('II.9 Group actions', 130, 1), ('II.10 Group objects in categories', 137, 1), ('III.1 Definition of ring', 141, 1), ('III.2 The category Ring', 151, 1), ('III.3 Ideals and quotient rings', 160, 1), ('III.4 Ideals and quotients: Remarks and examples. Prime and maximal ideals', 166, 1), ('III.5 Modules over a ring', 178, 1), ('III.6 Products, coproducts, etc., in R-Mod', 186, 1), ('III.7 Complexes and homology', 196, 1), ('IV.1 The conjugation action', 209, 1), ('IV.2 The Sylow theorems', 216, 1), ('IV.3 Composition series and solvability', 227, 1), ('IV.4 The symmetric group', 236, 1), ('IV.5 Products of groups', 248, 1), ('IV.6 Finite abelian groups', 256, 1), ('V.1 Chain conditions and existence of factorizations', 266, 1), ('V.2 UFDs, PIDs, Euclidean domains', 273, 1), ('V.3 Intermezzo: Zorn’s lemma', 283, 1), ('V.4 Unique factorization in polynomial rings', 289, 1), ('V.5 Irreducibility of polynomials', 302, 1), ('V.6 Further remarks and examples', 313, 1), ('VI.1 Free modules revisited', 327, 1), ('VI.2 Homomorphisms of free modules, I', 336, 1), ('VI.3 Homomorphisms of free modules, II', 349, 1), ('VI.7 Canonical forms', 393, 1), ('VII.1 Field extensions, I', 407, 1), ('VII.2 Algebraic closure, Nullstellensatz, and a little algebraic geometry', 422, 1), ('VII.3 Geometric impossibilities', 439, 1), ('VII.4 Field extensions, II', 450, 1), ('VII.5 Field extensions, III', 462, 1), ('VII.6 A little Galois theory', 476, 1), ('VII.7 Short march through applications of Galois theory', 490, 1), ('VIII.1 Preliminaries, reprise', 505, 1)])

# Silverman: sections of chapters III and VIII (0-based PDF pages), to split those two long tramos of Aritmética.
_add("aec", [('III.1 Weierstrass Equations', 59, 1), ('III.2 The Group Law', 68, 1), ('III.3 Elliptic Curves', 75, 1), ('III.4 Isogenies', 83, 1), ('III.5 The Invariant Differential', 92, 1), ('III.6 The Dual Isogeny', 97, 1), ('III.7 The Tate Module', 104, 1), ('III.8 The Weil Pairing', 109, 1), ('III.9 The Endomorphism Ring', 116, 1), ('III.10 The Automorphism Group', 120, 1), ('III Exercises', 121, 1), ('VIII.1 The Weak Mordell–Weil Theorem', 222, 1), ('VIII.2 The Kummer Pairing via Cohomology', 229, 1), ('VIII.3 The Descent Procedure', 232, 1), ('VIII.4 The Mordell–Weil Theorem over Q', 234, 1), ('VIII.5 Heights on Projective Space', 238, 1), ('VIII.6 Heights on Elliptic Curves', 248, 1), ('VIII.7 Torsion Points', 254, 1), ('VIII.8 The Minimal Discriminant', 257, 1), ('VIII.9 The Canonical Height', 261, 1), ('VIII.10 The Rank of an Elliptic Curve', 268, 1), ('VIII.11 Szpiro’s Conjecture and ABC', 269, 1), ('VIII Exercises', 275, 1)])

def _find(book, pat, scope=None):
    es = BOOKS[book]["es"]; rx = re.compile(pat); lo, hi = 0, len(es)
    if scope:
        srx = re.compile(scope)
        for i, e in enumerate(es):
            if srx.search(e["title"]):
                lo = i + 1
                hi = next((j for j in range(i + 1, len(es)) if es[j]["level"] <= e["level"]), len(es))
                break
        else:
            raise ValueError(f"scope {scope!r} not found in {book}")
    for i in range(lo, hi):
        if rx.search(es[i]["title"]) and es[i]["page"] is not None:
            return i
    raise ValueError(f"{pat!r} not found in {book} (scope {scope!r})")

_TEXT = {}
_MID_FILE = os.path.join(SP, "progtool", "midpages.json")
MID_CACHE = json.load(open(_MID_FILE)) if os.path.exists(_MID_FILE) else {}
MID_SEEN = {}  # filled while resolving pages from extracted text; build_programs.py saves it to midpages.json
def _text(book):
    """Page texts extracted from the book's PDF (alg/text, top/text or check/text), if any."""
    if book not in _TEXT:
        _TEXT[book] = None
        for d in ("alg/text", "top/text", "check/text"):
            f = os.path.join(SP, d, book + ".json")
            if os.path.exists(f):
                _TEXT[book] = json.load(open(f)); break
    return _TEXT[book]

# Entries known to start mid-page whose heading the OCR breaks ("Rieman n"), so the text search can't see it,
# or whose title the running head repeats at the top of the page (Forster §§3, 9 and 19; most Guillemin–Pollack sections).
MID_FORCE = {"ik": {131}, "forster": {18, 64, 158}, "hrbacek_jech": {241}, "munkres": {16, 22, 37, 40, 45, 53, 63, 69, 73, 79, 85, 87, 89, 93, 103, 113, 130, 137, 146, 149, 160, 164, 173, 179, 183, 196, 201, 208, 215, 225, 238, 245, 249, 253, 262, 272, 276, 282, 291, 301, 305, 317, 321}, "stein2": {36, 42, 52, 59, 63, 71, 82, 85, 90, 94, 101, 107, 111, 115, 119, 121, 126, 131, 132, 145, 149, 153, 158, 165, 171, 174, 186, 192, 197, 200, 206, 217, 221, 224, 236, 249, 266, 272}, "ahlfors": {31, 52, 61, 86, 95, 108, 133, 156, 167, 225, 231, 254, 260, 270},
             "aluffi0": {30, 40, 49, 53, 71, 80, 92, 110, 118, 130, 137, 151, 160, 166, 178, 186, 196, 216, 227, 236, 248, 256, 266, 273, 283, 289, 302, 313, 336, 349, 362, 371, 381, 393, 422, 439, 450, 462, 476, 490},
             "stanley1": {76, 306, 490, 538},  # 1.8 starts under a figure; 3.12, 4.5 and ch. 4 Notes start below the previous section's end
             "stein1": {34, 39, 46, 55, 60, 64, 67, 74, 81, 86, 97, 103, 117, 121, 129, 134, 136, 141, 147, 161, 169, 174, 177, 185},  # running heads repeat the section title on the page where it starts
             "grafakos1": {29, 43, 57, 106, 121, 136, 147, 160, 170, 187, 197, 206, 222, 231, 248, 257, 297, 326, 340, 350, 370, 384, 394, 424},
             "brin_stuck": {16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 44, 46, 49, 54, 58, 61, 69, 70, 73, 75, 77, 79, 80, 84, 86, 90, 93, 100, 103, 107, 110, 116, 120, 121, 123, 127, 130, 131, 135, 137, 141, 143, 146, 147, 150, 157, 164, 175, 183, 191, 194, 196, 202, 207, 210, 211, 213, 218, 224, 226, 231, 234},
             "ew_ergodic": {21, 22, 23, 26, 27, 28, 39, 41, 46, 50, 55, 66, 72, 79, 94, 109, 116, 121, 123, 128, 151, 163, 174, 176, 177, 181, 193, 196, 198, 219, 225, 236, 245, 253, 269, 300, 306, 323, 332, 335, 345, 375, 388, 406, 417},
             "hall_lie": {20, 27, 28, 31, 33, 35, 36, 46, 48, 51, 54, 59, 64, 69, 72, 74, 83, 89, 90, 92, 96, 104, 110, 111, 117, 122, 123, 128, 129, 131, 134, 137, 145, 148, 156, 158, 165, 168, 172, 177, 178, 180, 186, 189, 197, 198, 200, 201, 208, 210, 216, 225, 234, 246, 256, 264, 265, 270, 279, 281, 285, 289, 292},
             # Review of 2026-12-03: section starts below the top of the page that the text search misses
             # (Folland's OCR headings are uppercase; running heads repeat the title in Thomson–Bruckner, Neukirch, Kunen, Stewart–Tall).
             "folland": {93, 121, 150, 155, 183, 275, 313}, "tb": {44, 138, 174, 188, 272, 322}, "stewart_tall": {296},
             "neukirch": {38, 138, 458}, "kunen80": {287},
             "hatcher": {537},  # A.2 (the compact-open topology) starts mid-page
             "aec": {75, 83, 92, 97, 104, 109, 116, 120, 121, 222, 229, 234, 238, 248, 261, 269, 275},
             "moschovakis": {22, 27, 35, 38, 42, 46, 55, 60, 66, 71, 79, 83, 88, 94, 105, 110, 119, 127, 134, 139, 144, 151, 161, 167, 174, 211, 217, 223, 224, 238, 244, 253, 263, 281, 289, 299, 307, 318, 332, 348, 350, 364, 374, 390, 410, 425, 455, 477, 482},
             "lee_cm": {19, 20, 24, 35, 53, 60, 76, 93, 102, 111, 126, 130, 139, 149, 156, 166, 171, 176, 185, 195, 210, 214, 230, 238, 246, 251, 257, 263, 268, 277, 281, 320, 329, 349},
             "davidson_oa": {149, 153, 157, 183, 185, 203, 205, 221, 241, 247, 249, 265, 269, 273, 279, 289, 299, 307, 315, 347, 355, 363, 369, 375, 379, 387, 393, 399},
             "pascucci2": {26, 28, 36, 41, 48, 52, 54, 59, 73, 79, 82, 84, 87, 93, 94, 97, 104, 106, 107, 110, 122, 135, 140, 142, 147, 154, 156, 159, 162, 172, 178, 188, 195, 216, 218, 227, 232, 237, 242, 251, 257, 261, 264, 270, 278, 281, 286, 289, 293, 296, 298, 300, 305, 308, 317, 321, 332, 336, 339},
             "hhm": {13, 28, 41, 62, 84, 96, 112, 127, 137, 140, 147, 154, 160, 166, 174, 200, 227, 258, 274, 287, 292, 295, 311, 314, 328, 334, 337, 354, 357, 358, 362}, "west_gt": {399, 417, 473},
             "gp": {26, 40, 46, 52, 61, 77, 80, 90, 98, 104, 108, 120, 132, 145, 154, 161, 166, 175, 178, 187, 191, 195, 207}}  # HJ 12.3 starts below the exercises of 12.2 (scan, no text)

def _starts_mid_page(book, entry):
    """True when the entry's heading is found on its page but below the top, so that page also ends the previous section."""
    if entry["page"] in MID_FORCE.get(book, ()): return True
    if entry["level"] == 0 or re.match(r"(?i)(chapter|cap[ií]tulo|part|parte|appendix|ap[ée]ndice)\b", entry["title"]):
        return False  # chapters start on a new page
    t = _text(book)
    if not t:  # no extracted text (e.g. the public repository): use the decisions cached in midpages.json
        return entry["page"] in MID_CACHE.get(book, [])
    if BOOKS[book]["printed"] or entry["page"] >= len(t): return False
    page = t[entry["page"]].replace("ﬁ", "fi").replace("ﬀ", "ff").replace("ﬃ", "ffi").replace("ﬂ", "fl")
    words = [w for w in re.findall(r"[A-Za-zÀ-ÿ]{4,}", entry["title"]) if w.lower() not in ("chapter", "section", "part")]
    if not words: return False
    m = re.search(r"(?:\W+\w{1,3})*\W+".join(re.escape(w) for w in words[:3]), page)
    mid = bool(m) and m.start() > 250
    if mid: MID_SEEN.setdefault(book, set()).add(entry["page"])
    return mid

def _end(book, i):
    """Last PDF page (1-based) of entry i: the page before the next entry at the same or a higher level,
    or that entry's own page when it starts mid-page."""
    es = BOOKS[book]["es"]; lv = es[i]["level"]
    for j in range(i + 1, len(es)):
        if es[j]["level"] <= lv and es[j]["page"] is not None and es[j]["page"] > es[i]["page"]:
            return es[j]["page"] + (1 if _starts_mid_page(book, es[j]) else 0)
    return BOOKS[book]["n"]

def resolve(r):
    """Reading spec -> {book, label, a, b, n} (PDF pages) or {book, label, note} for books without a registered TOC."""
    if "book" not in r or r["book"] not in BOOKS:
        return {"book": r.get("book_name", r.get("book", "")), "label": r["label"], "note": r.get("note", "")}
    i = _find(r["book"], r["first"], r.get("scope"))
    j = _find(r["book"], r["last"], r.get("scope")) if r.get("last") else i
    a = BOOKS[r["book"]]["es"][i]["page"]; b = _end(r["book"], j)
    bk = BOOKS[r["book"]]; out = {"book": bk["name"], "label": r["label"], "a": a + 1, "b": b, "n": b - a}
    if bk["printed"]: out["printed"] = True
    if bk["buy"]: out["buy"] = True
    return out
