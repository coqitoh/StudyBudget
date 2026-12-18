from __future__ import annotations

import sqlite3
from typing import Any

from src.db import obtenir_connexio
from src.validacio import validar_pressupost


def obtenir_pressupost(
    mes: str, connexio: sqlite3.Connection | None = None
) -> sqlite3.Row | None:
    """Retorna el pressupost d'un mes, o None si no existeix."""
    connexio_local = connexio or obtenir_connexio()
    return connexio_local.execute(
        """
        SELECT id, mes, limit_centims
        FROM Pressupost
        WHERE mes = ?
        """,
        (mes,),
    ).fetchone()


def desar_pressupost(
    dades: dict[str, Any], connexio: sqlite3.Connection | None = None
) -> int:
    """Valida i desa el pressupost d'un mes, creant-lo o actualitzant el límit."""
    connexio_local = connexio or obtenir_connexio()
    pressupost_valid = validar_pressupost(dades)
    mes = pressupost_valid["mes"]
    limit_centims = pressupost_valid["limit_centims"]

    with connexio_local:
        existent = obtenir_pressupost(mes, connexio_local)
        if existent is None:
            cursor = connexio_local.execute(
                "INSERT INTO Pressupost (mes, limit_centims) VALUES (?, ?)",
                (mes, limit_centims),
            )
            return int(cursor.lastrowid)
        connexio_local.execute(
            "UPDATE Pressupost SET limit_centims = ? WHERE id = ?",
            (limit_centims, existent["id"]),
        )
        return int(existent["id"])
