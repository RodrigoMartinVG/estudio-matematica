"""OCR the first 25 and last 20 pages of scanned volumes (no text layer, no outline)."""
import os, json, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topics import outline_is_junk
from concurrent.futures import ThreadPoolExecutor

SP = os.path.dirname(os.path.abspath(__file__))
TOCX = os.path.join(SP, "tools", "tocx")
works = {w["id"]: w for w in json.load(open(os.path.join(SP, "works_resolved.json")))}
jobs = []
for fn in sorted(os.listdir(os.path.join(SP, "toc"))):
    if not fn.endswith(".json") or "__ocr" in fn or "__heads" in fn: continue
    d = json.load(open(os.path.join(SP, "toc", fn)))
    if outline_is_junk(d["outline"], d["pageCount"]) and d["textChars"] < 2000 and d["pageCount"] > 0:
        wid, i = fn[:-5].rsplit("__", 1)
        path = works[wid]["vols"][int(i)]["path"]
        n = d["pageCount"]
        jobs.append((fn[:-5] + "__ocrA", path, 0, min(24, n - 1)))
        jobs.append((fn[:-5] + "__ocrB", path, max(25, n - 20), n - 1))

def run(j):
    name, path, a, b = j
    out = os.path.join(SP, "toc", name + ".json")
    if os.path.exists(out): return name + " cached"
    if a > b: return name + " skip"
    r = subprocess.run([TOCX, path, out, "ocr", str(a), str(b)], capture_output=True, text=True, timeout=1800)
    return name + " " + (r.stdout.strip() or r.stderr.strip()[:200])

print(len(jobs), "jobs", flush=True)
with ThreadPoolExecutor(3) as ex:
    for line in ex.map(run, jobs):
        print(line, flush=True)
print("DONE")
