from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio


ARREL = Path(__file__).resolve().parents[1]


def _app(ruta_bd: Path):
    return create_app({"TESTING": True, "DATABASE": str(ruta_bd)})


def _id_categoria(app, tipus: str, nom: str) -> str:
    with app.app_context():
        categoria = next(c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom)
        return str(categoria["id"])


def _post_moviment(client, categoria_id: str, **overrides):
    dades = {
        "tipus": "DESPESA",
        "concepte": "Dinar",
        "import": "8,50",
        "categoria_id": categoria_id,
        "data": "2026-12-10",
    }
    dades.update(overrides)
    return client.post("/moviments/nou", data=dades)


def _contingut_bd_real() -> bytes | None:
    ruta_real = ARREL / "data" / "studybudget.db"
    if not ruta_real.exists():
        return None
    return ruta_real.read_bytes()


def test_gs44_concepte_amb_sintaxi_sql_es_emmagatzema_com_a_text(tmp_path: Path):
    app = _app(tmp_path / "test.db")
    client = app.test_client()
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")
    concepte = "'); DROP TABLE Moviment; --"

    resposta = _post_moviment(client, categoria_id, concepte=concepte)

    assert resposta.status_code == 303
    with app.app_context():
        connexio = obtenir_connexio()
        taules = connexio.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='Moviment'"
        ).fetchall()
        files = connexio.execute("SELECT concepte FROM Moviment").fetchall()

    assert len(taules) == 1
    assert [fila["concepte"] for fila in files] == [concepte]


def test_gs45_contingut_html_injectat_no_s_executa(tmp_path: Path):
    app = _app(tmp_path / "test.db")
    client = app.test_client()
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")
    concepte = "<script>alert(1)</script>"

    assert _post_moviment(client, categoria_id, concepte=concepte).status_code == 303
    cos = client.get("/").data.decode("utf-8")

    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in cos
    assert "<script>alert(1)</script>" not in cos


def test_gs46_peticio_directa_amb_import_negatiu_no_registra(tmp_path: Path):
    app = _app(tmp_path / "test.db")
    client = app.test_client()
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")

    resposta = _post_moviment(client, categoria_id, **{"import": "-5"})
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert "L&#39;import ha de ser superior a zero." in cos
    with app.app_context():
        total = obtenir_connexio().execute(
            "SELECT COUNT(*) AS total FROM Moviment"
        ).fetchone()["total"]
    assert total == 0


def test_gs47_dues_aplicacions_usen_bases_temporals_aillades(tmp_path: Path):
    abans = _contingut_bd_real()
    app1 = _app(tmp_path / "app1" / "test.db")
    app2 = _app(tmp_path / "app2" / "test.db")

    assert _post_moviment(app1.test_client(), _id_categoria(app1, "DESPESA", "Menjar")).status_code == 303

    with app1.app_context():
        total1 = obtenir_connexio().execute(
            "SELECT COUNT(*) AS total FROM Moviment"
        ).fetchone()["total"]
    with app2.app_context():
        total2 = obtenir_connexio().execute(
            "SELECT COUNT(*) AS total FROM Moviment"
        ).fetchone()["total"]

    assert total1 == 1
    assert total2 == 0
    assert _contingut_bd_real() == abans


def test_gs50_consultes_get_no_modifiquen_les_dades(tmp_path: Path):
    app = _app(tmp_path / "test.db")
    client = app.test_client()
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")
    moviment_id = 1
    assert _post_moviment(client, categoria_id, concepte="Dinar").status_code == 303

    sentencia = (
        "SELECT id, concepte, import_centims, data, categoria_id "
        "FROM Moviment ORDER BY id"
    )
    with app.app_context():
        abans = [tuple(fila) for fila in obtenir_connexio().execute(sentencia).fetchall()]

    for ruta in [
        "/",
        "/moviments/nou",
        f"/moviments/{moviment_id}/editar",
        f"/moviments/{moviment_id}/eliminar",
        "/moviments/999/editar",
        "/moviments/999/eliminar",
    ]:
        resposta = client.get(ruta)
        assert resposta.status_code in {200, 404}

    with app.app_context():
        despres = [tuple(fila) for fila in obtenir_connexio().execute(sentencia).fetchall()]

    assert abans == despres
    assert len(despres) == 1


def test_rnf04_claus_foranes_actives_en_connexions_independents(tmp_path: Path):
    app1 = _app(tmp_path / "app1.db")
    app2 = _app(tmp_path / "app2.db")

    with app1.app_context():
        claus1 = obtenir_connexio().execute("PRAGMA foreign_keys").fetchone()[0]
    with app2.app_context():
        claus2 = obtenir_connexio().execute("PRAGMA foreign_keys").fetchone()[0]

    assert claus1 == 1
    assert claus2 == 1

    with app1.app_context():
        connexio = obtenir_connexio()
        with pytest.raises(sqlite3.IntegrityError):
            connexio.execute(
                """
                INSERT INTO Moviment (concepte, import_centims, data, categoria_id)
                VALUES (?, ?, ?, ?)
                """,
                ("Dinar", 850, "2026-12-10", 999),
            )
        total = connexio.execute(
            "SELECT COUNT(*) AS total FROM Moviment"
        ).fetchone()["total"]

    assert total == 0


def test_vt07_consultes_sql_sense_interpolacio(tmp_path: Path):
    fitxers = ["src/app.py", "src/db.py", "src/moviments.py", "src/resum.py", "src/validacio.py"]

    for nom_fitxer in fitxers:
        codi = (ARREL / nom_fitxer).read_text(encoding="utf-8")
        assert 'execute(f"' not in codi
        assert 'executemany(f"' not in codi
        assert 'executescript(f"' not in codi
        assert ".format(" not in codi

    codi_moviments = (ARREL / "src" / "moviments.py").read_text(encoding="utf-8")
    assert "INSERT INTO Moviment" in codi_moviments
    assert "VALUES (?, ?, ?, ?)" in codi_moviments
    assert "WHERE id = ?" in codi_moviments


def test_vt07_imports_representats_amb_enters_en_centims(tmp_path: Path):
    for nom_fitxer in ["src/validacio.py", "src/resum.py", "src/moviments.py", "src/app.py"]:
        codi = (ARREL / nom_fitxer).read_text(encoding="utf-8")
        assert "float(" not in codi

    codi_validacio = (ARREL / "src" / "validacio.py").read_text(encoding="utf-8")
    assert "from decimal import Decimal" in codi_validacio
    assert "to_integral_value" in codi_validacio

    app = _app(tmp_path / "test.db")
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")
    assert _post_moviment(app.test_client(), categoria_id, **{"import": "0.10"}).status_code == 303

    with app.app_context():
        import_centims = obtenir_connexio().execute(
            "SELECT import_centims FROM Moviment"
        ).fetchone()["import_centims"]

    assert isinstance(import_centims, int)
    assert import_centims == 10
