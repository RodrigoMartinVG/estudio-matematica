"""Classify each volume: good outline vs needs printed-TOC parsing; dump candidate TOC text for the latter."""
import os, json, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topics import outline_is_junk

SP = os.path.dirname(os.path.abspath(__file__))
TOC, TXT = os.path.join(SP, "toc"), os.path.join(SP, "toc_text")
os.makedirs(TXT, exist_ok=True)
NUMLINE = re.compile(r"(\.{2,}|\s)\s*\d{1,4}\s*$")
KEY = re.compile(r"(contents|contenido|índice|indice|table des mati|inhalt)", re.I)

def toc_pages(pages):
    """Pick the contiguous run of pages that looks like a table of contents."""
    scored = []
    maxp = max((p["page"] for p in pages), default=0)
    for p in pages:
        lines = [l for l in p["text"].splitlines() if l.strip()]
        head = p["text"][:250].lower()
        if re.search(r"\bindex\b|alfab[eé]tico|anal[ií]tico|subject index|name index|[ií]ndice de (materias|nombres|autores)|\bglossary|bibliograf|references|answers|respuestas|solutions", head):
            continue
        numl = [l for l in lines if NUMLINE.search(l)]
        commas = sum(1 for l in numl if re.search(r",\s*\d{1,4}\s*$", l))
        if numl and commas > 0.35 * len(numl):
            continue  # alphabetical index
        num = len(numl)
        sc = num + (8 if KEY.search(p["text"][:400]) else 0) + (3 if p["page"] < 45 else 0)
        scored.append((p["page"], sc, num, len(lines)))
    good = [s for s in scored if s[2] >= 6 or (s[1] >= 8 and s[2] >= 3)]
    if not good: return []
    # group into runs of consecutive pages, keep the best-scoring runs (front and back), cap 16 pages total
    runs, cur = [], [good[0]]
    for s in good[1:]:
        if s[0] - cur[-1][0] <= 2: cur.append(s)
        else: runs.append(cur); cur = [s]
    runs.append(cur)
    runs.sort(key=lambda r: -sum(x[1] for x in r))
    keep = []
    for r in runs:
        if len(keep) + len(r) > 20: continue
        keep += [x[0] for x in r]
        if len(keep) >= 6: break
    return sorted(keep)

status = {}
for fn in sorted(os.listdir(TOC)):
    if not fn.endswith(".json") or "__ocr" in fn or "__heads" in fn: continue
    vid = fn[:-5]
    d = json.load(open(os.path.join(TOC, fn)))
    if d.get("pageCount", 0) == 0 and d["outline"]:
        status[vid] = "epub"; continue
    if not outline_is_junk(d["outline"], d["pageCount"]):
        status[vid] = "outline"; continue
    pages = d["textPages"]
    if d["textChars"] < 2000:
        pages = []
        for suf in ("A", "B"):
            f2 = os.path.join(TOC, f"{vid}__ocr{suf}.json")
            if os.path.exists(f2): pages += json.load(open(f2))["ocrPages"]
        if not pages:
            status[vid] = "needs_ocr"; continue
    sel = toc_pages(pages)
    if not sel:
        status[vid] = "no_toc_found"; continue
    with open(os.path.join(TXT, vid + ".txt"), "w") as f:
        f.write(f"# volume {vid} | physical pages in PDF: {d['pageCount']} | TOC pages (0-based physical): {sel}\n")
        for p in pages:
            if p["page"] in sel:
                f.write(f"\n===== physical page {p['page']} =====\n{p['text']}\n")
    status[vid] = "toc_text"
json.dump(status, open(os.path.join(SP, "qc_status.json"), "w"), indent=1)
from collections import Counter
print(Counter(status.values()))
for k, v in status.items():
    if v != "outline": print(f"{v:13s} {k}")
