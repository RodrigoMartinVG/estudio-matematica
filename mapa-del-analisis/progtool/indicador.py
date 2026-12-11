"""Indicador de verificación: cuánto de cada etapa se puede comprobar al estudiar solo. Solo informa, no bloquea nada
(por eso vive en progtool/ y no en check/, donde todo tiene que dar 0). Sale del análisis de los informes de madurez
(§2.1, V7) y del anexo A del informe «Madurez matemática y verificación».

Por etapa (lecturas de la base y de las rutas; tramos de las metas en G, P1 y P2) cuenta:
- las horas de las piezas que tienen algún canal para comprobar lo resuelto: un libro con soluciones en su lectura
  principal, un complemento, una alternativa o una lectura al lado (con el `soluciones` de cada referencia, que pisa el
  del libro), o un problema de examen con solución (`sol`) o con «dónde se prueba» (`ref`);
- los problemas de examen distintos (por `url` y `t`), cuántos tienen `sol` y cuántos `ref`;
- en los tramos, cuántos dicen qué ejercicios hacer (`ej`).
Y, para las materias de calificación, si su camino tiene al menos una tarea de contraejemplo en «Al terminar deberías poder»
(una búsqueda por palabras; conviene revisar a mano las que no aparecen).

    python3 progtool/build_programs.py && python3 progtool/indicador.py
"""
import json, os, re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, ".build", "programs.json")))
LEC = D["lecturas"] if isinstance(D["lecturas"], dict) else {x["id"]: x for x in D["lecturas"]}
TRAMOS = {t["id"]: t for r in D["rutas"] + D.get("sin_ruta", []) for t in r["tramos"]}  # also the books without a route
CON_SOL = ("completas", "seleccionadas")
CONTRA = re.compile(r"contraejemplo|\bno (es|son|tiene|cumple|converge|preserva|basta|alcanza|vale|se cumple|normal)\b|"
                    r"falla|excluye|hace falta|qué hipótesis|sin la hipótesis", re.I)


def refs_con_sol(p, campos):
    return any(isinstance(x, dict) and x.get("soluciones") in CON_SOL for c in campos for x in (p.get(c) or []))


def problemas(p):
    return [c for c in (p.get("control") or []) if isinstance(c, dict)]


agg, vistos = defaultdict(Counter), defaultdict(set)


def sumar(etapa, p, libro_con_sol):
    a, ps = agg[etapa], problemas(p)
    a["piezas"] += 1; a["horas"] += p.get("horas") or 0
    for c in ps:
        k = (c.get("url"), c.get("t"))
        if k in vistos[etapa]: continue
        vistos[etapa].add(k); a["problemas"] += 1; a["sol"] += bool(c.get("sol")); a["ref"] += bool(c.get("ref"))
    if libro_con_sol or any(c.get("sol") or c.get("ref") for c in ps): a["horas_canal"] += p.get("horas") or 0
    if "ej" in p or etapa != "Lecturas": a["con_ej"] += bool(p.get("ej"))


for p in LEC.values():
    sumar("Lecturas", p, refs_con_sol(p, ("main", "comp", "alt")))
for t in TRAMOS.values():
    sumar("Tramos " + (t.get("etapa") or "?"), t, t.get("soluciones") in CON_SOL or refs_con_sol(t, ("lado",)))

print("Etapa        piezas   horas  con canal  problemas  con sol  con ref  con ejercicios")
for k in ["Lecturas"] + sorted(x for x in agg if x != "Lecturas"):
    a = agg[k]; h = a["horas"] or 1
    print(f"{k:11s} {a['piezas']:6d} {a['horas']:7.0f}  {100 * a['horas_canal'] / h:7.1f} %  {a['problemas']:9d}  {a['sol']:7d}"
          f"  {a['ref']:7d}  {a['con_ej']:5d} de {a['piezas']}")

print("\nMaterias de calificación sin tarea de contraejemplo en su camino (búsqueda por palabras):")
faltan = []
for m in D["materias"]:
    if m.get("nivel") != "calificacion": continue
    piezas = [e["k"] if isinstance(e, dict) else e for e in m.get("camino", [])]
    textos = [x for k in piezas for x in ((LEC.get(k[2:]) if k.startswith("l:") else TRAMOS.get(k[2:])) or {}).get("aprender", [])]
    if not any(CONTRA.search(x) for x in textos): faltan.append(m["t"])
print("  " + (", ".join(faltan) if faltan else "ninguna"))
