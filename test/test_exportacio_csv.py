from __future__ import annotations

import csv
import io
from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment, exportar_moviments_csv


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _crear(app, tipus: str, categoria: str, concepte: str, import_text: str, data: str) -> None:
    with app.app_context():
        connexio = obtenir_connexio()
        cat = next(c for c in llistar_categories_per_tipus(tipus, connexio) if c["nom"] == categoria)
        crear_moviment(
            {
                "tipus": tipus,
                "concepte": concepte,
                "import": import_text,
                "categoria_id": str(cat["id"]),
                "data": data,
            },
            connexio,
        )


def _llegir_csv(text: str) -> list[list[str]]:
    contingut = text.lstrip("\ufeff")
    return list(csv.reader(io.StringIO(contingut), delimiter=";"))


def test_gs90_exportacio_csv_filtrada_i_contracte(tmp_path: Path):
    app = _app(tmp_path)
    _crear(app, "DESPESA", "Menjar", "Dinar", "8.50", "2026-12-10")
    _crear(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-15")
    _crear(app, "DESPESA", "Menjar", "Sopar", "10.00", "2026-11-10")

    resposta = app.test_client().get("/moviments/exportar?mes=2026-12")
    assert resposta.status_code == 200
    assert resposta.headers["Content-Type"].startswith("text/csv")
    assert "charset=utf-8" in resposta.headers["Content-Type"]
    assert 'attachment; filename="moviments.csv"' == resposta.headers["Content-Disposition"]

    cos = resposta.data.decode("utf-8-sig")
    files = _llegir_csv(cos)
    assert files[0] == ["tipus", "concepte", "import_euros", "categoria", "data"]
    assert files[1:] == [
        ["INGRES", "Beca", "250,00", "Beca", "2026-12-15"],
        ["DESPESA", "Dinar", "8,50", "Menjar", "2026-12-10"],
    ]


def test_gs91_exportacio_buida_només_capcalera(tmp_path: Path):
    app = _app(tmp_path)
    _crear(app, "DESPESA", "Menjar", "Dinar", "8.50", "2026-11-10")

    resposta = app.test_client().get("/moviments/exportar?mes=2026-12")
    files = _llegir_csv(resposta.data.decode("utf-8-sig"))
    assert files == [["tipus", "concepte", "import_euros", "categoria", "data"]]


def test_gs95_csv_escapa_camps_especials_i_formula(tmp_path: Path):
    app = _app(tmp_path)
    conceptes = ['Menjar; bo', 'Diu "hola"', "Linia1\nLinia2", "=SUM(A1:A2)"]
    dates = ["2026-12-14", "2026-12-13", "2026-12-12", "2026-12-11"]
    for concepte, data in zip(conceptes, dates):
        _crear(app, "DESPESA", "Menjar", concepte, "1.00", data)

    with app.app_context():
        connexio = obtenir_connexio()
        csv_text = exportar_moviments_csv(connexio)
        abans = [f["concepte"] for f in connexio.execute("SELECT concepte FROM Moviment ORDER BY id").fetchall()]

    files = _llegir_csv(csv_text)
    assert files[0] == ["tipus", "concepte", "import_euros", "categoria", "data"]
    llegits = [fila[1] for fila in files[1:]]
    # ordre desc per data/id: 14,13,12,11
    assert llegits == ['Menjar; bo', 'Diu "hola"', "Linia1\nLinia2", "'=SUM(A1:A2)"]
    assert abans == conceptes


def test_filtre_invalid_exportacio_retorna_400(tmp_path: Path):
    app = _app(tmp_path)
    resposta = app.test_client().get("/moviments/exportar?mes=2026-13")
    cos = resposta.data.decode("utf-8")
    assert resposta.status_code == 400
    assert "El mes no és vàlid. Utilitza el format YYYY-MM." in cos
