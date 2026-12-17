from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ARREL_PROJECTE = Path(__file__).resolve().parents[1]
if str(ARREL_PROJECTE) not in sys.path:
    sys.path.insert(0, str(ARREL_PROJECTE))

from src.app import create_app
from src.db import inicialitzar_base_de_dades, obtenir_connexio


def _obrir_connexio(ruta_bd: Path) -> sqlite3.Connection:
    connexio = sqlite3.connect(ruta_bd)
    connexio.row_factory = sqlite3.Row
    connexio.execute("PRAGMA foreign_keys = ON")
    return connexio


def _noms_taules(connexio: sqlite3.Connection) -> set[str]:
    files = connexio.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    return {fila["name"] for fila in files}


def _columnes(connexio: sqlite3.Connection, taula: str) -> dict[str, dict]:
    files = connexio.execute(f"PRAGMA table_info({taula})").fetchall()
    return {fila["name"]: dict(fila) for fila in files}


def _claus_foranes(connexio: sqlite3.Connection, taula: str) -> list[dict]:
    files = connexio.execute(f"PRAGMA foreign_key_list({taula})").fetchall()
    return [dict(fila) for fila in files]


def test_inicialitzacio_crea_taules(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        connexio = obtenir_connexio()
        taules = _noms_taules(connexio)

    assert "Categoria" in taules
    assert "Moviment" in taules


def test_estructura_taula_categoria(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        columnes = _columnes(obtenir_connexio(), "Categoria")

    assert set(columnes.keys()) == {"id", "nom", "tipus"}
    assert columnes["id"]["pk"] == 1
    assert columnes["nom"]["notnull"] == 1
    assert columnes["tipus"]["notnull"] == 1


def test_estructura_taula_moviment(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        connexio = obtenir_connexio()
        columnes = _columnes(connexio, "Moviment")
        fk = _claus_foranes(connexio, "Moviment")

    assert set(columnes.keys()) == {
        "id",
        "concepte",
        "import_centims",
        "data",
        "categoria_id",
    }
    assert columnes["id"]["pk"] == 1
    assert columnes["concepte"]["notnull"] == 1
    assert columnes["import_centims"]["notnull"] == 1
    assert columnes["data"]["notnull"] == 1
    assert columnes["categoria_id"]["notnull"] == 1

    assert len(fk) == 1
    assert fk[0]["table"] == "Categoria"
    assert fk[0]["from"] == "categoria_id"
    assert fk[0]["to"] == "id"


def test_claus_foranes_activades(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        valor = obtenir_connexio().execute("PRAGMA foreign_keys").fetchone()[0]

    assert valor == 1


def test_integritat_referencial_rebutja_categoria_inexistent(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        connexio = obtenir_connexio()
        with pytest.raises(sqlite3.IntegrityError):
            connexio.execute(
                """
                INSERT INTO Moviment (concepte, import_centims, data, categoria_id)
                VALUES (?, ?, ?, ?)
                """,
                ("Dinar", 850, "2026-12-10", 999),
            )


def test_inicialitzacio_no_elimina_dades_existents(tmp_path: Path):
    ruta_bd = tmp_path / "test.db"
    app = create_app({"TESTING": True, "DATABASE": str(ruta_bd)})

    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            "INSERT INTO Categoria (nom, tipus) VALUES (?, ?)",
            ("Categoria prova", "DESPESA"),
        )
        connexio.commit()
        inicialitzar_base_de_dades(connexio)
        files = connexio.execute(
            "SELECT nom, tipus FROM Categoria WHERE nom = ?",
            ("Categoria prova",),
        ).fetchall()
        total = connexio.execute("SELECT COUNT(*) AS total FROM Categoria").fetchone()["total"]

    assert len(files) == 1
    assert files[0]["nom"] == "Categoria prova"
    assert files[0]["tipus"] == "DESPESA"
    assert total == 11


def test_aillament_entre_bases_de_dades_temporals(tmp_path: Path):
    ruta_bd_1 = tmp_path / "app1.db"
    ruta_bd_2 = tmp_path / "app2.db"
    app1 = create_app({"TESTING": True, "DATABASE": str(ruta_bd_1)})
    app2 = create_app({"TESTING": True, "DATABASE": str(ruta_bd_2)})

    with app1.app_context():
        connexio1 = obtenir_connexio()
        connexio1.execute(
            "INSERT INTO Categoria (nom, tipus) VALUES (?, ?)",
            ("Categoria prova", "INGRES"),
        )
        connexio1.commit()

    with app2.app_context():
        connexio2 = obtenir_connexio()
        recompte = connexio2.execute(
            "SELECT COUNT(*) AS total FROM Categoria WHERE nom = ?",
            ("Categoria prova",),
        ).fetchone()

    assert recompte["total"] == 0

    with _obrir_connexio(ruta_bd_1) as connexio_real_1:
        total_1 = connexio_real_1.execute(
            "SELECT COUNT(*) AS total FROM Categoria WHERE nom = ?",
            ("Categoria prova",),
        ).fetchone()["total"]
    assert total_1 == 1
