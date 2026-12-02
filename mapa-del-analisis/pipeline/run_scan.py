"""Run the full-text scanner on every PDF volume (4 in parallel)."""
import os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
SP = os.path.dirname(os.path.abspath(__file__))
works = json.load(open(os.path.join(SP, "works_resolved.json")))
jobs = [(f"{w['id']}__{i}", v["path"]) for w in works for i, v in enumerate(w["vols"]) if v["path"].lower().endswith(".pdf")]
def run(j):
    vid, path = j
    out = os.path.join(SP, "scan", vid + ".json")
    if os.path.exists(out): return vid + " cached"
    r = subprocess.run([os.path.join(SP, "tools", "scan"), path, out], capture_output=True, text=True, timeout=3600)
    return vid + " " + (r.stdout.strip() or r.stderr.strip()[-200:])
print(len(jobs), "jobs", flush=True)
with ThreadPoolExecutor(4) as ex:
    for line in ex.map(run, jobs): print(line, flush=True)
print("DONE")
