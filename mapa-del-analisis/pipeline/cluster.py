"""Average-linkage clustering of subtopics by chapter co-occurrence; print clusters and consensus order."""
import json, os, sys, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subtopics as S
SP = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(SP, "sub_raw.json")))
sim = {tuple(k.split("|")): v for k, v in d["sim"].items()}
pos = d["pos_rig"]
ids = [s for s in S.SUB_IDS if s in pos]
def s_(a, b):
    if a == b: return 1
    return sim.get((a, b), sim.get((b, a), 0.0))
clusters = [[i] for i in ids]
def link(A, B): return statistics.mean(s_(a, b) for a in A for b in B)
target = int(sys.argv[1]) if len(sys.argv) > 1 else 16
while len(clusters) > target:
    best, bi, bj = -1, 0, 0
    for i in range(len(clusters)):
        for j in range(i + 1, len(clusters)):
            l = link(clusters[i], clusters[j])
            if l > best: best, bi, bj = l, i, j
    clusters[bi] += clusters[bj]; del clusters[bj]
clusters.sort(key=lambda c: statistics.median(pos[x] for x in c))
name = {s[0]: s[1] for s in S.SUBS}
for c in clusters:
    c.sort(key=lambda x: pos[x])
    coh = link(c, c) if len(c) > 1 else 1
    print(f"[pos {statistics.median(pos[x] for x in c):.2f} | cohesión {coh:.2f}] " + " · ".join(f"{name[x]} ({S.SUB_CAT[x]},{pos[x]:.2f})" for x in c))
