"""Build per-work topic coverage, depth scores, rankings and best combinations -> data.json"""
import os, json, sys, math, itertools, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topics import TOPICS, TOPIC_IDS, attribute, outline_is_junk

SP = os.path.dirname(os.path.abspath(__file__))
works = json.load(open(os.path.join(SP, "works_resolved.json")))
status = json.load(open(os.path.join(SP, "qc_status.json")))

# rigor level (1 cálculo estándar … 4 análisis avanzado)
LEVEL = {}
for w in works:
    LEVEL[w["id"]] = {"calc": 1, "prob": 1, "rig": 2, "adv": 2.5, "vec": 1.5, "ana": 3, "notes": 2.5, "comp": 3}[w["kind"]]
LEVEL.update({
 "lang_first": 1.5, "sadosky": 1.5, "demidovich": 1.5, "bachman": 1.5, "braver": 1.5, "fehribach": 1.5,
 "marsden_tromba": 1.5, "colley": 1.5, "arteaga": 1.5, "krantz_parks": 1.5, "baxandall": 2,
 "musa": 1, "franklin": 1, "mora": 1, "varias_etc": 1, "varias_etc2": 1, "edwards_penney": 1,
 "kaplan": 2, "callahan": 2, "dence": 2, "brand": 2, "caicedo": 2, "kosmala": 2, "velleman": 2, "portnoy": 2,
 "jacob_evans": 2.5, "courant_john": 2.5, "haaser": 2.5, "buck": 2.5, "taylor_mann": 2.5, "widder": 2.5,
 "hubbard": 3, "shifrin": 3, "munkres": 3, "shurman": 3, "coleman": 3, "shirali": 3, "fusco": 3, "galbis": 3,
 "edwards_forms": 3, "loomis": 3.5, "giaquinta": 3, "duistermaat": 4,
 "madden": 2.5, "cummings": 2.5, "cullinane": 2.5, "cunningham": 2.5,
 "zorich": 3.5, "amann_escher": 4, "godement": 4, "garling": 3.5, "kantorovitz": 4, "simmons": 3.5,
 "dshalalow": 4, "komornik": 3.5, "kuttler": 4, "katzourakis": 3.5, "gallier_basics": 3.5, "kriz": 3.5,
 "lang_ua": 3, "math_th_app": 3,
})
W_LEVEL = {1: 0.35, 1.5: 0.55, 2: 0.75, 2.5: 0.9, 3: 1.0, 3.5: 1.1, 4: 1.2}
MULTIVAR_VOLS = {"zill__1", "strang__2", "pita_ruiz__1", "apostol_calc__1", "courant_john__1", "jacob_evans__1",
                 "lebl__1", "giaquinta__1", "giaquinta__2", "duistermaat__0", "duistermaat__1", "peterson__1", "teo__1"}
TINFO = {t[0]: {"name": t[1], "group": t[2], "weight": t[3], "theory": t[4]} for t in TOPICS}

def load_entries(vid):
    st = status.get(vid)
    d = json.load(open(os.path.join(SP, "toc", vid + ".json")))
    pc = d.get("pageCount", 0)
    if st in ("outline", "epub"):
        return d["outline"], pc, ("marcadores del PDF" if st == "outline" else "índice del EPUB")
    pp = os.path.join(SP, "toc_parsed", vid + ".json")
    if os.path.exists(pp):
        t = json.load(open(pp))
        if t.get("found") and t.get("entries"):
            es = [{"level": int(e.get("level", 0)), "title": str(e.get("title", "")), "page": (e["page"] if isinstance(e.get("page"), int) else -1)} for e in t["entries"]]
            mx = max([e["page"] for e in es if e["page"] >= 0] or [0])
            if t.get("physical_pages"):
                return es, pc, "encabezados de página"
            return es, (mx + 12 if mx else pc), "índice impreso" + (" (OCR)" if d.get("textChars", 0) < 2000 else "")
    return [], pc, "sin índice"

def score(pages, lvl, theory):
    if pages <= 0: return 0.0
    s = W_LEVEL[lvl] * math.log2(1 + pages)
    if theory and lvl <= 1: s = min(s, 2.4)
    elif theory and lvl <= 1.5: s = min(s, 3.4)
    return round(min(s, 7.5), 2)

