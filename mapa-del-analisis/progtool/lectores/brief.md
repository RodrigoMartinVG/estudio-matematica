# Brief: the goal tramos of a book, read from its text (model v4)

Project: the `mapa-del-analisis` folder of this repository, a study-planning site in Spanish. A goal book (a book that is a destination of its own) is split into tramos, and each tramo says what it requires (`requiere`), so the site can compute what to read before it and how much it costs. You write the tramos of one goal book BY READING ITS ACTUAL TEXT. Do not edit any file of the project: write only the output folder your task names.

Where the tramos end up:
- if the book is the goal of a route (`next.book` of a file in `progtool/programs/`), in that route, with `python3 progtool/nueva_ruta.py <carpeta>` (a new route) or by hand (an existing one);
- if it is the goal of no route, in `progtool/tramos/<libro>.json`, with `python3 progtool/nuevo_destino.py <carpeta>`. A book lives in one file only: never write tramos for a book that already has them.

## Inputs
- The book's registration: `progtool/libros/<key>.json` (its `toc`: `[title as printed, 0-based PDF page, level]`; its edition, `exigencia` and `soluciones`). If the book is not registered, say so in your report: it is registered before anything else.
- Page text: `check/text/<key>.json`, `alg/text/<key>.json` or `top/text/<key>.json` (a JSON list of page strings, index = 0-based PDF page). They are in the main checkout only, not in the worktrees. Verify in the text every section start you rely on, and flag `mid` (a heading below the top of its page; running heads repeat titles, so look for the heading itself).
- What the site already has, to name it in `requiere` and in the texts: the readings (`progtool/lecturas/<id>.json`), the materias (`progtool/materias/<id>.json`, with their `camino` and `alternativas`), the equivalences (`progtool/equivalencias.json`), the tramos of the other goal books (`progtool/programs/*.json`, `next.rows`, and `progtool/tramos/*.json`) and the contracts (`progtool/destinos.json`, `libros`).
- Style model: `ejemplo_tramo.json` in this folder (a tramo of Aluffi, *Algebra: Chapter 0*). Match its tone, length and fields.

## Output
A folder with two files.

