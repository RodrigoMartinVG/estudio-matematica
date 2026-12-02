"""Consensus order by pairwise precedence (Copeland) among rigorous books (level >= 2)."""
import json, os, sys, statistics, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subtopics as S
SP = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(SP, "sub_raw.json")))
first, level = d["first"], d["level"]
books = [w for w in first if level.get(w, 0) >= float(sys.argv[1] if len(sys.argv) > 1 else 2)]
def cat_pos(w, mem):
    v = [first[w][x] for x in mem if x in first[w]]
    return statistics.median(v) if len(v) >= 1 else None
cats = S.FINAL_CATS
wins = {c[0]: 0.0 for c in cats}
pair = {}
for a, b in itertools.combinations(cats, 2):
    aw = bw = 0
    for w in books:
        pa, pb = cat_pos(w, a[2]), cat_pos(w, b[2])
        if pa is None or pb is None: continue
        if pa < pb: aw += 1
        elif pb < pa: bw += 1
    if aw + bw >= 3:
        pair[(a[0], b[0])] = (aw, bw)
        if aw > bw: wins[a[0]] += 1
        elif bw > aw: wins[b[0]] += 1
        else: wins[a[0]] += .5; wins[b[0]] += .5
order = sorted(cats, key=lambda c: -wins[c[0]])
def sub_order(mem):
    sw = {x: 0.0 for x in mem}
    for x, y in itertools.combinations(mem, 2):
        xw = yw = 0
        for w in books:
            if x in first[w] and y in first[w]:
                if first[w][x] < first[w][y]: xw += 1
                elif first[w][y] < first[w][x]: yw += 1
        if xw > yw: sw[x] += 1
        elif yw > xw: sw[y] += 1
        else: sw[x] += .5; sw[y] += .5
    return sorted(mem, key=lambda x: -sw[x])
res = []
for c in order:
    so = sub_order(c[2])
    res.append({"id": c[0], "name": c[1], "subs": so, "wins": wins[c[0]]})
    print(f"{wins[c[0]]:5.1f} {c[1]}: {', '.join(so)}")
json.dump({"order": res, "pairs": {f"{a}|{b}": v for (a, b), v in pair.items()}, "nbooks": len(books)}, open(os.path.join(SP, "order.json"), "w"), ensure_ascii=False)
print(len(books), "books")
