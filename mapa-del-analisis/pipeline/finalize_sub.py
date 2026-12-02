"""Assemble site/sub.json: consensus category order + didactic subtopic order + per-work coverage."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subtopics as S
SP = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(SP, "sub_raw.json")))
order = json.load(open(os.path.join(SP, "order.json")))
DIDACTIC = {
 "reales": ["axiomas", "supremo", "arquimediana", "desigualdades", "decimales", "construccion", "complejos"],
 "continuidad": ["lim_func", "continuas", "tvi", "weierstrass_ext", "unif_cont", "monot_inv"],
 "derivada": ["derivada_def", "tvm", "lhopital", "taylor", "extremos1", "aplic_deriv", "exp_log", "trig", "hiperbolicas"],
 "integral": ["darboux", "integrabilidad", "prop_int", "tfc", "tecnicas", "aplic_int", "numerica"],
 "topologia": ["metricos", "abiertos", "acumulacion", "compactos", "conexos", "completos", "contraccion", "cont_met", "cantor_baire"],
 "difrn": ["vectores", "curvas", "lim_cont_rn", "parciales", "diferencial", "taylor_rn", "extremos_rn", "inversa", "implicita", "subvariedades"],
 "vectorial": ["campos", "int_linea", "green", "int_superficie", "stokes", "gauss", "multilineal", "formas", "variedades", "stokes_gen"],
 "edo": ["edo_exist", "edo_metodos"],
 "comp": ["compleja", "variaciones"],
}
cats = []
for c in order["order"]:
    cats.append({"id": c["id"], "name": c["name"], "subs": DIDACTIC.get(c["id"], c["subs"])})
name = {s[0]: s[1] for s in S.SUBS}
cover = raw["cover"]
nb = {t: sum(1 for w in cover.values() if t in w and (w[t][0] >= 1)) for t in S.SUB_IDS}
out = {"cats": cats, "subs": {t: {"name": name[t], "n": nb[t]} for t in S.SUB_IDS}, "cover": cover,
       "pairs": order["pairs"], "nbooks": order["nbooks"]}
json.dump(out, open(os.path.join(SP, "site", "sub.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print("sub.json", os.path.getsize(os.path.join(SP, "site", "sub.json")) // 1024, "KB")
