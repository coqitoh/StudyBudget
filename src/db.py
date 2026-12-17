from __future__ import annotations

import sqlite3
from pathlib import Path

from flask import Flask, current_app, g


def obtenir_connexio() -> sqlite3.Connection:
    """Obté una connexió SQLite per a la petició actual."""
    if "db" not in g:
        ruta_bd = Path(current_app.config["DATABASE"])
        ruta_bd.parent.mkdir(parents=True, exist_ok=True)
        connexio = sqlite3.connect(ruta_bd)
        connexio.row_factory = sqlite3.Row
        connexio.execute("PRAGMA foreign_keys = ON")
        g.db = connexio
    return g.db


def tancar_connexio(_error: BaseException | None = None) -> None:
    """Tanca la connexió SQLite de la petició actual."""
    connexio = g.pop("db", None)
    if connexio is not None:
        connexio.close()


def inicialitzar_base_de_dades(connexio: sqlite3.Connection | None = None) -> None:
    """Crea les taules necessàries si no existeixen."""
    connexio_local = connexio or obtenir_connexio()
    connexio_local.executescript(
        """
        CREATE TABLE IF NOT EXISTS Categoria (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            tipus TEXT NOT NULL CHECK (tipus IN ('INGRES', 'DESPESA')),
            UNIQUE (nom, tipus)
        );

        CREATE TABLE IF NOT EXISTS Moviment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            concepte TEXT NOT NULL,
            import_centims INTEGER NOT NULL CHECK (import_centims BETWEEN 1 AND 99999999),
            data TEXT NOT NULL,
            categoria_id INTEGER NOT NULL,
            FOREIGN KEY (categoria_id) REFERENCES Categoria(id)
        );
        """
    )
    connexio_local.commit()


def init_app(app: Flask) -> None:
    """Registra la gestió de la base de dades a l'aplicació."""
    app.teardown_appcontext(tancar_connexio)

    ruta_per_defecte = Path(app.root_path).parent / "data" / "studybudget.db"
    app.config.setdefault("DATABASE", str(ruta_per_defecte))

    with app.app_context():
        inicialitzar_base_de_dades()
