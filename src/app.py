from __future__ import annotations

from flask import Flask, render_template

from src.db import init_app as init_db_app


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
        return render_template("index.html")

    return app


app = create_app()
