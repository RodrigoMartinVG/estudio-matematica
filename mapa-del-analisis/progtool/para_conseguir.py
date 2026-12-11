"""Books still to get: every book the routes (and the tramos of the books without a route, progtool/tramos/) mark
«para conseguir», plus the ones in progtool/para_conseguir_extra.json.

    python3 progtool/para_conseguir.py [--biblioteca CARPETA] [--fix]

Writes LIBROS-PARA-CONSEGUIR.md (grouped by how much each book is cited). With --biblioteca (or the BIBLIOTECA
environment variable) pointing at the folder of the library's PDFs, books found there are left out of the list and
reported as stale marks; --fix then removes those «para conseguir» marks from the route specs.

Each entry of progtool/para_conseguir_extra.json is {t, x}, plus, optionally, `libro` (the key of a book registered with
`buy`, whose automatic entry it replaces) and `no_se_consigue` (true: it was looked for and cannot be had for now, so
it goes to its own section, «Por ahora no se consiguen», and not to the books to get).
"""
import collections, datetime, glob, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROG = os.path.join(ROOT, "progtool", "programs")
OUT = os.path.join(ROOT, "LIBROS-PARA-CONSEGUIR.md")
EXTRA = os.path.join(ROOT, "progtool", "para_conseguir_extra.json")
# Marks that name an edition the library does not have, although it has another one: never treated as stale.
EDITION_SPECIFIC = ("2ª ed", "3ª ed", "copia completa")

# «Author, *Title*»: one or more capitalized names joined by spaces, «y», «e», «–» or «-».
# A title may hold an asterisk glued to a letter and followed by a hyphen («*C*-Algebras by Example*»).
CITE = re.compile(r"((?:[A-ZÁÉÍÓÚÖØŞȘŁŚŻČŠŽ][\w'’.\-–]+)(?:(?:\s(?:y|e|van|von|de|der|la|le|tom|du)\s|\s|–|-)[A-ZÁÉÍÓÚÖØŁŚŻČŠŽ][\w'’.\-–]+)*)(?:\s\(eds?\.\))?,\s\*((?:[^*]|(?<=\w)\*(?=-))+)\*")
MARK = re.compile(r"\((?:[^()]*?[,;]\s*)?(?:notas libres,\s*)?para conseguir\)")


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]+", " ", t)


def key_of(author, title):
    title = title.split(":")[0]  # «Harmonic Analysis» and «Harmonic Analysis: Real-Variable Methods…» are one book
    return " ".join(w for w in norm(title).split() if len(w) > 2 or re.fullmatch(r"[ivx]+|\d+", w))


def first_author(author):
    return norm(re.split(r"\s(?:y|e)\s|–|-|,", author)[0]).split()[-1]


def clause_end(text, start):
    """End of the clause that starts at `start`: the first «;» or «. » outside parentheses (or the end of the text)."""
    depth = 0
    for i in range(start, len(text)):
        c = text[i]
        if c == "(": depth += 1
        elif c == ")": depth = max(0, depth - 1)
        elif depth == 0 and (c == ";" or (c == "." and text[i + 1:i + 2] == " " and not re.search(r"(?:\bcap|caps|ed|vol|\bp|pp|\bt|§)$", text[max(0, i - 4):i]))):
            return i
    return len(text)


def cites(text, marked_only=True):
    """(author, title, marked) for each book a text cites; with marked_only, only the ones marked «para conseguir»."""
    out = []
    ms = list(CITE.finditer(text))
    for n, m in enumerate(ms):
        end = clause_end(text, m.end())
        if n + 1 < len(ms): end = min(end, ms[n + 1].start())
        marked = bool(MARK.search(text[m.end():end]))
        if marked or not marked_only:
            a = re.split(r"\.\s+", m.group(1))[-1]  # «… Fredholm. Douglas» → «Douglas»
            pre = text[:m.start()]
            more = re.search(r"((?:[A-ZÁÉÍÓÚÖØŁŚŻČŠŽ][\w’'\-]+,\s)+)$", pre)  # «Bosch, Lütkebohmert y Raynaud»
            if more and a == m.group(1): a = more.group(1) + a
            part = re.search(r"\b(du|van|von)\s$", pre)  # «du Sautoy»
            if part: a = part.group(1) + " " + a
            out.append((a, m.group(2).strip(), marked))
    return out


