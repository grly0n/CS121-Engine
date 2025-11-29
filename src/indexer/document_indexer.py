from .index import DocumentIndex
from .data_processor import DataProcessor


class DocumentIndexer:
    def __init__(self, data_processor: DataProcessor, mapping_file) -> None:
        self.data_processor = data_processor
        self.mapping_file = mapping_file

    def create_index(self, output_path):
        document_index = DocumentIndex()
        for doc_id, (frequencies, important_frequencies) in self.data_processor.pages(
            self.mapping_file
        ):
            document_index.process_document_info(
                doc_id=doc_id,
                frequencies=frequencies,
                important_frequencies=important_frequencies,
            )
        document_index.write(output_path)


def main():
    from .data_processor import DataProcessor
    from .extractor import Extractor
    import pathlib

    BASE_DIR = pathlib.Path(__file__).resolve().parents[2]
    DATA_DIR = BASE_DIR / "raw_data" / "DEV"
    DOC_MAP_FILE = BASE_DIR / "map.pkl"
    DOCUMENT_INDEX_FILE = BASE_DIR / "docidx.mpk"

    print("Starting mapping")
    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, extractor)
    indexer = DocumentIndexer(processor, DOC_MAP_FILE)
    print("Creating document index")
    indexer.create_index(DOCUMENT_INDEX_FILE)
    print("Document index created")


if __name__ == "__main__":
    main()
