from __future__ import annotations

from pathlib import Path

import pytest

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _id_categoria(app, tipus: str, nom: str) -> int:
    with app.app_context():
        categoria = next(
            c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom
        )
        return int(categoria["id"])


def _crear_moviment(
    app, tipus: str, nom_categoria: str, concepte: str, import_text: str, data: str
) -> int:
    with app.app_context():
        categoria = next(
            c
            for c in llistar_categories_per_tipus(tipus)
            if c["nom"] == nom_categoria
        )
        return crear_moviment(
            {
                "tipus": tipus,
                "concepte": concepte,
                "import": import_text,
                "categoria_id": str(categoria["id"]),
                "data": data,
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


def _posicio(cos: str, text: str) -> int:
    posicio = cos.find(text)
    assert posicio != -1
    return posicio


def _cos_moviments(cos: str) -> str:
    if "<tbody>" not in cos:
        return ""
    return cos.split("<tbody>", 1)[1].split("</tbody>", 1)[0]


def test_gs52_controls_de_filtratge(tmp_path: Path):
    app = _app(tmp_path)
    cos = app.test_client().get("/").data.decode("utf-8")

    for identificador in ["filtre-mes", "filtre-tipus", "filtre-categoria"]:
        assert f'id="{identificador}"' in cos
        assert f'<label for="{identificador}">' in cos
    assert cos.count("Sense filtre") == 3
    assert ">Filtrar</button>" in cos
    assert ">Restablir</a>" in cos


def test_gs53_filtre_mes_http(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar novembre", "8,50", "2026-11-30")
    _crear_moviment(app, "DESPESA", "Transport", "Metro desembre", "1,50", "2026-12-01")

    resposta = app.test_client().get("/?mes=2026-12")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "Metro desembre" in cos
    assert "Dinar novembre" not in cos
    assert 'value="2026-12" selected' in cos


def test_gs54_filtre_tipus_http(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    _crear_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-12-11")

    resposta = app.test_client().get("/?tipus=DESPESA")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    moviments = _cos_moviments(cos)
    assert "Dinar" in moviments
    assert "Beca" not in moviments
    assert 'value="DESPESA" selected' in cos


def test_gs55_filtre_categoria_http(tmp_path: Path):
    app = _app(tmp_path)
    id_menjar = _id_categoria(app, "DESPESA", "Menjar")
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Transport", "Metro", "1,50", "2026-12-10")

    resposta = app.test_client().get(f"/?categoria_id={id_menjar}")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    moviments = _cos_moviments(cos)
    assert "Dinar" in moviments
    assert "Metro" not in moviments
    assert f'value="{id_menjar}" selected' in cos


def test_gs56_combinacio_filtres_http_ordre_rn09(tmp_path: Path):
    app = _app(tmp_path)
    id_menjar = _id_categoria(app, "DESPESA", "Menjar")
    _crear_moviment(app, "DESPESA", "Menjar", "Menjar novembre", "5,00", "2026-11-15")
    _crear_moviment(app, "DESPESA", "Menjar", "Menjar desembre antic", "6,00", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Menjar", "Menjar desembre nou", "7,00", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Transport", "Transport desembre", "1,50", "2026-12-10")
    _crear_moviment(app, "INGRES", "Beca", "Beca desembre", "100,00", "2026-12-10")

    resposta = app.test_client().get(
        f"/?mes=2026-12&tipus=DESPESA&categoria_id={id_menjar}"
    )
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    moviments = _cos_moviments(cos)
    assert _posicio(moviments, "Menjar desembre nou") < _posicio(
        moviments, "Menjar desembre antic"
    )
    for absent in ["Menjar novembre", "Transport desembre", "Beca desembre"]:
        assert absent not in moviments


@pytest.mark.parametrize(
    ("query", "missatge"),
    [
        ("mes=2026-13", "El mes no és vàlid. Utilitza el format YYYY-MM."),
        ("tipus=DESCONEGUT", "El filtre seleccionat no és vàlid."),
        ("categoria_id=999999", "El filtre seleccionat no és vàlid."),
    ],
)
def test_gs57_filtres_invalids_http_400(tmp_path: Path, query: str, missatge: str):
    app = _app(tmp_path)
    client = app.test_client()

    resposta = client.get(f"/?{query}")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert missatge in cos


def test_gs57_tipus_invalid_conservat_http_400(tmp_path: Path):
    app = _app(tmp_path)

    resposta = app.test_client().get("/?tipus=DESCONEGUT")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert "El filtre seleccionat no és vàlid." in cos
    assert 'value="DESCONEGUT" selected' in cos


def test_gs57_categoria_incompatible_amb_tipus_http_400(tmp_path: Path):
    app = _app(tmp_path)
    id_beca = _id_categoria(app, "INGRES", "Beca")

    resposta = app.test_client().get(f"/?tipus=DESPESA&categoria_id={id_beca}")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert "El filtre seleccionat no és vàlid." in cos
    assert 'value="DESPESA" selected' in cos
    assert f'value="{id_beca}" selected' in cos


def test_gs57_respostes_invalides_no_modifiquen_dades(tmp_path: Path):
    app = _app(tmp_path)
    id_menjar = _id_categoria(app, "DESPESA", "Menjar")
    id_beca = _id_categoria(app, "INGRES", "Beca")
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    abans = _estat_moviments(app)
    client = app.test_client()

    for query in [
        "mes=2026-13",
        "tipus=DESCONEGUT",
        "categoria_id=999999",
        f"tipus=DESPESA&categoria_id={id_beca}",
    ]:
        resposta = client.get(f"/?{query}")
        assert resposta.status_code == 400

    assert _estat_moviments(app) == abans
    assert abans[0][4] == id_menjar


def test_gs58_restabliment_de_filtres(tmp_path: Path):
    app = _app(tmp_path)
    id_menjar = _id_categoria(app, "DESPESA", "Menjar")
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    _crear_moviment(app, "DESPESA", "Transport", "Metro", "1,50", "2026-12-11")

    client = app.test_client()
    filtrat = client.get(
        f"/?mes=2026-12&tipus=DESPESA&categoria_id={id_menjar}"
    ).data.decode("utf-8")
    assert "Dinar" in filtrat
    assert "Metro" not in filtrat

    restablert = client.get("/").data.decode("utf-8")
    moviments = _cos_moviments(restablert)
    assert "Dinar" in moviments
    assert "Metro" in moviments
    assert "Sense filtre" in restablert
    assert ">Restablir</a>" in restablert


def test_gs59_resultat_buit_filtrat(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar novembre", "8,50", "2026-11-10")

    resposta = app.test_client().get("/?mes=2026-12")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "Dinar novembre" not in _cos_moviments(cos)
    assert "No hi ha moviments que coincideixin amb els filtres." in cos
    assert "No hi ha moviments registrats." not in cos


def test_gs100_totals_globals_romanen_sense_filtrar(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "INGRES", "Beca", "Beca", "250.00", "2026-11-10")
    _crear_moviment(app, "DESPESA", "Menjar", "Dinar", "8,50", "2026-12-10")
    client = app.test_client()

    complet = client.get("/").data.decode("utf-8")
    filtrat = client.get("/?mes=2026-12").data.decode("utf-8")

    for total in ["250,00 €", "8,50 €", "241,50 €"]:
        assert total in complet
        assert total in filtrat
    assert "Beca" in _cos_moviments(complet)
    assert "Beca" not in _cos_moviments(filtrat)
