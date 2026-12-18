from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path

from src.app import create_app
from src.db import obtenir_connexio
from src.objectius import crear_objectiu
from src.pressupostos import desar_pressupost


class Analitzador(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.labels: dict[str, str] = {}
        self.controls: list[dict[str, str]] = []
        self._label_for: str | None = None
        self._control_nom: dict[str, str] | None = None
        self.h1 = 0
        self.h2 = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "label":
            self._label_for = a.get("for")
        if tag in {"input", "select", "textarea", "button", "a"}:
            if tag == "a" and "href" not in a:
                return
            c = {"tag": tag, "text": "", **a}
            self.controls.append(c)
            if tag in {"button", "a"}:
                self._control_nom = c
        if tag == "h1":
            self.h1 += 1
        if tag == "h2":
            self.h2 += 1

    def handle_data(self, data: str) -> None:
        t = data.strip()
        if not t:
            return
        if self._label_for:
            self.labels[self._label_for] = (self.labels.get(self._label_for, "") + " " + t).strip()
        if self._control_nom is not None:
            self._control_nom["text"] += t

    def handle_endtag(self, tag: str) -> None:
        if tag == "label":
            self._label_for = None
        if tag in {"button", "a"}:
            self._control_nom = None


def _a(html: str) -> Analitzador:
    p = Analitzador()
    p.feed(html)
    return p


def _app(tmp_path: Path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})


def _setup(app):
    with app.app_context():
        connexio = obtenir_connexio()
        desar_pressupost({"mes": "2026-12", "limit": "100.00"}, connexio)
        oid = crear_objectiu({"nom": "Viatge", "import_objectiu": "300.00"}, connexio)
        connexio.execute(
            "INSERT INTO Aportacio (objectiu_id, import_centims, data) VALUES (?, ?, ?)",
            (oid, 5000, "2026-12-10"),
        )
        connexio.commit()
        aid = connexio.execute("SELECT id FROM Aportacio WHERE objectiu_id=?", (oid,)).fetchone()["id"]
        return oid, aid


def test_gs98_estructura_accessible_pantalles_noves(tmp_path: Path):
    app = _app(tmp_path)
    oid, aid = _setup(app)
    client = app.test_client()
    rutes = [
        "/resum?mes=2026-12",
        "/pressupost?mes=2026-12",
        "/objectius",
        "/objectius/nou",
        f"/objectius/{oid}",
        f"/objectius/{oid}/editar",
        f"/objectius/{oid}/eliminar",
        f"/objectius/{oid}/aportacions/nova",
        f"/objectius/{oid}/aportacions/{aid}/eliminar",
    ]
    for ruta in rutes:
        cos = client.get(ruta).data.decode("utf-8")
        p = _a(cos)
        assert '<html lang="ca">' in cos
        assert 'name="viewport" content="width=device-width, initial-scale=1"' in cos
        assert 'href="/static/style.css"' in cos
        assert 'class="enllac-curt" href="#contingut-principal"' in cos
        assert p.h1 == 1
        assert p.h2 >= 1
        assert "<script src=" not in cos


def test_gs98_controls_nous_tenen_etiqueta_o_nom(tmp_path: Path):
    app = _app(tmp_path)
    oid, aid = _setup(app)
    client = app.test_client()
    for ruta in [
        "/resum?mes=2026-12",
        "/pressupost?mes=2026-12",
        "/objectius/nou",
        f"/objectius/{oid}/editar",
        f"/objectius/{oid}/aportacions/nova",
    ]:
        p = _a(client.get(ruta).data.decode("utf-8"))
        for c in p.controls:
            if c["tag"] in {"input", "select", "textarea"}:
                assert p.labels.get(c.get("id", ""), "").strip(), (ruta, c)
            else:
                assert c.get("aria-label") or c["text"].strip(), (ruta, c)


def test_gs94_indicadors_textuals_objectius_i_resum(tmp_path: Path):
    app = _app(tmp_path)
    oid, _ = _setup(app)
    client = app.test_client()

    cos = client.get(f"/objectius/{oid}").data.decode("utf-8")
    assert "Viatge" in cos
    assert "300,00 €" in cos
    assert "50,00 €" in cos
    assert "16%" in cos
    assert 'role="img"' in cos
    assert "aria-label=\"Barra de progrés" in cos


def test_css_responsive_sense_dependencies_externes(tmp_path: Path):
    app = _app(tmp_path)
    css = app.test_client().get("/static/style.css").data.decode("utf-8")
    assert "@media (max-width: 600px)" in css
    assert "overflow-x: auto" in css
    assert "minmax(min(100%" in css
    assert ":focus-visible" in css
    assert ".sr-only" in css
    assert "http://" not in css
    assert "https://" not in css
