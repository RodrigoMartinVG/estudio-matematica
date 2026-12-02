"""Extract TOC + front text (tocx) for algebra / algebraic-geometry candidates; full text (pagetext) for goal books."""
import glob, os, json, subprocess, unicodedata, sys
from concurrent.futures import ThreadPoolExecutor
SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAT = os.environ.get("BOOKS_DIR") or next(iter(glob.glob(os.path.expanduser("~/Library/CloudStorage/GoogleDrive-*/Other computers/My PC/books/matematica"))), "")
N = lambda x: unicodedata.normalize("NFC", x)
files = sorted(os.listdir(MAT))
T = {
 "vakil": "The rising sea Foundations of Algebraic Geometry (Ravi Vakil)",
 "bag1": "Basic Algebraic Geometry 1 Varieties in Projective Space Third Edition",
 "bag1_b": "Basic Algebraic Geometry 1 Varieties in Projective Space by Igor R. Shafarevich (auth.)",
 "bag2": "Basic Algebraic Geometry 2  (Shafarevich, Igor R)",
 "bag2_b": "Basic Algebraic Geometry 2 Schemes and Complex Manifolds by Igor R. Shafarevich (auth.)",
 "aluffi0": "Algebra Chapter 0 (2nd printing) by Paolo Aluffi", "aluffi_nu": "Algebra Notes from the Underground",
 "artin_a": "Algebra (Michael Artin)", "artin_b": "Algebra by Michael Artin", "artin2": "Algebra, Second Edition by Michael Artin",
 "am": "Introduction To Commutative Algebra (Michael F. Atiyah", "ferretti": "Commutative Algebra (Andrea Ferretti)",
 "rowen_c": "Graduate Algebra Commutative View (Louis Halle Rowen)", "matsumura": "Commutative Algebra, Second Edition (Hideyuki Matsumura)",
 "simis": "Commutative Algebra (Aron Simis)", "gamboa": "Anillos y cuerpos conmutativos",
 "reid": "Undergraduate Algebraic Geometry (Miles Reid)", "hulek": "Elementary Algebraic Geometry (Klaus Hulek)",
 "cox_iva": "Ideals, Varieties, and Algorithms", "kunz": "Introduction to Commutative Algebra and Algebraic Geometry (Ernst Kunz)",
 "bosch": "Algebraic Geometry and Commutative Algebra (Siegfried Bosch)", "hassett": "Introduction to algebraic geometry (Brendan Hassett)",
 "cutkosky": "Introduction to Algebraic Geometry by Steven Dale Cutkosky", "gw1": "Algebraic Geometry I Schemes", "garrity": "Algebraic Geometry A Problem Solving Approach",
 "kriz": "Introduction to Algebraic Geometry (Igor Kriz", "ueno": "Algebraic Geometry Vol. I. + II. + III. (Kenji Ueno)",
 "casas": "Analytic Projective Geometry by Eduardo Casas-Alvero", "richter": "Perspectives on Projective Geometry", "fortuna": "Projective Geometry Solved Problems",
 "coxeter_pg": "Projective Geometry, 2nd Edition by H.S.M. Coxeter", "casse": "Projective geometry an introduction by Rey Casse", "gomez_pg": "Introducción a la Geometría Proyectiva",
 "castellet": "Álgebra lineal y geometría (MANUEL CASTELLET", "roman_ala": "Advanced Linear Algebra (Steven Roman)", "roman_gtm": "GTM 135 Advanced linear algebra by Roman S.",
 "rojo1": "Algebra I 18ed (Armando Rojo)", "rojo2": "Algebra II 13ed. (Armando Rojo)",
 "shaf_la": "Linear Algebra and Geometry (Igor R. Shafarevich, Alexey O. Remizov)", "kostrikin": "Linear Algebra and Geometry (A. I. Kostrikin",
 "hk": "Linear Algebra (Kenneth Hoffman, Ray Kunze)", "dummit": "Abstract Algebra, 3rd Edition by David S. Dummit",
 "roman_field": "Field Theory (Steven Roman)", "gentile": "Estructuras Algebraicas I OEA 3", "stewart_galois": "Galois Theory (Ian Stewart)",
}
res = {}
for k, sub in T.items():
    m = [f for f in files if N(sub) in N(f)]
    res[k] = os.path.join(MAT, m[0]) if len(m) >= 1 else None
    if len(m) != 1: print("!!", k, len(m), m[:3])
json.dump(res, open(os.path.join(SP, "alg", "files.json"), "w"), ensure_ascii=False, indent=1)
FULL = set(sys.argv[1:])
def run(item):
    k, p = item
    if not p: return k + " missing"
    out = []
    o1 = os.path.join(SP, "alg", "toc", k + ".json")
    if not os.path.exists(o1):
        r = subprocess.run([os.path.join(SP, "tools", "tocx"), p, o1], capture_output=True, text=True, timeout=1800); out.append(r.stdout.strip()[:120] or r.stderr.strip()[:120])
    if k in FULL:
        o2 = os.path.join(SP, "alg", "text", k + ".json")
        if not os.path.exists(o2):
            r = subprocess.run([os.path.join(SP, "tools", "pagetext"), p, o2], capture_output=True, text=True, timeout=1800); out.append("text " + r.stdout.strip()[:60])
    return k + " " + " | ".join(out)
with ThreadPoolExecutor(4) as ex:
    for line in ex.map(run, res.items()): print(line, flush=True)
print("DONE")
