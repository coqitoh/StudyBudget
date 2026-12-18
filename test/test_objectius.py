from __future__ import annotations

from pathlib import Path

import pytest

from src.app import create_app
from src.db import obtenir_connexio
from src.objectius import crear_objectiu, llistar_objectius
from src.validacio import ErrorValidacio


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _estat(connexio) -> list[dict]:
    files = connexio.execute(
        """
        SELECT o.id, o.nom, o.import_objectiu_centims, COUNT(a.id) AS aportacions
        FROM ObjectiuEstalvi o
        LEFT JOIN Aportacio a ON a.objectiu_id = o.id
        GROUP BY o.id, o.nom, o.import_objectiu_centims
        ORDER BY o.id
        """
    ).fetchall()
    return [dict(fila) for fila in files]


def _crear_objectiu(app, nom: str, import_text: str) -> int:
    with app.app_context():
        return crear_objectiu(
            {"nom": nom, "import_objectiu": import_text}, obtenir_connexio()
        )


def test_gs75_creacio_objectiu_persistit(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        identificador = crear_objectiu(
            {"nom": "Viatge", "import_objectiu": "300.00"}, connexio
        )

        fila = connexio.execute(
            "SELECT id, nom, import_objectiu_centims FROM ObjectiuEstalvi WHERE id = ?",
            (identificador,),
        ).fetchone()

    assert isinstance(identificador, int)
    assert identificador > 0
    assert tuple(fila) == (identificador, "Viatge", 30000)


def test_gs76_validacio_creacio_objectiu_no_persisteix(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()

    with app.app_context():
        connexio = obtenir_connexio()
        crear_objectiu({"nom": "Viatge", "import_objectiu": "300.00"}, connexio)
        estat_inicial = _estat(connexio)

    casos = [
        ({"nom": "", "import_objectiu": "100.00"}, "El nom no pot estar buit."),
        (
            {"nom": "a" * 101, "import_objectiu": "100.00"},
            "El nom no pot superar els 100 caràcters.",
        ),
        (
            {"nom": "Reserva", "import_objectiu": "0"},
            "L&#39;import ha de ser superior a zero.",
        ),
        (
            {"nom": "Reserva", "import_objectiu": "-1"},
            "L&#39;import ha de ser superior a zero.",
        ),
        (
            {"nom": "Reserva", "import_objectiu": "1.234"},
            "L&#39;import ha de tenir com a màxim dos decimals.",
        ),
        ({"nom": "Reserva", "import_objectiu": "abc"}, "L&#39;import no és vàlid."),
    ]

    for dades, missatge in casos:
        resposta = client.post("/objectius/nou", data=dades)
        cos = resposta.data.decode("utf-8")
        assert resposta.status_code == 400
        assert missatge in cos

    with app.app_context():
        assert _estat(obtenir_connexio()) == estat_inicial


def test_gs77_llista_buida_mostra_missatge(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()

    resposta = client.get("/objectius")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "No hi ha objectius d'estalvi." in cos


def test_gs77_llista_mostra_objectius_en_ordre_descendent(tmp_path: Path):
    app = _app(tmp_path)
    _crear_objectiu(app, "Fons", "100.00")
    _crear_objectiu(app, "Viatge", "300.00")

    resposta = app.test_client().get("/objectius")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "Viatge" in cos
    assert "Fons" in cos
    assert cos.find("Viatge") < cos.find("Fons")
    assert "300,00 €" in cos
    assert "100,00 €" in cos
    assert "0,00 €" in cos
    assert "0%" in cos
    assert "No hi ha objectius d&#39;estalvi." not in cos


def test_gs92_creacio_redirigeix_i_mostra_confirmacio(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()

    resposta = client.post(
        "/objectius/nou", data={"nom": "Viatge", "import_objectiu": "300.00"}
    )

    assert resposta.status_code == 303
    assert resposta.headers["Location"].endswith(
        "/objectius?missatge=Objectiu+creat+correctament."
    )

    desti = client.get(resposta.headers["Location"])
    cos = desti.data.decode("utf-8")
    assert desti.status_code == 200
    assert "Objectiu creat correctament." in cos
    assert '<p class="confirmacio" role="status">' in cos


def test_gs85_cancelacio_creacio_no_persisteix(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()

    cos = client.get("/objectius/nou").data.decode("utf-8")
    assert 'href="/objectius">Cancel·lar</a>' in cos

    resposta = client.get("/objectius")
    assert resposta.status_code == 200

    with app.app_context():
        assert _estat(obtenir_connexio()) == []


def test_rnf20_get_objectius_no_modifica_dades(tmp_path: Path):
    app = _app(tmp_path)
    _crear_objectiu(app, "Viatge", "300.00")
    client = app.test_client()

    with app.app_context():
        abans = _estat(obtenir_connexio())

    resposta = client.get("/objectius")

    assert resposta.status_code == 200
    with app.app_context():
        assert _estat(obtenir_connexio()) == abans


def test_creacio_objectiu_normalitza_espais(tmp_path: Path):
    app = _app(tmp_path)

    with app.app_context():
        connexio = obtenir_connexio()
        crear_objectiu({"nom": "  Viatge  ", "import_objectiu": "300.00"}, connexio)
        objectiu = llistar_objectius(connexio)[0]

    assert objectiu["nom"] == "Viatge"
    assert objectiu["import_objectiu_centims"] == 30000


def test_formulari_objectiu_accessible(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()

    cos = client.get("/objectius/nou").data.decode("utf-8")
    assert '<html lang="ca">' in cos
    assert '<label for="nom">Nom</label>' in cos
    assert '<label for="import-objectiu">Import objectiu (€)</label>' in cos
    assert 'href="/objectius">Cancel·lar</a>' in cos

    cos_error = client.post(
        "/objectius/nou", data={"nom": "", "import_objectiu": "abc"}
    ).data.decode("utf-8")
    assert cos_error.count('role="alert"') >= 2
    assert 'aria-invalid="true"' in cos_error
