from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment
from src.objectius import crear_objectiu
from src.resum import formatar_import_centims


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _crear_objectiu(app, nom: str, import_text: str) -> int:
    with app.app_context():
        return crear_objectiu(
            {"nom": nom, "import_objectiu": import_text}, obtenir_connexio()
        )


def _crear_aportacio(app, objectiu_id: int, import_centims: int, data: str) -> None:
    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            "INSERT INTO Aportacio (objectiu_id, import_centims, data) VALUES (?, ?, ?)",
            (objectiu_id, import_centims, data),
        )
        connexio.commit()


def _crear_ingres(app, import_text: str) -> None:
    with app.app_context():
        connexio = obtenir_connexio()
        categoria = next(
            c for c in llistar_categories_per_tipus("INGRES", connexio) if c["nom"] == "Sou"
        )
        crear_moviment(
            {
                "tipus": "INGRES",
                "concepte": "Sou",
                "import": import_text,
                "categoria_id": str(categoria["id"]),
                "data": "2026-12-10",
            },
            connexio,
        )


def test_gs86_progres_parcial(tmp_path: Path):
    app = _app(tmp_path)
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    _crear_aportacio(app, objectiu_id, 5000, "2026-12-10")
    _crear_aportacio(app, objectiu_id, 10000, "2026-12-11")

    cos = app.test_client().get(f"/objectius/{objectiu_id}").data.decode("utf-8")

    assert "150,00 €" in cos
    assert "50%" in cos
    assert "Objectiu assolit" not in cos
    assert 'width: 50%' in cos


def test_gs87_objectiu_assolit_i_superat(tmp_path: Path):
    app = _app(tmp_path)
    objectiu_id = _crear_objectiu(app, "Fons", "100.00")
    _crear_aportacio(app, objectiu_id, 10000, "2026-12-10")
    client = app.test_client()

    cos = client.get(f"/objectius/{objectiu_id}").data.decode("utf-8")
    assert "100,00 €" in cos
    assert "100%" in cos
    assert "Objectiu assolit" in cos
    assert 'width: 100%' in cos

    _crear_aportacio(app, objectiu_id, 2500, "2026-12-11")
    cos = client.get(f"/objectius/{objectiu_id}").data.decode("utf-8")
    assert "125,00 €" in cos
    assert "125%" in cos
    assert "Objectiu assolit" in cos
    assert 'width: 100%' in cos


def test_gs88_actualitzacio_i_independencia_del_saldo(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "100.00")
    _crear_ingres(app, "200.00")

    def resum():
        r = client.get("/").data.decode("utf-8")
        return "200,00 €" in r

    assert "0%" in client.get(f"/objectius/{objectiu_id}").data.decode("utf-8")
    assert resum()

    client.post(f"/objectius/{objectiu_id}/aportacions/nova", data={"import": "50.00", "data": "2026-12-10"})
    assert "50%" in client.get(f"/objectius/{objectiu_id}").data.decode("utf-8")
    assert resum()

    client.post(f"/objectius/{objectiu_id}/editar", data={"nom": "Viatge", "import_objectiu": "200.00"})
    assert "25%" in client.get(f"/objectius/{objectiu_id}").data.decode("utf-8")
    assert resum()

    with app.app_context():
        aid = obtenir_connexio().execute("SELECT id FROM Aportacio WHERE objectiu_id=?", (objectiu_id,)).fetchone()["id"]
    client.post(f"/objectius/{objectiu_id}/aportacions/{aid}/eliminar")
    assert "0%" in client.get(f"/objectius/{objectiu_id}").data.decode("utf-8")
    assert resum()


def test_gs94_alternativa_textual_progres(tmp_path: Path):
    app = _app(tmp_path)
    objectiu_id = _crear_objectiu(app, "Ordinador", "500.00")
    _crear_aportacio(app, objectiu_id, 12500, "2026-12-10")

    cos = app.test_client().get(f"/objectius/{objectiu_id}").data.decode("utf-8")
    assert "Ordinador" in cos
    assert "500,00 €" in cos
    assert "125,00 €" in cos
    assert "25%" in cos
    assert "Progrés de l&#39;objectiu Ordinador: 25%" in cos or "Progrés de l'objectiu Ordinador: 25%" in cos


def test_gs99_precisio_enter_centims(tmp_path: Path):
    app = _app(tmp_path)
    objectiu_id = _crear_objectiu(app, "Precisió", "1.00")
    _crear_aportacio(app, objectiu_id, 10, "2026-12-10")
    _crear_aportacio(app, objectiu_id, 20, "2026-12-11")

    cos = app.test_client().get(f"/objectius/{objectiu_id}").data.decode("utf-8")
    assert "0,30 €" in cos
    assert "30%" in cos
    assert formatar_import_centims(30) == "0,30 €"