`config.json`:
```
{"book": "<key>", "materia": "<materia of most tramos>", "rol": "camino",
 "contrato": { ... }}
```
- `materia` and `rol`: where the tramos go by default. `rol` is `camino` (the materia's path), `alternativa` (a way worth the same as the path: the tramos of one run form one new alternative), `primera_vuelta`, `opcionales` or `repaso`. A tramo with another place says its own `materia` and `rol`.
- `contrato`: the book's entry contract, for `progtool/destinos.json` (read `_como_se_usa` there; `check/contratos.py` checks it). Read the preface, the introduction and the chapter openings:
  - `supone`: what the book says it assumes, with `donde`, `pag` (printed), `pdf` (0-based) and `cita` (at most 15 words, copied from the text). `usa` lists what the book really uses throughout (`m:<materia>`, `l:`/`t:`, or `{"m", "hasta"}`), `conviene` what helps without being used. `parcial: true` when the statement covers only part of the book (a chapter's opening). A passage read in another edition has `ed` and `pag`, no `pdf`. If the book says nothing, `supone` is `null` and a `nota` says where it was looked for.
  - `saltear`: what the book says can be skipped, each with its quote and page.
  - `en_orden`: whether the chapters are read in order (`true`, `false` or `"en parte"`), with a quote; without one, `inferido: true` and a `nota` saying from which structure it comes (the chapter dependencies, the cross-references).
  - `conviene_antes`: other books or materias the book recommends, with a quote; `paradas`: natural stopping points (`{"hasta": "t:<tramo>", "t": "…"}`).

`rows.json`: the tramos, in the book's order:
```
{"num": "II.8–II.10", "name": "Teoremas de isomorfismo, Lagrange y acciones", "etapa": "G",
 "first": "^II\\.8 ", "last": "^II\\.10 ",
 "sections": [["II.8 Canonical decomposition and Lagrange's theorem", 118], ...], "mid": [...],
 "requiere": [{"l": "grupos-acciones", "w": "fuerte", "tipo": "madurez", "por": "..."}, ...],
 "needs": "...", "side": "...", "ej": "...",
 "trata": "...", "temas": [...], "clave": [...], "aprender": [...]}
```
- `num`: short label by the book's own numbering («1», «2.1–2.4», «§§12–17»). The tramo's id is `<key>:<num>` in lowercase, without spaces (the builders write it).
- `name`: short Spanish name.
- `etapa`: "G" (last years of a licenciatura), "P1" (first year of graduate school: what qualifying exams cover) or "P2" (specialization). Split the book only where it clearly crosses stages; within a book the stage never goes down.
- `sections`: every section or chapter start the tramo relies on, as [title as printed, 0-based PDF page of its heading], including the start of the next section after the last tramo. A section that starts mid-page goes in `mid` too.
- `first` / `last`: Python regexes matched with `re.search` against the titles of the `toc`; each matches exactly one entry.
- `requiere`: what the tramo uses that it does not prove. Each item names one piece: a reading (`"l": <id>`), a tramo of another goal (`"t": <id>`), a materia (`"m": <id>`, met by its path or any alternative) or an equivalence (`"e": <id>`). Never the previous tramo of the same book: it is required without writing it (if a materia reads this tramo without the earlier chapters, `"sin_anterior": "<why>"`, and what it uses from them goes in `requiere`).
  - `w`, the weight: `fuerte` if the tramo uses it in a sustained way (a theory, several chained notions); `puntual` if it uses one or two results that can be taken as a black box or looked up (a couple of named theorems is puntual); `opt` if only exercises, starred sections or a comparison use it.
  - `tipo`, only when it is not `usa`: `madurez` (it is not used, but the tramo assumes the practice it gives: say which) or `consulta` (it is looked up, never fuerte). Both carry `por`.
  - `por`: what it uses and where, decided by reading the text, with the book's numbering or page. A reason never contradicts another requirement of the same tramo.
- `needs`: the same, written for the reader: which theorem or technique, and where it comes from. Name the site's pieces with symbolic links: `[[l:<lectura>]]`, `[[t:<tramo>]]`, `[[m:<materia>]]`, `[[r:<ruta>]]`, with `|text` if another name is needed. Never «unidad N». Anything cited without proof: «se cita sin prueba», and where it can be read.
- `side`: optional reading alongside, in text; `lado` (at most 2) the same with pages, like a reading (`{"book", "first", "last"?, "label"}`).
- `ej`: 3 to 5 exercises of the book, with its numbering, chosen by reading it: first those the book uses later and those with solutions, each with one phrase saying what it asks and where its solution or hint is. Verify every number in the text.
- `trata`: 2–3 sentences. `temas`: topics in reading order (6–12). `clave`: key theorems and definitions (5–8), with the book's numbering. `aprender`: 4 to 6 full sentences, each starting with an infinitive («Demostrar…», «Calcular…»).
- Optional: `control` (exam problems the tramo prepares), `soluciones` (when only some chapters have solutions).

## Writing rules
- Spanish, neutral and impersonal (the voseo is only for the page's own interface). «solo» without accent. Italics (`*…*`) only for book titles. Quotes of at most 15 words.
- Never mention Drive, PDF, copies, scans or OCR, and never address the author or the reader («tu copia», «lo tenés»).
- No piece leaves the lists of a route or a materia, and no content is removed.
- Before handing in, the builder and the checks must pass: `python3 progtool/build_programs.py`, `check/ids.py`, `check/pesos.py`, `check/tipos.py`, `check/destinos.py`, `check/materias.py`, `check/estilo.py`, `check/etapas.py`, `check/aristas.py`, `check/contratos.py` and, locally, `check/pages.py`.
