from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment
from src.resum import calcular_despeses_per_categoria, calcular_percentatge_despesa


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _crear_moviment(
    app,
    tipus: str,
    nom_categoria: str,
    import_text: str,
    data_moviment: str = "2026-12-10",
) -> int:
    with app.app_context():
        categoria = next(
            c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom_categoria
        )
        return crear_moviment(
            {
                "tipus": tipus,
                "concepte": "Beca" if tipus == "INGRES" else f"Despesa {nom_categoria}",
                "import": import_text,
                "categoria_id": str(categoria["id"]),
                "data": data_moviment,
            },
            obtenir_connexio(),
        )


def _despeses(app, mes: str = "2026-12") -> list[dict]:
    with app.app_context():
        return calcular_despeses_per_categoria(mes, obtenir_connexio())


def test_gs64_agrupacio_despeses_exclou_ingressos(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "10.00")
    _crear_moviment(app, "DESPESA", "Menjar", "5.00")
    _crear_moviment(app, "DESPESA", "Transport", "5.00")
    _crear_moviment(app, "INGRES", "Beca", "100.00")

    despeses = _despeses(app)

    assert despeses == [
        {"nom": "Menjar", "import_centims": 1500, "percentatge": 75},
        {"nom": "Transport", "import_centims": 500, "percentatge": 25},
    ]
    assert all(isinstance(despesa["import_centims"], int) for despesa in despeses)
    assert all(despesa["nom"] != "Beca" for despesa in despeses)


def test_gs64_agrupacio_ignora_altres_mesos(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "10.00", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Transport", "7.00", "2026-11-10")

    despeses = _despeses(app, "2026-12")

    assert len(despeses) == 1
    assert despeses[0]["nom"] == "Menjar"
    assert despeses[0]["import_centims"] == 1000


def test_gs65_grafic_barres_amb_nom_import_i_percentatge(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "10.00")
    _crear_moviment(app, "DESPESA", "Menjar", "5.00")
    _crear_moviment(app, "DESPESA", "Transport", "5.00")
    _crear_moviment(app, "INGRES", "Beca", "100.00")

    resposta = app.test_client().get("/resum?mes=2026-12")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "Despeses per categoria" in cos
    assert 'class="grafic-barres"' in cos
    assert cos.count('class="barra"') == 2
    assert "Menjar" in cos
    assert "15,00 €" in cos
    assert "75%" in cos
    assert "Transport" in cos
    assert "5,00 €" in cos
    assert "25%" in cos
    assert "Beca" not in cos


def test_gs66_grafic_buit_amb_ingressos(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "INGRES", "Beca", "100.00")

    resposta = app.test_client().get("/resum?mes=2026-12")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "No hi ha despeses aquest mes." in cos
    assert 'class="grafic-barres"' not in cos
    assert 'class="barra' not in cos
    assert 'style="width:' not in cos


def test_rn17_percentatges_amb_divisio_entera(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "10.00")
    _crear_moviment(app, "DESPESA", "Estudis", "20.00")

    despeses = {despesa["nom"]: despesa["percentatge"] for despesa in _despeses(app)}

    assert despeses == {"Estudis": 66, "Menjar": 33}
    assert all(isinstance(valor, int) for valor in despeses.values())
    assert calcular_percentatge_despesa(1000, 3000) == 33
    assert calcular_percentatge_despesa(2000, 3000) == 66
    assert calcular_percentatge_despesa(0, 0) == 0


def test_gs94_alternativa_textual_del_grafic(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "15.00")

    cos = app.test_client().get("/resum?mes=2026-12").data.decode("utf-8")

    assert '<span class="barra-nom">Menjar</span>' in cos
    assert '<span class="barra-import">15,00 €</span>' in cos
    assert '<span class="barra-percentatge">100%</span>' in cos
    assert '<div class="barra-pista" aria-hidden="true">' in cos
    assert "<script src=" not in cos


def test_rnf18_grafic_sense_dependencies_externes(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "15.00")

    cos = app.test_client().get("/resum?mes=2026-12").data.decode("utf-8")
    css = app.test_client().get("/static/style.css").data.decode("utf-8")

    assert "<canvas" not in cos
    assert "<script" not in cos
    assert "http://" not in cos
    assert "https://" not in cos
    assert "@import" not in css
    assert "http://" not in css
    assert "https://" not in css
    assert "barra-ompliment" in css
