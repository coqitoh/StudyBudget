from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment, llistar_moviments
from src.objectius import crear_objectiu
from src.pressupostos import desar_pressupost


ARREL = Path(__file__).resolve().parents[1]


def _app(ruta_bd: Path):
    return create_app({"TESTING": True, "DATABASE": str(ruta_bd)})


def _id_categoria(app, tipus: str, nom: str) -> str:
    with app.app_context():
        categoria = next(c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom)
        return str(categoria["id"])


def _crear_moviment(app, concepte="Dinar", import_text="8.50", data="2026-12-10"):
    with app.app_context():
        connexio = obtenir_connexio()
        return crear_moviment(
            {
                "tipus": "DESPESA",
                "concepte": concepte,
                "import": import_text,
                "categoria_id": _id_categoria(app, "DESPESA", "Menjar"),
                "data": data,
            },
            connexio,
        )


def _snapshot(app):
    with app.app_context():
        connexio = obtenir_connexio()
        return {
            "pressupostos": [tuple(f) for f in connexio.execute("SELECT mes, limit_centims FROM Pressupost ORDER BY mes").fetchall()],
            "objectius": [tuple(f) for f in connexio.execute("SELECT id, nom, import_objectiu_centims FROM ObjectiuEstalvi ORDER BY id").fetchall()],
            "aportacions": [tuple(f) for f in connexio.execute("SELECT id, objectiu_id, import_centims, data FROM Aportacio ORDER BY id").fetchall()],
            "moviments": [tuple(f) for f in connexio.execute("SELECT id, concepte, import_centims, data, categoria_id FROM Moviment ORDER BY id").fetchall()],
        }


def test_gs89_persistencia_ampliada_despres_reinici(tmp_path: Path):
    ruta = tmp_path / "app.db"
    app = _app(ruta)
    with app.app_context():
        connexio = obtenir_connexio()
        desar_pressupost({"mes": "2026-12", "limit": "100.00"}, connexio)
        oid = crear_objectiu({"nom": "Viatge", "import_objectiu": "300.00"}, connexio)
        connexio.execute(
            "INSERT INTO Aportacio (objectiu_id, import_centims, data) VALUES (?, ?, ?)",
            (oid, 5000, "2026-12-10"),
        )
        connexio.commit()
        abans = _snapshot(app)

    app2 = _app(ruta)
    with app2.app_context():
        despres = _snapshot(app2)

    assert despres == abans
    assert despres["pressupostos"] == [("2026-12", 10000)]
    assert despres["objectius"][0][1:] == ("Viatge", 30000)
    assert despres["aportacions"][0][1:] == (despres["objectius"][0][0], 5000, "2026-12-10")


def test_gs96_consultes_get_noves_no_modifiquen_dades(tmp_path: Path):
    app = _app(tmp_path / "test.db")
    with app.app_context():
        connexio = obtenir_connexio()
        desar_pressupost({"mes": "2026-12", "limit": "100.00"}, connexio)
        oid = crear_objectiu({"nom": "Viatge", "import_objectiu": "300.00"}, connexio)
        connexio.execute(
            "INSERT INTO Aportacio (objectiu_id, import_centims, data) VALUES (?, ?, ?)",
            (oid, 5000, "2026-12-10"),
        )
        connexio.commit()
        aid = connexio.execute("SELECT id FROM Aportacio").fetchone()["id"]
    abans = _snapshot(app)
    client = app.test_client()

    rutes = [
        "/?mes=2026-12",
        "/resum?mes=2026-12",
        "/pressupost?mes=2026-12",
        "/objectius",
        "/objectius/nou",
        f"/objectius/{oid}",
        f"/objectius/{oid}/editar",
        f"/objectius/{oid}/eliminar",
        f"/objectius/{oid}/aportacions/nova",
        f"/objectius/{oid}/aportacions/{aid}/eliminar",
        "/moviments/exportar?mes=2026-12",
        "/objectius/999",
    ]
    for ruta in rutes:
        resposta = client.get(ruta)
        assert resposta.status_code in {200, 404}

    assert _snapshot(app) == abans


def test_gs97_integritat_aportacio_objectiu_inexistent(tmp_path: Path):
    app = _app(tmp_path / "test.db")
    with app.app_context():
        connexio = obtenir_connexio()
        with pytest.raises(sqlite3.IntegrityError):
            connexio.execute(
                "INSERT INTO Aportacio (objectiu_id, import_centims, data) VALUES (?, ?, ?)",
                (999, 100, "2026-12-10"),
            )
        total = connexio.execute("SELECT COUNT(*) AS t FROM Aportacio").fetchone()["t"]
    assert total == 0


def test_gs100_totals_globals_no_canvien_amb_filtres(tmp_path: Path):
    app = _app(tmp_path / "test.db")
    _crear_moviment(app, "Dinar", "8.50", "2026-12-10")
    _crear_moviment(app, "Sopar", "10.00", "2026-11-10")
    client = app.test_client()
    complet = client.get("/").data.decode("utf-8")
    filtrat = client.get("/?mes=2026-12").data.decode("utf-8")
    assert "18,50 €" in complet
    assert "18,50 €" in filtrat


def test_vt11_consultes_sql_parametritzades_sense_interpolacio():
    fitxers = [
        "src/app.py",
        "src/db.py",
        "src/moviments.py",
        "src/objectius.py",
        "src/pressupostos.py",
        "src/resum.py",
        "src/validacio.py",
    ]
    for nom_fitxer in fitxers:
        codi = (ARREL / nom_fitxer).read_text(encoding="utf-8")
        assert 'execute(f"' not in codi, nom_fitxer
        assert "executemany(f\"" not in codi, nom_fitxer
        assert 'executescript(f"' not in codi, nom_fitxer
        assert ".format(" not in codi, nom_fitxer


def test_vt11_sense_float_ni_dependencies_noves():
    for nom_fitxer in [
        "src/app.py",
        "src/db.py",
        "src/moviments.py",
        "src/objectius.py",
        "src/pressupostos.py",
        "src/resum.py",
        "src/validacio.py",
    ]:
        codi = (ARREL / nom_fitxer).read_text(encoding="utf-8")
        assert "float(" not in codi

    req = (ARREL / "requirements.txt").read_text(encoding="utf-8").lower()
    assert "flask" in req
    assert "pytest" in req
    for prohibida in ["pandas", "matplotlib", "sqlalchemy", "bootstrap", "chart"]:
        assert prohibida not in req
