from __future__ import annotations

import sqlite3
from pathlib import Path

from flask import Flask, current_app, g

CATEGORIES_PREDEFINIDES = [
    ("Menjar", "DESPESA"),
    ("Transport", "DESPESA"),
    ("Estudis", "DESPESA"),
    ("Oci", "DESPESA"),
    ("Habitatge", "DESPESA"),
    ("Altres despeses", "DESPESA"),
    ("Sou", "INGRES"),
    ("Beca", "INGRES"),
    ("Ajuda familiar", "INGRES"),
    ("Altres ingressos", "INGRES"),
]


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

        CREATE TABLE IF NOT EXISTS Pressupost (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mes TEXT NOT NULL UNIQUE CHECK (
                mes GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]'
                AND substr(mes, 1, 4) BETWEEN '0001' AND '9999'
                AND substr(mes, 6, 2) BETWEEN '01' AND '12'
            ),
            limit_centims INTEGER NOT NULL CHECK (limit_centims BETWEEN 1 AND 99999999)
        );

        CREATE TABLE IF NOT EXISTS ObjectiuEstalvi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL CHECK (length(trim(nom)) BETWEEN 1 AND 100),
            import_objectiu_centims INTEGER NOT NULL CHECK (
                import_objectiu_centims BETWEEN 1 AND 99999999
            )
        );

        CREATE TABLE IF NOT EXISTS Aportacio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            objectiu_id INTEGER NOT NULL,
            import_centims INTEGER NOT NULL CHECK (import_centims BETWEEN 1 AND 99999999),
            data TEXT NOT NULL CHECK (
                data GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                AND substr(data, 1, 4) BETWEEN '0001' AND '9999'
                AND date(data) = data
            ),
            FOREIGN KEY (objectiu_id) REFERENCES ObjectiuEstalvi(id) ON DELETE CASCADE
        );
        """
    )
    connexio_local.commit()
    inicialitzar_categories(connexio_local)


def inicialitzar_categories(connexio: sqlite3.Connection | None = None) -> None:
    """Crea les categories predefinides que encara no existeixen."""
    connexio_local = connexio or obtenir_connexio()
    connexio_local.executemany(
        """
        INSERT OR IGNORE INTO Categoria (nom, tipus)
        VALUES (?, ?)
        """,
        CATEGORIES_PREDEFINIDES,
    )
    connexio_local.commit()


def llistar_categories_per_tipus(
    tipus: str, connexio: sqlite3.Connection | None = None
) -> list[sqlite3.Row]:
    """Retorna les categories d'un tipus ordenades per identificador."""
    connexio_local = connexio or obtenir_connexio()
    cursor = connexio_local.execute(
        """
        SELECT id, nom, tipus
        FROM Categoria
        WHERE tipus = ?
        ORDER BY id
        """,
        (tipus,),
    )
    return list(cursor.fetchall())


def obtenir_categoria_per_id(
    categoria_id: int, connexio: sqlite3.Connection | None = None
) -> sqlite3.Row | None:
    """Retorna una categoria pel seu identificador, o None si no existeix."""
    connexio_local = connexio or obtenir_connexio()
    cursor = connexio_local.execute(
        """
        SELECT id, nom, tipus
        FROM Categoria
        WHERE id = ?
        """,
        (categoria_id,),
    )
    return cursor.fetchone()


def init_app(app: Flask) -> None:
    """Registra la gestió de la base de dades a l'aplicació."""
    app.teardown_appcontext(tancar_connexio)

    ruta_per_defecte = Path(app.root_path).parent / "data" / "studybudget.db"
    app.config.setdefault("DATABASE", str(ruta_per_defecte))

    with app.app_context():
        inicialitzar_base_de_dades()
