"""How each route starts (run after build_programs.py, which computes `arranque`): no route goes straight into its goal
when that is a jump. A route that enters directly by the goal (`arranque.directo`) is fine when what it asks are whole
goals of other routes (level `examen`, as Simpléctica after Lee) or when its goal starts at the licenciatura (first
goal tramo of stage G). It needs a bridge unit first when:
- its goal starts with a dense book (`rampa` densa), or
- it goes from topics of the licenciatura (level `libre` or `carrera`) to a goal tramo of stage P1 or P2.
Pending: a reading at the side in every jump of two levels of exigencia inside a route (HOJA-DE-RUTA, phase 3)."""
import json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
programs = json.load(open(os.path.join(HERE, "site", "programs.json")))["programs"]
bad, directo = [], []
for p in programs:
    a = p.get("arranque")
    if not a or not a.get("directo"): continue
    st = next(s for s in p["route"] if s["t"] == "goal")
    first = p["next"]["rows"][st["rows"][0]]
    directo.append(p["id"])
    if a.get("rampa") == "densa":
        bad.append(f"{p['id']}: entra directo a una meta densa ({first['num']}); necesita una unidad puente antes")
    elif a.get("nivel") in ("libre", "carrera") and first.get("etapa") != "G":
        bad.append(f"{p['id']}: pasa de temas de la carrera a la meta ({first['num']}, etapa {first.get('etapa')}) sin ningún puente")
print("\n".join(bad) if bad else "sin problemas")
print(f"rutas que entran directo por la meta: {len(directo)} ({', '.join(directo)}); problemas {len(bad)}")
sys.exit(1 if bad else 0)
