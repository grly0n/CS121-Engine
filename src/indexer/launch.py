from .data_processor import DataProcessor
from .extractor import Extractor
from .indexer import Indexer
from .merger import Merger
from .splitter import main as splitter_main
from .document_indexer import main as document_main
from .locations import DATA_DIR, DOC_MAP_FILE, BASE_DIR, SUBINDICES_DIR, PROCESSED_FILE


def main():
    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, DOC_MAP_FILE, PROCESSED_FILE, extractor)

    page_limit = None  # set to a number if you want to index only a few pages
    # page_limit = 100 # set to a number if you want to index only a few pages
    indexer = Indexer(processor, page_limit)
    print("Starting subindex creation")
    indexer.create_index()
    print("Subindices created")

    subindices_list = list(SUBINDICES_DIR.iterdir())
    full_index_path = BASE_DIR / "full_index.mpk"

    print("Starting index merging")
    merger = Merger()
    merger.merge_partial_indices(subindices_list, full_index_path)

    print("Full index created")

    splitter_main()

    document_main()

if __name__ == "__main__":
    main()
