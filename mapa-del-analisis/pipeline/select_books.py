"""Select calculus + real analysis books from the Drive inventory and group duplicates."""
import glob, os, re, json, unicodedata

SP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("DRIVE_ROOT") or next(iter(glob.glob(os.path.expanduser("~/Library/CloudStorage/GoogleDrive-*/"))), "")

def strip_acc(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()

INCLUDE = re.compile(r"(calculus|c[aá]lculo|calculo|analysis|an[aá]lisis|analisis|analyse|analysi)", re.I)
EXCLUDE = re.compile(
    r"(complex|compleja|complejo|complejas|functional|funcional|numeric|num[eé]ric|fourier|harmonic|arm[oó]nico|stochastic|"
    r"estoc[aá]stic|data|datos|tensor|matrix|matrices|regression|statistic|estad[ií]stic|probab|measure|medida|lebesgue|"
    r"solution|soluci|solucionario|instructor|precalc|pre-calc|prec[aá]lculo|lambda|propositional|predicate|boolean|"
    r"concept analysis|algorithm|algoritm|cluster|time series|survival|bayes|multivariate statistical|variational|"
    r"spectral|wavelet|signal|se[nñ]al|operator|operador|banach|hilbert|distribution|distribucion|p-adic|padic|"
    r"nonstandard|non-standard|no est[aá]ndar|infinitesimal calculus of variations|calculus of variations|c[aá]lculo de variaciones|"
    r"stochastic|ito|malliavin|fractional|fraccional|quantum|cu[aá]ntic|tensorial|exterior|ricci|"
    r"dimensional analysis|an[aá]lisis dimensional|error analysis|sensitivity|convex analysis|nonlinear analysis|global analysis|"
    r"semiclassical|microlocal|pde|partial differential|ecuaciones diferenciales parciales|elementos finitos|finite element|"
    r"categor|logic|l[oó]gica|recursive|computab|proof theory|discrete|discreta|combinator|graph|grafo|"
    r"economic|econom|finance|financ|business|negocio|engineering mathematics|ingenier[ií]a|physicist|f[ií]sic|"
    r"geometric analysis|an[aá]lisis geom[eé]trico|potential theory|several complex|varias variables complejas|"
    r"vector analysis and an introduction to tensor|modern analysis \(kuttler)", re.I)
# keep some that exclusion would drop
FORCE_KEEP = re.compile(r"(vector calculus|c[aá]lculo vectorial|multivariable|varias variables|several variables|"
                        r"calculus on manifolds|analysis on manifolds|real analysis|an[aá]lisis real|"
                        r"advanced calculus|c[aá]lculo avanzado|mathematical analysis|an[aá]lisis matem[aá]tico)", re.I)
FORCE_DROP = re.compile(r"(complex|compleja|complejo|solution|soluci|instructor|precalc|prec[aá]lculo|statistic|probab|"
                        r"lambda|numerical|num[eé]ric|fourier|functional|funcional)", re.I)

rows = []
with open(os.path.join(SP, "drive_books.tsv"), encoding="utf-8") as f:
    for line in f:
        line = line.rstrip("\n")
        if "\t" not in line: continue
        size, path = line.split("\t", 1)
        if not size.isdigit(): continue
        if "/books/matematica/" not in path: continue
        name = os.path.basename(path)
        if not re.search(r"\.(pdf|djvu|epub)$", name, re.I): continue
        n = strip_acc(name)
        if not INCLUDE.search(n) and not INCLUDE.search(name): continue
        keep = FORCE_KEEP.search(name) or FORCE_KEEP.search(n)
        if FORCE_DROP.search(name) or FORCE_DROP.search(n):
            continue
        if EXCLUDE.search(name) and not keep:
            continue
        rows.append({"size": int(size), "path": path, "name": name})

def key(name):
    s = strip_acc(name).lower()
    # source tags some file names carry in parentheses: a list of domains, or the name of a library or archive
    s = re.sub(r"\((?:[\w-]+\.[a-z]{2,}(?:, [\w-]+\.[a-z]{2,})*|[^()]*(?:library|archive)[^()]*)\)", " ", s)
    s = re.sub(r"\(\d\)", " ", s)
    s = re.sub(r"\.(pdf|djvu|epub)$", "", s)
    s = re.sub(r"^\d{6,}-", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())

rows.sort(key=lambda r: key(r["name"]))
json.dump(rows, open(os.path.join(SP, "analysis_books_raw.json"), "w"), ensure_ascii=False, indent=1)
print(len(rows))
for r in rows:
    print(f"{r['size']/1e6:6.1f}  {r['name']}")
