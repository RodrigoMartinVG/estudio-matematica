"""Per (work, subtopic): depth (pages), breadth (sections + index terms), rigor (theorem/proof density).
Also consensus order + co-occurrence clustering. Writes sub.json and sub_analysis.json."""
import os, json, sys, re, math, statistics, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subtopics as S
from topics import norm

SP = os.path.dirname(os.path.abspath(__file__))
works = json.load(open(os.path.join(SP, "works_resolved.json")))
status = json.load(open(os.path.join(SP, "qc_status.json")))
data = json.load(open(os.path.join(SP, "data.json")))
LEVEL = {w["id"]: w["level"] for w in data["works"]}
KIND = {w["id"]: w["kind"] for w in data["works"]}
MULTIVAR_VOLS = {"zill__1", "strang__2", "pita_ruiz__1", "apostol_calc__1", "courant_john__1", "jacob_evans__1",
                 "lebl__1", "giaquinta__1", "giaquinta__2", "duistermaat__0", "duistermaat__1", "peterson__1", "teo__1"}

def load_entries(vid):
    st = status.get(vid)
    d = json.load(open(os.path.join(SP, "toc", vid + ".json")))
    pc = d.get("pageCount", 0)
    if st in ("outline", "epub"):
        return d["outline"], pc, ("phys" if st == "outline" else "none")
    pp = os.path.join(SP, "toc_parsed", vid + ".json")
    if os.path.exists(pp):
        t = json.load(open(pp))
        if t.get("found") and t.get("entries"):
            es = [{"level": int(e.get("level", 0)), "title": str(e.get("title", "")), "page": (e["page"] if isinstance(e.get("page"), int) else -1)} for e in t["entries"]]
            mx = max([e["page"] for e in es if e["page"] >= 0] or [0])
            if t.get("physical_pages"): return es, pc, "phys"
            return es, (mx + 12 if mx else pc), "printed"
    return [], pc, "none"

def load_scan(vid):
    p = os.path.join(SP, "scan", vid + ".json")
    return json.load(open(p)) if os.path.exists(p) else None

def offset_of(scan):
    """physical index - printed number (mode over pages with a page-number token)."""
    if not scan: return None
    c = collections.Counter()
    for i, pg in enumerate(scan["pages"]):
        for tok in (pg[4], pg[5]):
            if tok and tok > 0 and 0 <= i - tok <= 80:
                c[i - tok] += 1
    if not c: return None
    off, k = c.most_common(1)[0]
    return off if k >= max(8, 0.08 * len(scan["pages"])) else None

IDXLINE = re.compile(r"^(.{3,80}?)[,.\s]+(\d{1,4})(\s*[,–\-]\s*\d{1,4})*\s*$")
def index_hits(scan):
    """Parse the back-of-book alphabetical index: subtopic -> number of index entries."""
    hits = collections.Counter()
    if not scan: return hits, 0
    pages = scan["tail"]
    terms = []
    for p in pages:
        lines = [l.strip() for l in p["text"].splitlines() if l.strip()]
        il = [l for l in lines if IDXLINE.match(l)]
        commas = sum(1 for l in il if re.search(r",\s*\d", l))
        if len(il) >= 12 and commas >= 0.5 * len(il):
            terms += [IDXLINE.match(l).group(1) for l in il]
    for t in terms:
        tn = norm(t)
        for sid, tier, rx in S.RULES:
            if tier <= 2 and rx.search(tn):
                sid = S.PSEUDO.get(sid, sid)
                hits[sid] += 1
    return hits, len(terms)

