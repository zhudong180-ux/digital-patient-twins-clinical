"""Digital patient generator backend pipeline.

This __init__ also bootstraps sys.path so that any script in this package
can be executed directly (`python backend/synthea_runner.py`) without
needing the project root to be on PYTHONPATH.
"""
import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))