from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment, obtenir_moviment_per_id


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _id_categoria(app, tipus: str, nom: str) -> str:
    with app.app_context():
        categoria = next(c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom)
        return str(categoria["id"])


def _crear_dos_moviments(app):
    with app.app_context():
        connexio = obtenir_connexio()
        despesa = crear_moviment(
            {
                "tipus": "DESPESA",
                "concepte": "Dinar",
                "import": "8,50",
                "categoria_id": _id_categoria(app, "DESPESA", "Menjar"),
                "data": "2026-12-10",
            },
            connexio,
        )
        ingres = crear_moviment(
            {
                "tipus": "INGRES",
                "concepte": "Beca",
                "import": "250.00",
                "categoria_id": _id_categoria(app, "INGRES", "Beca"),
                "data": "2026-12-10",
            },
            connexio,
        )
    return despesa, ingres


def test_get_eliminar_mostra_confirmacio_sense_modificar(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    despesa, ingres = _crear_dos_moviments(app)

    resposta = client.get(f"/moviments/{despesa}/eliminar")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "Eliminar moviment" in cos
    assert str(despesa) in cos
    assert "Confirmar eliminació" in cos
    assert "Cancel·lar" in cos

    with app.app_context():
        assert obtenir_moviment_per_id(despesa, obtenir_connexio()) is not None
        assert obtenir_moviment_per_id(ingres, obtenir_connexio()) is not None


def test_confirmar_eliminacio_elimina_nomes_seleccionat(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    despesa, ingres = _crear_dos_moviments(app)

    resposta = client.post(f"/moviments/{despesa}/eliminar")
    assert resposta.status_code == 303
    assert resposta.headers["Location"].startswith("/?")

    confirmacio = client.get(resposta.headers["Location"]).data.decode("utf-8")
    assert "Moviment eliminat correctament." in confirmacio

    with app.app_context():
        connexio = obtenir_connexio()
        assert obtenir_moviment_per_id(despesa, connexio) is None
        moviment2 = obtenir_moviment_per_id(ingres, connexio)
        assert moviment2 is not None
        assert moviment2["concepte"] == "Beca"
        assert moviment2["import_centims"] == 25000


def test_cancelar_eliminacio_conserva_moviments(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    despesa, ingres = _crear_dos_moviments(app)

    assert client.get("/").status_code == 200

    with app.app_context():
        connexio = obtenir_connexio()
        assert obtenir_moviment_per_id(despesa, connexio) is not None
        assert obtenir_moviment_per_id(ingres, connexio) is not None


def test_eliminar_inexistent_retorna_404(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    despesa, ingres = _crear_dos_moviments(app)

    assert client.get("/moviments/999/eliminar").status_code == 404
    assert client.post("/moviments/999/eliminar").status_code == 404

    with app.app_context():
        connexio = obtenir_connexio()
        assert obtenir_moviment_per_id(despesa, connexio) is not None
        assert obtenir_moviment_per_id(ingres, connexio) is not None


def test_eliminacio_actualitza_resum(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    despesa, ingres = _crear_dos_moviments(app)

    resposta = client.post(f"/moviments/{despesa}/eliminar")
    cos = client.get(resposta.headers["Location"]).data.decode("utf-8")

    assert "250,00 €" in cos
    assert "0,00 €" in cos
    assert "250,00 €" in cos
