from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from src.app import create_app
from src.db import inicialitzar_base_de_dades, obtenir_connexio

TAULES_NOVES = ("Pressupost", "ObjectiuEstalvi", "Aportacio")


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


def _crear_app(ruta_bd: Path):
    return create_app({"TESTING": True, "DATABASE": str(ruta_bd)})


def test_inicialitzacio_crea_les_tres_taules_noves(tmp_path: Path):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        taules = _noms_taules(obtenir_connexio())

    for taula in TAULES_NOVES:
        assert taula in taules


def test_estructura_taula_pressupost(tmp_path: Path):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        columnes = _columnes(obtenir_connexio(), "Pressupost")

    assert set(columnes) == {"id", "mes", "limit_centims"}
    assert columnes["id"]["pk"] == 1
    assert columnes["mes"]["notnull"] == 1
    assert columnes["limit_centims"]["notnull"] == 1


def test_estructura_taula_objectiu_estalvi(tmp_path: Path):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        columnes = _columnes(obtenir_connexio(), "ObjectiuEstalvi")

    assert set(columnes) == {"id", "nom", "import_objectiu_centims"}
    assert columnes["id"]["pk"] == 1
    assert columnes["nom"]["notnull"] == 1
    assert columnes["import_objectiu_centims"]["notnull"] == 1


def test_estructura_taula_aportacio(tmp_path: Path):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        connexio = obtenir_connexio()
        columnes = _columnes(connexio, "Aportacio")
        claus_foranes = _claus_foranes(connexio, "Aportacio")

    assert set(columnes) == {"id", "objectiu_id", "import_centims", "data"}
    assert columnes["id"]["pk"] == 1
    assert columnes["objectiu_id"]["notnull"] == 1
    assert columnes["import_centims"]["notnull"] == 1
    assert columnes["data"]["notnull"] == 1

    assert len(claus_foranes) == 1
    assert claus_foranes[0]["table"] == "ObjectiuEstalvi"
    assert claus_foranes[0]["from"] == "objectiu_id"
    assert claus_foranes[0]["to"] == "id"
    assert claus_foranes[0]["on_delete"] == "CASCADE"


def test_gs51_gs93_migracio_idempotent_conserva_dades(tmp_path: Path):
    ruta_bd = tmp_path / "antiga.db"
    app = _crear_app(ruta_bd)

    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            """
            INSERT INTO Moviment (concepte, import_centims, data, categoria_id)
            VALUES (?, ?, ?, ?)
            """,
            ("Dinar", 850, "2026-12-10", 1),
        )
        connexio.commit()
        connexio.executescript(
            """
            DROP TABLE Aportacio;
            DROP TABLE ObjectiuEstalvi;
            DROP TABLE Pressupost;
            """
        )

    connexio = _obrir_connexio(ruta_bd)
    inicialitzar_base_de_dades(connexio)
    inicialitzar_base_de_dades(connexio)

    moviment = connexio.execute(
        """
        SELECT concepte, import_centims, data, categoria_id
        FROM Moviment
        WHERE id = 1
        """
    ).fetchone()
    total_categories = connexio.execute(
        "SELECT COUNT(*) AS total FROM Categoria"
    ).fetchone()["total"]
    total_taules_noves = connexio.execute(
        """
        SELECT COUNT(*) AS total
        FROM sqlite_master
        WHERE type = 'table' AND name IN (?, ?, ?)
        """,
        TAULES_NOVES,
    ).fetchone()["total"]

    assert tuple(moviment) == ("Dinar", 850, "2026-12-10", 1)
    assert total_categories == 10
    assert total_taules_noves == 3
    connexio.close()


def test_valors_limit_acceptats(tmp_path: Path):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            "INSERT INTO Pressupost (mes, limit_centims) VALUES (?, ?)",
            ("0001-01", 1),
        )
        connexio.execute(
            "INSERT INTO Pressupost (mes, limit_centims) VALUES (?, ?)",
            ("9999-12", 99999999),
        )
        connexio.execute(
            """
            INSERT INTO ObjectiuEstalvi (nom, import_objectiu_centims)
            VALUES (?, ?)
            """,
            ("Objectiu", 1),
        )
        objectiu_id = connexio.execute(
            "SELECT last_insert_rowid() AS id"
        ).fetchone()["id"]
        connexio.execute(
            """
            INSERT INTO Aportacio (objectiu_id, import_centims, data)
            VALUES (?, ?, ?)
            """,
            (objectiu_id, 1, "0001-01-01"),
        )
        connexio.execute(
            """
            INSERT INTO Aportacio (objectiu_id, import_centims, data)
            VALUES (?, ?, ?)
            """,
            (objectiu_id, 99999999, "9999-12-31"),
        )
        connexio.commit()

        totals = {
            "pressupostos": connexio.execute(
                "SELECT COUNT(*) AS total FROM Pressupost"
            ).fetchone()["total"],
            "objectius": connexio.execute(
                "SELECT COUNT(*) AS total FROM ObjectiuEstalvi"
            ).fetchone()["total"],
            "aportacions": connexio.execute(
                "SELECT COUNT(*) AS total FROM Aportacio"
            ).fetchone()["total"],
        }

    assert totals == {"pressupostos": 2, "objectius": 1, "aportacions": 2}


