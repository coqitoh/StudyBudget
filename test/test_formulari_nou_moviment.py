from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio


def _crear_client(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    return app, app.test_client()


def test_formulari_nou_moviment_get_mostra_camps(tmp_path: Path):
    app, client = _crear_client(tmp_path)

    resposta = client.get("/moviments/nou")

    assert resposta.status_code == 200
    cos = resposta.data.decode("utf-8")
    assert 'name="tipus"' in cos
    assert 'name="concepte"' in cos
    assert 'name="import"' in cos
    assert 'name="categoria_id"' in cos
    assert 'name="data"' in cos
    assert "Desar" in cos
    assert "Cancel·lar" in cos


def test_formulari_nou_moviment_mostra_categories_per_tipus(tmp_path: Path):
    app, client = _crear_client(tmp_path)

    cos = client.get("/moviments/nou").data.decode("utf-8")

    with app.app_context():
        despeses = [c["nom"] for c in llistar_categories_per_tipus("DESPESA")]
        ingressos = [c["nom"] for c in llistar_categories_per_tipus("INGRES")]

    for nom in despeses:
        assert nom in cos
    for nom in ingressos:
        # hi són al JS de categories_per_tipus, però no al select inicial de DESPESA
        assert nom in cos

    # select inicial (DESPESA) només mostra categories de despesa com opcions renderitzades
    select_inici = cos.split('<select id="categoria_id"', 1)[1].split("</select>", 1)[0]
    for nom in despeses:
        assert nom in select_inici
    for nom in ingressos:
        assert nom not in select_inici


def test_pagina_principal_te_enllac_a_nou_moviment(tmp_path: Path):
    app, client = _crear_client(tmp_path)
    cos = client.get("/").data.decode("utf-8")
    assert 'href="/moviments/nou"' in cos
    assert "Nou moviment" in cos


def test_cancelar_registre_no_crea_moviment(tmp_path: Path):
    app, client = _crear_client(tmp_path)

    resposta = client.get("/")
    assert resposta.status_code == 200

    with app.app_context():
        total = obtenir_connexio().execute("SELECT COUNT(*) AS total FROM Moviment").fetchone()["total"]
    assert total == 0
