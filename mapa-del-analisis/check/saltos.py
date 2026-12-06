"""Jumps of exigencia (run after build_programs.py, which computes `arranque` and `saltos`).

How each route starts: no route goes straight into its goal when that is a jump. A route that enters directly by the
goal (`arranque.directo`) is fine when what it asks are whole goals of other routes (level `examen`, as Simpléctica
after Lee) or when its goal starts at the licenciatura (first goal tramo of stage G). It needs a bridge unit first when:
- its goal starts with a dense book (`rampa` densa), or
- it goes from topics of the licenciatura (level `libre` or `carrera`) to a goal tramo of stage P1 or P2.

Inside a route, a jump of two levels of exigencia (`saltos`: dense tramos reached only through units read in guided
books, consecutive tramos of one book forming one jump) needs, in its first tramo, a reading at the side (`lado`) in a
guided or standard book; every reading at the side has to resolve to pages of a registered book."""
import json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
programs = json.load(open(os.path.join(HERE, ".build", "programs.json")))["rutas"]
bad, directo, saltos = [], [], 0
for p in programs:
    rows = {r["num"]: r for r in p.get("tramos", [])}
    by_id = {r["id"]: r for r in p.get("tramos", [])}
    a = p.get("arranque")
    if a and a.get("directo"):
        first = by_id[next(s["k"][2:] for s in p["pasos"] if s["k"].startswith("t:"))]
        directo.append(p["id"])
        if a.get("rampa") == "densa":
            bad.append(f"{p['id']}: entra directo a una meta densa ({first['num']}); necesita una unidad puente antes")
        elif a.get("nivel") in ("libre", "carrera") and first.get("etapa") != "G":
            bad.append(f"{p['id']}: pasa de temas de la carrera a la meta ({first['num']}, etapa {first.get('etapa')}) sin ningún puente")
    for r in rows.values():
        for x in r.get("lado", []):
            if not x.get("a"):
                bad.append(f"{p['id']} {r['num']}: la lectura al lado «{x.get('label', '')[:40]}» no tiene páginas")
    for j in p.get("saltos", []):
        saltos += 1
        first = rows[j["rows"][0]]
        if not any(x.get("exigencia") in ("guiada", "estandar") and x.get("a") for x in first.get("lado", [])):
            bad.append(f"{p['id']} {first['num']}: salto hacia {j['bname'].split(',')[0]}, un libro denso, sin lectura al lado guiada o estándar (`lado`)")
print("\n".join(bad) if bad else "sin problemas")
print(f"rutas que entran directo por la meta: {len(directo)} ({', '.join(directo)}); "
      f"saltos de exigencia dentro de una ruta: {saltos}; problemas {len(bad)}")
sys.exit(1 if bad else 0)
