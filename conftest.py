"""Pytest configuration: ensure the project root is on sys.path so that
`from backend import common` works without installing the package.
"""
import sys
from pathlib import Path

# Add project root to sys.path
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))