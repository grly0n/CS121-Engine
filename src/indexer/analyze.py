from .data_processor import DataProcessor
from .extractor import Extractor
from .locations import DATA_DIR, DOC_MAP_FILE, PROCESSED_FILE


def main():
    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, DOC_MAP_FILE, PROCESSED_FILE, extractor)
    processor.read_map_from_file()
    print(f"Number of documents from processor: {len(processor.id_to_path)}")


if __name__ == "__main__":
    main()
