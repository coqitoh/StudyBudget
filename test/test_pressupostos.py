from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from src.app import create_app
from src.db import obtenir_connexio
from src.pressupostos import desar_pressupost, obtenir_pressupost
from src.validacio import ErrorValidacio, validar_pressupost


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _pressupostos(connexio) -> list[tuple[str, int]]:
    files = connexio.execute(
        "SELECT mes, limit_centims FROM Pressupost ORDER BY mes"
    ).fetchall()
    return [(fila["mes"], fila["limit_centims"]) for fila in files]


def test_gs68_desar_pressupost_crea_i_actualitza_un_sol_registre(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        identificador = desar_pressupost({"mes": "2026-12", "limit": "100.00"}, connexio)

        pressupost = obtenir_pressupost("2026-12", connexio)
        assert pressupost["limit_centims"] == 10000
        assert pressupost["mes"] == "2026-12"

        identificador_actualitzat = desar_pressupost(
            {"mes": "2026-12", "limit": "120.00"}, connexio
        )
        assert identificador_actualitzat == identificador
        assert obtenir_pressupost("2026-12", connexio)["limit_centims"] == 12000
        assert _pressupostos(connexio) == [("2026-12", 12000)]


def test_gs68_actualitzacio_no_altera_altres_mesos(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        desar_pressupost({"mes": "2026-11", "limit": "80.00"}, connexio)
        desar_pressupost({"mes": "2026-12", "limit": "100.00"}, connexio)
        desar_pressupost({"mes": "2026-12", "limit": "120.00"}, connexio)

        assert obtenir_pressupost("2026-11", connexio)["limit_centims"] == 8000
        assert obtenir_pressupost("2026-12", connexio)["limit_centims"] == 12000
        assert _pressupostos(connexio) == [("2026-11", 8000), ("2026-12", 12000)]


def test_gs68_obtenir_pressupost_inexistent(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        desar_pressupost({"mes": "2026-12", "limit": "100.00"}, connexio)

        assert obtenir_pressupost("2026-10", connexio) is None


@pytest.mark.parametrize(
    ("limit", "missatge"),
    [
        ("0", "L'import ha de ser superior a zero."),
        ("-1", "L'import ha de ser superior a zero."),
        ("8.500", "L'import ha de tenir com a màxim dos decimals."),
        ("abc", "L'import no és vàlid."),
        ("1000000", "L'import supera el màxim permès."),
    ],
)
def test_gs69_limit_invalid_rebutjat_sense_canvis(
    tmp_path: Path, limit: str, missatge: str
):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        desar_pressupost({"mes": "2026-12", "limit": "100.00"}, connexio)

        with pytest.raises(ErrorValidacio) as excinfo:
            desar_pressupost({"mes": "2026-12", "limit": limit}, connexio)

        assert excinfo.value.errors == {"limit": missatge}
        assert _pressupostos(connexio) == [("2026-12", 10000)]


@pytest.mark.parametrize(
    "mes", ["2026-00", "2026-13", "2026-1", "0000-01", "", None]
)
def test_gs69_mes_invalid_rebutjat_sense_canvis(tmp_path: Path, mes):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        desar_pressupost({"mes": "2026-12", "limit": "100.00"}, connexio)

        with pytest.raises(ErrorValidacio) as excinfo:
            desar_pressupost({"mes": mes, "limit": "120.00"}, connexio)

        assert "mes" in excinfo.value.errors
        assert _pressupostos(connexio) == [("2026-12", 10000)]


@pytest.mark.parametrize(
    ("limit", "centims"),
    [
        ("0.01", 1),
        ("12,34", 1234),
        ("100.00", 10000),
        ("999999.99", 99999999),
    ],
)
def test_rnf16_limit_convertit_a_centims_exacts(tmp_path: Path, limit: str, centims: int):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        desar_pressupost({"mes": "2026-12", "limit": limit}, connexio)

        valor = obtenir_pressupost("2026-12", connexio)["limit_centims"]

    assert valor == centims
    assert isinstance(valor, int)


def test_validar_pressupost_normalitza_mes_i_limit():
    assert validar_pressupost({"mes": " 2026-12 ", "limit": " 100,00 "}) == {
        "mes": "2026-12",
        "limit_centims": 10000,
    }


def test_rnf20_desar_pressupost_fes_rollback_en_error(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        desar_pressupost({"mes": "2026-12", "limit": "100.00"}, connexio)

        with patch(
            "src.pressupostos.obtenir_pressupost", side_effect=RuntimeError("fallada")
        ):
            with pytest.raises(RuntimeError):
                desar_pressupost({"mes": "2026-12", "limit": "120.00"}, connexio)

        assert obtenir_pressupost("2026-12", connexio)["limit_centims"] == 10000
