"""The destinations and the suggested plans (model v4, stage D), computed from the build of build_programs.py.

Inputs, edited by hand:
- progtool/destinos.json: the goal books, each with its entry contract, its stops (`paradas`) and, for the five that are
  the goal of no route, the pieces it reads (`objetivo`);
- progtool/planes.json: the suggested plans. Each one extends others (`extiende`, a list of {plan, hasta?}: the whole
  plan, or its steps up to the one whose `id` is `hasta`) and has its own steps (`pasos`). A step is one of:
    {"id", "d": "<book>", "desde"?, "hasta"?}  a goal book (an entry of destinos.json), whole or from/up to a piece of it;
    {"id", "d": "materia:<id>", "forma"?}      a materia, in the form the cost chooses or in the one read in book `forma`;
    {"id", "d": "examen:<bloque>", "hasta"}    a block of the exam, in «lo común» or «todo» (the rule of the exam plan);
    {"id", "en_paralelo": [parts]}             parts read alternating: the union of their pieces;
    {"id", "uno_de": [options], "elegido"?}    options of the same level; the chosen one (the first that is not of stage
                                               E by default) is the one that counts, and each one shows what it adds;
    {"id", "etapa_e": "<book>"}                a book of progtool/libros/ that waits for stage E: shown, never counted.
  A part or an option is a step without `id`. Any step can carry `t`, its name, when the book's or the materia's is not
  enough (a part of a book that is not one of its stops). `incluye` declares, by step id, what a step brings without
  completing it (materias as «materia:<id>», pieces as «l:<id>»/«t:<id>»): the coherence check (check/planes.py) allows
  a step to bring at most 15 h of anything else from outside its own pieces and what the chain already has.
  The exam plan (`grupo` «examen») has no steps: its `regla` says which programs are chosen by default and in which order
  the blocks go, and its steps are «lo común» of each block those programs evaluate (destinoDe, the page's rule).
- progtool/rutas_destino.json: where each visible text of each route goes (a destination, a plan or a materia) and the
  plan each `#ruta/<id>` leads to.

The costs are those of the page and of the rest of the generator (`aconsejado`, `plus_hours`): a step adds its minimum
and its advised cost to what the steps before it left (in each mode, what that mode gathered), each page once, with its
review apart; a materia is reached in the form the cost chooses. «Desde cero» is the whole chain; «después» is the plan's
own steps after the chain of what it extends. Outputs: site/data/destinos.json and site/data/planes.json (what the page
loads), and the same data in .build/programs.json (`destinos`, `planes`) for check/planes.py."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
GRUPOS = ("fundamentos", "tronco", "area", "entre_areas", "examen")
FAMILIAS = ("analisis", "geometria-topologia", "algebra", "numeros", "logica", "combinatoria")
UMBRAL_TRAE = 15  # hours a step may bring from outside its own pieces, its `incluye` and its chain


class Planes:
    def __init__(self, G):
        self.G, self.fail = G, G["fail"]
        self.LM, self.DEST = G["LIBROS_META"], G["DESTINOS"]
        self.MAT, self.MATERIAS, self.OPTIONS = G["MAT_BY_ID"], G["MATERIAS"], G["OPTIONS"]
        self.BOOKS, self.CERO = G["BOOKS"], G["CERO"]
        self.memo = {}
        self.owner = {}  # piece -> the first materia, in the order of the base, that has it in one of its forms
        for m in self.MATERIAS:
            for f in [m.get("camino") or []] + [a.get("piezas") or [] for a in m.get("alternativas", [])]:
                for k in f: self.owner.setdefault(k, "materia:" + m["id"])
        self.P = json.load(open(os.path.join(HERE, "planes.json")))
        self.PLANES = {p["id"]: p for p in self.P["planes"]}
        if len(self.PLANES) != len(self.P["planes"]): self.fail("planes.json: hay dos planes con el mismo id")
        self.EXAMEN = next((p for p in self.P["planes"] if p.get("grupo") == "examen"), None)
        self.RD = json.load(open(os.path.join(HERE, "rutas_destino.json")))

    # ---------- costs ----------

    def con_cero(self, R):
        return any(r == self.CERO or (r in self.OPTIONS and any(self.CERO in f for f in self.OPTIONS[r])) for r in R)

    def desde(self, R, have=frozenset(), haveA=None, prefer=frozenset(), where=""):
        """What goal R adds to `have` (minimum) and to `haveA` (advised cost), each page once: the hours, the two sets of
        pieces and the review of each mode with its hours (the page's `desdeCero` with the pages of `have` skipped)."""
        have = frozenset(have); haveA = have if haveA is None else frozenset(haveA); prefer = frozenset(prefer)
        key = (tuple(R), have, haveA, prefer)
        if key in self.memo: return self.memo[key]
        A, ph = self.G["aconsejado"], self.G["plus_hours"]
        mn, rm, ac, ra = A(list(R), set(have), set(prefer))
        if haveA != have: _, _, ac, ra = A(list(R), set(haveA), set(prefer))
        mn, ac = set(mn), set(ac)
        self.G["cerrado"](where or "un paso de un plan", list(R), mn, ac, set(have), set(haveA))
        if self.con_cero(R):
            if self.CERO not in have: mn.add(self.CERO)
            if self.CERO not in haveA: ac.add(self.CERO)
        rmK, raK = set(rm) - have, set(ra) - haveA - ac
        (pm, hm), (pa, ha) = ph(have, mn), ph(haveA, ac)
        z = {"min": hm, "ac": ha, "min_p": pm, "ac_p": pa, "mn": frozenset(mn), "acS": frozenset(ac),
             "rm": rmK, "ra": raK, "rm_h": ph(have | mn, rmK)[1], "ra_h": ph(haveA | ac, raK)[1]}
        self.memo[key] = z
        return z

    @staticmethod
    def rp(P):
        """What the page needs to compute a step again (planes-calculo.js): its pieces and the forms it prefers."""
        return {"R": list(P["R"]), "prefer": sorted(P["prefer"])}

    def completas(self, S):
        """The materias a set of pieces leaves complete (a form all there), in the order of the base."""
        return [m["id"] for m in self.MATERIAS if any(f and set(f) <= S for f in self.OPTIONS["m:" + m["id"]])]

    def expand(self, R):
        """The pieces of a goal: a materia stands for all its forms."""
        out = set()
        for r in R: out |= {k for f in self.OPTIONS[r] for k in f} if r in self.OPTIONS else {r}
        return out

    # ---------- the exam ----------

    def marca(self, p, m):
        x = next((y for y in (self.G["FICHAS"].get(m) or {}).get("piden", []) if y["p"] == p), None)
        return x.get("marca") if x else None

    def bloque(self, b, progs):
        """A block of the exam for the chosen programs, as the page computes it (destinoDe and fueraDe): who evaluates it,
        what all of them ask (`comun`, with the pieces asked outside the materias that all of them ask) and what only
        some ask."""
        blk = next((x for x in self.G["EXAMENES"].get("bloques", []) if x["id"] == b), None)
        if blk is None: self.fail(f"planes.json: el bloque del examen «{b}» no existe")
        ms = [m for m in blk.get("materias", []) if m in self.MAT]
        num = lambda p, m: isinstance(self.marca(p, m), (int, float)) and not isinstance(self.marca(p, m), bool)
        ev = [p for p in progs if any(num(p, m) for m in ms)]
        comun, algunos = [], []
        for m in ms:
            por = [p for p in ev if num(p, m)]
            if ev and len(por) == len(ev): comun.append(m)
            elif por: algunos.append({"m": m, "por": por})
        algunos.sort(key=lambda a: (-len(a["por"]), ms.index(a["m"])))
        fp = {}
        for m in ms:
            for p in ev:
                x = next((y for y in (self.G["FICHAS"].get(m) or {}).get("piden", []) if y["p"] == p), None)
                if not (x and num(p, m)): continue
                for f in x.get("fuera") or []:
                    if f.get("en"): fp.setdefault(f["en"], set()).add(p)
        fuera = sorted(fp, key=lambda k: -len(fp[k]))  # stable: the most asked first, then as they come
        fuera_comun = [k for k in fuera if ev and len(fp[k]) == len(ev)]
        return {"id": b, "t": blk["t"], "evalua": ev, "no": [p for p in progs if p not in ev], "comun": comun, "algunos": algunos,
                "fuera": fuera, "fuera_comun": fuera_comun}

    def bloque_R(self, b, hasta, progs=None):
        x = self.bloque(b, progs or self.EXAMEN["regla"]["programas"])
        if hasta == "comun": return ["m:" + m for m in x["comun"]] + x["fuera_comun"]
        return ["m:" + m for m in x["comun"] + [a["m"] for a in x["algunos"]]] + x["fuera"]

    # ---------- destinations and steps ----------

    def titulo(self, b):
        e = self.DEST.get(b) or {}
        return e.get("t") or self.BOOKS[b]["name"]

    def piezas(self, b):
        return self.LM[b]["piezas"]

    def libro_de(self, k):
        if k.startswith("t:"):
            pid, i = self.G["ROW"][k[2:]]
            return self.G["BY_ID"][pid]["tramos"][i]["book"]
        return next((r.get("book") for r in self.G["CATALOGO"][k[2:]].get("main", [])), None)

    def ref(self, s, where):
        """A step that names one destination: its pieces (R), the forms it prefers and its name."""
        d = s.get("d")
        if not isinstance(d, str): self.fail(f"{where}: el paso no tiene `d`, `en_paralelo`, `uno_de` ni `etapa_e`")
        if d.startswith("materia:"):
            m = d[8:]
            if m not in self.MAT: self.fail(f"{where}: la materia «{m}» no existe")
            prefer = set()
            if "forma" in s:  # the first form of the materia that reads something in that book
                fs = [f for f in self.OPTIONS["m:" + m] if any(self.libro_de(k) == s["forma"] for k in f)]
                if not fs: self.fail(f"{where}: ninguna forma de {m} se lee en «{s['forma']}»")
                prefer = set(fs[0])
            return {"R": ["m:" + m], "prefer": prefer, "t": s.get("t") or self.MAT[m]["t"], "d": d}
        if d.startswith("examen:"):
            b = d[7:]
            if s.get("hasta") not in ("comun", "todo"): self.fail(f"{where}: un bloque del examen va hasta «comun» o «todo»")
            t = self.bloque(b, self.EXAMEN["regla"]["programas"])["t"]
            return {"R": self.bloque_R(b, s["hasta"]), "prefer": set(), "t": s.get("t") or f"{t}, {'lo común' if s['hasta'] == 'comun' else 'todo'}", "d": d}
        if d not in self.LM or d not in self.DEST or self.DEST[d].get("parte_de"):
            self.fail(f"{where}: «{d}» no es un destino (un libro de progtool/destinos.json que no es parte de otro)")
        ps = self.piezas(d)
        a = ps.index(s["desde"]) if "desde" in s and s["desde"] in ps else 0
        z = ps.index(s["hasta"]) if "hasta" in s and s["hasta"] in ps else len(ps) - 1
        for k in ("desde", "hasta"):
            if k in s and s[k] not in ps: self.fail(f"{where}: «{s[k]}» no es una pieza de {d}{' (es uno de sus tramos opcionales, que no suman)' if s[k] in (self.LM[d].get('opcionales') or []) else ''}")
        if a > z: self.fail(f"{where}: `desde` va después de `hasta`")
        t = s.get("t")
        if not t:
            parada = next((x["t"] for x in self.DEST[d].get("paradas", []) if x["hasta"] == s.get("hasta")), None)
            if "desde" in s or ("hasta" in s and not parada): self.fail(f"{where}: una parte de {d} que no es una de sus paradas lleva su nombre (`t`)")
            t = self.titulo(d) + (f", {parada[0].lower()}{parada[1:]}" if parada else "")
        return {"R": ps[a:z + 1], "prefer": set(), "t": t, "d": d, **({"desde": s["desde"]} if "desde" in s else {}), **({"hasta": s["hasta"]} if "hasta" in s else {})}

    def paso(self, s, where):
        """A step resolved: its kind, its pieces, the forms it prefers, its name and its parts or options."""
        if "etapa_e" in s:
            b = s["etapa_e"]
            if b not in self.BOOKS: self.fail(f"{where}: «{b}» no es un libro de progtool/libros/")
            if b in self.LM: self.fail(f"{where}: {b} ya es un destino: va como paso con `d`")
            return {"tipo": "etapa_e", "e": True, "R": [], "prefer": set(), "t": s.get("t") or self.BOOKS[b]["name"], "libro": b}
        if "en_paralelo" in s or "uno_de" in s:
            k = "en_paralelo" if "en_paralelo" in s else "uno_de"
            xs = [self.paso(x, f"{where}, {k}[{i}]") for i, x in enumerate(s[k])]
            if len(xs) < 2: self.fail(f"{where}: `{k}` tiene menos de dos partes")
            vivas = [i for i, x in enumerate(xs) if not x["e"]]
            if k == "en_paralelo":
                R = list(dict.fromkeys(r for x in xs if not x["e"] for r in x["R"]))
                return {"tipo": k, "e": not vivas, "R": R, "prefer": set().union(*[x["prefer"] for x in xs]),
                        "t": s.get("t") or " ∥ ".join(x["t"] for x in xs), "partes": xs}
            el = s.get("elegido", vivas[0] if vivas else 0)
            if vivas and el not in vivas: self.fail(f"{where}: la opción elegida no se puede calcular (es de la etapa E)")
            ch = xs[el] if vivas else None
            return {"tipo": k, "e": not vivas, "R": ch["R"] if ch else [], "prefer": ch["prefer"] if ch else set(),
                    "t": s.get("t") or " | ".join(x["t"] for x in xs), "opciones": xs, "elegido": el}
        return {"tipo": "d", "e": False, **self.ref(s, where)}

    # ---------- chains ----------

    def cadena_de(self, pid, hasta=None, pila=()):
        """The whole chain of plan pid: the steps of what it extends, in order, each plan cut at its `hasta`, and then its
        own (cut at `hasta`, if any), each step as (plan, step) and only once."""
        if pid in pila: self.fail(f"planes.json: `extiende` tiene un ciclo: {' → '.join(pila + (pid,))}")
        p = self.PLANES.get(pid)
        if p is None: self.fail(f"planes.json: el plan «{pid}» no existe")
        out = self.base_de(pid, pila + (pid,))
        own = p.get("pasos", [])
        if hasta is not None:
            ids = [s.get("id") for s in own]
            if hasta not in ids: self.fail(f"planes.json: «{hasta}» no es un paso del plan {pid}")
            own = own[:ids.index(hasta) + 1]
        return out + [(pid, s) for s in own if (pid, s.get("id")) not in {(a, t.get("id")) for a, t in out}]

    def base_de(self, pid, pila=()):
        out = []
        for e in self.PLANES[pid].get("extiende", []):
            for a, s in self.cadena_de(e["plan"], e.get("hasta"), pila or (pid,)):
                if (a, s.get("id")) not in {(x, t.get("id")) for x, t in out}: out.append((a, s))
        return out

    def por_duenio(self, U, keys):
        """The hours of each piece of `keys` after `U` (the page's `costoDe`, piece by piece), added up by the materia that
        has it in a form (or by the piece itself, if none does), the most first."""
        por = {}
        for k in keys:
            h = self.G["plus_hours"](U, [k])[1]
            if h: o = self.owner.get(k, k); por[o] = por.get(o, 0) + h
        return dict(sorted(por.items(), key=lambda kv: -kv[1]))

    def cadena(self, pasos, pre=None, where=""):
        """The rows of a chain of steps after what `pre` left ({U, UA}): what each step adds in each mode, its review, the
        running totals, what it brings from outside its own pieces (by materia) and the materias it completes."""
        U, UA = (set(pre["U"]), set(pre["UA"])) if pre else (set(), set())
        V = set(pre["V"]) if pre else set()  # what the chain reads as review of its minimum
        rows, cm, ca = [], 0, 0
        ph = self.G["plus_hours"]
        for origen, s in pasos:
            w = f"{where} plan {origen}, paso {s.get('id')}"
            P = self.paso(s, w)
            row = {"plan": origen, "id": s.get("id"), "t": P["t"], "tipo": P["tipo"]}
            for k in ("d", "desde", "hasta"):
                if k in P: row[k] = P[k]
            if not P["e"]: row.update(self.rp(P))
            if P["tipo"] == "etapa_e": row["libro"] = P["libro"]
            subs = P.get("partes") or P.get("opciones")
            if P["e"]:
                row["etapa_e"] = True
                if subs: row["opciones" if "opciones" in P else "partes"] = [{"t": x["t"], "etapa_e": True, **({"libro": x["libro"]} if "libro" in x else {})} for x in subs]
                rows.append(row); continue
            prev = set(self.completas(U))
            z = self.desde(P["R"], U, UA, P["prefer"], w)
            nuevos = set(z["mn"]) - U
            Rs = self.expand(P["R"])
            tk = sorted(k for k in nuevos if k not in Rs)
            por = self.por_duenio(U, tk)
            sub = []
            for x in subs or []:
                if x["e"]: sub.append({"t": x["t"], "etapa_e": True, **({"libro": x["libro"]} if "libro" in x else {})}); continue
                y = self.desde(x["R"], U, UA, x["prefer"], w)
                sub.append({"t": x["t"], **{k: x[k] for k in ("d", "desde", "hasta") if k in x}, **self.rp(x), "minimo": y["min"], "aconsejado": y["ac"]})
                if "opciones" in P:  # each option is held to the same coherence as the one chosen
                    tx = sorted(k for k in set(y["mn"]) - U if k not in self.expand(x["R"]))
                    sub[-1]["trae"], sub[-1]["trae_por"] = ph(U, tx)[1], self.por_duenio(U, tx)
            cm += z["min"]; ca += z["ac"]
            U2, UA2 = U | set(z["mn"]), UA | set(z["acS"])
            row.update({"_mn": sorted(nuevos), "minimo": z["min"], "aconsejado": z["ac"], "repaso": {"minimo": z["rm_h"], "aconsejado": z["ra_h"]},
                        "acumulado": {"minimo": cm, "aconsejado": ca}, "trae": ph(U, tk)[1],
                        "trae_por": por,
                        "completa": [m for m in self.completas(U2) if m not in prev]})
            # a materia the step completes with none of its own pieces in the form it completes: it should be a step (C5)
            fuera = [m for m in row["completa"] if not any(f and set(f) <= U2 and set(f) & Rs for f in self.OPTIONS["m:" + m])]
            if fuera: row["completa_fuera"] = fuera
            if subs: row["opciones" if "opciones" in P else "partes"] = sub
            if "elegido" in P: row["elegido"] = P["elegido"]
            if "partes" in P:  # a part that is (85 % of its hours) inside another is not a parallel reading
                Ps = [self.expand(x["R"]) for x in P["partes"] if not x["e"]]
                for i, A in enumerate(Ps):
                    for j, Bp in enumerate(Ps):
                        if i != j and A and ph(set(), A & Bp)[1] >= 0.85 * ph(set(), A)[1]: row.setdefault("solapa", []).append([i, j])
            row["_rs"], row["_tk"] = Rs, tk
            rows.append(row)
            U, UA = U2, UA2
            V |= set(z["rm"])
        # what a step brings of the own pieces of a later step (the order of the plan should be the other way round)
        for i, r in enumerate(rows):
            for q in rows[i + 1:]:
                if "_tk" not in r or "_rs" not in q: continue
                h = ph(set(), [k for k in r["_tk"] if k in q["_rs"]])[1]
                if h: r.setdefault("usa_de_despues", {})[q["id"]] = h
        for r in rows: r.pop("_rs", None); r.pop("_tk", None)
        return {"rows": rows, "U": U, "UA": UA, "V": V, "minimo": cm, "aconsejado": ca}

    # ---------- outputs ----------

    def materias_de(self, nuevos):
        """The materias of the base whose path a plan reads (`nuevos`: what its own steps add to the minimum), with how
        many pieces of the path, in the base's order: the materia's page lists the plans that pass through it."""
        out = {}
        for m, os in self.OPTIONS.items():
            n = sum(1 for k in os[0] if k in nuevos) if m.startswith("m:") else 0
            if n: out[m[2:]] = n
        return out

    def plan_out(self, p):
        pid = p["id"]
        base = self.cadena(self.base_de(pid), where="")
        own = self.cadena([(pid, s) for s in p.get("pasos", [])], base)
        inc = p.get("incluye", {})
        for r in own["rows"]:
            if r.get("etapa_e"): continue
            decl = inc.get(r["id"], [])
            r["incluye"] = decl
            resto = lambda x: sum(v for k, v in x["trae_por"].items() if k not in decl)  # same rounding as trae_por
            r["resto"] = max([resto(r)] + [resto(x) for x in r.get("opciones", []) if "trae" in x])
        cero_rows = base["rows"] + own["rows"]
        U, UA = own["U"], own["UA"]
        cont = []
        for i, c in enumerate(p.get("continuaciones", [])):
            P = self.paso(c, f"plan {pid}, continuación {i}")
            z = self.desde(P["R"], U, UA, P["prefer"], f"plan {pid}, continuación {i}")
            cont.append({"t": P["t"], **{k: P[k] for k in ("d", "desde", "hasta") if k in P}, **self.rp(P), "minimo": z["min"], "aconsejado": z["ac"]})
        vueltas = []
        for v in p.get("vueltas", []):
            z = self.desde(v["piezas"], where=f"plan {pid}, primera vuelta")
            vueltas.append({"t": v["t"], "piezas": v["piezas"], "minimo": z["min"], "aconsejado": z["ac"]})
        acum = {r["id"]: r.get("acumulado") for r in cero_rows if r["plan"] == pid}
        out = {k: p[k] for k in ("id", "t", "grupo", "familia", "extiende", "motivo", "te_conviene_si", "tene_en_cuenta", "rutas") if k in p}
        out.update({
            "cadena": [{"plan": r["plan"], "id": r["id"], "t": r["t"], **({"etapa_e": True} if r.get("etapa_e") else {
                "R": r["R"], "prefer": r["prefer"], "minimo": r["minimo"], "aconsejado": r["aconsejado"], "acumulado": {"minimo": r["acumulado"]["minimo"] + (0 if r["plan"] != pid else base["minimo"]),
                                                                                      "aconsejado": r["acumulado"]["aconsejado"] + (0 if r["plan"] != pid else base["aconsejado"])}})}
                       for r in cero_rows],
            "pasos": own["rows"],
            "desde_cero": {"minimo": base["minimo"] + own["minimo"], "aconsejado": base["aconsejado"] + own["aconsejado"]},
            "despues": {"minimo": own["minimo"], "aconsejado": own["aconsejado"]},
            "base": {"minimo": base["minimo"], "aconsejado": base["aconsejado"]},
            "paradas": [{"paso": x, "acumulado": {"minimo": acum[x]["minimo"] + base["minimo"], "aconsejado": acum[x]["aconsejado"] + base["aconsejado"]}}
                        for x in p.get("paradas", []) if acum.get(x)],
            "continuaciones": cont,
            **({"vueltas": vueltas} if vueltas else {}),
            "materias": self.materias_de(own["U"] - base["U"]),
            "textos": self.textos_de("plan:" + pid),
        })
        # the readings its own steps add (minimum or advised), for «La leen» on a reading's card
        own["lee"] = {k[2:]: 1 if k in own["U"] else 0 for k in (own["U"] | own["UA"]) - (base["U"] | base["UA"]) if k.startswith("l:")}
        for v in p.get("vueltas", []):  # a first pass (primera vuelta) the plan suggests: 2
            for k in v["piezas"]:
                if k.startswith("l:"): own["lee"].setdefault(k[2:], 2)
        return out, own

    def examen_out(self):
        p = self.EXAMEN
        reg = p["regla"]
        progs = reg["programas"]
        bl = {b: self.bloque(b, progs) for grupo in reg["orden"] for b in grupo}
        pasos = []
        for i, grupo in enumerate(reg["orden"]):
            partes = [{"d": f"examen:{b}", "hasta": "comun"} for b in grupo if bl[b]["evalua"]]
            if len(partes) == 1: pasos.append({"id": f"bloques-{i + 1}", **partes[0]})
            elif partes: pasos.append({"id": f"bloques-{i + 1}", "en_paralelo": partes})
        ch = self.cadena([("examen", s) for s in pasos], where="el plan del examen:")
        todo_R = list(dict.fromkeys(r for grupo in reg["orden"] for b in grupo for r in self.bloque_R(b, "todo", progs)))
        z = self.desde(todo_R, prefer=ch["U"], where="el plan del examen, todo")
        # since stage E (A6): «todo» shows apart what the programs ask outside their materias (`fuera`): what it adds to
        # the materias alone, so that both add up to «todo»
        zm = self.desde([r for r in todo_R if r.startswith("m:")], prefer=ch["U"], where="el plan del examen, todo sin lo de fuera")
        fuera = {"minimo": z["min"] - zm["min"], "aconsejado": z["ac"] - zm["ac"]}
        if min(fuera.values()) < 0: self.fail(f"el plan del examen: lo que piden fuera de las materias resta horas a «todo» ({fuera})")
        seq, U, UA, sm, sa = [], set(), set(), 0, 0
        for grupo in reg["orden"]:
            for b in grupo:
                if not bl[b]["evalua"]: seq.append({"bloque": b, "evalua": []}); continue
                y = self.desde(self.bloque_R(b, "comun", progs), U, UA, where=f"el plan del examen, {b}")
                sm += y["min"]; sa += y["ac"]; U |= set(y["mn"]); UA |= set(y["acS"])
                seq.append({"bloque": b, "minimo": y["min"], "aconsejado": y["ac"]})
        out = {k: p[k] for k in ("id", "t", "grupo", "motivo", "te_conviene_si", "tene_en_cuenta", "rutas") if k in p}
        out.update({"regla": reg, "bloques": [bl[b] for grupo in reg["orden"] for b in grupo], "pasos": ch["rows"],
                    "lo_comun": {"minimo": ch["minimo"], "aconsejado": ch["aconsejado"]}, "por_bloque": seq,
                    "todo": {"minimo": z["min"], "aconsejado": z["ac"], "materias": {"minimo": zm["min"], "aconsejado": zm["ac"]}, "fuera": fuera},
                    "materias": self.materias_de(ch["U"])})
        return out

    def textos_de(self, target):
        """The texts of the routes that go to `target` (rutas_destino.json), as {ruta, campo, x} (and `lectura` for a unit,
        `i` for an item of a list)."""
        out = []
        R = self.G["SPECS"]
        for rid, x in self.RD["rutas"].items():
            s = R.get(rid) or {}
            for campo, v in x["campos"].items():
                if campo == "units":
                    for u in s.get("units", []):
                        if v.get(u["lectura"]) == target:
                            out.append({"ruta": rid, "campo": "units", "lectura": u["lectura"], "x": {k: u[k] for k in u if k != "lectura"}})
                elif isinstance(v, list):
                    out.extend({"ruta": rid, "campo": campo, "i": i, "x": s[campo][i]} for i, t in enumerate(v) if t == target)
                elif v == target and campo == "next":  # the tramos are pieces: their texts stay with them, here only their ids
                    nx = s["next"]
                    out.append({"ruta": rid, "campo": campo, "x": {"title": nx.get("title"), "book": nx.get("book"), "tramos": [r["id"] for r in nx.get("rows", [])]}})
                elif v == target and campo in s:
                    out.append({"ruta": rid, "campo": campo, "x": s[campo]})
        return out

    def problemas(self, keys):
        probs, seen = {}, set()
        for k in keys:
            for i, c in enumerate(self.G["control_of"](k)):
                key = (c.get("t"), c.get("url"))
                if key in seen: continue
                seen.add(key); probs.setdefault(self.G["clase_de"](c.get("t", "")) or "?", []).append([k, i])
        return {c: probs[c] for c in self.G["CLASE_ORDER"] + ["?"] if c in probs}

    def en_planes(self, b, U_de):
        """The plans whose whole chain (its minimum and the review of it) leaves at most UMBRAL_TRAE hours of the pieces of
        destination b unread, and the hours that no plan reads (a book read by parts, at its stops, in several plans)."""
        ps, ph = self.piezas(b), self.G["plus_hours"]
        enteros = [pid for pid, U in U_de.items() if ph(U, [k for k in ps if k not in U])[1] <= UMBRAL_TRAE]
        todos = set().union(*U_de.values())
        return enteros, ph(todos, [k for k in ps if k not in todos])[1]

    def tipos_de(self, R, z):
        """The marks of a destination's list in each mode (the page's tipoRowHTML, as a route's `tipos`): in the advised
        cost, the advised pieces with the `por` of the requirements that advise them (or the piece they come through,
        `via`); in each mode, its review with what it repeats (`de`: the materias and equivalences whose other form is
        there), the materia it is the review of (`rol`) or the pieces of review that use it (`para`). Also the chains of
        «¿Por qué está esto en mi camino?» (`por_que`, the generator's)."""
        G, OPT, isOpt = self.G, self.OPTIONS, self.G["isOpt"]
        mn, ac, own = set(z["mn"]), set(z["acS"]), set(R)
        rv = {"minimo": set(z["rm"]), "aconsejado": set(z["ra"])}
        pq = G["por_que"](None, list(R), mn, ac, mn | ac | rv["minimo"] | rv["aconsejado"])
        def motivo(k):
            out = []
            for x in sorted(ac | own):
                for y, w, por, _, t in G["GRAFO"].get(x, []):
                    if t == "madurez" and por and (y == k or (isOpt(y) and any(k in f for f in G["WAYS"][y]))) and por not in out: out.append(por)
            return out
        def repaso(k, S, rs):
            de = sorted(y for y, fs in OPT.items() if any(k in f for f in fs) and any(set(f) <= S and k not in f for f in fs))
            if de: return {"t": "repaso", "de": de}
            para = sorted(x for x in rs if k in G["USES"].get(x, ()))
            if para and k not in G["REPASO"]: return {"t": "repaso", "de": sorted(G["otra_forma"](k, mn)), "para": para}
            if G["ROLE"].get(k) == "repaso": return {"t": "repaso", "de": [], "rol": G["PIECE_MAT"][k]}
            return {"t": "repaso", "de": []}
        tipos = {"minimo": {k: repaso(k, mn, rv["minimo"]) for k in sorted(rv["minimo"])}, "aconsejado": {}}
        for k in sorted(ac - mn):
            if k == self.CERO: continue
            por = motivo(k); v = None if por else G["via"](pq.get(k) or [], "madurez")
            tipos["aconsejado"][k] = {"t": "aconsejada", **({"por": por} if por else {"via": v} if v and v != k else {})}
        for k in sorted(rv["aconsejado"]): tipos["aconsejado"][k] = repaso(k, mn | ac, rv["aconsejado"])
        return tipos, pq

    def destino_out(self, b, por_libro, U_de):
        e = self.DEST[b]
        ps = self.piezas(b)
        z = self.desde(ps, where=f"el destino {b}")
        paradas = []
        for x in e.get("paradas", []):
            if x["hasta"] not in ps: self.fail(f"el destino {b}: la parada {x['hasta']} no es una de sus piezas{' (es uno de sus tramos opcionales, que no suman)' if x['hasta'] in (self.LM[b].get('opcionales') or []) else ''}")
            y = self.desde(ps[:ps.index(x["hasta"]) + 1], where=f"el destino {b}, parada {x['hasta']}")
            paradas.append({**x, "minimo": y["min"], "aconsejado": y["ac"], "repaso": {"minimo": y["rm_h"], "aconsejado": y["ra_h"]}})
        contrato = lambda c: {k: v for k, v in c.items() if k not in ("paradas", "objetivo", "t", "parte_de")}
        partes = [x for x, d in sorted(self.DEST.items()) if d.get("parte_de") == b]
        opc = self.LM[b].get("opcionales") or []  # its optional tramos that no piece of it uses: apart, they do not count
        return {"t": self.titulo(b), "piezas": ps, **({"opcionales": opc} if opc else {}), **({"partes": partes} if partes else {}),
                "minimo": {"paginas": z["min_p"], "horas": z["min"]}, "aconsejado": {"paginas": z["ac_p"], "horas": z["ac"]},
                "repaso": {"minimo": z["rm_h"], "aconsejado": z["ra_h"]}, "paradas": paradas,
                "contrato": contrato(e), **({"contratos_partes": {x: contrato(self.DEST[x]) for x in partes}} if partes else {}),
                "textos": self.textos_de("destino:" + b), "planes": por_libro.get(b, []), **({"sigue_de": self.SIGUE_DE[b]} if b in self.SIGUE_DE else {}), "en_planes": self.en_planes(b, U_de)[0], "sin_plan": self.en_planes(b, U_de)[1],
                "problemas": self.problemas(ps + opc), **dict(zip(("tipos", "por_que"), self.tipos_de(ps, z)))}

    def armar(self):
        planes, PO, OWN = [], {}, {}
        for p in self.P["planes"]:
            if p.get("grupo") == "examen": continue
            o, own = self.plan_out(p)
            PO[p["id"]], OWN[p["id"]] = o, own
        examen = self.examen_out()
        for p in self.P["planes"]:
            planes.append(examen if p.get("grupo") == "examen" else PO[p["id"]])
        # the plans that read each destination: an own step whose minimum brings pieces of it
        por_libro, propias = {}, {}
        for b in self.LM:
            for k in self.piezas(b): propias.setdefault(k, set()).add(b)
        for p in self.P["planes"]:
            for r in OWN.get(p["id"], {}).get("rows", []) if p.get("grupo") != "examen" else examen["pasos"]:
                for b in sorted({b for k in r.get("_mn", []) for b in propias.get(k, ())}):
                    por_libro.setdefault(b, []).append({"plan": p["id"], "paso": r["id"]})
        for p in planes:
            for r in p["pasos"]: r.pop("_mn", None)
        # the plans that name a destination among what follows them («Sigue con»), with what it adds after their chain
        sigue_de = {}
        for p in planes:
            for c in p.get("continuaciones", []):
                if c.get("d") in self.DEST: sigue_de.setdefault(c["d"], []).append({"plan": p["id"], "minimo": c["minimo"], "aconsejado": c["aconsejado"]})
        self.SIGUE_DE = sigue_de
        como_materia = self.P.get("libros_como_materia", {})
        U_de = {pid: own["U"] | own["V"] for pid, own in OWN.items()}
        libros = {b: self.destino_out(b, por_libro, U_de) for b in sorted(self.DEST) if not self.DEST[b].get("parte_de") and b not in como_materia}
        materias = {m[8:]: {"libro": b, "contrato": {k: v for k, v in self.DEST[b].items() if k != "paradas"}, "textos": self.textos_de(m)}
                    for b, m in sorted(como_materia.items())}
        rutas = {rid: {"lleva_a": x["lleva_a"]} for rid, x in self.RD["rutas"].items()}
        # each reading: the plans whose own steps read it, in the order of the plans; [plan] if in its minimum, [plan, 0]
        # if only in its advised path, [plan, 2] if as a first pass the plan suggests
        lecturas = {}
        for p in self.P["planes"]:
            for l, c in sorted(OWN.get(p["id"], {}).get("lee", {}).items()):
                lecturas.setdefault(l, []).append([p["id"]] if c == 1 else [p["id"], c])
        return {"planes": planes, "rutas": rutas, "lecturas": dict(sorted(lecturas.items()))}, {"libros": libros, "materias": materias}


def armar(G):
    """(site/data/planes.json, site/data/destinos.json), from the generator's namespace G."""
    return Planes(G).armar()
