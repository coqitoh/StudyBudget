from __future__ import annotations

import sqlite3
from typing import Any

from src.db import obtenir_connexio


def _totals_en_centims(fila: sqlite3.Row) -> dict[str, int]:
    """Converteix una fila d'agregació en totals enters en cèntims."""
    total_ingressos = int(fila["total_ingressos_centims"])
    total_despeses = int(fila["total_despeses_centims"])
    return {
        "total_ingressos_centims": total_ingressos,
        "total_despeses_centims": total_despeses,
        "saldo_centims": total_ingressos - total_despeses,
    }


def calcular_resum(connexio: sqlite3.Connection | None = None) -> dict[str, int]:
    """Calcula totals econòmics en cèntims."""
    connexio_local = connexio or obtenir_connexio()
    fila = connexio_local.execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN c.tipus = 'INGRES' THEN m.import_centims ELSE 0 END), 0) AS total_ingressos_centims,
            COALESCE(SUM(CASE WHEN c.tipus = 'DESPESA' THEN m.import_centims ELSE 0 END), 0) AS total_despeses_centims
        FROM Moviment m
        JOIN Categoria c ON c.id = m.categoria_id
        """
    ).fetchone()
    return _totals_en_centims(fila)


def calcular_resum_mensual(
    mes: str, connexio: sqlite3.Connection | None = None
) -> dict[str, int]:
    """Calcula els totals econòmics d'un mes en cèntims."""
    connexio_local = connexio or obtenir_connexio()
    fila = connexio_local.execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN c.tipus = 'INGRES' THEN m.import_centims ELSE 0 END), 0) AS total_ingressos_centims,
            COALESCE(SUM(CASE WHEN c.tipus = 'DESPESA' THEN m.import_centims ELSE 0 END), 0) AS total_despeses_centims
        FROM Moviment m
        JOIN Categoria c ON c.id = m.categoria_id
        WHERE substr(m.data, 1, 7) = ?
        """,
        (mes,),
    ).fetchone()
    return _totals_en_centims(fila)


def calcular_percentatge_despesa(import_centims: int, total_centims: int) -> int:
    """Calcula el percentatge enter d'una despesa sobre el total segons RN-17."""
    if total_centims <= 0:
        return 0
    return 100 * int(import_centims) // int(total_centims)


def calcular_despeses_per_categoria(
    mes: str, connexio: sqlite3.Connection | None = None
) -> list[dict[str, Any]]:
    """Agrega les despeses del mes per categoria amb el seu percentatge."""
    connexio_local = connexio or obtenir_connexio()
    files = connexio_local.execute(
        """
        SELECT c.nom AS nom_categoria, SUM(m.import_centims) AS total_centims
        FROM Moviment m
        JOIN Categoria c ON c.id = m.categoria_id
        WHERE substr(m.data, 1, 7) = ? AND c.tipus = 'DESPESA'
        GROUP BY c.id, c.nom
        ORDER BY total_centims DESC, c.id
        """,
        (mes,),
    ).fetchall()
    despeses = [
        {"nom": fila["nom_categoria"], "import_centims": int(fila["total_centims"])}
        for fila in files
    ]
    total_centims = sum(despesa["import_centims"] for despesa in despeses)
    for despesa in despeses:
        despesa["percentatge"] = calcular_percentatge_despesa(
            despesa["import_centims"], total_centims
        )
    return despeses


def formatar_import_centims(import_centims: int) -> str:
    """Formata un import en cèntims com a text en euros."""
    signe = "-" if import_centims < 0 else ""
    valor_absolut = abs(int(import_centims))
    euros = valor_absolut // 100
    centims = valor_absolut % 100
    return f"{signe}{euros},{centims:02d} €"
