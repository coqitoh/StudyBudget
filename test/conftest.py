from __future__ import annotations

import sys
from pathlib import Path

ARREL_PROJECTE = Path(__file__).resolve().parents[1]
if str(ARREL_PROJECTE) not in sys.path:
    sys.path.insert(0, str(ARREL_PROJECTE))
