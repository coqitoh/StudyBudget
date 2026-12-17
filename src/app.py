from __future__ import annotations

from flask import Flask, redirect, render_template, request, url_for

from src.db import init_app as init_db_app, obtenir_connexio
from src.moviments import crear_moviment, llistar_moviments
from src.resum import calcular_resum, formatar_import_centims
from src.validacio import ErrorValidacio


def create_app(test_config: dict | None = None) -> Flask:
    """Crea i configura l'aplicació Flask de StudyBudget."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
    )

    if test_config:
        app.config.update(test_config)

    init_db_app(app)

    @app.get("/")
    def pagina_principal():
        connexio = obtenir_connexio()
        moviments = llistar_moviments(connexio)
        resum = calcular_resum(connexio)
        missatge_confirmacio = request.args.get("missatge")
        return render_template(
            "index.html",
            moviments=moviments,
            total_ingressos=formatar_import_centims(resum["total_ingressos_centims"]),
            total_despeses=formatar_import_centims(resum["total_despeses_centims"]),
            saldo=formatar_import_centims(resum["saldo_centims"]),
            formatar_import_centims=formatar_import_centims,
            missatge_confirmacio=missatge_confirmacio,
        )

    def _obtenir_categories_per_tipus(connexio):
        files = connexio.execute(
            "SELECT id, nom, tipus FROM Categoria ORDER BY id"
        ).fetchall()
        categories = [
            {"id": fila["id"], "nom": fila["nom"], "tipus": fila["tipus"]} for fila in files
        ]
        return {
            "DESPESA": [c for c in categories if c["tipus"] == "DESPESA"],
            "INGRES": [c for c in categories if c["tipus"] == "INGRES"],
        }

    def _render_formulari_nou_moviment(
        valors: dict[str, str],
        errors: dict[str, str],
        status: int = 200,
    ):
        connexio = obtenir_connexio()
        categories_per_tipus = _obtenir_categories_per_tipus(connexio)
        tipus_seleccionat = valors.get("tipus", "DESPESA")
        if tipus_seleccionat not in categories_per_tipus:
            tipus_seleccionat = "DESPESA"
        return (
            render_template(
                "nou_moviment.html",
                categories=categories_per_tipus[tipus_seleccionat],
                categories_per_tipus=categories_per_tipus,
                tipus_seleccionat=tipus_seleccionat,
                valors=valors,
                errors=errors,
            ),
            status,
        )

    @app.get("/moviments/nou")
    def formulari_nou_moviment():
        return _render_formulari_nou_moviment({}, {})

    @app.post("/moviments/nou")
    def registrar_moviment():
        connexio = obtenir_connexio()
        valors = {
            "tipus": request.form.get("tipus", "").strip(),
            "concepte": request.form.get("concepte", ""),
            "import": request.form.get("import", ""),
            "categoria_id": request.form.get("categoria_id", "").strip(),
            "data": request.form.get("data", "").strip(),
        }
        try:
            crear_moviment(valors, connexio)
        except ErrorValidacio as exc:
            return _render_formulari_nou_moviment(valors, exc.errors, 400)

        return redirect(url_for("pagina_principal", missatge="Moviment registrat correctament."), code=303)

    return app
