from datetime import date

from herramientas.avisar import decidir

HOY = date(2026, 12, 3)


def estado(ok_fecha, ok=False, advertencias=()):
    return {"ultima_actualizacion_ok": f"{ok_fecha}T07:40:00-03:00" if ok_fecha else None, "ok": ok,
            "advertencias": list(advertencias)}


def test_actualizado_hoy_cierra_el_aviso():
    assert decidir(estado("2026-12-03", ok=True), HOY)[0] == "cerrar"


def test_actualizado_ayer_todavia_no_avisa():
    # Puede que solo haya fallado el primer intento del día: hay más intentos programados.
    assert decidir(estado("2026-12-02"), HOY)[0] is None


def test_un_dia_entero_sin_actualizar_abre_el_aviso():
    accion, texto = decidir(estado("2026-12-01", advertencias=["La corrida falló: el portal parece caído"]), HOY)
    assert accion == "abrir"
    assert "1 de diciembre" in texto and "el portal parece caído" in texto


def test_sin_ninguna_actualizacion_abre_el_aviso():
    assert decidir(estado(None), HOY)[0] == "abrir"
