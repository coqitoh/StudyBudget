from __future__ import annotations

from flask import Flask, render_template

from src.db import init_app as init_db_app, obtenir_connexio
from src.moviments import llistar_moviments
from src.resum import calcular_resum, formatar_import_centims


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
        return render_template(
            "index.html",
            moviments=moviments,
            total_ingressos=formatar_import_centims(resum["total_ingressos_centims"]),
            total_despeses=formatar_import_centims(resum["total_despeses_centims"]),
            saldo=formatar_import_centims(resum["saldo_centims"]),
            formatar_import_centims=formatar_import_centims,
        )

    return app
