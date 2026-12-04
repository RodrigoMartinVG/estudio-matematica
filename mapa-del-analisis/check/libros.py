"""Every book the routes use says how demanding it is and whether it has solutions, with a note that justifies it:
`exigencia` (guiada, estandar or densa) with `exigencia_nota`, and `soluciones` (completas, seleccionadas or ninguna),
in progtool/libros/<key>.json. The criteria are in DISENO-MODELO-DE-DATOS.md, section 6. A book marked `libre` (free and
legal) needs an https link and a note saying who offers it."""
import glob, json, os, re, sys
sys.path.insert(0, "progtool")
import books

EXIG, SOL = {"guiada", "estandar", "densa"}, {"completas", "seleccionadas", "ninguna"}
used = set()
for f in glob.glob("progtool/programs/*.json") + glob.glob("progtool/lecturas/*.json"):
    if os.path.basename(f).startswith("_"): continue
    used |= set(re.findall(r'"book": "([a-z0-9_]+)"', open(f).read()))
bad, count = [], {"exigencia": {}, "soluciones": {}}
for k in sorted(used & set(books.BOOKS)):
    d = json.load(open(os.path.join(books.LIB, k + ".json")))
    e, s = d.get("exigencia"), d.get("soluciones")
    if e not in EXIG: bad.append(f"{k}: exigencia inválida o ausente ({e})")
    elif not (d.get("exigencia_nota") or "").strip(): bad.append(f"{k}: falta exigencia_nota")
    if s not in SOL: bad.append(f"{k}: soluciones inválidas o ausentes ({s})")
    lib = d.get("libre")
    if lib is not None and not (isinstance(lib, dict) and str(lib.get("url", "")).startswith("https://") and (lib.get("nota") or "").strip()):
        bad.append(f"{k}: «libre» tiene que tener un enlace https y una nota")
    count["exigencia"][e] = count["exigencia"].get(e, 0) + 1; count["soluciones"][s] = count["soluciones"].get(s, 0) + 1
print("\n".join(bad[:40]) + ("\n…" if len(bad) > 40 else "") if bad else "sin problemas")
print(f"libros usados: {len(used & set(books.BOOKS))}; exigencia {count['exigencia']}; soluciones {count['soluciones']}; problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
