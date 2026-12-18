from __future__ import annotations

import re
import sqlite3
from collections.abc import Callable, Mapping
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

from src.db import obtenir_categoria_per_id

TIPUS_VALID = {"INGRES", "DESPESA"}
FORMAT_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FORMAT_MES = re.compile(r"^\d{4}-\d{2}$")
FORMAT_IMPORT_NUMERIC = re.compile(r"^-?\d+([.,]\d+)?$")
MAX_IMPORT = Decimal("999999.99")
MAX_SQLITE_INT = 2**63 - 1
MISSATGE_MES_INVALID = "El mes no és vàlid. Utilitza el format YYYY-MM."
MISSATGE_FILTRE_INVALID = "El filtre seleccionat no és vàlid."


class ErrorValidacio(ValueError):
    """Error de validació de dades."""

    def __init__(self, errors: dict[str, str]):
        self.errors = errors
        super().__init__("Dades invàlides")


def _text_opcional(valor: Any) -> str | None:
    text = "" if valor is None else str(valor).strip()
    return text or None


def _aplicar_validacio(
    errors: dict[str, str], funcio: Callable[..., Any], *args: Any
) -> Any:
    try:
        return funcio(*args)
    except ErrorValidacio as exc:
        errors.update(exc.errors)
        return None


def validar_mes_filtre(valor: Any) -> str | None:
    """Normalitza un mes opcional en format YYYY-MM."""
    text = _text_opcional(valor)
    if text is None:
        return None
    if not FORMAT_MES.fullmatch(text):
        raise ErrorValidacio({"mes": MISSATGE_MES_INVALID})
    any_del_mes, numero_mes = (int(part) for part in text.split("-"))
    if (
        any_del_mes < 1
        or any_del_mes > 9999
        or numero_mes < 1
        or numero_mes > 12
    ):
        raise ErrorValidacio({"mes": MISSATGE_MES_INVALID})
    return text


def validar_tipus_filtre(valor: Any) -> str | None:
    """Normalitza un tipus opcional de moviment."""
    text = _text_opcional(valor)
    if text is None:
        return None
    if text not in TIPUS_VALID:
        raise ErrorValidacio({"tipus": MISSATGE_FILTRE_INVALID})
    return text


def validar_categoria_filtre(
    valor: Any,
    tipus: str | None = None,
    connexio: sqlite3.Connection | None = None,
) -> int | None:
    """Normalitza una categoria opcional existent i compatible amb el tipus."""
    text = _text_opcional(valor)
    if text is None:
        return None
    if not re.fullmatch(r"\d+", text):
        raise ErrorValidacio({"categoria_id": MISSATGE_FILTRE_INVALID})
    try:
        categoria_id = int(text)
    except ValueError:
        raise ErrorValidacio({"categoria_id": MISSATGE_FILTRE_INVALID}) from None
    if categoria_id < 1 or categoria_id > MAX_SQLITE_INT:
        raise ErrorValidacio({"categoria_id": MISSATGE_FILTRE_INVALID})

    categoria = obtenir_categoria_per_id(categoria_id, connexio)
    if categoria is None or (tipus is not None and categoria["tipus"] != tipus):
        raise ErrorValidacio({"categoria_id": MISSATGE_FILTRE_INVALID})
    return categoria_id


def validar_filtres(
    filtres: Mapping[str, Any], connexio: sqlite3.Connection | None = None
) -> dict[str, Any]:
    """Valida i normalitza els filtres opcionals de moviments."""
    errors: dict[str, str] = {}
    mes = _aplicar_validacio(errors, validar_mes_filtre, filtres.get("mes"))
    tipus = _aplicar_validacio(errors, validar_tipus_filtre, filtres.get("tipus"))
    categoria_id = _aplicar_validacio(
        errors,
        validar_categoria_filtre,
        filtres.get("categoria_id"),
        tipus,
        connexio,
    )

    if errors:
        raise ErrorValidacio(errors)

    return {"mes": mes, "tipus": tipus, "categoria_id": categoria_id}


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


def _validar_import(
    valor: Any, errors: dict[str, str], camp: str = "import"
) -> int | None:
    text = "" if valor is None else str(valor).strip()
    if not text:
        errors[camp] = "L'import no és vàlid."
        return None

    # Distingeix format invàlid de nombre vàlid però no permès (ex: -5).
    if not FORMAT_IMPORT_NUMERIC.fullmatch(text):
        errors[camp] = "L'import no és vàlid."
        return None

    normalitzat = text.replace(",", ".")
    try:
        decimal_import = Decimal(normalitzat)
    except InvalidOperation:
        errors[camp] = "L'import no és vàlid."
        return None

    if not decimal_import.is_finite():
        errors[camp] = "L'import no és vàlid."
        return None

    parts = normalitzat.lstrip("-+").split(".")
    decimals = len(parts[1]) if len(parts) == 2 else 0
    if decimals > 2:
        errors[camp] = "L'import ha de tenir com a màxim dos decimals."
        return None

    if decimal_import <= 0:
        errors[camp] = "L'import ha de ser superior a zero."
        return None

    if decimal_import > MAX_IMPORT:
        errors[camp] = "L'import supera el màxim permès."
        return None

    centims = int((decimal_import * 100).to_integral_value())
    return centims


def validar_import(valor: Any, camp: str = "import") -> int:
    """Valida un import en euros i el retorna convertit a cèntims."""
    errors: dict[str, str] = {}
    centims = _validar_import(valor, errors, camp)
    if errors:
        raise ErrorValidacio(errors)
    return centims


def validar_pressupost(dades: Mapping[str, Any]) -> dict[str, Any]:
    """Valida i normalitza el mes i el límit d'un pressupost."""
    errors: dict[str, str] = {}
    mes = _aplicar_validacio(errors, validar_mes_filtre, dades.get("mes"))
    if mes is None and "mes" not in errors:
        errors["mes"] = MISSATGE_MES_INVALID
    limit_centims = _aplicar_validacio(
        errors, validar_import, dades.get("limit"), "limit"
    )
    if errors:
        raise ErrorValidacio(errors)
    return {"mes": mes, "limit_centims": limit_centims}


def validar_objectiu(dades: Mapping[str, Any]) -> dict[str, Any]:
    """Valida i normalitza les dades d'un objectiu d'estalvi."""
    errors: dict[str, str] = {}
    nom = _validar_concepte(dades.get("nom"), errors)
    if "concepte" in errors:
        errors["nom"] = errors.pop("concepte").replace("concepte", "nom")

    import_objectiu_centims = _aplicar_validacio(
        errors, validar_import, dades.get("import_objectiu"), "import_objectiu"
    )
    if errors:
        raise ErrorValidacio(errors)
    return {"nom": nom, "import_objectiu_centims": import_objectiu_centims}


def validar_aportacio(dades: Mapping[str, Any]) -> dict[str, Any]:
    """Valida i normalitza les dades d'una aportació."""
    errors: dict[str, str] = {}
    import_centims = _aplicar_validacio(errors, validar_import, dades.get("import"), "import")
    data = _validar_data(dades.get("data"), errors)
    if errors:
        raise ErrorValidacio(errors)
    return {"import_centims": import_centims, "data": data}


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
