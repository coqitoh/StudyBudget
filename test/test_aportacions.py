from __future__ import annotations

from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment, llistar_moviments
from src.objectius import crear_objectiu


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _crear_objectiu(app, nom: str, import_text: str) -> int:
    with app.app_context():
        return crear_objectiu(
            {"nom": nom, "import_objectiu": import_text}, obtenir_connexio()
        )


def _crear_moviment(app) -> int:
    with app.app_context():
        connexio = obtenir_connexio()
        categoria = next(
            c for c in llistar_categories_per_tipus("INGRES", connexio) if c["nom"] == "Sou"
        )
        return crear_moviment(
            {
                "tipus": "INGRES",
                "concepte": "Sou",
                "import": "200.00",
                "categoria_id": str(categoria["id"]),
                "data": "2026-12-10",
            },
            connexio,
        )


def _estat_dades(app):
    with app.app_context():
        connexio = obtenir_connexio()
        aportacions = [
            dict(fila)
            for fila in connexio.execute(
                "SELECT id, objectiu_id, import_centims, data FROM Aportacio ORDER BY id"
            ).fetchall()
        ]
        moviments = [(m["id"], m["concepte"], m["import_centims"]) for m in llistar_moviments(connexio)]
        return aportacions, moviments


def test_gs80_registre_aportacio_persistit(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")

    resposta = client.post(
        f"/objectius/{objectiu_id}/aportacions/nova",
        data={"import": "50.00", "data": "2026-12-17"},
    )

    assert resposta.status_code == 303
    assert resposta.headers["Location"].endswith(
        f"/objectius/{objectiu_id}?missatge=Aportaci%C3%B3+registrada+correctament."
    )

    with app.app_context():
        fila = obtenir_connexio().execute(
            "SELECT objectiu_id, import_centims, data FROM Aportacio"
        ).fetchone()
    assert tuple(fila) == (objectiu_id, 5000, "2026-12-17")


def test_gs81_validacio_aportacio_400_sense_canvis(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")

    for dades, missatge in [
        ({"import": "0", "data": "2026-12-17"}, "L&#39;import ha de ser superior a zero."),
        ({"import": "50.00", "data": "2026-02-30"}, "La data no és vàlida."),
    ]:
        resposta = client.post(f"/objectius/{objectiu_id}/aportacions/nova", data=dades)
        cos = resposta.data.decode("utf-8")
        assert resposta.status_code == 400
        assert missatge in cos
        assert 'value="50.00"' in cos or 'value="0"' in cos

    with app.app_context():
        total = obtenir_connexio().execute("SELECT COUNT(*) AS t FROM Aportacio").fetchone()["t"]
    assert total == 0


def test_gs82_consulta_aportacions_ordre_i_buit(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu1 = _crear_objectiu(app, "Viatge", "300.00")
    objectiu2 = _crear_objectiu(app, "Fons", "100.00")

    client.post(f"/objectius/{objectiu1}/aportacions/nova", data={"import": "10.00", "data": "2026-12-10"})
    client.post(f"/objectius/{objectiu1}/aportacions/nova", data={"import": "20.00", "data": "2026-12-15"})
    client.post(f"/objectius/{objectiu1}/aportacions/nova", data={"import": "30.00", "data": "2026-12-15"})

    cos1 = client.get(f"/objectius/{objectiu1}").data.decode("utf-8")
    assert cos1.find("2026-12-15") < cos1.rfind("2026-12-15") < cos1.find("2026-12-10")
    assert "30,00 €" in cos1 and "20,00 €" in cos1 and "10,00 €" in cos1
    assert "No hi ha aportacions." not in cos1

    cos2 = client.get(f"/objectius/{objectiu2}").data.decode("utf-8")
    assert "No hi ha aportacions." in cos2
    assert "30,00 €" not in cos2


def test_gs84_aportacio_objectiu_inexistent_404_sense_canvis(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    moviment_id = _crear_moviment(app)

    with app.app_context():
        abans = _estat_dades(app)

    assert client.get("/objectius/999/aportacions/nova").status_code == 404
    resposta = client.post(
        "/objectius/999/aportacions/nova", data={"import": "10.00", "data": "2026-12-10"}
    )
    assert resposta.status_code == 404

    with app.app_context():
        assert _estat_dades(app) == abans
        assert obtenir_connexio().execute("SELECT id FROM ObjectiuEstalvi").fetchone()["id"] == objectiu_id
        assert llistar_moviments(obtenir_connexio())[0]["id"] == moviment_id


def test_gs85_cancelacio_aportacio_no_modifica(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")

    cos = client.get(f"/objectius/{objectiu_id}/aportacions/nova").data.decode("utf-8")
    assert f'href="/objectius/{objectiu_id}">Cancel·lar</a>' in cos

    detall = client.get(f"/objectius/{objectiu_id}")
    assert detall.status_code == 200
    with app.app_context():
        assert obtenir_connexio().execute("SELECT COUNT(*) AS t FROM Aportacio").fetchone()["t"] == 0


def test_gs92_confirmacio_aportacio(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")

    resposta = client.post(
        f"/objectius/{objectiu_id}/aportacions/nova",
        data={"import": "50.00", "data": "2026-12-17"},
    )
    cos = client.get(resposta.headers["Location"]).data.decode("utf-8")
    assert "Aportació registrada correctament." in cos
    assert '<p class="confirmacio" role="status">' in cos


def test_rnf20_get_formulari_aportacio_no_modifica(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    _crear_moviment(app)

    with app.app_context():
        abans = _estat_dades(app)
    resposta = client.get(f"/objectius/{objectiu_id}/aportacions/nova")
    assert resposta.status_code == 200
    with app.app_context():
        assert _estat_dades(app) == abans


def _crear_aportacio_directa(app, objectiu_id: int, import_centims: int, data: str) -> int:
    with app.app_context():
        connexio = obtenir_connexio()
        cursor = connexio.execute(
            "INSERT INTO Aportacio (objectiu_id, import_centims, data) VALUES (?, ?, ?)",
            (objectiu_id, import_centims, data),
        )
        connexio.commit()
        return int(cursor.lastrowid)


def test_gs83_eliminacio_aportacio_només_seleccionada(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    a1 = _crear_aportacio_directa(app, objectiu_id, 5000, "2026-12-10")
    a2 = _crear_aportacio_directa(app, objectiu_id, 10000, "2026-12-15")

    confirmacio = client.get(f"/objectius/{objectiu_id}/aportacions/{a1}/eliminar")
    cos = confirmacio.data.decode("utf-8")
    assert confirmacio.status_code == 200
    assert "Confirmar eliminació" in cos
    assert f'href="/objectius/{objectiu_id}">Cancel·lar</a>' in cos

    resposta = client.post(f"/objectius/{objectiu_id}/aportacions/{a1}/eliminar")
    assert resposta.status_code == 303
    assert resposta.headers["Location"].endswith(
        f"/objectius/{objectiu_id}?missatge=Aportaci%C3%B3+eliminada+correctament."
    )
    desti = client.get(resposta.headers["Location"])
    assert "Aportació eliminada correctament." in desti.data.decode("utf-8")

    with app.app_context():
        files = obtenir_connexio().execute(
            "SELECT id, objectiu_id, import_centims FROM Aportacio ORDER BY id"
        ).fetchall()
    assert [tuple(f) for f in files] == [(a2, objectiu_id, 10000)]


def test_gs84_eliminar_aportacio_inexistent_o_daltre_objectiu_404(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    obj1 = _crear_objectiu(app, "Viatge", "300.00")
    obj2 = _crear_objectiu(app, "Fons", "100.00")
    a1 = _crear_aportacio_directa(app, obj1, 5000, "2026-12-10")

    with app.app_context():
        abans = _estat_dades(app)

    for resp in [
        client.get(f"/objectius/{obj2}/aportacions/{a1}/eliminar"),
        client.post(f"/objectius/{obj2}/aportacions/{a1}/eliminar"),
        client.get(f"/objectius/{obj1}/aportacions/999/eliminar"),
        client.post(f"/objectius/{obj1}/aportacions/999/eliminar"),
    ]:
        assert resp.status_code == 404

    with app.app_context():
        assert _estat_dades(app) == abans


def test_gs85_cancelacio_eliminar_aportacio_conserva_dades(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    _crear_aportacio_directa(app, objectiu_id, 5000, "2026-12-10")

    cos = client.get(f"/objectius/{objectiu_id}").data.decode("utf-8")
    assert "Eliminar" in cos
    # cancel·lar és un enllaç a detall a la pàgina de confirmació
    with app.app_context():
        aid = obtenir_connexio().execute("SELECT id FROM Aportacio").fetchone()["id"]
    conf = client.get(f"/objectius/{objectiu_id}/aportacions/{aid}/eliminar").data.decode("utf-8")
    assert f'href="/objectius/{objectiu_id}">Cancel·lar</a>' in conf

    with app.app_context():
        total = obtenir_connexio().execute("SELECT COUNT(*) AS t FROM Aportacio").fetchone()["t"]
    assert total == 1


def test_rnf20_get_confirmacio_eliminar_aportacio_no_modifica(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    objectiu_id = _crear_objectiu(app, "Viatge", "300.00")
    aid = _crear_aportacio_directa(app, objectiu_id, 5000, "2026-12-10")

    with app.app_context():
        abans = _estat_dades(app)
    resposta = client.get(f"/objectius/{objectiu_id}/aportacions/{aid}/eliminar")
    assert resposta.status_code == 200
    with app.app_context():
        assert _estat_dades(app) == abans
