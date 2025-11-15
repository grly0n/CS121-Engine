from data_processor import DataProcessor
from extractor import Extractor
import pathlib
from indexer import Indexer
from indexer_fileio import IndexFileIO
from merger import Merger

BASE_DIR = pathlib.Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "raw_data" / "DEV"
MAP_FILE = BASE_DIR / "map.pkl"


def main():
    print("Starting mapping")
    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, extractor)
    io_handler = IndexFileIO()
    
    # list(processor.pages(MAP_FILE))
    # print(processor.id_to_path)
    # print(processor.id_to_url)
    # print(processor.url_to_id)
    # print("Mapping finished")

    page_limit = None # set to a number if you want to index only a few pages
    # page_limit = 100 # set to a number if you want to index only a few pages
    indexer = Indexer(MAP_FILE, processor, io_handler, page_limit)
    print("Starting subindex creation")
    indexer.create_index()
    print("Subindices created")

    subindices_dir = BASE_DIR / "subindices"
    subindices_list = [x for x in subindices_dir.iterdir()]
    full_index_path = BASE_DIR / "full_index.jsonl"

    print("Starting index merging")
    merger = Merger()
    
    merger.merge_partial_indices(subindices_list, full_index_path)

    print("Full index created")

 

if __name__ == "__main__":
    main()