def walk(o, fn, path=""):
    if isinstance(o, dict):
        if o.get("book_name"): fn(o["book_name"] + " (para conseguir)", path + ".book_name")
        for k, v in o.items():
            if k != "book_name": walk(v, fn, path + "." + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, fn, f"{path}[{i}]")
    elif isinstance(o, str):
        fn(o, path)


def specs():
    """The route specs, and then the books without a route (progtool/tramos/<libro>.json, stage E), each as a spec whose
    `next` is its file, so that the same walk reads its tramos' texts; its tag is the book, «<libro> (sin ruta)»."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from catalogo import load_spec, tramo_files
    for f in sorted(glob.glob(os.path.join(PROG, "*.json"))):
        s = load_spec(f)
        if s.get("id") in (None, "tema-nuevo") or os.path.basename(f).startswith("_"): continue
        yield f, s
    for f in tramo_files():
        b = os.path.basename(f)[:-5]
        yield f, {"id": "tramos/" + b, "tag": f"{b} (sin ruta)", "next": json.load(open(f))}


def spec_paths():
    """The files --fix may edit: the routes, the books without a route and the readings."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from catalogo import tramo_files
    return sorted(glob.glob(os.path.join(PROG, "*.json"))) + tramo_files() + sorted(glob.glob(os.path.join(ROOT, "progtool", "lecturas", "*.json")))


def collect():
    books = collections.OrderedDict()
    for f, s in specs():
        tag = s.get("tag") or s["id"]
        def fn(text, path, s=s, tag=tag):
            buy = path.startswith(".buy")
            for a, t, marked in cites(text, marked_only=not buy):
                k = key_of(a, t)
                if not k: continue
                b = books.setdefault(k, {"author": a, "title": t, "routes": collections.Counter(), "n": 0, "edition": False, "nopages": False, "ed": ""})
                if path.endswith(".book_name"): b["nopages"] = True
                b["routes"][tag] += 1; b["n"] += 1
                if " y " in a and " y " not in b["author"]: b["author"] = a
                i = text.find(t); around = text[max(0, i - 40):i + len(t) + 60]
                if any(e in around for e in EDITION_SPECIFIC): b["edition"] = True
                ed = re.search(r"\dª ed", around[40:])
                if ed and not b["ed"]: b["ed"] = ed.group(0) + "."
        walk({k: v for k, v in s.items() if k in ("units", "next", "after", "buy")}, fn)
    return books


def in_library(books, folder):
    files = [norm(x) for x in os.listdir(folder)]
    found = set()
    for k, b in books.items():
        if b["edition"]: continue
        words = [w for w in k.split() if len(w) > 3][:5] or k.split()
        au = first_author(b["author"])
        if any(au in f and all(w in f for w in words) for f in files): found.add(k)
    return found


def unmark(text, title):
    """Text with the «para conseguir» mark removed from every citation of `title`."""
    out, pos = [], 0
    for m in re.finditer(r"\*" + re.escape(title) + r"\*", text):
        if m.start() < pos: continue
        end = clause_end(text, m.end())
        nxt = re.search(r"\*", text[m.end():end])
        if nxt: end = m.end() + nxt.start()
        w = text[m.end():end]
        w2 = re.sub(r",?\s*\((?:notas libres,\s*|libre,\s*)?para conseguir\)", "", w, count=1)
        if w2 == w: w2 = re.sub(r"[;,]\s*para conseguir\)", ")", w, count=1)
        out.append(text[pos:m.end()] + w2); pos = end
    return "".join(out) + text[pos:]


