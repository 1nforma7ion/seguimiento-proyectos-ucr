from conftest import fx
from recolector.sesiones import clave_sesion, parse_diarios, parse_taquigrafica, unir


def test_clave_de_la_sesion_del_recorrido():
    assert clave_sesion("Sesión Ordinaria 21 del Período 147") == "147-21-ordinaria"
    assert clave_sesion("Sesión Especial 3 del Período 148") == "148-3-especial"
    assert clave_sesion(None) is None
    assert clave_sesion("algo raro") is None


def test_diarios_de_sesiones():
    d = parse_diarios(fx("diarios.html"))
    s = d["147-21-ordinaria"]
    assert s["fecha"] == "2025-12-03"
    assert s["url"].startswith("https://gld.legislaturacba.gob.ar/Handlers/File.ashx?file=")
    assert s["fuente"] == "diario"
    assert "124-2-ordinaria" not in d          # solo los períodos recientes


def test_version_taquigrafica():
    t = parse_taquigrafica(fx("taquigrafica.html"))
    s = t["148-18-ordinaria"]
    assert s["fecha"] == "2026-10-29"
    assert s["url"] == "https://gld.legislaturacba.gob.ar/Publics/Taquigrafica.aspx?id=O5L4wJNECQM="
    assert s["fuente"] == "taquigrafica"


def test_unir_prefiere_la_version_taquigrafica():
    a = {"1-1-ordinaria": {"fecha": "x", "url": "diario", "fuente": "diario"}}
    b = {"1-1-ordinaria": {"fecha": "x", "url": "taqui", "fuente": "taquigrafica"}}
    assert unir(a, b)["1-1-ordinaria"]["url"] == "taqui"