out = {}
analysis = {"pos": collections.defaultdict(list), "pos_rig": collections.defaultdict(list), "co": collections.Counter(), "both": collections.Counter()}
dens_all = []
for w in works:
    wid = w["id"]; lvl = LEVEL[wid]
    agg = {}
    book_markers = book_textpages = 0
    for i, v in enumerate(w["vols"]):
        vid = f"{wid}__{i}"
        es, pc, mode = load_entries(vid)
        scan = load_scan(vid)
        off = 0 if mode == "phys" else offset_of(scan) if mode == "printed" else None
        pages, secs, resolved = S.attribute(es, pc, multivar=(vid in MULTIVAR_VOLS or KIND[wid] == "vec"))
        ih, nterms = index_hits(scan)
        P = scan["pages"] if scan else []
        text_ok = bool(P) and statistics.median([p[0] for p in P] or [0]) > 400
        if text_ok:
            for p in P:
                if p[0] > 300: book_textpages += 1; book_markers += p[1] + p[2] + 0.5 * p[3]
        # consensus positions (first appearance) + chapter co-occurrence
        valid = [e for e in es if e["page"] >= 0]
        if len(valid) >= 8 and len(w["vols"]) == 1:
            first, lastp = min(e["page"] for e in valid), max(e["page"] for e in valid)
            span = max(1, lastp - first)
            seen = {}
            for e, tops in zip([e for e in es if e.get("page") is not None], resolved):
                if e["page"] < 0 or not tops or tops[0] in ("_back", "_pre"): continue
                for t in tops:
                    seen.setdefault(t, (e["page"] - first) / span)
            for t, pos in seen.items():
                analysis["pos"][t].append(pos)
                if lvl >= 2.5: analysis["pos_rig"][t].append(pos)
            # chapters: top-level groups
            chap, groups = None, []
            for e, tops in zip([e for e in es if e.get("page") is not None], resolved):
                if e["level"] == 0: chap = set(); groups.append(chap)
                if chap is not None and tops and tops[0] not in ("_back", "_pre"): chap.update(tops)
            present = set(seen)
            for a in present:
                for b in present:
                    if a < b:
                        analysis["both"][(a, b)] += 1
                        if any(a in g and b in g for g in groups): analysis["co"][(a, b)] += 1
        for e, tops in zip([e for e in es if e.get("page") is not None], resolved):
            if e["page"] < 0 or not tops or tops[0] in ("_back", "_pre"): continue
            for t in tops:
                if t in S.SUB_CAT:
                    key = i * 100000 + e["page"]
                    fw = analysis.setdefault("first", {}).setdefault(wid, {})
                    if t not in fw or key < fw[t]: fw[t] = key
        for t in set(pages) | set(ih):
            if t not in S.SUB_CAT: continue
            a = agg.setdefault(t, {"pages": 0.0, "secs": [], "idx": 0, "mk": 0.0, "tp": 0})
            a["pages"] += pages.get(t, 0)
            a["idx"] += ih.get(t, 0)
            for (title, p0, p1, lv) in secs.get(t, []):
                pdf0 = (p0 + off + 1) if (off is not None and p0 >= 0) else None
                pdf1 = (p1 + off + 1) if (off is not None and p1 >= 0) else None
                a["secs"].append([v["label"], title, pdf0, pdf1, p0 if mode == "printed" else None])
                if text_ok and pdf0:
                    for ph in range(pdf0 - 1, min(len(P), pdf1)):
                        if P[ph][0] > 300:
                            a["tp"] += 1; a["mk"] += P[ph][1] + P[ph][2] + 0.5 * P[ph][3]
    for t, a in agg.items():
        if a["tp"] >= 2:
            a["dens"] = a["mk"] / a["tp"]; dens_all.append(a["dens"])
    out[wid] = {"agg": agg, "level": lvl, "book_dens": (book_markers / book_textpages) if book_textpages > 50 else None}

# rigor percentiles
dens_sorted = sorted(dens_all)
def pct(x):
    import bisect
    return bisect.bisect_left(dens_sorted, x) / max(1, len(dens_sorted))
LVL_R = {1: 1.0, 1.5: 1.6, 2: 2.4, 2.5: 3.0, 3: 3.5, 3.5: 4.0, 4: 4.4}
cover = {}
for wid, o in out.items():
    c = {}
    for t, a in o["agg"].items():
        pages, nsec, idx = a["pages"], len(a["secs"]), a["idx"]
        if pages <= 0 and nsec == 0 and idx == 0: continue
        D = round(min(5, math.log2(1 + pages) * 0.95), 2) if pages > 0 else (0.5 if (idx or nsec) else 0)
        B = round(min(5, math.log2(1 + nsec + 0.5 * idx) * 1.7), 2)
        if "dens" in a:
            R = round(0.75 * 5 * pct(a["dens"]) + 0.25 * LVL_R[o["level"]], 2); est = 0
        else:
            R = LVL_R[o["level"]]; est = 1
        secs = sorted(a["secs"], key=lambda s: (s[0], s[2] or 0))
        # keep the 4 longest sections for display
        secs = sorted(secs, key=lambda s: -((s[3] or 0) - (s[2] or 0)))[:4]
        secs.sort(key=lambda s: (s[0], s[2] or 0))
        c[t] = [D, B, R, round(pages), nsec, idx, est, secs, (round(a["dens"], 2) if "dens" in a else None)]
    cover[wid] = c

# ---- consensus order + clustering report
pos = {t: round(statistics.median(v), 3) for t, v in analysis["pos_rig"].items() if len(v) >= 5}
pos_all = {t: round(statistics.median(v), 3) for t, v in analysis["pos"].items() if len(v) >= 5}
sim = {}
for (a, b), n in analysis["both"].items():
    if n >= 6: sim[(a, b)] = analysis["co"][(a, b)] / n
json.dump({"cover": cover, "pos_rig": pos, "pos_all": pos_all, "nbooks": {t: len(v) for t, v in analysis["pos"].items()},
           "sim": {f"{a}|{b}": round(v, 3) for (a, b), v in sim.items()}, "first": analysis.get("first", {}), "level": LEVEL}, open(os.path.join(SP, "sub_raw.json"), "w"), ensure_ascii=False)
print("works", len(cover), "pairs", sum(len(c) for c in cover.values()), "dens samples", len(dens_all))
print("subs with rigorous-order data:", len(pos))
