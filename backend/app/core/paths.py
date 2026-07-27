from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_ROOT.parent
DATA_ROOT = PROJECT_ROOT / "data"
MAPS_ROOT = DATA_ROOT / "maps"
CURRENT_MAP_PATH = MAPS_ROOT / "cad_map_v3.json"
