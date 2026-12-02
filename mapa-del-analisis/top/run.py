"""Extract TOC + front text (tocx) for algebraic-topology candidates; full text (pagetext) for goal books."""
import glob, os, json, subprocess, unicodedata, sys
from concurrent.futures import ThreadPoolExecutor
SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAT = os.environ.get("BOOKS_DIR") or next(iter(glob.glob(os.path.expanduser("~/Library/CloudStorage/GoogleDrive-*/Other computers/My PC/books/matematica"))), "")
N = lambda x: unicodedata.normalize("NFC", x)
files = sorted(os.listdir(MAT))
T = {
 "hatcher": "Algebraic topology by Allen Hatcher", "lee_tm": "GTM202.Introduction.to.Topological.Manifolds", "lee_tm_b": "Introduction to Topological Manifolds (John Lee)",
 "munkres": "Topology (James Munkres)", "fulton": "Algebraic Topology A First Course (William Fulton)", "kosniowski": "A First Course in Algebraic Topology (Czes Kosniowski)",
 "kosniowski_es": "Topologia-Algebraica-Kosniowski", "rotman_at": "An introduction to algebraic topology (Joseph J. Rotman)", "tomdieck": "Algebraic Topology (EMS Textbooks in Mathematics) by Tammo tom Dieck",
 "munkres_eat": "Elements of Algebraic Topology - 2nd editon", "munkres_eat_b": "Elements of algebraic topology (Munkres, James R)", "kammeyer": "Introduction to Algebraic Topology (Holger Kammeyer)",
 "miller": "Lectures On Algebraic Topology (Haynes Miller)", "bradley": "Topology A Categorical Approach", "richter_cat": "From Categories to Homotopy Theory (Birgit Richter)",
 "agp": "Topología Algebraica. Un enfoque homotópico", "macho": "Topología Algebraica by Marta Macho Stadler", "prieto_tb": "Topología basica - prieto",
 "manetti": "Topology (Marco Manetti)", "lawson": "Topology A Geometric Approach (Terry Lawson)", "mccleary": "A First Course in Topology. (John McCleary)",
 "laures": "A Basic Course in Topology (Gerd Laures", "crossley": "Essential Topology", "sutherland": "Introduction to Metric and Topological Spaces (Wilson A Sutherland)",
 "prasolov": "Elements of Homology Theory (V. V. Prasolov)", "switzer": "Algebraic Topology — Homotopy and Homology", "spanier": "Algebraic Topology (Edwin H. Spanier)",
 "maclane_h": "Homology (Classics in Mathematics) (Saunders Mac Lane)", "lee_sm": "Introduction to Smooth Manifolds (John M. Lee)", "jänich": "Topology (Jänich, Klaus)",
 "knudson": "Algebraic Topology A Toolkit (Kevin P. Knudson)", "wallace": "Algebraic Topology Homology and Cohomology (Andrew H. Wallace)", "shastri_at": "Basic Algebraic Topology by Shastri",
 "ault": "Understanding Topology A Practical Introduction by Shaun V. Ault", "adhikari3": "Basic Topology 3 Algebraic Topology",
}
res = {}
for k, sub in T.items():
    m = [f for f in files if N(sub) in N(f)]
    res[k] = os.path.join(MAT, m[0]) if len(m) >= 1 else None
    if len(m) != 1: print("!!", k, len(m), m[:3])
json.dump(res, open(os.path.join(SP, "top", "files.json"), "w"), ensure_ascii=False, indent=1)
FULL = set(sys.argv[1:])
def run(item):
    k, p = item
    if not p: return k + " missing"
    out = []
    o1 = os.path.join(SP, "top", "toc", k + ".json")
    if not os.path.exists(o1):
        r = subprocess.run([os.path.join(SP, "tools", "tocx"), p, o1], capture_output=True, text=True, timeout=1800); out.append(r.stdout.strip()[:120] or r.stderr.strip()[:120])
    if k in FULL:
        o2 = os.path.join(SP, "top", "text", k + ".json")
        if not os.path.exists(o2):
            r = subprocess.run([os.path.join(SP, "tools", "pagetext"), p, o2], capture_output=True, text=True, timeout=1800); out.append("text " + r.stdout.strip()[:60])
    return k + " " + " | ".join(out)
with ThreadPoolExecutor(4) as ex:
    for line in ex.map(run, res.items()): print(line, flush=True)
print("DONE")
