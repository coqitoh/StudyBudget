from __future__ import annotations

from datetime import date
from pathlib import Path
from unittest.mock import patch

import pytest

from src.app import create_app
from src.db import obtenir_connexio
from src.pressupostos import desar_pressupost

MISSATGE_MES_INVALID = "El mes no és vàlid. Utilitza el format YYYY-MM."


class _DataFixa:
    @staticmethod
    def today() -> date:
        return date(2026, 12, 15)


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _desar(app, mes: str, limit: str) -> None:
    with app.app_context():
        desar_pressupost({"mes": mes, "limit": limit}, obtenir_connexio())


def _estat_pressupostos(app) -> list[tuple[str, int]]:
    with app.app_context():
        files = (
            obtenir_connexio()
            .execute("SELECT mes, limit_centims FROM Pressupost ORDER BY mes")
            .fetchall()
        )
        return [(fila["mes"], fila["limit_centims"]) for fila in files]


def test_gs67_formulari_mostra_mes_i_limit_preemplenats(tmp_path: Path):
    app = _app(tmp_path)
    _desar(app, "2026-12", "100.00")

    resposta = app.test_client().get("/pressupost?mes=2026-12")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert 'id="mes" name="mes"' in cos
    assert 'value="2026-12"' in cos
    assert 'id="limit" name="limit"' in cos
    assert 'value="100.00"' in cos
    assert "Límit desat: 100,00 €" in cos
    assert "<label for=\"limit\">Límit (€)</label>" in cos
    assert ">Desar</button>" in cos


def test_gs67_formulari_sense_parametre_usa_mes_local(tmp_path: Path):
    app = _app(tmp_path)

    with patch("src.app.date", _DataFixa):
        cos = app.test_client().get("/pressupost").data.decode("utf-8")

    assert 'value="2026-12"' in cos
    assert "Límit desat:" not in cos


def test_gs68_post_crea_pressupost_i_redirigeix_303(tmp_path: Path):
    app = _app(tmp_path)

    resposta = app.test_client().post(
        "/pressupost", data={"mes": "2026-12", "limit": "100.00"}
    )

    assert resposta.status_code == 303
    assert "/resum?mes=2026-12" in resposta.headers["Location"]
    assert _estat_pressupostos(app) == [("2026-12", 10000)]


def test_gs92_destinacio_mostra_confirmacio_en_catala(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()

    resposta = client.post("/pressupost", data={"mes": "2026-12", "limit": "100.00"})
    desti = client.get(resposta.headers["Location"])
    cos = desti.data.decode("utf-8")

    assert desti.status_code == 200
    assert "Pressupost desat correctament." in cos
    assert '<p class="confirmacio" role="status">' in cos
    assert 'href="/pressupost?mes=2026-12">Configurar pressupost</a>' in cos


def test_gs68_post_actualitza_nomes_el_limit_existent(tmp_path: Path):
    app = _app(tmp_path)
    _desar(app, "2026-11", "80.00")
    _desar(app, "2026-12", "100.00")

    resposta = app.test_client().post(
        "/pressupost", data={"mes": "2026-12", "limit": "120.00"}
    )

    assert resposta.status_code == 303
    assert _estat_pressupostos(app) == [("2026-11", 8000), ("2026-12", 12000)]


@pytest.mark.parametrize(
    ("limit", "missatge"),
    [
        ("0", "L&#39;import ha de ser superior a zero."),
        ("-1", "L&#39;import ha de ser superior a zero."),
        ("8.500", "L&#39;import ha de tenir com a màxim dos decimals."),
        ("abc", "L&#39;import no és vàlid."),
        ("1000000", "L&#39;import supera el màxim permès."),
    ],
)
def test_gs69_post_limit_invalid_http_400_sense_canvis(
    tmp_path: Path, limit: str, missatge: str
):
    app = _app(tmp_path)
    _desar(app, "2026-12", "100.00")

    resposta = app.test_client().post(
        "/pressupost", data={"mes": "2026-12", "limit": limit}
    )
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert missatge in cos
    assert 'id="error-limit" class="error-camp" role="alert"' in cos
    assert 'aria-describedby="error-limit" aria-invalid="true"' in cos
    assert f'value="{limit}"' in cos
    assert _estat_pressupostos(app) == [("2026-12", 10000)]


@pytest.mark.parametrize("mes", ["2026-00", "2026-13", "2026-1", "0000-01"])
def test_gs63_get_mes_invalid_http_400(tmp_path: Path, mes: str):
    app = _app(tmp_path)
    _desar(app, "2026-12", "100.00")

    resposta = app.test_client().get(f"/pressupost?mes={mes}")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert MISSATGE_MES_INVALID in cos
    assert f'value="{mes}"' in cos
    assert _estat_pressupostos(app) == [("2026-12", 10000)]


@pytest.mark.parametrize("mes", ["2026-00", "2026-13", "2026-1", "0000-01", ""])
def test_gs69_post_mes_invalid_http_400(tmp_path: Path, mes: str):
    app = _app(tmp_path)
    _desar(app, "2026-12", "100.00")

    resposta = app.test_client().post(
        "/pressupost", data={"mes": mes, "limit": "120.00"}
    )
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert MISSATGE_MES_INVALID in cos
    assert 'id="error-mes" class="error-camp" role="alert"' in cos
    assert _estat_pressupostos(app) == [("2026-12", 10000)]


def test_gs85_cancelacio_torna_al_resum_sense_modificar_dades(tmp_path: Path):
    app = _app(tmp_path)
    _desar(app, "2026-12", "100.00")
    client = app.test_client()

    cos = client.get("/pressupost?mes=2026-12").data.decode("utf-8")
    assert 'href="/resum?mes=2026-12">Cancel·lar</a>' in cos

    desti = client.get("/resum?mes=2026-12")
    assert desti.status_code == 200
    assert _estat_pressupostos(app) == [("2026-12", 10000)]


def test_formulari_pressupost_estructura_accessible(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()

    cos = client.get("/pressupost").data.decode("utf-8")
    assert '<html lang="ca">' in cos
    assert cos.count("<h1") == 1
    assert cos.count("<h2") == 1
    assert '<label for="mes">Mes</label>' in cos
    assert '<label for="limit">Límit (€)</label>' in cos
    assert "<script src=" not in cos

    cos_error = client.post(
        "/pressupost", data={"mes": "2026-12", "limit": "abc"}
    ).data.decode("utf-8")
    assert 'aria-invalid="true"' in cos_error
    assert 'role="alert"' in cos_error
