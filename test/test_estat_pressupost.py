from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment
from src.pressupostos import (
    ESTAT_ASSOLIT,
    ESTAT_DISPONIBLE,
    ESTAT_SENSE,
    ESTAT_SUPERAT,
    calcular_estat_pressupost,
    desar_pressupost,
)


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _id_categoria(app, tipus: str, nom: str) -> str:
    with app.app_context():
        categoria = next(c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom)
        return str(categoria["id"])


def _crear_moviment(
    app,
    tipus: str,
    nom_categoria: str,
    import_text: str,
    data: str = "2026-12-10",
) -> int:
    with app.app_context():
        return crear_moviment(
            {
                "tipus": tipus,
                "concepte": f"Moviment {nom_categoria}",
                "import": import_text,
                "categoria_id": _id_categoria(app, tipus, nom_categoria),
                "data": data,
            },
            obtenir_connexio(),
        )


def _desar_pressupost(app, limit: str, mes: str = "2026-12") -> None:
    with app.app_context():
        desar_pressupost({"mes": mes, "limit": limit}, obtenir_connexio())


def _cos_resum(app, mes: str = "2026-12") -> str:
    return app.test_client().get(f"/resum?mes={mes}").data.decode("utf-8")


def test_gs70_estat_pressupost_disponible(tmp_path: Path):
    app = _app(tmp_path)
    _desar_pressupost(app, "100.00")
    _crear_moviment(app, "DESPESA", "Menjar", "75.00")

    cos = _cos_resum(app)

    assert "Estat del pressupost" in cos
    assert "Límit: 100,00 €" in cos
    assert "Despeses: 75,00 €" in cos
    assert "Restant: 25,00 €" in cos
    assert "Disponible" in cos
    assert "Pressupost superat" not in cos


def test_gs71_avís_de_superacio(tmp_path: Path):
    app = _app(tmp_path)
    _desar_pressupost(app, "100.00")
    _crear_moviment(app, "DESPESA", "Menjar", "120.00")

    cos = _cos_resum(app)

    assert "Pressupost superat" in cos
    assert "Excés: 20,00 €" in cos
    assert "class=\"avis avis--superat\"" in cos


def test_gs72_pressupost_assolit_sense_avís_de_superacio(tmp_path: Path):
    app = _app(tmp_path)
    _desar_pressupost(app, "100.00")
    _crear_moviment(app, "DESPESA", "Menjar", "100.00")

    cos = _cos_resum(app)

    assert "Pressupost assolit" in cos
    assert "Restant: 0,00 €" in cos
    assert "Pressupost superat" not in cos
    assert "Disponible" not in cos


def test_gs73_absencia_de_pressupost_sense_avís(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviment(app, "DESPESA", "Menjar", "75.00")

    cos = _cos_resum(app)

    assert "No hi ha pressupost configurat." in cos
    assert "Pressupost superat" not in cos
    assert "Límit:" not in cos


def test_gs74_recalcul_despres_de_crear_editar_i_eliminar(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    _desar_pressupost(app, "100.00")
    moviment_id = _crear_moviment(app, "DESPESA", "Menjar", "90.00")

    primer = _cos_resum(app)
    assert "Restant: 10,00 €" in primer
    assert "Pressupost superat" not in primer

    resposta = client.post(
        f"/moviments/{moviment_id}/editar",
        data={
            "tipus": "DESPESA",
            "concepte": "Dinar",
            "import": "110.00",
            "categoria_id": _id_categoria(app, "DESPESA", "Menjar"),
            "data": "2026-12-10",
        },
    )
    assert resposta.status_code == 303
    segon = _cos_resum(app)
    assert "Pressupost superat" in segon
    assert "Excés: 10,00 €" in segon

    assert client.post(f"/moviments/{moviment_id}/eliminar").status_code == 303
    tercer = _cos_resum(app)
    assert "Despeses: 0,00 €" in tercer
    assert "Restant: 100,00 €" in tercer
    assert "Pressupost superat" not in tercer
    assert "No hi ha despeses aquest mes." in tercer


def test_estat_pressupost_nomes_compta_despeses_del_mes(tmp_path: Path):
    app = _app(tmp_path)
    _desar_pressupost(app, "100.00")
    _crear_moviment(app, "DESPESA", "Menjar", "75.00")
    _crear_moviment(app, "INGRES", "Beca", "1000.00")
    _crear_moviment(app, "DESPESA", "Transport", "50.00", "2026-11-10")

    cos = _cos_resum(app)

    assert "Despeses: 75,00 €" in cos
    assert "Restant: 25,00 €" in cos
    assert "Pressupost superat" not in cos


def test_calcular_estat_pressupost_unitari(tmp_path: Path):
    app = _app(tmp_path)
    _desar_pressupost(app, "100.00")
    _crear_moviment(app, "DESPESA", "Menjar", "75.00")

    with app.app_context():
        connexio = obtenir_connexio()
        estat = calcular_estat_pressupost("2026-12", connexio)
        sense = calcular_estat_pressupost("2026-10", connexio)

    assert estat == {
        "te_pressupost": True,
        "limit_centims": 10000,
        "despeses_centims": 7500,
        "restant_centims": 2500,
        "exces_centims": 0,
        "estat": ESTAT_DISPONIBLE,
    }
    assert sense["estat"] == ESTAT_SENSE
    assert sense["te_pressupost"] is False


def test_calcular_estat_pressupost_estats_limit(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        sense = calcular_estat_pressupost("2026-12", connexio)

    assert sense["estat"] == ESTAT_SENSE
    assert sense["despeses_centims"] == 0

    _desar_pressupost(app, "100.00")
    with app.app_context():
        disponible = calcular_estat_pressupost("2026-12", obtenir_connexio())
    assert disponible["estat"] == ESTAT_DISPONIBLE
    assert disponible["restant_centims"] == 10000

    _crear_moviment(app, "DESPESA", "Menjar", "100.00")
    with app.app_context():
        assolit = calcular_estat_pressupost("2026-12", obtenir_connexio())
    assert assolit["estat"] == ESTAT_ASSOLIT
    assert assolit["restant_centims"] == 0

    _desar_pressupost(app, "80.00")
    with app.app_context():
        superat = calcular_estat_pressupost("2026-12", obtenir_connexio())
    assert superat["estat"] == ESTAT_SUPERAT
    assert superat["exces_centims"] == 2000
