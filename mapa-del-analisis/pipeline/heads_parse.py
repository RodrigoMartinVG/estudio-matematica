"""Reconstruct a TOC from running page headers (Chapter N Title / §N.M Title)."""
import json, re, sys, os, difflib
SP = os.path.dirname(os.path.abspath(__file__))
vid = sys.argv[1]
heads = json.load(open(os.path.join(SP, "toc", vid + "__heads.json")))
entries, seen = [], set()
key = lambda s: re.sub(r"[^a-z]", "", s.lower())[:22]
for p, t in heads:
    p = int(p); line = t.split("|")[0]
    m = re.search(r"Chapter\s+\S+\s+([A-Z][A-Za-z ,'\-:]+)", line)
    if m:
        title = m.group(1).strip()
        k = "C" + key(title)
        prev = [e["title"] for e in entries if e["level"] == 0]
        dup = any(difflib.SequenceMatcher(None, key(title), key(x)).ratio() > 0.75 for x in prev)
        if k not in seen and len(title) > 8 and not dup and not re.match(r"(Proof|Theorem Proofs|Worked Examples|Solution|Exercises)", title) and not any(x.startswith(title) for x in prev):
            seen.add(k); entries.append({"level": 0, "title": title, "page": p})
    m = re.search(r"§\s*(\d+)\s*\.\s*'?(\d+)\s+([A-Za-z][^|]*?)\s*\d*\s*$", line)
    if m:
        title = f"{m.group(1)}.{m.group(2)} {m.group(3).strip()}"
        k = "S" + m.group(1) + "." + m.group(2)
        if k not in seen:
            seen.add(k); entries.append({"level": 1, "title": title, "page": p})
    m = re.search(r"(Worked Examples|Theorem Proofs|Exercises) for Chapter", line)
    if m:
        k = "X" + m.group(1) + str(len([e for e in entries if e["level"] == 0]))
        if k not in seen:
            seen.add(k); entries.append({"level": 1, "title": "Exercises", "page": p})
    m = re.search(r"Appendix [A-C]\s+([A-Z][A-Za-z ]+)", line)
    if m and ("A" + m.group(1)[:10]) not in seen:
        seen.add("A" + m.group(1)[:10]); entries.append({"level": 0, "title": "Appendix " + m.group(1).strip(), "page": p})
entries.sort(key=lambda e: (e["page"], e["level"]))
json.dump({"vid": vid, "found": True, "physical_pages": True, "entries": entries, "notes": "reconstruido de los encabezados de página"}, open(os.path.join(SP, "toc_parsed", vid + ".json"), "w"), ensure_ascii=False, indent=1)
print(len(entries))
for e in entries: print("  " * e["level"] + e["title"], e["page"])
