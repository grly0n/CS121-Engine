from .data_processor import DataProcessor
from .extractor import Extractor
import pathlib
from .indexer import Indexer
from .indexer_fileio import IndexFileIO
from .merger import Merger
from .splitter import Splitter

BASE_DIR = pathlib.Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "raw_data" / "DEV"
DOC_MAP_FILE = BASE_DIR / "map.pkl"
SPLIT_DIR = BASE_DIR / "shards"
QUERY_MAP_FILE = SPLIT_DIR / "manifest.pkl"


def main():
    print("Starting mapping")
    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, extractor)
    io_handler = IndexFileIO()
    
    page_limit = None # set to a number if you want to index only a few pages
    # page_limit = 100 # set to a number if you want to index only a few pages
    indexer = Indexer(DOC_MAP_FILE, processor, io_handler, page_limit)
    print("Starting subindex creation")
    indexer.create_index()
    print("Subindices created")

    subindices_dir = BASE_DIR / "subindices"
    subindices_list = list(subindices_dir.iterdir())
    full_index_path = BASE_DIR / "full_index.mpk"

    print("Starting index merging")
    merger = Merger()
    merger.merge_partial_indices(subindices_list, full_index_path)

    print("Full index created")

    print("Splitting index")
    split_index_postings_limit = int(1e6)
    splitter = Splitter(SPLIT_DIR, split_index_postings_limit)
    splitter.split_index(full_index_path)
    print("Index split")

if __name__ == "__main__":
    main()
