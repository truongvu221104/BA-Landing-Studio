"""Shared paths anchored at the project root, independent of the working directory."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
SAMPLES_DIR = DATA_DIR / "samples"
LOGIC_FILE = DATA_DIR / "logic.json"
SCHEMA_FILE = DATA_DIR / "schema.json"
