from __future__ import annotations

import sqlite3
from typing import Any

from src.db import obtenir_connexio
from src.resum import calcular_resum_mensual
from src.validacio import validar_pressupost

ESTAT_SENSE = "sense"
ESTAT_DISPONIBLE = "disponible"
ESTAT_ASSOLIT = "assolit"
ESTAT_SUPERAT = "superat"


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


def calcular_estat_pressupost(
    mes: str, connexio: sqlite3.Connection | None = None
) -> dict[str, Any]:
    """Calcula l'estat del pressupost d'un mes segons RN-13."""
    connexio_local = connexio or obtenir_connexio()
    pressupost = obtenir_pressupost(mes, connexio_local)
    if pressupost is None:
        return {
            "te_pressupost": False,
            "limit_centims": 0,
            "despeses_centims": 0,
            "restant_centims": 0,
            "exces_centims": 0,
            "estat": ESTAT_SENSE,
        }

    limit_centims = int(pressupost["limit_centims"])
    despeses_centims = calcular_resum_mensual(mes, connexio_local)[
        "total_despeses_centims"
    ]
    restant_centims = limit_centims - despeses_centims
    if restant_centims < 0:
        estat = ESTAT_SUPERAT
        exces_centims = -restant_centims
    else:
        estat = ESTAT_ASSOLIT if restant_centims == 0 else ESTAT_DISPONIBLE
        exces_centims = 0
    return {
        "te_pressupost": True,
        "limit_centims": limit_centims,
        "despeses_centims": despeses_centims,
        "restant_centims": restant_centims,
        "exces_centims": exces_centims,
        "estat": estat,
    }
