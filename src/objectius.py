from __future__ import annotations

import sqlite3
from typing import Any

from src.db import obtenir_connexio
from src.validacio import validar_aportacio, validar_objectiu


def crear_objectiu(dades: dict[str, Any], connexio: sqlite3.Connection | None = None) -> int:
    connexio_local = connexio or obtenir_connexio()
    objectiu_valid = validar_objectiu(dades)
    with connexio_local:
        cursor = connexio_local.execute(
            """
            INSERT INTO ObjectiuEstalvi (nom, import_objectiu_centims)
            VALUES (?, ?)
            """,
            (objectiu_valid["nom"], objectiu_valid["import_objectiu_centims"]),
        )
        return int(cursor.lastrowid)


def llistar_objectius(connexio: sqlite3.Connection | None = None) -> list[dict[str, Any]]:
    connexio_local = connexio or obtenir_connexio()
    files = connexio_local.execute(
        """
        SELECT
            o.id,
            o.nom,
            o.import_objectiu_centims,
            COALESCE(SUM(a.import_centims), 0) AS estalvi_centims
        FROM ObjectiuEstalvi o
        LEFT JOIN Aportacio a ON a.objectiu_id = o.id
        GROUP BY o.id, o.nom, o.import_objectiu_centims
        ORDER BY o.id DESC
        """
    ).fetchall()
    objectius: list[dict[str, Any]] = []
    for fila in files:
        import_objectiu = int(fila["import_objectiu_centims"])
        estalvi = int(fila["estalvi_centims"])
        percentatge = 100 * estalvi // import_objectiu if import_objectiu > 0 else 0
        objectius.append(
            {
                "id": int(fila["id"]),
                "nom": fila["nom"],
                "import_objectiu_centims": import_objectiu,
                "estalvi_centims": estalvi,
                "percentatge": percentatge,
                "assolit": estalvi >= import_objectiu,
            }
        )
    return objectius


def obtenir_objectiu_per_id(
    objectiu_id: int, connexio: sqlite3.Connection | None = None
) -> dict[str, Any] | None:
    connexio_local = connexio or obtenir_connexio()
    fila = connexio_local.execute(
        """
        SELECT
            o.id,
            o.nom,
            o.import_objectiu_centims,
            COALESCE(SUM(a.import_centims), 0) AS estalvi_centims
        FROM ObjectiuEstalvi o
        LEFT JOIN Aportacio a ON a.objectiu_id = o.id
        WHERE o.id = ?
        GROUP BY o.id, o.nom, o.import_objectiu_centims
        """,
        (objectiu_id,),
    ).fetchone()
    if fila is None:
        return None
    import_objectiu = int(fila["import_objectiu_centims"])
    estalvi = int(fila["estalvi_centims"])
    percentatge = 100 * estalvi // import_objectiu if import_objectiu > 0 else 0
    return {
        "id": int(fila["id"]),
        "nom": fila["nom"],
        "import_objectiu_centims": import_objectiu,
        "estalvi_centims": estalvi,
        "percentatge": percentatge,
        "assolit": estalvi >= import_objectiu,
    }


def actualitzar_objectiu(
    objectiu_id: int, dades: dict[str, Any], connexio: sqlite3.Connection | None = None
) -> bool:
    connexio_local = connexio or obtenir_connexio()
    if obtenir_objectiu_per_id(objectiu_id, connexio_local) is None:
        return False
    objectiu_valid = validar_objectiu(dades)
    with connexio_local:
        connexio_local.execute(
            """
            UPDATE ObjectiuEstalvi
            SET nom = ?, import_objectiu_centims = ?
            WHERE id = ?
            """,
            (objectiu_valid["nom"], objectiu_valid["import_objectiu_centims"], objectiu_id),
        )
    return True


def eliminar_objectiu(objectiu_id: int, connexio: sqlite3.Connection | None = None) -> bool:
    connexio_local = connexio or obtenir_connexio()
    if obtenir_objectiu_per_id(objectiu_id, connexio_local) is None:
        return False
    with connexio_local:
        connexio_local.execute("DELETE FROM ObjectiuEstalvi WHERE id = ?", (objectiu_id,))
    return True


def crear_aportacio(
    objectiu_id: int, dades: dict[str, Any], connexio: sqlite3.Connection | None = None
) -> int:
    connexio_local = connexio or obtenir_connexio()
    if obtenir_objectiu_per_id(objectiu_id, connexio_local) is None:
        return -1
    aportacio = validar_aportacio(dades)
    with connexio_local:
        cursor = connexio_local.execute(
            """
            INSERT INTO Aportacio (objectiu_id, import_centims, data)
            VALUES (?, ?, ?)
            """,
            (objectiu_id, aportacio["import_centims"], aportacio["data"]),
        )
        return int(cursor.lastrowid)


def llistar_aportacions(
    objectiu_id: int, connexio: sqlite3.Connection | None = None
) -> list[dict[str, Any]]:
    connexio_local = connexio or obtenir_connexio()
    files = connexio_local.execute(
        """
        SELECT id, objectiu_id, import_centims, data
        FROM Aportacio
        WHERE objectiu_id = ?
        ORDER BY data DESC, id DESC
        """,
        (objectiu_id,),
    ).fetchall()
    return [dict(fila) for fila in files]


def obtenir_aportacio_per_id(
    objectiu_id: int, aportacio_id: int, connexio: sqlite3.Connection | None = None
) -> dict[str, Any] | None:
    connexio_local = connexio or obtenir_connexio()
    fila = connexio_local.execute(
        """
        SELECT id, objectiu_id, import_centims, data
        FROM Aportacio
        WHERE id = ? AND objectiu_id = ?
        """,
        (aportacio_id, objectiu_id),
    ).fetchone()
    return dict(fila) if fila is not None else None


def eliminar_aportacio(
    objectiu_id: int, aportacio_id: int, connexio: sqlite3.Connection | None = None
) -> bool:
    connexio_local = connexio or obtenir_connexio()
    if obtenir_aportacio_per_id(objectiu_id, aportacio_id, connexio_local) is None:
        return False
    with connexio_local:
        connexio_local.execute(
            "DELETE FROM Aportacio WHERE id = ? AND objectiu_id = ?",
            (aportacio_id, objectiu_id),
        )
    return True
