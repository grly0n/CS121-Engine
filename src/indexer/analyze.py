from data_processor import DataProcessor
from extractor import Extractor
import pathlib
from indexer import Indexer
from indexer_fileio import IndexFileIO
from merger import Merger

BASE_DIR = pathlib.Path(__file__).resolve().parents[2]
INDEX_FILE = BASE_DIR / "full_index.jsonl"
DATA_DIR = BASE_DIR / "raw_data" / "DEV"
MAP_FILE = BASE_DIR / "map.pkl"

def main():
    index = IndexFileIO().read_index(INDEX_FILE)
    index.print_diagnostics()
    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, extractor)
    processor.read_map_from_file(MAP_FILE)
    print(f"Number of documents from processor: {len(processor.id_to_path)}")

if __name__ == "__main__":
    main()
