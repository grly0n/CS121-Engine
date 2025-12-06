from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "raw_data" / "DEV"
DOC_MAP_FILE = BASE_DIR / "map.pkl"
PROCESSED_FILE = BASE_DIR / "processed.mpk"
DOCUMENT_INDEX_FILE = BASE_DIR / "docidx.mpk"
INDEX_PATH = BASE_DIR / "full_index.mpk"
QUERY_MAP_FILE = BASE_DIR / "manifest.mpk"
SUBINDICES_DIR = BASE_DIR / "subindices"
