# Brief: a «segunda etapa» route (goal rows read from the text, plus its units)

Project: the `mapa-del-analisis` folder of this repository, a study-planning site (Spanish). Each route ("programa") prepares a goal book; the goal book is split into "rows" (tramos), and each row says what it needs from earlier units, so the reader knows when they can read it. You write the rows for one goal book by READING ITS ACTUAL TEXT. Do not edit any file of the project; write only your output file.

## Inputs
- Page text: `check/text/<key>.json` (JSON list of page strings, index = 0-based PDF page); bookmarks in `grad/toc/<key>.json` (`outline`). Verify every section start you rely on in the text and flag `mid` (heading below the top of its page; running heads repeat titles).
- Style model: `ejemplo_tramo.json` in this folder (a row of the algebra route, read from Aluffi). Match its tone, length and fields.

## Output
A JSON file (path given in your task) with a list of row objects, in book order:
```
{"num": "§§12–17", "name": "Espacios topológicos, bases y topologías básicas",
 "first": "^§12 ", "last": "^§17 ",
 "sections": [["§12 Topological Spaces", 94], ["§13 Basis for a Topology", 96], ...],
 "needs": "...", "side": "...", "ej": "...",
 "trata": "...", "temas": [...], "clave": [...], "aprender": [...]}
```
- `num`: short label of the tramo, as the book numbers it (by the book's own numbering: «1», «2.1–2.4», «3–4», …).
- `name`: short Spanish name of the tramo.
- `etapa`: the row's stage, "G" (last years of a licenciatura), "P1" (first year of graduate school: what qualifying exams cover) or "P2" (specialization). Use the book's level from «Areas y rutas de la matematica pura de posgrado» (reports/), and split the book only where it clearly crosses stages. Within a book the stage never goes down.
- `sections`: every section (or chapter) start the row relies on, as [title as printed, 0-based PDF page where its heading is]. Include ALL section starts of the book range you cover (not only first/last), and the start of the next section after your last row, so page ranges can be computed. If a section starts mid-page, give that page anyway and add its title to a list `"mid": [...]` on the row.
- `first` / `last`: Python regexes matched with re.search against the section titles you listed (first and last section of the tramo); each must match exactly one of your titles.
- `needs`: what this tramo USES that it does not prove, written for the reader, in Spanish. Name units like this:
  - units of THIS route: «unidad 1», «unidades 1–2» (exactly this wording; the generator parses it);
  - units of OTHER routes: always «<Tag>, unidad N», e.g. «Medida, unidad 10», «Lógica, unidad 2» (the comma form is required);
  - earlier tramos of the goal book: «Lee 3.2», «Pascucci 10.4», etc.;
  - anything cited without proof: say «se cita sin prueba» and where it can be read.
  Be concrete: which theorem or technique, and where it comes from. Check in the text what each section really uses (look for «by Theorem…», «recall…», «we use…», exercises that later sections rely on, and the preface's stated prerequisites).
- `side`: optional reading alongside (can be ""). Only books listed below or well-known classics; say «(para conseguir)» if not among the books below.
- `ej`: 3 to 5 exercises of the goal book chosen by reading it, with the book's numbering: first those the book uses later (the `needs` of later rows may name them) and those with solutions. Each with one phrase saying what it asks and, if any, where its solution or hint is. If a reading at the side solves exercises on the same topic, add 1 or 2 of those, saying they are solved and where. Verify every number in the text.
- `trata`: 2–3 sentences: what the tramo is about.
- `temas`: topics in reading order (6–12 items).
- `clave`: key theorems/definitions to master (5–8 items), with the book's numbering when it has it.
- `aprender`: what the reader should be able to do afterwards; each item a full sentence starting with an infinitive («Demostrar…», «Calcular…»).
- Spanish (neutral rioplatense, prefer impersonal). `*itálica*` for book titles. Never mention Drive, files, copies or the author («tu copia», «lo tenés»).

## Citing other routes
- Units of other routes: «<Tag>, unidad N» in `needs` (a prerequisite) with a matching `ext` entry {"p": route_id, "n": "N"}. Tags/ids: Medida→mira, Topología algebraica→topologia-algebraica, Geometría→geometria-algebraica, Aritmética→aritmetica, Riemann→riemann, Diferencial→geometria-diferencial, Funcional→analisis-funcional, Probabilidad→probabilidad, Superficies→superficies-riemann, Representaciones→representaciones, Lógica→logica, Combinatoria→combinatoria, Dinámica→dinamica. Do not cite the optional routes (Topología general, Variable compleja, Álgebra, Orden y categorías, Análisis armónico, Grupos de Lie) as prerequisites; point to their books in `side`.
- Medida's goal book: «MIRA, cap. N» with ext {"p": "mira", "meta": "N"}.
- Every ext entry carries a weight `w`: "fuerte" if the row uses that material in a sustained way (a theory, several chained notions, or it is the first pass), "puntual" if it uses one or two results that can be taken as a black box or looked up, "opt" if only exercises, starred sections or a comparison use it. Example: {"p": "mira", "meta": "5", "w": "puntual"}. A couple of named theorems (Fubini, Riesz) is puntual, not fuerte.
- Goal tramos of other routes (their goal books): cite them by book and chapter in the text, e.g. «Lee, *Smooth Manifolds*, caps. 14–16 (Diferencial)», and add an ext entry {"p": route_id, "meta": "<tramo num>"} with the exact tramo label. Existing tramo labels: Diferencial (Lee SM): 1–3, 4–6, 7–8, 9–10, 11–13, 14–16, 17–18, 19–22; (Lee RM): R1–R3, R4–R6, R7–R8, R9, R10–R11. Topología algebraica (Hatcher): 0, 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.C, 3.1, 3.2, 3.3, 3.A–3.B. Superficies (Forster): §§1–2, §§3–5, §§6–8, §§9–11, §§12–14, §§15–16, §§17–18, §§19–21, §§22–24, §§25–27, §§28–31. Probabilidad (Durrett): D1 … D9 (D1 medida, D2 independencia y LGN, D3 TCL, D4 esperanza condicional y martingalas, D5 cadenas de Markov, D6 teoremas ergódicos, D7 movimiento browniano, D8 encajes y principios de invariancia, D9 browniano multidimensional). Funcional (Brezis): B1–B2, B3, B4–B5, B6, B7, B8, B9, B10; (Evans): E2 … E7. Lógica (Tent–Ziegler): 1–2, 3, … 9–10; (Kunen): I, II, III–IV, V–VI, VII.1–VII.4, VII.5–VII.9, VIII.1–VIII.4, VIII.5–VIII.7.
- Units of other routes worth knowing: Medida 0 lenguaje y conjuntos; 8–9 álgebra lineal; 10 espacios métricos; 11 espacios de funciones (Arzelà–Ascoli, Stone–Weierstrass, Baire); 12 cálculo en ℝⁿ; 13 variable compleja básica (Sasane); 15 (opcional) Folland 4, 5.3–5.4, 7. Probabilidad 2: Williams (martingalas en tiempo discreto). Funcional 1: Kreyszig (análisis funcional, primera vuelta); 5: EDO (Hirsch–Smale–Devaney); 6: Folland 5.4, 8–9 y Kreyszig 9 (distribuciones, Fourier, teoría espectral acotada). Diferencial 1: Munkres AOM 5–8 (formas y Stokes en ℝⁿ); 3: Lee TM 7–8, 11–12 (grupo fundamental, recubrimientos). Topología algebraica 4: Lee TM 2–4 (topología general). Geometría 12: Aluffi I, III, VIII (categorías, módulos, producto tensorial). Lógica 2: Hrbacek–Jech (ordinales, cardinales, elección); 4 (opcional): Enderton (computabilidad).
- A mere pointer must not be written as a prerequisite (no «Tag, unidad N» in `needs`; put it in `side`).

## Writing rules
- Own units: «unidad N» (lowercase) in `needs` = prerequisite. Spanish, neutral; «solo» without accent; `*itálica*` for titles; no mention of files, Drive, scans or OCR. Keep each `needs` under ~1200 characters; `temas` 6–10, `clave` 5–7, `aprender` 4–6.
