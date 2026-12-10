"""Pruebas de check/referencia.py, con datos inventados: que revisar() encuentre cada problema que dice buscar y que una
tabla correcta pase, y que usados() junte los libros de las lecturas y de las rutas. Sin dependencias; lo corre el flujo
de GitHub. Uso, desde mapa-del-analisis/: python3 check/pruebas/referencia.py"""
import importlib.util, os, sys

_spec = importlib.util.spec_from_file_location("referencia", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "referencia.py"))
ref = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ref)

LIBROS = {"abbott", "mira", "folland", "bass5", "krick"}
MATERIAS = {"analisis-real": "nucleo", "medida": "nucleo", "funcional-edp": "area", "fourier": "compartida"}
USADO = {"abbott", "mira", "folland", "krick"}
L = lambda *ks: [{"t": k, "libro": k} for k in ks]


def fila(materia, materias, referencia=(), siguiente=(), alternativas=(), castellano=()):
    return {"materia": materia, "materias": list(materias), "referencia": L(*referencia), "siguiente": L(*siguiente),
            "alternativas": L(*alternativas), "castellano": L(*castellano), "programas": "—"}


BIEN = [fila("Análisis", ["analisis-real"], ["abbott"], ["mira"], castellano=["krick"]),
        fila("Medida", ["medida"], ["mira"], ["folland"]),
        fila("EDP", ["funcional-edp"], ["folland"])]
PRUEBAS = []
prueba = lambda f: PRUEBAS.append(f) or f


@prueba
def una_tabla_correcta_pasa():
    assert ref.revisar(BIEN, LIBROS, MATERIAS, USADO) == []


@prueba
def una_materia_compartida_puede_no_tener_fila():
    assert "fourier" not in {m for f in BIEN for m in f["materias"]} and ref.revisar(BIEN, LIBROS, MATERIAS, USADO) == []


@prueba
def una_clave_que_no_es_un_libro():
    t = BIEN + [fila("Otra", [], alternativas=["gallian"])]
    assert ref.revisar(t, LIBROS, MATERIAS, USADO) == ["fila 4 (Otra), «alternativas»: «gallian» no es un libro registrado (progtool/libros/)"]


@prueba
def un_item_sin_clave():
    t = BIEN + [{**fila("Otra", []), "castellano": [{"t": "Un apunte"}]}]
    assert ref.revisar(t, LIBROS, MATERIAS, USADO) == ["fila 4 (Otra), «castellano»: «None» no es un libro registrado (progtool/libros/)"]


@prueba
def un_libro_registrado_que_nadie_usa():
    for c in ref.CELDAS:
        t = BIEN + [fila("Otra", [], **{c: ["bass5"]})]
        assert ref.revisar(t, LIBROS, MATERIAS, USADO) == [f"fila 4 (Otra), «{c}»: bass5 no se usa en ninguna lectura ni ruta"], c


@prueba
def una_materia_que_no_existe():
    t = BIEN + [fila("Otra", ["topologia"])]
    assert ref.revisar(t, LIBROS, MATERIAS, USADO) == ["fila 4 (Otra): la materia «topologia» no está en progtool/materias.json"]


@prueba
def una_materia_del_nucleo_o_de_area_sin_fila():
    assert ref.revisar(BIEN[1:], LIBROS, MATERIAS, USADO) == ["la materia «analisis-real» (del núcleo) no tiene fila en la tabla"]
    assert ref.revisar(BIEN[:2], LIBROS, MATERIAS, USADO) == ["la materia «funcional-edp» (de área) no tiene fila en la tabla"]


@prueba
def dos_filas_con_el_mismo_nombre():
    t = BIEN + [fila("Medida", [])]
    assert ref.revisar(t, LIBROS, MATERIAS, USADO) == ["fila 4 (Medida): hay otra fila con el mismo nombre"]


@prueba
def usados_junta_lecturas_tramos_y_lecturas_al_lado():
    lecturas = {"a": {"main": [{"book": "abbott"}], "comp": [{"book": "krick"}], "alt": [{"book": "bass5"}], "optr": [{"book": "tb"}],
                      "control": [{"ref": {"book": "rudin"}}]},
                "b": {"main": [{"book": "mira"}]}}
    rutas = {"r": {"next": {"book": "folland", "rows": [{"num": "1"}, {"num": "2", "book": "evans", "lado": [{"book": "salsa"}]}]}},
             "s": {"units": [{"lectura": "a"}]}}
    assert ref.usados(lecturas, rutas) == {"abbott", "krick", "bass5", "tb", "mira", "folland", "evans", "salsa"}


if __name__ == "__main__":
    fallas = 0
    for p in PRUEBAS:
        try:
            p()
        except AssertionError as e:
            fallas += 1
            print(f"FALLA {p.__name__}: {e}")
    print(f"pruebas de check/referencia.py: {len(PRUEBAS)}; fallas: {fallas}")
    raise SystemExit(1 if fallas else 0)
