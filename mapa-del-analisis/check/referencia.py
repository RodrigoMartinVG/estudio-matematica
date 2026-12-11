"""The reference table (progtool/referencia.json) says what the readings and the routes read, so that it cannot drift from
them again (it did once: it was written by hand and nobody went back to it when a reading gained an alternative):
- every book of its four book cells (referencia, siguiente, alternativas, castellano) is a registered book (its key is a
  file of progtool/libros/);
- every book of the table is used: some reading of the catalog has it as its main reading, a complement, an alternative
  or an optional one (main, comp, alt, optr), or some route has it as the book of a tramo or as a reading at the side
  (lado). A book the routes only mention in a text, unregistered, goes in the row's note, not in a cell;
- every materia a row names (`materias`) is one of progtool/materias/, and every materia of the qualifying exams (nivel
  calificacion) has a row: the others may have one;
- no two rows have the same name.
The generator (progtool/build_programs.py) checks the shape of each row. The pure part, revisar() and usados(), has its
tests in check/pruebas/referencia.py."""
import json, os, sys

CELDAS = ("referencia", "siguiente", "alternativas", "castellano")
ROLES = ("main", "comp", "alt", "optr")


def usados(lecturas, rutas):
    """The keys of the books some reading or route uses: the readings of a lectura (main, comp, alt, optr), and the book
    of each tramo of a route's goal (its own `book`, or the goal's) and of each reading at its side (`lado`)."""
    out = set()
    for d in lecturas.values():
        out |= {r.get("book") for k in ROLES for r in d.get(k) or []}
    for s in rutas.values():
        nx = s.get("next") or {}
        for r in nx.get("rows") or []:
            out.add(r.get("book", nx.get("book")))
            out |= {y.get("book") for y in r.get("lado") or []}
    return out - {None}


def revisar(filas, libros, materias, usado):
    """What is wrong with the table: `libros` is the set of registered keys, `materias` maps each materia to its level
    (calificacion, area, grado, especialidad) and `usado` is what usados() returns. Returns a list of problems, empty if there is none."""
    bad, nombres, con_fila = [], set(), set()
    for i, f in enumerate(filas):
        w = f"fila {i + 1} ({f.get('materia')})"
        if f.get("materia") in nombres: bad.append(f"{w}: hay otra fila con el mismo nombre")
        nombres.add(f.get("materia"))
        for m in f.get("materias") or []:
            if m not in materias: bad.append(f"{w}: la materia «{m}» no está en progtool/materias/")
            con_fila.add(m)
        for c in CELDAS:
            for x in f.get(c) or []:
                k = x.get("libro") if isinstance(x, dict) else None
                if k not in libros: bad.append(f"{w}, «{c}»: «{k}» no es un libro registrado (progtool/libros/)")
                elif k not in usado: bad.append(f"{w}, «{c}»: {k} no se usa en ninguna lectura ni ruta")
    for m, nivel in sorted(materias.items()):
        if nivel == "calificacion" and m not in con_fila:
            bad.append(f"la materia «{m}» (de calificación) no tiene fila en la tabla")
    return bad


if __name__ == "__main__":
    sys.path.insert(0, "progtool")
    from catalogo import CATALOGO, load_routes, load_materias, goal_specs
    filas = json.load(open("progtool/referencia.json"))["filas"]
    libros = {f[:-5] for f in os.listdir("progtool/libros") if f.endswith(".json")}
    materias = {m["id"]: m.get("nivel") for m in load_materias()}
    bad = revisar(filas, libros, materias, usados(CATALOGO, {pid: {"next": nx} for pid, nx in goal_specs()}))  # the routes and the books without a route
    claves = {x["libro"] for f in filas for c in CELDAS for x in f.get(c) or [] if isinstance(x, dict)}
    cubiertas = {m for f in filas for m in f.get("materias") or []}
    print("\n".join(bad) if bad else "sin problemas")
    print(f"filas: {len(filas)}, libros nombrados: {len(claves)}, materias con fila: {len(cubiertas)} de {len(materias)}; problemas {len(bad)}")
    raise SystemExit(1 if bad else 0)
