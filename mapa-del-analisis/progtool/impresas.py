"""Printed page numbers from the PDF pages: `python3 progtool/impresas.py calcular|aplicar [libro …]`.

The readings and tramos point to physical PDF pages (1-based in the routes, 0-based in the tables of contents). The page
shows the printed numbers instead, which do not depend on the file. For every book with page text (alg/text, top/text,
check/text) this reads the number printed in the first or last line of each page, takes page − number as that page's
offset, and keeps the offsets that hold for a run of pages: `impresas` in progtool/libros/<key>.json, a list of
[first 1-based PDF page, offset] (printed = PDF page − offset from that page on, until the next entry). Pages before the
first entry, or in a run with no clear offset, have no printed number (front matter in roman numerals, plates).
`calcular` prints what it finds; `aplicar` writes it. Books marked `printed` already use printed pages.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import books

ROOT = books.SP
TEXT_DIRS = ("alg/text", "top/text", "check/text")


def text_of(k):
    for d in TEXT_DIRS:
        f = os.path.join(ROOT, d, k + ".json")
        if os.path.exists(f): return json.load(open(f))
    return None


def numbers(page, where="both"):
    """Candidate printed numbers: an integer at the start or end of the first two lines (head), of the last two (foot)
    or of both."""
    lines = [l.strip() for l in (page or "").splitlines() if l.strip()]
    out = []
    for l in (lines[:2] if where == "head" else lines[-2:] if where == "foot" else lines[:2] + lines[-2:]):
        for m in (re.match(r"^(\d{1,4})\b", l), re.search(r"\b(\d{1,4})$", l)):
            if m: out.append(int(m.group(1)))
        for m in (re.match(r"^(\d{1,3}(?: \d{1,3}){1,3})\b", l), re.search(r"\b(\d{1,3}(?: \d{1,3}){1,3})$", l)):  # «6 3», «10 8»: digits split apart
            if m and len(m.group(1).replace(" ", "")) <= 4: out.append(int(m.group(1).replace(" ", "")))
    return out


def segments(pages):
    """The numbering of the book: from its headers and footers together, unless one of them alone covers clearly more
    pages (some files carry a second numbering, from the scan, at the foot)."""
    sh, sf = _segments(pages, "head"), _segments(pages, "foot")
    big = lambda s: max(((s[k + 1][0] if k + 1 < len(s) else len(pages) + 1) - s[k][0], s[k][1]) for k in range(len(s)))[1] if s else None
    # two numberings that disagree (the book's running heads above, a scan's count below): the running heads win
    if sh and sf and big(sh) != big(sf) and _coverage(pages, sh, "head") >= len(pages) / 3 and _coverage(pages, sf, "foot") >= len(pages) / 3: return sh
    best = None
    for where in ("both", "head", "foot"):
        s = _segments(pages, where)
        cov = _coverage(pages, s, where)
        if best is None or cov > best[1] * 1.15: best = (s, cov)
    return best[0]


def _coverage(pages, segs, where):
    """How many pages show the printed number the segments give them."""
    return sum(1 for i, p in enumerate(pages) if (x := printed(segs, i + 1)) is not None and x in numbers(p, where))


def _segments(pages, where):
    """[[first 1-based page, offset]]: printed = page − offset from that page until the next entry.

    Each page's candidate offsets come from the numbers in its first and last lines. A page is confirmed with an offset
    when at least three pages within five of it share that offset (headers agree; equation or exercise numbers do not).
    A change of offset starts at the first confirmed page that has it, and only if the next confirmed pages keep it, so a
    page missing from the file or repeated in it moves the numbering exactly there. Pages before the first confirmed one
    (front matter in roman numerals) have no printed number."""
    n = len(pages)
    cand = [{i + 1 - x for x in numbers(p, where) if 0 < x <= n + 60} for i, p in enumerate(pages)]
    conf = [None] * n
    for i in range(n):
        best = None
        for o in cand[i]:
            sup = sum(o in cand[j] for j in range(max(0, i - 5), min(n, i + 6)))
            if sup >= 3 and (best is None or sup > best[1]): best = (o, sup)
        if best: conf[i] = best[0]
    segs = []
    for i in range(n):
        o = conf[i]
        if o is None or (segs and segs[-1][1] == o): continue
        ahead = [conf[j] for j in range(i, min(n, i + 10)) if conf[j] is not None][:4]
        if sum(x == o for x in ahead) < min(3, len(ahead)): continue
        segs.append([i + 1, o])
    # printed numbers move forward: from one segment to the next the offset may drop (pages missing in the file) or rise
    # by one or two (a page repeated in it), nothing else. The chain starts at the segment that covers the most pages
    # and grows both ways; what does not fit is a misread. A book that loses more than a quarter of its pages that way
    # (unreadable text) gets no printed pages.
    if not segs: return []
    ends = [segs[k + 1][0] for k in range(len(segs) - 1)] + [n + 1]
    size = [ends[k] - segs[k][0] for k in range(len(segs))]
    fits = lambda prev, nxt: -2 <= prev - nxt <= 60
    # a segment with a dozen pages confirming it is no misread, whatever its jump (chapters out of order in a compiled file)
    strong = [sum(conf[j] == segs[k][1] for j in range(segs[k][0] - 1, ends[k] - 1)) >= 12 for k in range(len(segs))]
    m = max(range(len(segs)), key=lambda k: size[k]); chain = [m]
    for k in range(m + 1, len(segs)):
        if strong[k] or fits(segs[chain[-1]][1], segs[k][1]): chain.append(k)
    for k in range(m - 1, -1, -1):
        if strong[k] or fits(segs[k][1], segs[chain[0]][1]): chain.insert(0, k)
    lost = sum(size[k] for k in range(len(segs)) if k not in chain)
    if lost > (n - segs[0][0] + 1) / 4: return []
    if segs[chain[0]][0] > n / 4: return []  # numbers found only near the end (an index, a scan's last pages): not the book's
    keep = []
    for k in chain:
        if not keep or keep[-1][1] != segs[k][1]: keep.append(list(segs[k]))
    return keep


def printed(segs, page):
    """The printed number of a 1-based PDF page, or None."""
    if not segs: return None
    o = segs[0][1]  # before the first segment, its offset still holds while it gives a page 1 or later (a chapter opening)
    for first, off in segs:
        if page >= first: o = off
        else: break
    return page - o if page - o >= 1 else None


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "calcular"
    keys = sys.argv[2:] or sorted(books.BOOKS)
    ok = sin = 0
    for k in keys:
        b = books.BOOKS[k]
        if b["printed"] or b["buy"]: continue
        t = text_of(k)
        if not t: sin += 1; print(f"{k}: sin texto"); continue
        s = segments(t)
        if not s: sin += 1; print(f"{k}: sin números impresos reconocibles"); continue
        ok += 1
        if cmd == "calcular": print(f"{k}: {s}")
        elif cmd == "aplicar": books.update_book(k, impresas=s)
    print(f"con páginas impresas: {ok}; sin: {sin}")
