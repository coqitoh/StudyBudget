from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment
from src.resum import calcular_resum_mensual, formatar_import_centims


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _afegir_moviment(
    connexio,
    tipus: str,
    nom_categoria: str,
    concepte: str,
    import_text: str,
    data: str,
) -> None:
    categoria = next(
        c for c in llistar_categories_per_tipus(tipus, connexio) if c["nom"] == nom_categoria
    )
    crear_moviment(
        {
            "tipus": tipus,
            "concepte": concepte,
            "import": import_text,
            "categoria_id": str(categoria["id"]),
            "data": data,
        },
        connexio,
    )


def test_gs61_totals_mensuals_exclouen_altres_mesos(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        _afegir_moviment(connexio, "INGRES", "Beca", "Beca desembre", "100.00", "2026-12-10")
        _afegir_moviment(connexio, "DESPESA", "Menjar", "Dinar desembre", "25.00", "2026-12-11")
        _afegir_moviment(connexio, "INGRES", "Sou", "Sou novembre", "50.00", "2026-11-10")
        resum = calcular_resum_mensual("2026-12", connexio)

    assert resum == {
        "total_ingressos_centims": 10000,
        "total_despeses_centims": 2500,
        "saldo_centims": 7500,
    }
    assert formatar_import_centims(resum["total_ingressos_centims"]) == "100,00 €"
    assert formatar_import_centims(resum["total_despeses_centims"]) == "25,00 €"
    assert formatar_import_centims(resum["saldo_centims"]) == "75,00 €"


def test_gs62_resum_mensual_buit(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        _afegir_moviment(connexio, "INGRES", "Beca", "Beca novembre", "50.00", "2026-11-10")
        _afegir_moviment(connexio, "DESPESA", "Menjar", "Dinar desembre", "25.00", "2026-12-10")
        resum = calcular_resum_mensual("2026-10", connexio)

    assert resum == {
        "total_ingressos_centims": 0,
        "total_despeses_centims": 0,
        "saldo_centims": 0,
    }
    assert formatar_import_centims(resum["total_ingressos_centims"]) == "0,00 €"
    assert formatar_import_centims(resum["total_despeses_centims"]) == "0,00 €"
    assert formatar_import_centims(resum["saldo_centims"]) == "0,00 €"


def test_resum_mensual_saldo_negatiu(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        _afegir_moviment(connexio, "INGRES", "Beca", "Beca desembre", "10.00", "2026-12-10")
        _afegir_moviment(connexio, "DESPESA", "Menjar", "Dinar desembre", "15.00", "2026-12-11")
        _afegir_moviment(connexio, "INGRES", "Sou", "Sou novembre", "1000.00", "2026-11-10")
        resum = calcular_resum_mensual("2026-12", connexio)

    assert resum["total_ingressos_centims"] == 1000
    assert resum["total_despeses_centims"] == 1500
    assert resum["saldo_centims"] == -500
    assert formatar_import_centims(resum["saldo_centims"]) == "-5,00 €"


def test_resum_mensual_precisio_en_centims(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        _afegir_moviment(connexio, "INGRES", "Beca", "A", "0.10", "2026-12-10")
        _afegir_moviment(connexio, "INGRES", "Sou", "B", "0.20", "2026-12-10")
        _afegir_moviment(connexio, "DESPESA", "Menjar", "C", "0.05", "2026-12-10")
        resum = calcular_resum_mensual("2026-12", connexio)

    assert resum == {
        "total_ingressos_centims": 30,
        "total_despeses_centims": 5,
        "saldo_centims": 25,
    }
    assert all(isinstance(valor, int) for valor in resum.values())
