"""Edition and year of each book's PDF, read from its first pages: `python3 progtool/ediciones.py proponer|aplicar`.

The pages the routes show are the printed ones of one edition, so each book says which: `ed` («2ª») when the book
states its edition, and `anio` (the year of that edition: the latest copyright year in its first pages). `proponer`
prints what it finds for the books the routes use; `aplicar` writes `anio` everywhere it found one, and `ed` only
where the book has none yet (an `ed` already set was checked by hand and wins).
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import books
from impresas import text_of

ORD = {"first": "1ª", "second": "2ª", "third": "3ª", "fourth": "4ª", "fifth": "5ª", "sixth": "6ª", "seventh": "7ª", "eighth": "8ª",
       "1st": "1ª", "2nd": "2ª", "3rd": "3ª", "4th": "4ª", "5th": "5ª", "6th": "6ª", "7th": "7ª", "8th": "8ª",
       "primera": "1ª", "segunda": "2ª", "tercera": "3ª", "cuarta": "4ª", "quinta": "5ª", "sexta": "6ª"}


def find(k, pages=14):
    t = text_of(k) or []
    front = "\n".join(t[:pages])
    eds = [ORD[m.group(1).lower()] for m in re.finditer(r"(?i)\b(first|second|third|fourth|fifth|sixth|seventh|eighth|1st|2nd|3rd|4th|5th|6th|7th|8th)\s+edition\b", front)]
    eds += [ORD[m.group(1).lower()] for m in re.finditer(r"(?i)\b(primera|segunda|tercera|cuarta|quinta|sexta)\s+edici[oó]n\b", front)]
    years = [int(y) for y in re.findall(r"(?:©|\(c\)|[Cc]opyright)\s*(?:©\s*)?(?:by\s+[^\n,]{0,40}?)?((?:19|20)\d\d)", front)]
    return eds, years


def used():
    u = set()
    for f in glob.glob(os.path.join(books.SP, "progtool", "programs", "*.json")) + glob.glob(os.path.join(books.SP, "progtool", "lecturas", "*.json")):
        if not os.path.basename(f).startswith("_"): u |= set(re.findall(r'"book": "([a-z0-9_]+)"', open(f).read()))
    return sorted(u & set(books.BOOKS))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "proponer"
    for k in used():
        b = books.BOOKS[k]; eds, years = find(k)
        ed = b.get("ed") or (max(eds, key=lambda e: int(e[0])) if eds else None)
        anio = max(years) if years else None
        if cmd == "proponer": print(f"{k:16} ed={b.get('ed') or '—':4} encontrada={sorted(set(eds)) or '—'} años={sorted(set(years))[-4:] or '—'}  → {ed or '—'} {anio or '—'} | {b['name'][:60]}")
        elif cmd == "aplicar":
            f = {}
            if anio: f["anio"] = anio
            if ed and not b.get("ed"): f["ed"] = ed
            if f: books.update_book(k, **f)
