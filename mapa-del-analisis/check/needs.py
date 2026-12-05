"""Check that every unit is available (in the row's cumulative `upto`) at the first goal row its `uses` mentions."""
import json, re
P = json.load(open("site/programs.json"))["programs"]
def row_cover(num):
    """Set of (vol, chap, sec) keys a row covers; sec None = whole chapter. Labels it can't read (I.1–I.3) cover nothing."""
    try: return _row_cover(num)
    except ValueError: return []
def _row_cover(num):
    m = re.match(r"T\. (\d+), cap\. (\d+)", num)
    if m: return [(int(m.group(1)), int(m.group(2)), None)]
    m = re.fullmatch(r"(\d+)\.(\d+)–(\d+)\.(\d+)", num)
    if m: return [(1, int(m.group(1)), s) for s in range(int(m.group(2)), int(m.group(4)) + 1)]
    m = re.fullmatch(r"(\d+)\.(\d+)", num)
    if m: return [(1, int(m.group(1)), int(m.group(2)))]
    return [(1, int(num), None)]
def tokens(uses):
    uses = re.split(r"(?i)después|Folland|Vakil", uses)[0]
    out = []
    for m in re.finditer(r"tomo (\d+), caps?\. (\d+)(?:–(\d+))?", uses):
        out += [(int(m.group(1)), c, None) for c in range(int(m.group(2)), int(m.group(3) or m.group(2)) + 1)]
    uses = re.sub(r"tomo \d+, caps?\. [\d–]+", "", uses)
    for m in re.finditer(r"cap\. (\d+)", uses): out.append((1, int(m.group(1)), None))
    uses = re.sub(r"cap\. \d+", "", uses)
    for m in re.finditer(r"(?<![A-Za-z\d])(\d+)(?!-[^\W\d])(?:\.(\d+))?[A-Z]?(?:–(\d+)(?:\.(\d+))?)?", uses):  # not «R1–R3» (another book's tramo) nor «1-formas»
        c, s = int(m.group(1)), (int(m.group(2)) if m.group(2) else None)
        out.append((1, c, s))
    return out
def first_row(rows, tok):
    v, c, s = tok
    for i, r in enumerate(rows):
        for (rv, rc, rs) in row_cover(r["num"]):
            if rv == v and rc == c and (s is None or rs is None or rs == s): return i
    return None
bad = 0
for p in P:
    if not p.get("next"): continue  # catalogs (Complementos) have no goal rows
    rows = p["next"]["rows"]
    for u in p["units"]:
        if u.get("opt"): continue
        idx = [first_row(rows, t) for t in tokens(u["uses"])]
        idx = [i for i in idx if i is not None]
        if not idx: continue
        i = min(idx)
        if u["n"] not in rows[i]["upto"]:
            bad += 1; print(f'{p["id"][:4]} U{u["n"]} se usa en {rows[i]["num"]} pero no está en «hasta acá»: {",".join(rows[i]["upto"])}')
print("problemas", bad)
raise SystemExit(1 if bad else 0)
