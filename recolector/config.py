import json
from dataclasses import dataclass, field
from pathlib import Path

from .util import normalizar


@dataclass
class Legislador:
    slug: str
    id_portal: int
    nombre_portal: str
    nombre_mostrar: str
    departamental: bool = False
    alias: list[str] = field(default_factory=list)
    cargo: str | None = None

    def es_autor(self, nombre: str) -> bool:
        n = normalizar(nombre)
        return any(n == normalizar(x) for x in [self.nombre_portal, *self.alias])


@dataclass
class Config:
    legisladores: list[Legislador]
    etapas: dict
    ajustes: dict
    # Proyectos que el bloque sigue aunque no los haya firmado, con su posición opcional:
    # [{"numero": "44749/L/25", "posicion": "Votó a favor en general…"}]
    destacados: list[dict] = field(default_factory=list)


def _leer(ruta: Path):
    return json.loads(ruta.read_text(encoding="utf-8"))


def cargar_config(raiz: Path) -> Config:
    d = Path(raiz) / "config"
    return Config(
        legisladores=[Legislador(**x) for x in _leer(d / "legisladores.json")],
        etapas=_leer(d / "etapas.json"),
        ajustes=_leer(d / "ajustes.json"),
        destacados=_leer(d / "destacados.json") if (d / "destacados.json").exists() else [],
    )
