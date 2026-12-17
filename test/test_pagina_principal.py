from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment


def _crear_client(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    return app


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


def test_pagina_principal_buida_mostra_resum_i_missatge(tmp_path: Path):
    app = _crear_client(tmp_path)
    client = app.test_client()

    resposta = client.get("/")

    assert resposta.status_code == 200
    cos = resposta.data.decode("utf-8")
    assert "StudyBudget" in cos
    assert "Total d'ingressos" in cos
    assert "Total de despeses" in cos
    assert "Saldo" in cos
    assert "0,00 €" in cos
    assert "No hi ha moviments registrats." in cos


def test_pagina_principal_mostra_moviments_i_format_monetari(tmp_path: Path):
    app = _crear_client(tmp_path)
    with app.app_context():
        connexio = obtenir_connexio()
        crear_moviment(_dades_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-11"), connexio)

    resposta = app.test_client().get("/")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "Dinar" in cos
    assert "Beca" in cos
    assert "Menjar" in cos
    assert "2026-12-10" in cos
    assert "2026-12-11" in cos
    assert "8,50 €" in cos
    assert "250,00 €" in cos
    assert "Despesa" in cos
    assert "Ingrés" in cos


def test_pagina_principal_ordena_per_data_i_id_desc(tmp_path: Path):
    app = _crear_client(tmp_path)
    with app.app_context():
        connexio = obtenir_connexio()
        crear_moviment(_dades_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app, "DESPESA", "Transport", "Metro", "1,50", "2026-12-15"), connexio)
        crear_moviment(_dades_moviment(app, "DESPESA", "Estudis", "Llibre", "15,00", "2026-12-15"), connexio)

    cos = app.test_client().get("/").data.decode("utf-8")

    pos_llibre = cos.find("Llibre")
    pos_metro = cos.find("Metro")
    pos_dinar = cos.find("Dinar")
    assert pos_llibre != -1 and pos_metro != -1 and pos_dinar != -1
    assert pos_llibre < pos_metro < pos_dinar


def test_pagina_principal_mostra_resum_calculat(tmp_path: Path):
    app = _crear_client(tmp_path)
    with app.app_context():
        connexio = obtenir_connexio()
        crear_moviment(_dades_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app, "INGRES", "Sou", "Sou", "100.00", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app, "DESPESA", "Menjar", "Dinar", "8.50", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app, "DESPESA", "Transport", "Metro", "1.50", "2026-12-10"), connexio)

    cos = app.test_client().get("/").data.decode("utf-8")
    assert "350,00 €" in cos
    assert "10,00 €" in cos
    assert "340,00 €" in cos


def test_pagina_principal_saldo_negatiu_i_zero(tmp_path: Path):
    app = _crear_client(tmp_path)
    with app.app_context():
        connexio = obtenir_connexio()
        crear_moviment(_dades_moviment(app, "INGRES", "Beca", "Beca", "10.00", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app, "DESPESA", "Menjar", "Dinar", "15.00", "2026-12-10"), connexio)
    cos = app.test_client().get("/").data.decode("utf-8")
    assert "-5,00 €" in cos

    app2 = _crear_client(tmp_path / "zero")
    app2.config["DATABASE"]  # ensure exists
    with app2.app_context():
        connexio = obtenir_connexio()
        crear_moviment(_dades_moviment(app2, "INGRES", "Beca", "Beca", "50.00", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app2, "DESPESA", "Menjar", "Dinar", "50.00", "2026-12-10"), connexio)
    cos2 = app2.test_client().get("/").data.decode("utf-8")
    assert "0,00 €" in cos2


def test_pagina_principal_precisio_monetaria(tmp_path: Path):
    app = _crear_client(tmp_path)
    with app.app_context():
        connexio = obtenir_connexio()
        crear_moviment(_dades_moviment(app, "INGRES", "Beca", "A", "0.10", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app, "INGRES", "Sou", "B", "0.20", "2026-12-10"), connexio)

    cos = app.test_client().get("/").data.decode("utf-8")
    assert "0,30 €" in cos


def test_pagina_principal_escapa_html(tmp_path: Path):
    app = _crear_client(tmp_path)
    with app.app_context():
        connexio = obtenir_connexio()
        crear_moviment(
            _dades_moviment(app, "DESPESA", "Menjar", "<script>alert(1)</script>", "8,50", "2026-12-10"),
            connexio,
        )

    resposta = app.test_client().get("/")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "<script>alert(1)</script>" not in cos
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in cos
