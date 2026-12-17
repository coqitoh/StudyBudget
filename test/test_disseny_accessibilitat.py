from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path

from src.app import create_app
from src.db import llistar_categories_per_tipus, obtenir_connexio
from src.moviments import crear_moviment


class AnalitzadorAccessibilitat(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.etiquetes: dict[str, str] = {}
        self.controls: list[dict[str, str]] = []
        self.etiqueta_actual: str | None = None
        self.control_amb_nom: dict[str, str] | None = None
        self.titol_principal = 0
        self.titol_seccio = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        atributs = {nom: valor or "" for nom, valor in attrs}
        if tag == "label":
            self.etiqueta_actual = atributs.get("for")
        if tag in {"input", "select", "textarea", "button", "a"}:
            if tag == "a" and "href" not in atributs:
                return
            control = {"tag": tag, "text": "", **atributs}
            self.controls.append(control)
            if tag in {"button", "a"}:
                self.control_amb_nom = control
        if tag == "h1":
            self.titol_principal += 1
        if tag == "h2":
            self.titol_seccio += 1

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if not text:
            return
        if self.etiqueta_actual:
            self.etiquetes[self.etiqueta_actual] = (
                self.etiquetes.get(self.etiqueta_actual, "") + " " + text
            ).strip()
        if self.control_amb_nom is not None:
            self.control_amb_nom["text"] += text

    def handle_endtag(self, tag: str) -> None:
        if tag == "label":
            self.etiqueta_actual = None
        if tag in {"button", "a"}:
            self.control_amb_nom = None


def _analitzar(html: str) -> AnalitzadorAccessibilitat:
    analitzador = AnalitzadorAccessibilitat()
    analitzador.feed(html)
    return analitzador


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _id_categoria(app, tipus: str, nom: str) -> str:
    with app.app_context():
        categoria = next(c for c in llistar_categories_per_tipus(tipus) if c["nom"] == nom)
        return str(categoria["id"])


def _crear_moviments(app):
    with app.app_context():
        connexio = obtenir_connexio()
        return (
            crear_moviment(
                {
                    "tipus": "DESPESA",
                    "concepte": "Dinar",
                    "import": "8,50",
                    "categoria_id": _id_categoria(app, "DESPESA", "Menjar"),
                    "data": "2026-12-10",
                },
                connexio,
            ),
            crear_moviment(
                {
                    "tipus": "INGRES",
                    "concepte": "Beca",
                    "import": "250.00",
                    "categoria_id": _id_categoria(app, "INGRES", "Beca"),
                    "data": "2026-12-11",
                },
                connexio,
            ),
        )


def test_fullsteria_te_disseny_local_i_recursiu(tmp_path: Path):
    app = _app(tmp_path)
    resposta = app.test_client().get("/static/style.css")
    css = resposta.data.decode("utf-8")

    assert resposta.status_code == 200
    assert "--color-primari" in css
    assert "--color-text" in css
    assert ":focus-visible" in css
    assert "overflow-x: auto" in css
    assert "@media (max-width: 600px)" in css
    assert "minmax(min(100%" in css
    assert "indicador--ingressos" in css
    assert "indicador--despeses" in css
    assert "@import" not in css
    assert "http://" not in css
    assert "https://" not in css


def test_estructura_comuna_es_accessible(tmp_path: Path):
    app = _app(tmp_path)
    despesa, _ = _crear_moviments(app)
    client = app.test_client()
    rutes = [
        "/",
        "/moviments/nou",
        f"/moviments/{despesa}/editar",
        f"/moviments/{despesa}/eliminar",
    ]

    for ruta in rutes:
        cos = client.get(ruta).data.decode("utf-8")
        analitzador = _analitzar(cos)

        assert '<html lang="ca">' in cos
        assert 'name="viewport" content="width=device-width, initial-scale=1"' in cos
        assert 'href="/static/style.css"' in cos
        assert 'class="enllac-curt" href="#contingut-principal"' in cos
        assert analitzador.titol_principal == 1
        assert analitzador.titol_seccio >= 1
        assert "<script src=" not in cos


def test_pagina_principal_te_indicadors_i_taula_llegible(tmp_path: Path):
    app = _app(tmp_path)
    _crear_moviments(app)
    cos = app.test_client().get("/").data.decode("utf-8")

    assert 'class="resum-targetes"' in cos
    assert 'class="indicador indicador--ingressos"' in cos
    assert 'class="indicador indicador--despeses"' in cos
    assert 'class="indicador indicador--saldo"' in cos
    assert 'class="taula-container"' in cos
    assert 'scope="col"' in cos
    assert 'class="import"' in cos
    assert 'class="tipus tipus--ingres">Ingrés<' in cos
    assert 'class="tipus tipus--despesa">Despesa<' in cos


def test_tots_els_controls_interactius_tenen_nom(tmp_path: Path):
    app = _app(tmp_path)
    despesa, _ = _crear_moviments(app)
    client = app.test_client()

    for ruta in ["/moviments/nou", f"/moviments/{despesa}/editar"]:
        analitzador = _analitzar(client.get(ruta).data.decode("utf-8"))
        for control in analitzador.controls:
            if control["tag"] in {"input", "select", "textarea"}:
                identificador = control["id"]
                assert analitzador.etiquetes.get(identificador, "").strip()
            else:
                assert control.get("aria-label") or control["text"].strip()


def test_errors_de_formulari_sont_identificables_per_text(tmp_path: Path):
    app = _app(tmp_path)
    client = app.test_client()
    categoria = _id_categoria(app, "DESPESA", "Menjar")

    resposta = client.post(
        "/moviments/nou",
        data={"tipus": "DESPESA", "concepte": "", "import": "x", "categoria_id": categoria, "data": "bad"},
    )
    cos = resposta.data.decode("utf-8")

    assert resposta.status_code == 400
    assert 'id="error-concepte" class="error-camp" role="alert"' in cos
    assert 'id="error-import" class="error-camp" role="alert"' in cos
    assert 'aria-describedby="error-concepte" aria-invalid="true"' in cos
    assert 'aria-describedby="error-import" aria-invalid="true"' in cos


def test_textos_de_la_interficie_sont_en_catala(tmp_path: Path):
    app = _app(tmp_path)
    despesa, _ = _crear_moviments(app)
    client = app.test_client()

    cos = client.get("/").data.decode("utf-8")
    assert "Resum econòmic" in cos
    assert "Total d'ingressos" in cos
    assert "Total de despeses" in cos
    assert "Moviments" in cos
    assert "Nou moviment" in cos

    for ruta in ["/moviments/nou", f"/moviments/{despesa}/editar"]:
        cos = client.get(ruta).data.decode("utf-8")
        for text in ["Concepte", "Import (€)", "Categoria", "Data", "Desar", "Cancel·lar"]:
            assert text in cos
        assert ">Submit<" not in cos
        assert ">Save<" not in cos
        assert ">Cancel<" not in cos

    cos = client.get(f"/moviments/{despesa}/eliminar").data.decode("utf-8")
    assert "Eliminar moviment" in cos
    assert "Confirmar eliminació" in cos
    assert "Vols eliminar el moviment" in cos
