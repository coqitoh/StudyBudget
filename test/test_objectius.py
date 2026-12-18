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


def _crear_aportacio(app, objectiu_id: int, import_text: str, data: str) -> None:
    with app.app_context():
        connexio = obtenir_connexio()
        connexio.execute(
            "INSERT INTO Aportacio (objectiu_id, import_centims, data) VALUES (?, ?, ?)",
            (objectiu_id, int(round(float(import_text) * 100)), data),
        )
        connexio.commit()


def test_gs78_edicio_mostra_formulari_preemplenat(tmp_path: Path):
    app = _app(tmp_path)
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")

    resposta = app.test_client().get(f"/objectius/{objectiu_id}/editar")
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert 'value="Viatge"' in cos
    assert 'value="300.00"' in cos


def test_gs78_gs92_edicio_actualitza_i_preserva_aportacions(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    _crear_aportacio(app, objectiu_id, "50.00", "2026-12-10")

    resposta = client.post(
        f"/objectius/{objectiu_id}/editar",
        data={"nom": "Vacances", "import_objectiu": "400.00"},
    )

    assert resposta.status_code == 303
    assert resposta.headers["Location"].endswith(
        f"/objectius/{objectiu_id}?missatge=Objectiu+modificat+correctament."
    )

    desti = client.get(resposta.headers["Location"])
    cos = desti.data.decode("utf-8")
    assert "Objectiu modificat correctament." in cos
    assert "Vacances" in cos
    assert "400,00 €" in cos

    with app.app_context():
        connexio = obtenir_connexio()
        objectiu = connexio.execute(
            "SELECT id, nom, import_objectiu_centims FROM ObjectiuEstalvi WHERE id = ?",
            (objectiu_id,),
        ).fetchone()
        aportacions = connexio.execute(
            "SELECT objectiu_id, import_centims, data FROM Aportacio WHERE objectiu_id = ?",
            (objectiu_id,),
        ).fetchall()

    assert tuple(objectiu) == (objectiu_id, "Vacances", 40000)
    assert [tuple(fila) for fila in aportacions] == [(objectiu_id, 5000, "2026-12-10")]


def test_gs76_gs85_edicio_invalida_mostra_errors_i_conserva(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    _crear_aportacio(app, objectiu_id, "50.00", "2026-12-10")

    resposta = client.post(
        f"/objectius/{objectiu_id}/editar",
        data={"nom": "", "import_objectiu": "abc"},
    )
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert "El nom no pot estar buit." in cos
    assert "L&#39;import no és vàlid." in cos
    assert 'name="nom"' in cos
    assert 'value="abc"' in cos

    with app.app_context():
        connexio = obtenir_connexio()
        objectiu = connexio.execute(
            "SELECT nom, import_objectiu_centims FROM ObjectiuEstalvi WHERE id = ?",
            (objectiu_id,),
        ).fetchone()
        aportacions = connexio.execute(
            "SELECT COUNT(*) AS total FROM Aportacio WHERE objectiu_id = ?",
            (objectiu_id,),
        ).fetchone()["total"]

    assert tuple(objectiu) == ("Viatge", 30000)
    assert aportacions == 1


def test_gs84_objectiu_inexistent_retorna_404(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")

    with app.app_context():
        abans = _estat(obtenir_connexio())

    for resposta in [
        client.get("/objectius/999"),
        client.get("/objectius/999/editar"),
        client.post("/objectius/999/editar", data={"nom": "X", "import_objectiu": "10.00"}),
    ]:
        assert resposta.status_code == 404

    with app.app_context():
        assert _estat(obtenir_connexio()) == abans
        assert obtenir_connexio().execute("SELECT id FROM ObjectiuEstalvi").fetchone()["id"] == objectiu_id


def test_gs85_cancelacio_edicio_no_modifica_dades(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    _crear_aportacio(app, objectiu_id, "50.00", "2026-12-10")

    cos = client.get(f"/objectius/{objectiu_id}/editar").data.decode("utf-8")
    assert f'href="/objectius/{objectiu_id}">Cancel·lar</a>' in cos

    resposta = client.get(f"/objectius/{objectiu_id}")
    assert resposta.status_code == 200

    with app.app_context():
        connexio = obtenir_connexio()
        objectiu = connexio.execute(
            "SELECT nom, import_objectiu_centims FROM ObjectiuEstalvi WHERE id = ?",
            (objectiu_id,),
        ).fetchone()
    assert tuple(objectiu) == ("Viatge", 30000)


def test_gs79_gs92_eliminacio_objectiu_elimina_aportacions(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    id1 = _crear_objectiu(app, "Viatge", "300.00")
    id2 = _crear_objectiu(app, "Fons", "100.00")
    _crear_aportacio(app, id1, "50.00", "2026-12-10")
    _crear_aportacio(app, id2, "20.00", "2026-12-11")

    resposta = client.post(f"/objectius/{id1}/eliminar")

    assert resposta.status_code == 303
    assert resposta.headers["Location"].endswith(
        "/objectius?missatge=Objectiu+eliminat+correctament."
    )
    desti = client.get(resposta.headers["Location"])
    cos = desti.data.decode("utf-8")
    assert "Objectiu eliminat correctament." in cos

    with app.app_context():
        connexio = obtenir_connexio()
        ids = [fila["id"] for fila in connexio.execute("SELECT id FROM ObjectiuEstalvi ORDER BY id").fetchall()]
        aportacions = [dict(fila) for fila in connexio.execute("SELECT objectiu_id, import_centims FROM Aportacio ORDER BY id").fetchall()]
    assert ids == [id2]
    assert aportacions == [{"objectiu_id": id2, "import_centims": 2000}]


def test_gs79_confirmacio_mostra_avís_i_cancelacio_no_modifica(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    _crear_aportacio(app, objectiu_id, "50.00", "2026-12-10")

    confirmacio = client.get(f"/objectius/{objectiu_id}/eliminar")
    cos = confirmacio.data.decode("utf-8")

    assert confirmacio.status_code == 200
    assert "Aquesta acció també eliminarà les aportacions associades." in cos
    assert f'href="/objectius/{objectiu_id}">Cancel·lar</a>' in cos

    detall = client.get(f"/objectius/{objectiu_id}")
    assert detall.status_code == 200

    with app.app_context():
        connexio = obtenir_connexio()
        assert _estat(connexio)[0]["aportacions"] == 1
        assert obtenir_connexio().execute("SELECT COUNT(*) AS t FROM ObjectiuEstalvi").fetchone()["t"] == 1


def test_gs84_eliminar_objectiu_inexistent_404_sense_canvis(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")

    with app.app_context():
        abans = _estat(obtenir_connexio())

    assert client.get("/objectius/999/eliminar").status_code == 404
    assert client.post("/objectius/999/eliminar").status_code == 404

    with app.app_context():
        assert _estat(obtenir_connexio()) == abans
        assert obtenir_connexio().execute("SELECT id FROM ObjectiuEstalvi").fetchone()["id"] == objectiu_id


def test_rnf20_get_confirmacio_eliminar_no_modifica_dades(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    _crear_aportacio(app, objectiu_id, "50.00", "2026-12-10")

    with app.app_context():
        abans = _estat(obtenir_connexio())
        aportacions_abans = [dict(f) for f in obtenir_connexio().execute("SELECT * FROM Aportacio ORDER BY id").fetchall()]

    resposta = client.get(f"/objectius/{objectiu_id}/eliminar")
    assert resposta.status_code == 200

    with app.app_context():
        assert _estat(obtenir_connexio()) == abans
        aportacions_despres = [dict(f) for f in obtenir_connexio().execute("SELECT * FROM Aportacio ORDER BY id").fetchall()]
    assert aportacions_despres == aportacions_abans
