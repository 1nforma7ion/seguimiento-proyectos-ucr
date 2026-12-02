"""Enlaces a lo que se dijo y votó en cada sesión: Versión Taquigráfica y Diario de Sesiones.

La Legislatura no publica cómo votó cada legislador: casi todo se vota a mano alzada y queda registrado
solo en el texto de la sesión. Por eso la ficha de cada proyecto enlaza, para cada paso que ocurrió en
una sesión, el documento de esa sesión. Las versiones taquigráficas salen enseguida; los Diarios de
Sesiones (PDF), con meses de atraso, pero cubren todos los años.
"""
import re
from datetime import datetime

from bs4 import BeautifulSoup

BASE = "https://gld.legislaturacba.gob.ar/"
URL_DIARIOS = BASE + "Publics/Diarios.aspx"
URL_TAQUIGRAFICA = BASE + "Publics/Taquigrafica.aspx"
PERIODO_MINIMO = 145  # 2023 en adelante: el mandato actual y el anterior

RE_SESION = re.compile(r"Sesi[óo]n\s+(\w+)\s+(\d+)\s+del\s+Per[íi]odo\s+(\d+)", re.I)
RE_DIARIO = re.compile(r"^(\d{4}-\d{2}-\d{2})_\s*Diario de Sesiones-(\d+)º-\s*(\d+)º\s*Sesi[óo]n\s+(\w+)", re.I)


def clave_sesion(texto: str | None) -> str | None:
    """"Sesión Ordinaria 21 del Período 147" → "147-21-ordinaria"."""
    m = RE_SESION.search(texto or "")
    return f"{m.group(3)}-{int(m.group(2))}-{m.group(1).lower()}" if m else None


def parse_diarios(html: str) -> dict[str, dict]:
    sesiones = {}
    for a in BeautifulSoup(html, "html.parser").find_all("a"):
        href = a.get("href") or ""
        m = RE_DIARIO.match(a.get_text(" ", strip=True))
        if "File.ashx" not in href or not m or int(m.group(2)) < PERIODO_MINIMO:
            continue
        url = BASE + href.split("../", 1)[-1].lstrip("/")
        sesiones[f"{m.group(2)}-{int(m.group(3))}-{m.group(4).lower()}"] = {
            "fecha": m.group(1), "url": url, "fuente": "diario"}
    return sesiones


def parse_taquigrafica(html: str) -> dict[str, dict]:
    sesiones = {}
    for tr in BeautifulSoup(html, "html.parser").find_all("tr"):
        celdas = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
        # Columnas: (vacía), #, Cámara, Período, Reunión, N.º de sesión, Tipo, Fecha, Enlace
        if len(celdas) < 9 or not celdas[3].isdigit() or not celdas[8].startswith("http"):
            continue
        periodo, numero, tipo, fecha, url = celdas[3], celdas[5], celdas[6], celdas[7], celdas[8]
        if not numero.isdigit():
            continue
        sesiones[f"{periodo}-{int(numero)}-{tipo.lower()}"] = {
            "fecha": datetime.strptime(fecha, "%d/%m/%Y").date().isoformat(), "url": url, "fuente": "taquigrafica"}
    return sesiones


def unir(diarios: dict, taquigraficas: dict) -> dict:
    """La versión taquigráfica se lee en el navegador: se prefiere al PDF del Diario."""
    return {**diarios, **taquigraficas}


def sesiones_en_linea(portal) -> dict[str, dict]:
    return unir(parse_diarios(portal.get(URL_DIARIOS)), parse_taquigrafica(portal.get(URL_TAQUIGRAFICA)))