def fix_marks(keys, books, paths):
    """Remove the «para conseguir» mark after each citation of a book now in the library."""
    changed = []
    for f in paths:
        d = json.load(open(f))
        def fx(o):
            if isinstance(o, str):
                for k in keys: o = unmark(o, books[k]["title"])
                return o
            if isinstance(o, list): return [fx(x) for x in o]
            if isinstance(o, dict): return {k2: fx(v) for k2, v in o.items()}
            return o
        n = fx(d)
        if n != d:
            json.dump(n, open(f, "w"), ensure_ascii=False, indent=1); changed.append(os.path.basename(f))
    return changed


def write(books, skip):
    extra = json.load(open(EXTRA)) if os.path.exists(EXTRA) else []
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from books import BOOKS  # books registered with printed pages because the library has no PDF of them
    named = {e.get("libro") for e in extra}
    for k, b in BOOKS.items():
        if b.get("buy") and k not in named: extra.append({"t": b["name"], "x": "las rutas lo usan con sus páginas impresas; falta el PDF."})
    in_extra = {key_of(a, t) for e in extra for a, t, _ in cites(e["t"], marked_only=False)}
    todo = [b for k, b in books.items() if k not in skip and k not in in_extra and not any(e.startswith(k + " ") for e in in_extra)]
    many = sorted([b for b in todo if b["n"] >= 4], key=lambda b: (-b["n"], b["author"]))
    rest = [b for b in todo if b["n"] < 4]
    by_route = collections.defaultdict(list)
    for b in rest: by_route[b["routes"].most_common(1)[0][0]].append(b)
    name = lambda b: f'{b["author"]}, *{b["title"]}*' + (f' ({b["ed"]})' if b["ed"] else "")
    L = ["# Libros para conseguir", "",
         f"Generado el {datetime.date.today().isoformat()} con `python3 progtool/para_conseguir.py`, a partir de lo que las rutas marcan «para conseguir». "
         "Cuando un libro llega a la biblioteca, el script lo saca de la lista y avisa que hay que quitarle la marca en las rutas.", ""]
    faltan, no = [e for e in extra if not e.get("no_se_consigue")], [e for e in extra if e.get("no_se_consigue")]
    if faltan:
        L += ["## Para rutas nuevas o copias que faltan", ""] + [f'- **{e["t"]}**: {e["x"]}' for e in faltan] + [""]
    if no:
        L += ["## Por ahora no se consiguen", "", "Se buscaron y no se consiguen; no se vuelven a pedir hasta que eso cambie.", ""]
        L += [f'- **{e["t"]}**: {e["x"]}' for e in no] + [""]
    if many:
        L += ["## Los más citados en las rutas", "", "| Libro | Rutas | Menciones |", "|---|---|---|"]
        L += [f'| {name(b)} | {", ".join(r for r, _ in b["routes"].most_common())} | {b["n"]} |' for b in many] + [""]
    if by_route:
        L += ["## El resto, por ruta", ""]
        for r in sorted(by_route): L.append(f"- **{r}:** " + "; ".join(name(b) for b in sorted(by_route[r], key=lambda b: b["author"])) + ".")
        L.append("")
    open(OUT, "w").write("\n".join(L))
    return len(faltan), len(no), len(many), len(rest)


if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--biblioteca") + 1] if "--biblioteca" in args else os.environ.get("BIBLIOTECA")
    books = collect()
    found = in_library(books, folder) if folder and os.path.isdir(folder) else set()
    if found:
        print("Ya están en la biblioteca y las rutas todavía los marcan «para conseguir»:")
        for k in sorted(found, key=lambda k: books[k]["author"]):
            b = books[k]; print(f'  {b["author"]}, *{b["title"]}* ({b["n"]})' + ("  ← citado sin páginas: hay que registrarlo en books.py" if b["nopages"] else ""))
        if "--fix" in args:
            print("Marcas quitadas en:", ", ".join(fix_marks(found, books, spec_paths())) or "ninguno")
    e, n, m, r = write(books, found)
    print(f"{OUT}: {e} para rutas nuevas, {n} que por ahora no se consiguen, {m} muy citados, {r} más")
