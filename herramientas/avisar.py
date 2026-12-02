"""Avisa por GitHub cuando el sitio pasa un día entero sin actualizarse.

Lo corre la automatización al final de cada intento. Si hace falta, abre un "issue" en el repositorio,
asignado al dueño: GitHub le manda un mail. Cuando el sitio se vuelve a actualizar, cierra ese aviso
solo. Uso: python -m herramientas.avisar (necesita la variable GH_TOKEN; la pone la automatización).
"""
import json
import os
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ARGENTINA = timezone(timedelta(hours=-3))
ETIQUETA = "sin-actualizar"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]


def decidir(estado: dict | None, hoy: date) -> tuple[str | None, str | None]:
    """Devuelve ("abrir", texto), ("cerrar", texto) o (None, None).

    Se avisa recién cuando pasó un día entero sin ninguna actualización completa: cada día hay varios
    intentos programados, así que una falla a la mañana suele resolverse sola más tarde.
    """
    estado = estado or {}
    ok = estado.get("ultima_actualizacion_ok")
    ultima = date.fromisoformat(ok[:10]) if ok else None
    if ultima == hoy:
        return "cerrar", f"El sitio se volvió a actualizar el {ultima.day} de {MESES[ultima.month - 1]}."
    if ultima is not None and ultima >= hoy - timedelta(days=1):
        return None, None
    desde = f"el {ultima.day} de {MESES[ultima.month - 1]}" if ultima else "nunca"
    motivos = "\n".join(f"- {a}" for a in estado.get("advertencias", [])[:8]) or "- (sin detalle)"
    texto = (f"El sitio de seguimiento no se actualiza desde {desde}.\n\n"
             f"Lo que informó el último intento:\n{motivos}\n\n"
             "Cada día hay varios intentos automáticos; este aviso se cierra solo cuando uno sale bien. "
             "Si sigue abierto, se puede lanzar una corrida a mano desde Actions › actualizar › Run workflow "
             "(ver MANTENIMIENTO.md).")
    return "abrir", texto


def _gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout.strip()


def main() -> int:
    raiz = Path(__file__).resolve().parent.parent
    ruta = raiz / "sitio" / "data" / "estado.json"
    estado = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None
    accion, texto = decidir(estado, datetime.now(ARGENTINA).date())
    abierto = _gh("issue", "list", "--label", ETIQUETA, "--state", "open", "--json", "number",
                  "--jq", ".[0].number // empty")
    if accion == "abrir":
        if abierto:
            _gh("issue", "comment", abierto, "--body", texto)
        else:
            _gh("label", "create", ETIQUETA, "--color", "B60205", "--force",
                "--description", "El sitio dejó de actualizarse")
            dueño = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
            _gh("issue", "create", "--title", "El sitio de seguimiento dejó de actualizarse", "--body", texto,
                "--label", ETIQUETA, *(["--assignee", dueño] if dueño else []))
        print("Aviso abierto o actualizado.")
    elif accion == "cerrar" and abierto:
        _gh("issue", "close", abierto, "--comment", texto)
        print("Aviso cerrado: el sitio volvió a actualizarse.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
