from index import Index, IndexLine, Posting
from indexer_fileio import IndexFileIO
from data_processor import DataProcessor
from extractor import Extractor
from pathlib import Path

class Indexer:
    def __init__(self, mapping_file: str, data_processor: DataProcessor, extractor: Extractor, index_file_io: IndexFileIO):
        self.mapping_file = mapping_file
        self.data_processor = data_processor
        self.extractor = extractor
        self.index_file_io = index_file_io
        self.index = Index()
        self.index_page_limit = 500

        self.current_index_part = 1

    def create_index(self):
        current_page_count = 0
        for docID, page_info in self.data_processor.pages(self.mapping_file):
            frequencies = self.extractor.extract(page_info["content"])
            for stem, frequency in frequencies.items():
                if stem not in self.index.term_postings.keys():
                    new_line = IndexLine(term=stem, postings=[Posting(document_id=docID, term_frequency=frequency)])
                    self.index.add_line(new_line)
                else:
                    self.index.add_posting(stem, Posting(document_id=docID, term_frequency=frequency))
            
            current_page_count += 1
            # If pages counted exceeds page limit, write current index to file and reset
            if current_page_count == self.index_page_limit:

                path_to_index = Path(__file__).resolve().parents[2] / "subindices" / Path("partial_index" + str(self.current_index_part) + ".jsonl")
                self.index_file_io.write_index(self.index, path_to_index)
                print(f"Finished creating index {self.current_index_part}")
                self.current_index_part += 1

                self.index = Index()
                current_page_count = 0

        # After all pages have been processed, check to see if there are any leftover pages
        if (current_page_count != 0):
            path_to_index = Path(__file__).resolve().parents[2] / "subindices" / Path("partial_index" + str(self.current_index_part) + ".jsonl")
            self.index_file_io.write_index(self.index, path_to_index)
            print(f"Finished creating index {self.current_index_part}")



if __name__ == "__main__":
    pass
