from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment
from src.resum import calcular_resum, formatar_import_centims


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


def test_resum_sense_moviments(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})

    with app.app_context():
        resum = calcular_resum(obtenir_connexio())

    assert resum["total_ingressos_centims"] == 0
    assert resum["total_despeses_centims"] == 0
    assert resum["saldo_centims"] == 0


def test_calcul_saldo_positiu(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    moviments = [
        _dades_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-10"),
        _dades_moviment(app, "INGRES", "Sou", "Sou", "100.00", "2026-12-10"),
        _dades_moviment(app, "DESPESA", "Menjar", "Dinar", "8.50", "2026-12-10"),
        _dades_moviment(app, "DESPESA", "Transport", "Metro", "1.50", "2026-12-10"),
    ]

    with app.app_context():
        connexio = obtenir_connexio()
        for dades in moviments:
            crear_moviment(dades, connexio)
        resum = calcular_resum(connexio)

    assert resum["total_ingressos_centims"] == 35000
    assert resum["total_despeses_centims"] == 1000
    assert resum["saldo_centims"] == 34000


def test_calcul_saldo_negatiu_i_zero(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})

    with app.app_context():
        connexio = obtenir_connexio()
        crear_moviment(_dades_moviment(app, "INGRES", "Beca", "Beca", "10.00", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app, "DESPESA", "Menjar", "Dinar", "15.00", "2026-12-10"), connexio)
        resum_negatiu = calcular_resum(connexio)
        crear_moviment(_dades_moviment(app, "INGRES", "Sou", "Extra", "5.00", "2026-12-10"), connexio)
        resum_zero = calcular_resum(connexio)

    assert resum_negatiu["saldo_centims"] == -500
    assert resum_zero["saldo_centims"] == 0


def test_precisio_monetaria_en_centims(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})

    with app.app_context():
        connexio = obtenir_connexio()
        crear_moviment(_dades_moviment(app, "INGRES", "Beca", "A", "0.10", "2026-12-10"), connexio)
        crear_moviment(_dades_moviment(app, "INGRES", "Sou", "B", "0.20", "2026-12-10"), connexio)
        resum = calcular_resum(connexio)

    assert resum["total_ingressos_centims"] == 30
    assert resum["saldo_centims"] == 30


def test_format_monetari():
    assert formatar_import_centims(0) == "0,00 €"
    assert formatar_import_centims(30) == "0,30 €"
    assert formatar_import_centims(850) == "8,50 €"
    assert formatar_import_centims(25000) == "250,00 €"
    assert formatar_import_centims(-500) == "-5,00 €"
