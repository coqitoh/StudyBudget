from __future__ import annotations

from datetime import date
from pathlib import Path
from unittest.mock import patch

import pytest

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment

DATA_LOCAL = date(2026, 12, 15)
MISSATGE_MES_INVALID = "El mes no és vàlid. Utilitza el format YYYY-MM."


class _DataFixa:
    @staticmethod
    def today() -> date:
        return DATA_LOCAL


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _crear_moviment(
    app,
    tipus: str,
    nom_categoria: str,
    concepte: str,
    import_text: str,
    data_moviment: str,
) -> int:
    with app.app_context():
        categoria = next(
            c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom_categoria
        )
        return crear_moviment(
            {
                "tipus": tipus,
                "concepte": concepte,
                "import": import_text,
                "categoria_id": str(categoria["id"]),
                "data": data_moviment,
            },
            obtenir_connexio(),
        )


def _estat_moviments(app) -> list[tuple]:
    with app.app_context():
        return [
            tuple(fila)
            for fila in obtenir_connexio()
            .execute(
                """
                SELECT id, concepte, import_centims, data, categoria_id
                FROM Moviment
                ORDER BY id
                """
            )
            .fetchall()
        ]


def test_gs60_resum_mostra_mes_local_per_defecte_i_selector(tmp_path: Path):
    app = _app(tmp_path)

    with patch("src.app.date", _DataFixa):
        resposta = app.test_client().get("/resum")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "Resum mensual" in cos
    assert 'id="selector-mes"' in cos
    assert '<label for="selector-mes">Mes</label>' in cos
    assert 'name="mes"' in cos
    assert 'value="2026-12" selected' in cos
    assert "Mes consultat: <strong>2026-12</strong>" in cos
    assert ">Consultar</button>" in cos


def test_gs60_navegacio_accedeix_a_moviments_i_resum(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()

    for ruta in ["/", "/resum"]:
        cos = client.get(ruta).data.decode("utf-8")
        assert '<nav class="navegacio" aria-label="Navegació principal">' in cos
        assert 'href="/">Moviments</a>' in cos
        assert 'href="/resum">Resum mensual</a>' in cos


def test_gs61_totals_mensuals_http(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "INGRES", "Beca", "Beca desembre", "100.00", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar desembre", "25.00", "2026-12-11")
    _crear_moviment(app, "INGRES", "Sou", "Sou novembre", "50.00", "2026-11-10")

    resposta = app.test_client().get("/resum?mes=2026-12")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    for total in ["100,00 €", "25,00 €", "75,00 €"]:
        assert total in cos
    assert "50,00 €" not in cos
    assert 'value="2026-12" selected' in cos


def test_gs62_resum_mensual_buit_http(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "INGRES", "Beca", "Beca novembre", "50.00", "2026-11-10")

    resposta = app.test_client().get("/resum?mes=2026-10")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert cos.count("0,00 €") >= 3
    assert "50,00 €" not in cos
    assert 'value="2026-10" selected' in cos


@pytest.mark.parametrize("mes", ["2026-00", "2026-13", "2026-1", "0000-01"])
def test_gs63_mes_invalid_http_400(tmp_path: Path, mes: str):
    app = _app(tmp_path)

    resposta = app.test_client().get(f"/resum?mes={mes}")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert MISSATGE_MES_INVALID in cos
    assert 'id="error-mes-resum" class="error-camp" role="alert"' in cos
    assert 'aria-describedby="error-mes-resum" aria-invalid="true"' in cos
    assert f'value="{mes}" selected' in cos


def test_gs63_resum_no_modifica_dades(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    abans = _estat_moviments(app)
    client = app.test_client()

    for mes in ["2026-00", "2026-13", "2026-1", "0000-01", "2026-12"]:
        assert client.get(f"/resum?mes={mes}").status_code in (200, 400)

    assert _estat_moviments(app) == abans


def test_resum_mensual_estructura_accessible(tmp_path: Path):
    app = _app(tmp_path)

    cos_buit = app.test_client().get("/resum").data.decode("utf-8")
    assert '<html lang="ca">' in cos_buit
    assert cos_buit.count("<h1") == 1
    assert cos_buit.count("<h2") == 1
    assert 'class="resum-targetes"' in cos_buit
    assert 'class="indicador indicador--ingressos"' in cos_buit
    assert 'class="indicador indicador--despeses"' in cos_buit
    assert 'class="indicador indicador--saldo"' in cos_buit
    assert "<script src=" not in cos_buit

    cos_error = app.test_client().get("/resum?mes=2026-13").data.decode("utf-8")
    assert "Mes" in cos_error
    assert 'aria-invalid="true"' in cos_error
    assert 'role="alert"' in cos_error
