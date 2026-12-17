from __future__ import annotations

import sqlite3
from typing import Any

from src.db import obtenir_connexio
from src.validacio import validar_moviment


def crear_moviment(dades: dict[str, Any], connexio: sqlite3.Connection | None = None) -> int:
    """Valida i emmagatzema un moviment nou. Retorna l'identificador creat."""
    connexio_local = connexio or obtenir_connexio()
    moviment_valid = validar_moviment(dades, connexio_local)
    cursor = connexio_local.execute(
        """
        INSERT INTO Moviment (concepte, import_centims, data, categoria_id)
        VALUES (?, ?, ?, ?)
        """,
        (
            moviment_valid["concepte"],
            moviment_valid["import_centims"],
            moviment_valid["data"],
            moviment_valid["categoria_id"],
        ),
    )
    connexio_local.commit()
    return int(cursor.lastrowid)
