from .data_processor import DataProcessor
from .extractor import Extractor
from .indexer import Indexer
from .merger import main as merger_main
from .document_indexer import main as document_main
from .optimizer import main as optimizer_main
from .locations import (
    DATA_DIR,
    DOC_MAP_FILE,
    PROCESSED_FILE,
)


def main():
    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, DOC_MAP_FILE, PROCESSED_FILE, extractor)

    page_limit = None  # set to a number if you want to index only a few pages
    # page_limit = 100 # set to a number if you want to index only a few pages
    indexer = Indexer(processor, page_limit)
    print("Starting subindex creation")
    indexer.create_index()
    print("Subindices created")

    merger_main()
    document_main()
    optimizer_main()


if __name__ == "__main__":
    main()
