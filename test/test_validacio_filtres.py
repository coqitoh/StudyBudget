from __future__ import annotations

from pathlib import Path

import pytest

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.validacio import (
    ErrorValidacio,
    MAX_SQLITE_INT,
    validar_filtres,
    validar_mes_filtre,
    validar_tipus_filtre,
)

MISSATGE_MES_INVALID = "El mes no és vàlid. Utilitza el format YYYY-MM."
MISSATGE_FILTRE_INVALID = "El filtre seleccionat no és vàlid."


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _id_categoria(app, tipus: str, nom: str) -> int:
    with app.app_context():
        categoria = next(
            c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom
        )
        return int(categoria["id"])


def _validar(app, filtres: dict[str, object]) -> dict[str, object]:
    with app.app_context():
        return validar_filtres(filtres, obtenir_connexio())


def _error_camp(app, filtres: dict[str, object], camp: str) -> str:
    with pytest.raises(ErrorValidacio) as exc:
        _validar(app, filtres)
    assert camp in exc.value.errors
    return exc.value.errors[camp]


def test_filtres_absents_i_buits_no_restringeixen(tmp_path: Path):
    app = _app(tmp_path)

    assert _validar(app, {}) == {"mes": None, "tipus": None, "categoria_id": None}
    assert _validar(
        app, {"mes": None, "tipus": "", "categoria_id": "   "}
    ) == {"mes": None, "tipus": None, "categoria_id": None}


@pytest.mark.parametrize("mes", ["0001-01", "2026-02", "9999-12"])
def test_mesos_valids(mes: str):
    assert validar_mes_filtre(mes) == mes
    assert validar_mes_filtre(f"  {mes}  ") == mes


@pytest.mark.parametrize(
    "mes",
    ["2026-00", "2026-13", "2026-1", "0000-01", "2026-12-01", "abcd-01", "2026-1a"],
)
def test_mesos_invalids(mes: str):
    with pytest.raises(ErrorValidacio) as exc:
        validar_mes_filtre(mes)

    assert exc.value.errors == {"mes": MISSATGE_MES_INVALID}


@pytest.mark.parametrize("mes", ["2026-00", "2026-13", "2026-1", "0000-01"])
def test_gs63_mes_invalid_en_filtres(tmp_path: Path, mes: str):
    app = _app(tmp_path)

    assert _error_camp(app, {"mes": mes}, "mes") == MISSATGE_MES_INVALID


def test_tipus_filtre_valid_i_absent():
    assert validar_tipus_filtre(None) is None
    assert validar_tipus_filtre("") is None
    assert validar_tipus_filtre(" DESPESA ") == "DESPESA"
    assert validar_tipus_filtre("INGRES") == "INGRES"


def test_tipus_filtre_invalid(tmp_path: Path):
    app = _app(tmp_path)

    assert _error_camp(app, {"tipus": "DESCONEGUT"}, "tipus") == MISSATGE_FILTRE_INVALID


def test_filtres_valids_es_normalitzen(tmp_path: Path):
    app = _app(tmp_path)
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")

    resultat = _validar(
        app,
        {
            "mes": " 2026-12 ",
            "tipus": " DESPESA ",
            "categoria_id": f" {categoria_id} ",
        },
    )

    assert resultat == {
        "mes": "2026-12",
        "tipus": "DESPESA",
        "categoria_id": categoria_id,
    }


def test_categoria_existent_sense_tipus(tmp_path: Path):
    app = _app(tmp_path)
    categoria_id = _id_categoria(app, "INGRES", "Beca")

    assert _validar(app, {"categoria_id": str(categoria_id)}) == {
        "mes": None,
        "tipus": None,
        "categoria_id": categoria_id,
    }


def test_categoria_inexistent(tmp_path: Path):
    app = _app(tmp_path)

    assert (
        _error_camp(app, {"categoria_id": "999999"}, "categoria_id")
        == MISSATGE_FILTRE_INVALID
    )


@pytest.mark.parametrize(
    "categoria_id",
    ["abc", "0", "-1", str(MAX_SQLITE_INT + 1), "9" * 40],
)
def test_categoria_id_invalid_o_fora_de_rang(tmp_path: Path, categoria_id: str):
    app = _app(tmp_path)

    assert (
        _error_camp(app, {"categoria_id": categoria_id}, "categoria_id")
        == MISSATGE_FILTRE_INVALID
    )


def test_categoria_incompatible_amb_tipus(tmp_path: Path):
    app = _app(tmp_path)
    categoria_ingres = _id_categoria(app, "INGRES", "Beca")

    assert (
        _error_camp(
            app,
            {"tipus": "DESPESA", "categoria_id": str(categoria_ingres)},
            "categoria_id",
        )
        == MISSATGE_FILTRE_INVALID
    )


def test_varios_filtres_invalidos_acumulen_errors(tmp_path: Path):
    app = _app(tmp_path)

    with pytest.raises(ErrorValidacio) as exc:
        _validar(app, {"mes": "2026-13", "tipus": "DESCONEGUT"})

    assert exc.value.errors == {
        "mes": MISSATGE_MES_INVALID,
        "tipus": MISSATGE_FILTRE_INVALID,
    }


def test_gs57_validacio_no_modifica_dades(tmp_path: Path):
    app = _app(tmp_path)
    categoria_id = _id_categoria(app, "DESPESA", "Menjar")
    categoria_ingres = _id_categoria(app, "INGRES", "Beca")

    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            """
            INSERT INTO Moviment (concepte, import_centims, data, categoria_id)
            VALUES (?, ?, ?, ?)
            """,
            ("Dinar", 850, "2026-12-10", categoria_id),
        )
        connexio.commit()

    sentencia_moviments = (
        "SELECT id, concepte, import_centims, data, categoria_id "
        "FROM Moviment ORDER BY id"
    )
    with app.app_context():
        connexio = obtenir_connexio()
        moviments_abans = [
            tuple(fila) for fila in connexio.execute(sentencia_moviments).fetchall()
        ]
        categories_abans = connexio.execute(
            "SELECT COUNT(*) AS total FROM Categoria"
        ).fetchone()["total"]

    filtres_invalids = [
        {"mes": "2026-13"},
        {"tipus": "DESCONEGUT"},
        {"categoria_id": "999999"},
        {"tipus": "DESPESA", "categoria_id": str(categoria_ingres)},
    ]
    for filtres in filtres_invalids:
        with pytest.raises(ErrorValidacio):
            _validar(app, filtres)

    with app.app_context():
        connexio = obtenir_connexio()
        moviments_despres = [
            tuple(fila) for fila in connexio.execute(sentencia_moviments).fetchall()
        ]
        categories_despres = connexio.execute(
            "SELECT COUNT(*) AS total FROM Categoria"
        ).fetchone()["total"]

    assert moviments_despres == moviments_abans
    assert categories_despres == categories_abans