out_works = []
for w in works:
    lvl = LEVEL[w["id"]]
    tot_pages, tot_m, vols_out, sources = {}, {}, [], set()
    phys = 0
    for i, v in enumerate(w["vols"]):
        vid = f"{w['id']}__{i}"
        es, pc, src = load_entries(vid)
        sources.add(src)
        phys += json.load(open(os.path.join(SP, "toc", vid + ".json"))).get("pageCount", 0)
        pages, ment, _ = attribute(es, pc, multivar=(vid in MULTIVAR_VOLS or w["kind"] == "vec"))
        for t, p in pages.items(): tot_pages[t] = tot_pages.get(t, 0) + p
        for t, m in ment.items(): tot_m[t] = tot_m.get(t, 0) + m
        # compact TOC for display: levels 0-1, max 160 lines
        toc = [[e["level"], e["title"][:110], e["page"]] for e in es if e["level"] <= 1 and e["title"].strip()][:160]
        vols_out.append({"label": v["label"], "file": v["file"], "pages": pc if src == "marcadores del PDF" else None, "toc": toc, "source": src})
    # Riemann–Stieltjes chapters also teach the Riemann integral
    if tot_pages.get("stieltjes", 0) > 0:
        tot_pages["riemann"] = tot_pages.get("riemann", 0) + 0.7 * tot_pages["stieltjes"]
    sc = {}
    for t in TOPIC_IDS:
        p = tot_pages.get(t, 0)
        s = score(p, lvl, TINFO[t]["theory"])
        if s == 0 and tot_m.get(t, 0) > 0: s = round(0.8 * W_LEVEL[lvl] * 1.5, 2)  # mentioned, pages unknown
        sc[t] = s
    wsum = sum(TINFO[t]["weight"] for t in TOPIC_IDS)
    breadth = sum(TINFO[t]["weight"] for t in TOPIC_IDS if sc[t] >= 2) / wsum
    depth = sum(TINFO[t]["weight"] * min(sc[t], 6) / 6 for t in TOPIC_IDS) / wsum
    out_works.append({
        "id": w["id"], "title": w["title"], "author": w["author"], "kind": w["kind"], "lang": w["lang"], "level": lvl,
        "physPages": phys, "source": sorted(sources), "pages": {t: round(p) for t, p in tot_pages.items() if t in TINFO},
        "scores": sc, "breadth": round(breadth * 100), "index": round(depth * 100), "vols": vols_out,
    })

# best combinations: maximise weighted sum of best score per topic (cap 6)
wsum = sum(TINFO[t]["weight"] for t in TOPIC_IDS)
def combo_index(ws):
    return sum(TINFO[t]["weight"] * min(max(x["scores"][t] for x in ws), 6) / 6 for t in TOPIC_IDS) / wsum * 100
# translations of these works are also in the Drive (Spanish copies)
ALSO_ES = {"courant_john", "rudin", "apostol_ma", "bartle_sherbert", "stewart", "thomas", "larson", "adams", "rogawski", "marsden_tromba", "colley", "purcell", "zill"}
NOTES = {"clapp_mat": "fragmento", "franklin": "fragmento", "apex": "solo vol. 1", "edwards_penney": "solo varias variables",
         "spivak": "índice reconstruido", "sadosky": "índice parcial", "noriega": "índice parcial", "goursat": "índice solo vol. I", "mcgraw_1175": "índice parcial", "ilin": "índice parcial", "marsden_hoffman": "índice de encabezados", "widder": "índice sin páginas"}
for x in out_works:
    x["es"] = x["lang"] == "es" or x["id"] in ALSO_ES
    if x["id"] in NOTES: x["note"] = NOTES[x["id"]]
eligible = [x for x in out_works if x["kind"] not in ("prob", "comp") and "sin índice" not in x["source"]]
def top_combos(pool, k, n=10):
    best = []
    for c in itertools.combinations(pool, k):
        best.append((combo_index(c), sum(x["physPages"] for x in c), [x["id"] for x in c]))
    best.sort(key=lambda r: (-r[0], r[1]))
    return [{"index": round(b[0], 1), "pages": b[1], "ids": b[2]} for b in best[:n]]
pool = sorted(eligible, key=lambda x: -x["index"])[:45]
combos = {str(k): top_combos(pool, k) for k in (2, 3, 4)}
combos["sinAE"] = top_combos([x for x in pool if x["id"] != "amann_escher"], 3)
combos["es"] = top_combos(sorted([x for x in eligible if x["es"]], key=lambda x: -x["index"])[:30], 3)

data = {"topics": [{"id": t[0], "name": t[1], "group": t[2], "weight": t[3]} for t in TOPICS], "works": out_works, "combos": combos}
json.dump(data, open(os.path.join(SP, "data.json"), "w"), ensure_ascii=False)
print("works", len(out_works), "no-toc:", [x["id"] for x in out_works if "sin índice" in x["source"]])
for x in sorted(out_works, key=lambda x: -x["index"])[:30]:
    print(f"{x['index']:3d} br={x['breadth']:3d} L{x['level']} {x['physPages']:5d}p {x['id']:18s} {x['title'][:50]}")
for k in combos:
    print(k, combos[k][:3])
