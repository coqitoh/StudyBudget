from __future__ import annotations

import sys
from pathlib import Path

import pytest


from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.validacio import ErrorValidacio, validar_moviment


def _dades_base(app, tipus: str = "DESPESA", nom_categoria: str = "Menjar") -> dict[str, str]:
    with app.app_context():
        categoria = next(
            c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom_categoria
        )
        categoria_id = str(categoria["id"])
    return {
        "tipus": tipus,
        "concepte": "Dinar",
        "import": "8.50",
        "categoria_id": categoria_id,
        "data": "2026-12-10",
    }


def _validar(app, dades: dict[str, str]) -> dict:
    with app.app_context():
        return validar_moviment(dades, obtenir_connexio())


def _error_camp(app, dades: dict[str, str], camp: str) -> str:
    with pytest.raises(ErrorValidacio) as exc:
        _validar(app, dades)
    return exc.value.errors[camp]


def test_moviment_valid_es_normalitza(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_base(app)
    dades["concepte"] = "  Dinar  "
    dades["import"] = "8,50"

    resultat = _validar(app, dades)

    assert resultat["concepte"] == "Dinar"
    assert resultat["import_centims"] == 850
    assert resultat["tipus"] == "DESPESA"
    assert resultat["data"] == "2026-12-10"
    assert isinstance(resultat["categoria_id"], int)


def test_concepte_buit_o_espais(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_base(app)

    dades["concepte"] = ""
    assert _error_camp(app, dades, "concepte") == "El concepte no pot estar buit."

    dades["concepte"] = "   "
    assert _error_camp(app, dades, "concepte") == "El concepte no pot estar buit."


def test_concepte_massa_llarg_i_limits(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_base(app)

    dades["concepte"] = "a" * 101
    assert (
        _error_camp(app, dades, "concepte")
        == "El concepte no pot superar els 100 caràcters."
    )

    dades["concepte"] = "a"
    assert _validar(app, dades)["concepte"] == "a"

    dades["concepte"] = "b" * 100
    assert _validar(app, dades)["concepte"] == "b" * 100


def test_imports_invalids(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    base = _dades_base(app)

    casos = {
        "abc": "L'import no és vàlid.",
        "": "L'import no és vàlid.",
        "NaN": "L'import no és vàlid.",
        "1e3": "L'import no és vàlid.",
        "0": "L'import ha de ser superior a zero.",
        "-5": "L'import ha de ser superior a zero.",
        "8.555": "L'import ha de tenir com a màxim dos decimals.",
        "8.500": "L'import ha de tenir com a màxim dos decimals.",
        "0.010": "L'import ha de tenir com a màxim dos decimals.",
        "1000000.00": "L'import supera el màxim permès.",
        "99999999999999999999999999": "L'import supera el màxim permès.",
    }

    for valor, missatge in casos.items():
        dades = dict(base)
        dades["import"] = valor
        assert _error_camp(app, dades, "import") == missatge


def test_imports_valids_i_limits(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    base = _dades_base(app)

    casos = {
        "0.01": 1,
        "8": 800,
        "8.5": 850,
        "8,50": 850,
        "999999.99": 99999999,
    }

    for valor, esperat in casos.items():
        dades = dict(base)
        dades["import"] = valor
        assert _validar(app, dades)["import_centims"] == esperat


def test_tipus_invalid(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_base(app)
    dades["tipus"] = "DESCONEGUT"

    assert _error_camp(app, dades, "tipus") == "El tipus de moviment no és vàlid."


def test_categoria_inexistent(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_base(app)
    dades["categoria_id"] = "999999"

    assert _error_camp(app, dades, "categoria_id") == "La categoria no existeix."


def test_categoria_id_fora_de_rang_no_provoca_excepcio(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    base = _dades_base(app)

    for valor in ["999999999999999999999999999999", "-999999999999999999999999999999", "0"]:
        dades = dict(base)
        dades["categoria_id"] = valor
        assert _error_camp(app, dades, "categoria_id") == "La categoria no existeix."


def test_categoria_incompatible(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_base(app, tipus="DESPESA", nom_categoria="Menjar")
    with app.app_context():
        categoria_ingres = llistar_categories_per_tipus("INGRES")[0]["id"]
    dades["categoria_id"] = str(categoria_ingres)

    assert (
        _error_camp(app, dades, "categoria_id")
        == "La categoria no correspon al tipus de moviment."
    )


def test_dates_invalides(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    base = _dades_base(app)

    formats = ["10/12/2026", "2026-1-01"]
    for valor in formats:
        dades = dict(base)
        dades["data"] = valor
        assert _error_camp(app, dades, "data") == "La data ha de tenir el format YYYY-MM-DD."

    inexistents = ["2026-02-30", "2026-02-29", "2026-13-01"]
    for valor in inexistents:
        dades = dict(base)
        dades["data"] = valor
        assert _error_camp(app, dades, "data") == "La data no és vàlida."


def test_data_traspas_valida(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    dades = _dades_base(app)
    dades["data"] = "2028-02-29"

    assert _validar(app, dades)["data"] == "2028-02-29"
