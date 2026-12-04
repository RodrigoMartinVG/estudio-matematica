"""Weights of cross-route references: w = "fuerte" | "puntual" | "opt" on every `ext` (goal tramos) and `pre_ext` (units).

    python3 progtool/pesos.py proponer propuesta.json     # every reference without w, with its clause and the proposed weight
    python3 progtool/pesos.py aplicar decisiones.json     # write the weights into progtool/programs/*.json

- fuerte: the tramo uses a body of material from that unit or tramo in a sustained way (a theory, several chained
  notions, or the unit is the tramo's first pass).
- puntual: it uses one or two results or notions that can be taken as a black box or read on their own, even basic ones.
- opt: only exercises, starred or optional sections, or a comparison use it.

A proposal comes from progtool/pesos_heuristica.py (version 3). Decisions are a list of
{"route", "row", "idx", "w"} for goal tramos (idx = position in the row's ext) or {"route", "unit", "idx", "w"} for
units (pre_ext). A reference that already has w keeps it unless a decision names it.
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROG = os.path.join(ROOT, "progtool", "programs")
W = ("fuerte", "puntual", "opt")


def specs():
    for f in sorted(glob.glob(os.path.join(PROG, "*.json"))):
        if os.path.basename(f).startswith("_"): continue
        s = json.load(open(f))
        if s.get("id") != "tema-nuevo": yield f, s


def propose():
    sys.path.insert(0, os.path.join(ROOT, "progtool"))
    import pesos_heuristica as H
    have = {}
    for _, s in specs():
        for r in (s.get("next") or {}).get("rows", []):
            for i, e in enumerate(r.get("ext", [])): have[(s["id"], r["num"], i)] = e.get("w")
    out, pos = [], {}
    for rec in H.all_ext3():
        k = (rec["route"], rec["row"]); i = pos.get(k, 0); pos[k] = i + 1
        if have.get((rec["route"], rec["row"], i)): continue
        out.append({"route": rec["route"], "row": rec["row"], "idx": i, "target": rec["e"], "w": rec["w3"],
                    "why": rec["why3"], "clause": rec.get("clause3") or rec.get("clause", "")})
    for _, s in specs():
        for u in s["units"]:
            for i, e in enumerate(u.get("pre_ext", [])):
                if not e.get("w"):
                    out.append({"route": s["id"], "unit": u["n"], "idx": i, "target": e, "w": "fuerte",
                                "why": "requisito de una unidad (sin texto del que sacar un peso)", "clause": ""})
    return out


def apply(decisions):
    by_row = {(d["route"], d["row"], d["idx"]): d["w"] for d in decisions if "row" in d}
    by_unit = {(d["route"], d["unit"], d["idx"]): d["w"] for d in decisions if "unit" in d}
    bad = [d for d in decisions if d.get("w") not in W]
    if bad: sys.exit(f"pesos inválidos: {bad[:3]}")
    n = 0
    for f, s in specs():
        changed = False
        for r in (s.get("next") or {}).get("rows", []):
            for i, e in enumerate(r.get("ext", [])):
                w = by_row.get((s["id"], r["num"], i))
                if w and e.get("w") != w: e["w"] = w; changed = True; n += 1
        for u in s["units"]:
            for i, e in enumerate(u.get("pre_ext", [])):
                w = by_unit.get((s["id"], u["n"], i))
                if w and e.get("w") != w: e["w"] = w; changed = True; n += 1
        if changed: json.dump(s, open(f, "w"), ensure_ascii=False, indent=1)
    return n


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("proponer", "aplicar"): sys.exit(__doc__)
    if sys.argv[1] == "proponer":
        p = propose(); json.dump(p, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
        import collections
        print(len(p), "referencias sin peso:", dict(collections.Counter(x["w"] for x in p)))
    else:
        print(apply(json.load(open(sys.argv[2]))), "pesos escritos")
