from __future__ import annotations

import re
import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

from src.db import obtenir_categoria_per_id

TIPUS_VALID = {"INGRES", "DESPESA"}
FORMAT_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FORMAT_IMPORT_NUMERIC = re.compile(r"^-?\d+([.,]\d+)?$")
MAX_IMPORT = Decimal("999999.99")
MAX_SQLITE_INT = 2**63 - 1


class ErrorValidacio(ValueError):
    """Error de validació de dades de moviment."""

    def __init__(self, errors: dict[str, str]):
        self.errors = errors
        super().__init__("Dades de moviment invàlides")


def validar_moviment(dades: dict[str, Any], connexio: sqlite3.Connection | None = None) -> dict[str, Any]:
    """Valida i normalitza les dades d'un moviment."""
    errors: dict[str, str] = {}

    concepte = _validar_concepte(dades.get("concepte"), errors)
    tipus = _validar_tipus(dades.get("tipus"), errors)
    import_centims = _validar_import(dades.get("import"), errors)
    data_moviment = _validar_data(dades.get("data"), errors)
    categoria_id = _validar_categoria(dades.get("categoria_id"), tipus, errors, connexio)

    if errors:
        raise ErrorValidacio(errors)

    return {
        "concepte": concepte,
        "import_centims": import_centims,
        "tipus": tipus,
        "categoria_id": categoria_id,
        "data": data_moviment,
    }


def _validar_concepte(valor: Any, errors: dict[str, str]) -> str | None:
    concepte = "" if valor is None else str(valor).strip()
    if not concepte:
        errors["concepte"] = "El concepte no pot estar buit."
        return None
    if len(concepte) > 100:
        errors["concepte"] = "El concepte no pot superar els 100 caràcters."
        return None
    return concepte


def _validar_tipus(valor: Any, errors: dict[str, str]) -> str | None:
    tipus = "" if valor is None else str(valor).strip()
    if tipus not in TIPUS_VALID:
        errors["tipus"] = "El tipus de moviment no és vàlid."
        return None
    return tipus


def _validar_import(valor: Any, errors: dict[str, str]) -> int | None:
    text = "" if valor is None else str(valor).strip()
    if not text:
        errors["import"] = "L'import no és vàlid."
        return None

    # Distingeix format invàlid de nombre vàlid però no permès (ex: -5).
    if not FORMAT_IMPORT_NUMERIC.fullmatch(text):
        errors["import"] = "L'import no és vàlid."
        return None

    normalitzat = text.replace(",", ".")
    try:
        decimal_import = Decimal(normalitzat)
    except InvalidOperation:
        errors["import"] = "L'import no és vàlid."
        return None

    if not decimal_import.is_finite():
        errors["import"] = "L'import no és vàlid."
        return None

    parts = normalitzat.lstrip("-+").split(".")
    decimals = len(parts[1]) if len(parts) == 2 else 0
    if decimals > 2:
        errors["import"] = "L'import ha de tenir com a màxim dos decimals."
        return None

    if decimal_import <= 0:
        errors["import"] = "L'import ha de ser superior a zero."
        return None

    if decimal_import > MAX_IMPORT:
        errors["import"] = "L'import supera el màxim permès."
        return None

    centims = int((decimal_import * 100).to_integral_value())
    return centims


def _validar_categoria(
    valor: Any,
    tipus: str | None,
    errors: dict[str, str],
    connexio: sqlite3.Connection | None,
) -> int | None:
    text = "" if valor is None else str(valor).strip()
    if not re.fullmatch(r"[+-]?\d+", text):
        errors["categoria_id"] = "La categoria no existeix."
        return None

    try:
        categoria_id = int(text)
    except ValueError:
        errors["categoria_id"] = "La categoria no existeix."
        return None

    if categoria_id < 1 or categoria_id > MAX_SQLITE_INT:
        errors["categoria_id"] = "La categoria no existeix."
        return None

    categoria = obtenir_categoria_per_id(categoria_id, connexio)
    if categoria is None:
        errors["categoria_id"] = "La categoria no existeix."
        return None

    if tipus is not None and categoria["tipus"] != tipus:
        errors["categoria_id"] = "La categoria no correspon al tipus de moviment."
        return None

    return categoria_id


def _validar_data(valor: Any, errors: dict[str, str]) -> str | None:
    text = "" if valor is None else str(valor).strip()
    if not FORMAT_DATA.fullmatch(text):
        errors["data"] = "La data ha de tenir el format YYYY-MM-DD."
        return None

    try:
        data_valida = date.fromisoformat(text)
    except ValueError:
        errors["data"] = "La data no és vàlida."
        return None

    # fromisoformat accepta dates vàlides; tornem a format canònic.
    return data_valida.isoformat()
