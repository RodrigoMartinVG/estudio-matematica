"""Run tocx over every resolved volume (4 in parallel). Writes toc/<work>__<n>.json and a log line per volume."""
import os, json, subprocess, sys, zipfile, re, html
from concurrent.futures import ThreadPoolExecutor

SP = os.path.dirname(os.path.abspath(__file__))
TOCX = os.path.join(SP, "tools", "tocx")
OUT = os.path.join(SP, "toc")
os.makedirs(OUT, exist_ok=True)
works = json.load(open(os.path.join(SP, "works_resolved.json")))

jobs = []
for w in works:
    for i, v in enumerate(w["vols"]):
        jobs.append((w["id"], i, v))

def epub_toc(path, out):
    entries = []
    with zipfile.ZipFile(path) as z:
        ncx = [n for n in z.namelist() if n.endswith(".ncx")]
        if ncx:
            x = z.read(ncx[0]).decode("utf-8", "ignore")
            depth = 0
            for tok in re.finditer(r"<navPoint\b|</navPoint>|<text>(.*?)</text>", x, re.S):
                t = tok.group(0)
                if t.startswith("<navPoint"): depth += 1
                elif t == "</navPoint>": depth -= 1
                else: entries.append({"level": depth - 1, "title": html.unescape(tok.group(1)).strip(), "page": -1})
    json.dump({"pageCount": 0, "outline": entries, "textPages": [], "textChars": 0, "ocrPages": [], "error": None}, open(out, "w"), ensure_ascii=False)
    return f"epub outline={len(entries)}"

def run(job):
    wid, i, v = job
    out = os.path.join(OUT, f"{wid}__{i}.json")
    if os.path.exists(out):
        return f"{wid}__{i} cached"
    try:
        if v["path"].lower().endswith(".epub"):
            msg = epub_toc(v["path"], out)
        else:
            r = subprocess.run([TOCX, v["path"], out], capture_output=True, text=True, timeout=900)
            msg = (r.stdout.strip() or r.stderr.strip()[:200])
    except Exception as e:
        msg = f"ERROR {e}"
    return f"{wid}__{i} {msg}"

with ThreadPoolExecutor(4) as ex:
    for line in ex.map(run, jobs):
        print(line, flush=True)
print("DONE", len(jobs))
