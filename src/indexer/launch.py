from data_processor import DataProcessor
from extractor import Extractor
from pathlib import Path
from indexer import Indexer
from indexer_fileio import IndexFileIO

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "raw_data" / "DEV"
MAP_FILE = BASE_DIR / "map.pkl"


def main():
    print("Starting mapping")
    extractor = Extractor()
    processor = DataProcessor(DATA_DIR)
    io_handler = IndexFileIO()
    
    list(processor.pages(MAP_FILE))
    # print(processor.id_to_path)
    # print(processor.id_to_url)
    # print(processor.url_to_id)
    print("Mapping finished")

    indexer = Indexer(MAP_FILE, processor, extractor, io_handler)
    print("Starting subindex creation")
    indexer.create_index()
    print("Subindices created")

 

if __name__ == "__main__":
    main()
