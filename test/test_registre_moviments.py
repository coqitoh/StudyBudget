from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _id_categoria(app, tipus: str, nom: str) -> str:
    with app.app_context():
        categoria = next(c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom)
        return str(categoria["id"])


def _post_moviment(client, **overrides):
    dades = {
        "tipus": "DESPESA",
        "concepte": "Dinar",
        "import": "8,50",
        "categoria_id": overrides.pop("categoria_id", None),
        "data": "2026-12-10",
    }
    dades.update(overrides)
    return client.post("/moviments/nou", data=dades)


def test_registre_despesa_valida_redirigeix_i_mostra_confirmacio(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")

    resposta = _post_moviment(client, categoria_id=categoria_id)
    assert resposta.status_code == 303
    assert resposta.headers["Location"].startswith("/?")

    segona = client.get(resposta.headers["Location"])
    cos = segona.data.decode("utf-8")
    assert segona.status_code == 200
    assert "Moviment registrat correctament." in cos
    assert "8,50 €" in cos
    assert "Dinar" in cos

    with app.app_context():
        fila = obtenir_connexio().execute("SELECT concepte, import_centims FROM Moviment").fetchone()
    assert fila["concepte"] == "Dinar"
    assert fila["import_centims"] == 850


def test_registre_ingres_valid(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    categoria_id = _id_categoria(app, "INGRES", "Beca")

    resposta = _post_moviment(
        client,
        tipus="INGRES",
        concepte="Beca",
        **{"import": "250.00"},
        categoria_id=categoria_id,
    )
    assert resposta.status_code == 303

    with app.app_context():
        fila = obtenir_connexio().execute(
            "SELECT m.import_centims, c.tipus FROM Moviment m JOIN Categoria c ON c.id=m.categoria_id"
        ).fetchone()
    assert fila["import_centims"] == 25000
    assert fila["tipus"] == "INGRES"


def test_registre_invalid_retorna_400_i_no_persisteix(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")

    resposta = _post_moviment(client, categoria_id=categoria_id, **{"import": "abc"})
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert "L&#39;import no és vàlid." in cos
    with app.app_context():
        total = obtenir_connexio().execute("SELECT COUNT(*) AS total FROM Moviment").fetchone()["total"]
    assert total == 0


def test_registre_invalid_conserva_camps_valids(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")

    resposta = _post_moviment(
        client,
        categoria_id=categoria_id,
        **{"import": "abc"},
        concepte="Dinar",
        data="2026-12-10",
        tipus="DESPESA",
    )
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert 'value="Dinar"' in cos
    assert 'value="2026-12-10"' in cos
    assert 'option value="DESPESA" selected' in cos


def test_registre_invalid_tipus_categoria_i_data(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    categoria_ingres = _id_categoria(app, "INGRES", "Beca")

    r_tipus = _post_moviment(client, tipus="DESCONEGUT", categoria_id=categoria_ingres)
    assert r_tipus.status_code == 400
    assert "El tipus de moviment no és vàlid." in r_tipus.data.decode("utf-8")

    r_cat = _post_moviment(client, tipus="DESPESA", categoria_id=categoria_ingres)
    assert r_cat.status_code == 400
    assert "La categoria no correspon al tipus de moviment." in r_cat.data.decode("utf-8")

    r_data = _post_moviment(
        client,
        tipus="DESPESA",
        categoria_id=_id_categoria(app, "DESPESA", "Menjar"),
        data="2026-02-30",
    )
    assert r_data.status_code == 400
    assert "La data no és vàlida." in r_data.data.decode("utf-8")

    with app.app_context():
        total = obtenir_connexio().execute("SELECT COUNT(*) AS total FROM Moviment").fetchone()["total"]
    assert total == 0


def test_registre_actualitza_resum(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    cat_ingres = _id_categoria(app, "INGRES", "Beca")
    cat_despesa = _id_categoria(app, "DESPESA", "Menjar")

    assert _post_moviment(
        client, tipus="INGRES", concepte="Beca", **{"import": "100.00"}, categoria_id=cat_ingres
    ).status_code == 303
    resposta = _post_moviment(
        client, tipus="DESPESA", concepte="Dinar", **{"import": "25.00"}, categoria_id=cat_despesa
    )
    cos = client.get(resposta.headers["Location"]).data.decode("utf-8")

    assert "100,00 €" in cos
    assert "25,00 €" in cos
    assert "75,00 €" in cos