@pytest.mark.parametrize(
    ("mes", "limit_centims"),
    [
        ("2026-1", 100),
        ("0000-01", 100),
        ("2026-00", 100),
        ("2026-13", 100),
        ("2026-12", 0),
        ("2026-12", 100000000),
    ],
)
def test_pressupost_invalid_rebutjat(
    tmp_path: Path, mes: str, limit_centims: int
):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        connexio = obtenir_connexio()
        with pytest.raises(sqlite3.IntegrityError):
            connexio.execute(
                "INSERT INTO Pressupost (mes, limit_centims) VALUES (?, ?)",
                (mes, limit_centims),
            )


def test_mes_pressupost_unic(tmp_path: Path):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            "INSERT INTO Pressupost (mes, limit_centims) VALUES (?, ?)",
            ("2026-12", 1000),
        )
        with pytest.raises(sqlite3.IntegrityError):
            connexio.execute(
                "INSERT INTO Pressupost (mes, limit_centims) VALUES (?, ?)",
                ("2026-12", 2000),
            )


@pytest.mark.parametrize(
    ("nom", "import_objectiu_centims"),
    [
        ("", 100),
        (" " * 101, 100),
        ("Objectiu", 0),
        ("Objectiu", 100000000),
    ],
)
def test_objectiu_invalid_rebutjat(
    tmp_path: Path, nom: str, import_objectiu_centims: int
):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        connexio = obtenir_connexio()
        with pytest.raises(sqlite3.IntegrityError):
            connexio.execute(
                """
                INSERT INTO ObjectiuEstalvi (nom, import_objectiu_centims)
                VALUES (?, ?)
                """,
                (nom, import_objectiu_centims),
            )


def test_nom_objectiu_de_100_caracters_despres_de_retallar(tmp_path: Path):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            """
            INSERT INTO ObjectiuEstalvi (nom, import_objectiu_centims)
            VALUES (?, ?)
            """,
            (" " + "a" * 100 + " ", 100),
        )
        connexio.commit()
        noms = connexio.execute(
            "SELECT nom FROM ObjectiuEstalvi"
        ).fetchall()

    assert [fila["nom"] for fila in noms] == [" " + "a" * 100 + " "]


def test_gs97_aportacio_orfena_rebutjada(tmp_path: Path):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        connexio = obtenir_connexio()
        with pytest.raises(sqlite3.IntegrityError):
            connexio.execute(
                """
                INSERT INTO Aportacio (objectiu_id, import_centims, data)
                VALUES (?, ?, ?)
                """,
                (999, 100, "2026-12-10"),
            )
        total = connexio.execute(
            "SELECT COUNT(*) AS total FROM Aportacio"
        ).fetchone()["total"]

    assert total == 0


@pytest.mark.parametrize(
    ("import_centims", "data"),
    [
        (0, "2026-12-10"),
        (100000000, "2026-12-10"),
        (100, "2026-02-30"),
        (100, "0000-01-01"),
        (100, "10/12/2026"),
    ],
)
def test_aportacio_invalid_rebutjada(
    tmp_path: Path, import_centims: int, data: str
):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            """
            INSERT INTO ObjectiuEstalvi (nom, import_objectiu_centims)
            VALUES (?, ?)
            """,
            ("Objectiu", 10000),
        )
        objectiu_id = connexio.execute(
            "SELECT last_insert_rowid() AS id"
        ).fetchone()["id"]
        with pytest.raises(sqlite3.IntegrityError):
            connexio.execute(
                """
                INSERT INTO Aportacio (objectiu_id, import_centims, data)
                VALUES (?, ?, ?)
                """,
                (objectiu_id, import_centims, data),
            )


def test_eliminar_objectiu_elimina_aportacions(tmp_path: Path):
    app = _crear_app(tmp_path / "test.db")

    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            """
            INSERT INTO ObjectiuEstalvi (nom, import_objectiu_centims)
            VALUES (?, ?)
            """,
            ("Objectiu", 10000),
        )
        objectiu_id = connexio.execute(
            "SELECT last_insert_rowid() AS id"
        ).fetchone()["id"]
        connexio.execute(
            """
            INSERT INTO Aportacio (objectiu_id, import_centims, data)
            VALUES (?, ?, ?)
            """,
            (objectiu_id, 100, "2026-12-10"),
        )
        connexio.commit()
        connexio.execute(
            "DELETE FROM ObjectiuEstalvi WHERE id = ?",
            (objectiu_id,),
        )
        connexio.commit()
        total = connexio.execute(
            "SELECT COUNT(*) AS total FROM Aportacio"
        ).fetchone()["total"]

    assert total == 0
