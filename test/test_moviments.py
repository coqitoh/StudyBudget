from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ARREL_PROJECTE = Path(__file__).resolve().parents[1]
if str(ARREL_PROJECTE) not in sys.path:
    sys.path.insert(0, str(ARREL_PROJECTE))

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment
from src.validacio import ErrorValidacio


def _dades_moviment(app, tipus: str, nom_categoria: str, concepte: str, import_text: str, data: str) -> dict[str, str]:
    with app.app_context():
        categoria = next(
            c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom_categoria
        )
        categoria_id = str(categoria["id"])
    return {
        "tipus": tipus,
        "concepte": concepte,
        "import": import_text,
        "categoria_id": categoria_id,
        "data": data,
    }


def _obtenir_moviment(app):
    with app.app_context():
        return obtenir_connexio().execute(
            """
            SELECT m.id, m.concepte, m.import_centims, m.data, c.nom AS categoria_nom, c.tipus
            FROM Moviment m
            JOIN Categoria c ON c.id = m.categoria_id
            """
        ).fetchall()


def test_crear_despesa_valida(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")

    with app.app_context():
        moviment_id = crear_moviment(dades, obtenir_connexio())

    moviments = _obtenir_moviment(app)
    assert moviment_id > 0
    assert len(moviments) == 1
    assert moviments[0]["id"] == moviment_id
    assert moviments[0]["concepte"] == "Dinar"
    assert moviments[0]["import_centims"] == 850
    assert moviments[0]["categoria_nom"] == "Menjar"
    assert moviments[0]["tipus"] == "DESPESA"
    assert moviments[0]["data"] == "2026-12-10"


def test_crear_ingres_valid(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-10")

    with app.app_context():
        crear_moviment(dades, obtenir_connexio())

    moviments = _obtenir_moviment(app)
    assert len(moviments) == 1
    assert moviments[0]["import_centims"] == 25000
    assert moviments[0]["tipus"] == "INGRES"
    assert moviments[0]["categoria_nom"] == "Beca"


def test_identificadors_unics(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades1 = _dades_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    dades2 = _dades_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-10")

    with app.app_context():
        id1 = crear_moviment(dades1, obtenir_connexio())
        id2 = crear_moviment(dades2, obtenir_connexio())

    moviments = _obtenir_moviment(app)
    assert len(moviments) == 2
    assert id1 != id2


def test_dades_invalides_no_es_registren(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_moviment(app, "DESPESA", "Menjar", "Dinar", "abc", "2026-12-10")

    with app.app_context():
        with pytest.raises(ErrorValidacio):
            crear_moviment(dades, obtenir_connexio())
        total = obtenir_connexio().execute("SELECT COUNT(*) AS total FROM Moviment").fetchone()["total"]

    assert total == 0


def test_persistencia_despres_de_reiniciar(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})
    dades = _dades_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")

    with app.app_context():
        moviment_id = crear_moviment(dades, obtenir_connexio())

    app2 = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})
    with app2.app_context():
        fila = obtenir_connexio().execute(
            "SELECT id, concepte, import_centims, data, categoria_id FROM Moviment WHERE id = ?",
            (moviment_id,),
        ).fetchone()

    assert fila is not None
    assert fila["id"] == moviment_id
    assert fila["concepte"] == "Dinar"
    assert fila["import_centims"] == 850
    assert fila["data"] == "2026-12-10"


def test_insercio_usa_consulta_parametritzada_text_sql(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_moviment(
        app,
        "DESPESA",
        "Menjar",
        "'); DROP TABLE Moviment; --",
        "8,50",
        "2026-12-10",
    )

    with app.app_context():
        crear_moviment(dades, obtenir_connexio())
        taules = obtenir_connexio().execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='Moviment'"
        ).fetchall()
        fila = obtenir_connexio().execute("SELECT concepte FROM Moviment").fetchone()

    assert len(taules) == 1
    assert fila["concepte"] == "'); DROP TABLE Moviment; --"
