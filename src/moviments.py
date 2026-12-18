from __future__ import annotations

import csv
import io
import sqlite3
from collections.abc import Mapping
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


def llistar_moviments(
    connexio: sqlite3.Connection | None = None,
    filtres: Mapping[str, Any] | None = None,
) -> list[sqlite3.Row]:
    """Retorna moviments amb la categoria associada, ordenats per data i id desc."""
    connexio_local = connexio or obtenir_connexio()
    condicions: list[str] = []
    parametres: list[Any] = []
    filtres_actius = filtres or {}

    mes = filtres_actius.get("mes")
    if mes is not None:
        condicions.append("substr(m.data, 1, 7) = ?")
        parametres.append(mes)

    tipus = filtres_actius.get("tipus")
    if tipus is not None:
        condicions.append("c.tipus = ?")
        parametres.append(tipus)

    categoria_id = filtres_actius.get("categoria_id")
    if categoria_id is not None:
        condicions.append("m.categoria_id = ?")
        parametres.append(categoria_id)

    clausula_where = f"WHERE {' AND '.join(condicions)}" if condicions else ""
    consulta = f"""
        SELECT
            m.id,
            m.concepte,
            m.import_centims,
            m.data,
            m.categoria_id,
            c.nom AS categoria_nom,
            c.tipus AS tipus
        FROM Moviment m
        JOIN Categoria c ON c.id = m.categoria_id
        {clausula_where}
        ORDER BY m.data DESC, m.id DESC
    """
    cursor = connexio_local.execute(consulta, parametres)
    return list(cursor.fetchall())


def obtenir_moviment_per_id(
    moviment_id: int, connexio: sqlite3.Connection | None = None
) -> sqlite3.Row | None:
    """Retorna un moviment pel seu identificador, o None si no existeix."""
    connexio_local = connexio or obtenir_connexio()
    cursor = connexio_local.execute(
        """
        SELECT
            m.id,
            m.concepte,
            m.import_centims,
            m.data,
            m.categoria_id,
            c.nom AS categoria_nom,
            c.tipus AS tipus
        FROM Moviment m
        JOIN Categoria c ON c.id = m.categoria_id
        WHERE m.id = ?
        """,
        (moviment_id,),
    )
    return cursor.fetchone()


def actualitzar_moviment(
    moviment_id: int, dades: dict[str, Any], connexio: sqlite3.Connection | None = None
) -> bool:
    """Valida i actualitza un moviment existent. Retorna False si no existeix."""
    connexio_local = connexio or obtenir_connexio()
    if obtenir_moviment_per_id(moviment_id, connexio_local) is None:
        return False

    moviment_valid = validar_moviment(dades, connexio_local)
    connexio_local.execute(
        """
        UPDATE Moviment
        SET concepte = ?, import_centims = ?, data = ?, categoria_id = ?
        WHERE id = ?
        """,
        (
            moviment_valid["concepte"],
            moviment_valid["import_centims"],
            moviment_valid["data"],
            moviment_valid["categoria_id"],
            moviment_id,
        ),
    )
    connexio_local.commit()
    return True


def eliminar_moviment(
    moviment_id: int, connexio: sqlite3.Connection | None = None
) -> bool:
    """Elimina un moviment existent. Retorna False si no existeix."""
    connexio_local = connexio or obtenir_connexio()
    cursor = connexio_local.execute(
        "DELETE FROM Moviment WHERE id = ?",
        (moviment_id,),
    )
    connexio_local.commit()
    return cursor.rowcount > 0


def _formatar_import_csv(import_centims: int) -> str:
    valor_absolut = abs(int(import_centims))
    return f"{valor_absolut // 100},{valor_absolut % 100:02d}"


def _sanititzar_csv(text: str) -> str:
    valor = str(text)
    if valor[:1] in ("\t", "\r"):
        return "'" + valor
    if valor.lstrip(" ")[:1] in ("=", "+", "-", "@"):
        return "'" + valor
    return valor


def exportar_moviments_csv(
    connexio: sqlite3.Connection | None = None,
    filtres: Mapping[str, Any] | None = None,
) -> str:
    moviments = llistar_moviments(connexio, filtres)
    sortida = io.StringIO()
    sortida.write("\ufeff")
    escriptor = csv.writer(sortida, delimiter=";", lineterminator="\r\n", quoting=csv.QUOTE_MINIMAL)
    escriptor.writerow(["tipus", "concepte", "import_euros", "categoria", "data"])
    for moviment in moviments:
        escriptor.writerow(
            [
                moviment["tipus"],
                _sanititzar_csv(moviment["concepte"]),
                _formatar_import_csv(moviment["import_centims"]),
                _sanititzar_csv(moviment["categoria_nom"]),
                moviment["data"],
            ]
        )
    return sortida.getvalue()
