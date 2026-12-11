"""Every goal tramo, of a route or of a book without a route (progtool/tramos/<libro>.json), has a stage, `etapa`: G
(last years of a licenciatura), P1 (first year of graduate school, what qualifying exams cover) or P2 (specialization).
Within one book the stage never goes down: goal books are read in order."""
import sys
sys.path.insert(0, "progtool")
from catalogo import goal_specs

E = ["G", "P1", "P2"]
bad, count = [], {e: 0 for e in E}
for pid, nx in goal_specs():
    if not nx or pid == "tema-nuevo": continue
    last = {}
    for r in nx.get("rows", []):
        e, bk = r.get("etapa"), r.get("book", nx.get("book"))
        if e not in E: bad.append(f"{pid} {r['num']}: etapa inválida o ausente ({e})"); continue
        count[e] += 1
        if bk in last and E.index(e) < E.index(last[bk][0]):
            bad.append(f"{pid} {r['num']}: etapa {e} después de {last[bk][1]} ({last[bk][0]}) en el mismo libro")
        last[bk] = (e, r["num"])
print("\n".join(bad) if bad else "sin problemas")
print(f"tramos: {sum(count.values())} ({', '.join(f'{k}: {v}' for k, v in count.items())}); problemas {len(bad)}")
raise SystemExit(1 if bad else 0)
