from __future__ import annotations

import sys
from pathlib import Path

ARREL_PROJECTE = Path(__file__).resolve().parents[1]
if str(ARREL_PROJECTE) not in sys.path:
    sys.path.insert(0, str(ARREL_PROJECTE))

from src.app import create_app
from src.db import (
    inicialitzar_base_de_dades,
    inicialitzar_categories,
    llistar_categories_per_tipus,
    obtenir_categoria_per_id,
    obtenir_connexio,
)


CATEGORIES_DESPESA = [
    "Menjar",
    "Transport",
    "Estudis",
    "Oci",
    "Habitatge",
    "Altres despeses",
]
CATEGORIES_INGRES = ["Sou", "Beca", "Ajuda familiar", "Altres ingressos"]


def test_inicialitzacio_crea_10_categories(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        connexio = obtenir_connexio()
        total = connexio.execute("SELECT COUNT(*) AS total FROM Categoria").fetchone()["total"]
        despeses = connexio.execute(
            "SELECT COUNT(*) AS total FROM Categoria WHERE tipus = 'DESPESA'"
        ).fetchone()["total"]
        ingressos = connexio.execute(
            "SELECT COUNT(*) AS total FROM Categoria WHERE tipus = 'INGRES'"
        ).fetchone()["total"]

    assert total == 10
    assert despeses == 6
    assert ingressos == 4


def test_categories_predefinides_coincideixen_amb_especificacio(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        despeses = [c["nom"] for c in llistar_categories_per_tipus("DESPESA")]
        ingressos = [c["nom"] for c in llistar_categories_per_tipus("INGRES")]

    assert despeses == CATEGORIES_DESPESA
    assert ingressos == CATEGORIES_INGRES


def test_reinicialitzar_no_duplica_categories(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        connexio = obtenir_connexio()
        inicialitzar_base_de_dades(connexio)
        inicialitzar_categories(connexio)
        total = connexio.execute("SELECT COUNT(*) AS total FROM Categoria").fetchone()["total"]

    assert total == 10


def test_reiniciar_app_no_duplica_categories(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    create_app({"TESTING": True, "DATABASE": str(ruta_bd)})
    app2 = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app2.app_context():
        total = obtenir_connexio().execute(
            "SELECT COUNT(*) AS total FROM Categoria"
        ).fetchone()["total"]

    assert total == 10


def test_consulta_categoria_per_id(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        categoria = llistar_categories_per_tipus("INGRES")[0]
        trobada = obtenir_categoria_per_id(categoria["id"])
        inexistent = obtenir_categoria_per_id(999999)

    assert trobada is not None
    assert trobada["id"] == categoria["id"]
    assert trobada["nom"] == categoria["nom"]
    assert trobada["tipus"] == "INGRES"
    assert inexistent is None


def test_llistar_categories_per_tipus_filtra_correctament(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        despeses = llistar_categories_per_tipus("DESPESA")
        ingressos = llistar_categories_per_tipus("INGRES")

    assert len(despeses) == 6
    assert all(c["tipus"] == "DESPESA" for c in despeses)
    assert len(ingressos) == 4
    assert all(c["tipus"] == "INGRES" for c in ingressos)
