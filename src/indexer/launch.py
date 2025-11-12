from data_processor import DataProcessor
from extractor import Extractor
from partial_indexer import PartialIndexer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "raw_data"
MAP_FILE = BASE_DIR / "map.pkl"


def main():
    print("Starting processing")
    extractor = Extractor()
    partial_indexer = PartialIndexer()
    processor = DataProcessor(DATA_DIR)
    list(processor.pages(MAP_FILE))
    print(processor.id_to_path)
    print(processor.id_to_url)
    print(processor.url_to_id)


if __name__ == "__main__":
    main()
