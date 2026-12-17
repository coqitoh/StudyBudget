from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment, llistar_moviments, obtenir_moviment_per_id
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


def test_llistar_moviments_buit(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})

    with app.app_context():
        moviments = llistar_moviments(obtenir_connexio())

    assert moviments == []


def test_llistar_moviments_ordre_i_categoria(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades1 = _dades_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    dades2 = _dades_moviment(app, "DESPESA", "Transport", "Metro", "1,50", "2026-12-15")
    dades3 = _dades_moviment(app, "DESPESA", "Estudis", "Llibre", "15,00", "2026-12-15")

    with app.app_context():
        connexio = obtenir_connexio()
        id1 = crear_moviment(dades1, connexio)
        id2 = crear_moviment(dades2, connexio)
        id3 = crear_moviment(dades3, connexio)
        moviments = llistar_moviments(connexio)

    assert [m["concepte"] for m in moviments] == ["Llibre", "Metro", "Dinar"]
    assert [m["id"] for m in moviments] == [id3, id2, id1]
    assert moviments[0]["tipus"] == "DESPESA"
    assert moviments[0]["categoria_nom"] == "Estudis"


def test_obtenir_moviment_per_id_i_inexistent(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-11")

    with app.app_context():
        connexio = obtenir_connexio()
        moviment_id = crear_moviment(dades, connexio)
        moviment = obtenir_moviment_per_id(moviment_id, connexio)
        inexistent = obtenir_moviment_per_id(999999, connexio)

    assert moviment is not None
    assert moviment["id"] == moviment_id
    assert moviment["concepte"] == "Beca"
    assert moviment["import_centims"] == 25000
    assert moviment["tipus"] == "INGRES"
    assert moviment["categoria_nom"] == "Beca"
    assert inexistent is None


def _id_categoria(app, tipus: str, nom: str) -> int:
    with app.app_context():
        categoria = next(
            c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom
        )
        return int(categoria["id"])


def _crear_moviment(app, tipus: str, nom_categoria: str, concepte: str, import_text: str, data: str) -> int:
    dades = _dades_moviment(app, tipus, nom_categoria, concepte, import_text, data)
    with app.app_context():
        return crear_moviment(dades, obtenir_connexio())


def _estat_moviments(connexio):
    return [
        dict(fila)
        for fila in connexio.execute(
            """
            SELECT id, concepte, import_centims, data, categoria_id
            FROM Moviment
            ORDER BY id
            """
        ).fetchall()
    ]


def test_llistar_moviments_sense_filtres_equival_a_actual(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Transport", "Metro", "1,50", "2026-12-15")
    _crear_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-11-20")

    with app.app_context():
        connexio = obtenir_connexio()
        sense_filtres = llistar_moviments(connexio)
        amb_none = llistar_moviments(
            connexio, {"mes": None, "tipus": None, "categoria_id": None}
        )
        amb_buit = llistar_moviments(connexio, {})

    assert [m["id"] for m in sense_filtres] == [m["id"] for m in amb_none]
    assert [m["id"] for m in sense_filtres] == [m["id"] for m in amb_buit]


def test_llistar_moviments_filtre_mes_gs53(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    id_novembre = _crear_moviment(app, "DESPESA", "Menjar", "Dinar novembre", "8,50", "2026-11-30")
    id_desembre_1 = _crear_moviment(app, "DESPESA", "Transport", "Metro", "1,50", "2026-12-01")
    id_desembre_2 = _crear_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-20")

    with app.app_context():
        moviments = llistar_moviments(obtenir_connexio(), {"mes": "2026-12"})

    assert [m["id"] for m in moviments] == [id_desembre_2, id_desembre_1]
    assert all(m["data"].startswith("2026-12") for m in moviments)
    assert id_novembre not in [m["id"] for m in moviments]


def test_llistar_moviments_filtre_tipus_gs54(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    id_ingres = _crear_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-10")
    id_despesa = _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")

    with app.app_context():
        moviments = llistar_moviments(obtenir_connexio(), {"tipus": "DESPESA"})

    assert [m["id"] for m in moviments] == [id_despesa]
    assert moviments[0]["tipus"] == "DESPESA"
    assert id_ingres not in [m["id"] for m in moviments]


def test_llistar_moviments_filtre_categoria_gs55(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    id_menjar = _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Transport", "Metro", "1,50", "2026-12-10")
    categoria_menjar = _id_categoria(app, "DESPESA", "Menjar")

    with app.app_context():
        moviments = llistar_moviments(
            obtenir_connexio(), {"categoria_id": categoria_menjar}
        )

    assert [m["id"] for m in moviments] == [id_menjar]
    assert all(m["categoria_nom"] == "Menjar" for m in moviments)


def test_llistar_moviments_filtre_combinat_gs56(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    categoria_menjar = _id_categoria(app, "DESPESA", "Menjar")
    _crear_moviment(app, "DESPESA", "Menjar", "Menjar novembre", "5,00", "2026-11-15")
    id_desembre_antic = _crear_moviment(app, "DESPESA", "Menjar", "Menjar desembre 1", "6,00", "2026-12-10")
    id_desembre_nou = _crear_moviment(app, "DESPESA", "Menjar", "Menjar desembre 2", "7,00", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Transport", "Transport desembre", "1,50", "2026-12-10")
    _crear_moviment(app, "INGRES", "Beca", "Beca desembre", "100,00", "2026-12-10")

    with app.app_context():
        moviments = llistar_moviments(
            obtenir_connexio(),
            {"mes": "2026-12", "tipus": "DESPESA", "categoria_id": categoria_menjar},
        )

    assert [m["id"] for m in moviments] == [id_desembre_nou, id_desembre_antic]
    assert [m["concepte"] for m in moviments] == ["Menjar desembre 2", "Menjar desembre 1"]
    assert all(m["data"].startswith("2026-12") for m in moviments)
    assert all(m["tipus"] == "DESPESA" for m in moviments)
    assert all(m["categoria_nom"] == "Menjar" for m in moviments)


def test_llistar_moviments_filtre_sense_resultats(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-11-10")

    with app.app_context():
        moviments = llistar_moviments(obtenir_connexio(), {"mes": "2026-12"})

    assert moviments == []


def test_llistar_moviments_filtre_no_modifica_dades(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    categoria_menjar = _id_categoria(app, "DESPESA", "Menjar")
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Transport", "Metro", "1,50", "2026-12-11")

    with app.app_context():
        connexio = obtenir_connexio()
        abans = _estat_moviments(connexio)
        total_abans = connexio.execute("SELECT COUNT(*) AS total FROM Moviment").fetchone()["total"]
        resultat = llistar_moviments(
            connexio,
            {"mes": "2026-12", "tipus": "DESPESA", "categoria_id": categoria_menjar},
        )
        despres = _estat_moviments(connexio)
        total_despres = connexio.execute("SELECT COUNT(*) AS total FROM Moviment").fetchone()["total"]

    assert len(resultat) == 1
    assert abans == despres
    assert total_abans == total_despres == 2
