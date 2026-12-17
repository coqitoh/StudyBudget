from __future__ import annotations

import sys
from pathlib import Path

from flask import Flask

# Permet executar les proves des de l'arrel del projecte

from src.app import create_app


def test_create_app_retorna_instancia_flask():
    app = create_app({"TESTING": True})
    assert isinstance(app, Flask)
    assert app.config["TESTING"] is True


def test_ruta_principal_respon_200():
    app = create_app({"TESTING": True})
    client = app.test_client()

    resposta = client.get("/")

    assert resposta.status_code == 200
    assert b"StudyBudget" in resposta.data
