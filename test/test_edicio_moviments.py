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


def _crear_moviment_base(app):
    dades = {
        "tipus": "DESPESA",
        "concepte": "Dinar",
        "import": "8,50",
        "categoria_id": _id_categoria(app, "DESPESA", "Menjar"),
        "data": "2026-12-10",
    }
    with app.app_context():
        return crear_moviment(dades, obtenir_connexio())


def _post_editar(client, moviment_id: int, **overrides):
    dades = {
        "tipus": "DESPESA",
        "concepte": "Dinar",
        "import": "8,50",
        "categoria_id": overrides.pop("categoria_id", None),
        "data": "2026-12-10",
    }
    dades.update(overrides)
    return client.post(f"/moviments/{moviment_id}/editar", data=dades)


def test_formulari_edicio_mostra_valors_actuals(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    moviment_id = _crear_moviment_base(app)

    resposta = client.get(f"/moviments/{moviment_id}/editar")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert 'value="DESPESA" selected' in cos
    assert 'value="Dinar"' in cos
    assert 'value="8.50"' in cos
    assert 'value="2026-12-10"' in cos
    assert "Menjar" in cos


def test_modificacio_valida_conserva_id_i_actualitza_dades(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    moviment_id = _crear_moviment_base(app)
    categoria_oci = _id_categoria(app, "DESPESA", "Oci")

    resposta = _post_editar(
        client,
        moviment_id,
        concepte="Sopar",
        **{"import": "15.00"},
        categoria_id=categoria_oci,
        data="2026-12-11",
    )

    assert resposta.status_code == 303
    assert client.get(resposta.headers["Location"]).status_code == 200
    assert "Moviment modificat correctament." in client.get(resposta.headers["Location"]).data.decode("utf-8")

    with app.app_context():
        moviment = obtenir_moviment_per_id(moviment_id, obtenir_connexio())
    assert moviment["id"] == moviment_id
    assert moviment["concepte"] == "Sopar"
    assert moviment["import_centims"] == 1500
    assert moviment["categoria_nom"] == "Oci"
    assert moviment["data"] == "2026-12-11"


def test_canviar_tipus_actualitza_categoria(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    moviment_id = _crear_moviment_base(app)
    categoria_sou = _id_categoria(app, "INGRES", "Sou")

    resposta = _post_editar(client, moviment_id, tipus="INGRES", categoria_id=categoria_sou)
    assert resposta.status_code == 303

    with app.app_context():
        moviment = obtenir_moviment_per_id(moviment_id, obtenir_connexio())
    assert moviment["tipus"] == "INGRES"
    assert moviment["categoria_nom"] == "Sou"


def test_modificacions_invalides_no_alteren_dades(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    moviment_id = _crear_moviment_base(app)
    categoria_despesa = _id_categoria(app, "DESPESA", "Menjar")
    categoria_ingres = _id_categoria(app, "INGRES", "Beca")

    casos = [
        {"concepte": ""},
        {"import": "-5"},
        {"tipus": "DESCONEGUT"},
        {"categoria_id": categoria_ingres},
        {"data": "2026-02-30"},
    ]
    for overrides in casos:
        dades = {"tipus": "DESPESA", "categoria_id": categoria_despesa}
        dades.update(overrides)
        resposta = _post_editar(client, moviment_id, **dades)
        assert resposta.status_code == 400

    with app.app_context():
        moviment = obtenir_moviment_per_id(moviment_id, obtenir_connexio())
    assert moviment["concepte"] == "Dinar"
    assert moviment["import_centims"] == 850
    assert moviment["tipus"] == "DESPESA"
    assert moviment["categoria_nom"] == "Menjar"
    assert moviment["data"] == "2026-12-10"


def test_editar_moviment_inexistent_retorna_404(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()

    assert client.get("/moviments/999/editar").status_code == 404
    assert client.post("/moviments/999/editar", data={}).status_code == 404


def test_cancelar_edicio_no_modifica_dades(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    moviment_id = _crear_moviment_base(app)

    resposta = client.get("/")
    assert resposta.status_code == 200
    assert f"/moviments/{moviment_id}/editar" in resposta.data.decode("utf-8")

    with app.app_context():
        moviment = obtenir_moviment_per_id(moviment_id, obtenir_connexio())
    assert moviment["concepte"] == "Dinar"
    assert moviment["import_centims"] == 850


def test_edicio_actualitza_resum(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    categoria_ingres = _id_categoria(app, "INGRES", "Beca")
    categoria_despesa = _id_categoria(app, "DESPESA", "Menjar")
    with app.app_context():
        crear_moviment(
            {"tipus": "INGRES", "concepte": "Beca", "import": "100.00", "categoria_id": categoria_ingres, "data": "2026-12-10"},
            obtenir_connexio(),
        )
        moviment_id = crear_moviment(
            {"tipus": "DESPESA", "concepte": "Dinar", "import": "25.00", "categoria_id": categoria_despesa, "data": "2026-12-10"},
            obtenir_connexio(),
        )

    resposta = _post_editar(client, moviment_id, categoria_id=categoria_despesa, **{"import": "40.00"})
    cos = client.get(resposta.headers["Location"]).data.decode("utf-8")

    assert "100,00 €" in cos
    assert "40,00 €" in cos
    assert "60,00 €" in cos
