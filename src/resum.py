from __future__ import annotations

import sqlite3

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


def formatar_import_centims(import_centims: int) -> str:
    """Formata un import en cèntims com a text en euros."""
    signe = "-" if import_centims < 0 else ""
    valor_absolut = abs(int(import_centims))
    euros = valor_absolut // 100
    centims = valor_absolut % 100
    return f"{signe}{euros},{centims:02d} €"
