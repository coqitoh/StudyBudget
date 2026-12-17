from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def test_importar_moduls_no_crea_base_de_dades_real(tmp_path: Path):
    arrel = Path(__file__).resolve().parents[1]
    codi = """
import src.app
import src.db
import src.moviments
import src.validacio
"""
    entorn = os.environ.copy()
    entorn["PYTHONPATH"] = str(arrel)
    resultat = subprocess.run(
        [sys.executable, "-c", codi],
        cwd=tmp_path,
        env=entorn,
        capture_output=True,
        text=True,
        check=True,
    )

    assert resultat.returncode == 0
    assert not (tmp_path / "data" / "studybudget.db").exists()
