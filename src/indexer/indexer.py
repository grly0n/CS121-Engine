from .index import Index, IndexLine, Posting
from .indexer_fileio import IndexFileIO
from .data_processor import DataProcessor
from .extractor import Extractor
from pathlib import Path
from itertools import islice


class Indexer:
    def __init__(
        self,
        mapping_file,
        data_processor: DataProcessor,
        index_file_io: IndexFileIO,
        page_limit=None,  # Limit number of pages in full index
    ):
        self.mapping_file = mapping_file
        self.data_processor = data_processor
        self.index_file_io = index_file_io
        self.index = Index()
        self.index_page_limit = 500
        self.page_limit = page_limit

        self.current_index_part = 1

    def create_index(self):
        current_page_count = 0

        unique_terms = set()
        total_postings = 0

        (Path(__file__).resolve().parents[2] / "subindices").mkdir(
            parents=True, exist_ok=True
        )

        def offload_index():
            nonlocal unique_terms
            nonlocal total_postings
            nonlocal current_page_count
            path_to_index = (
                Path(__file__).resolve().parents[2]
                / "subindices"
                / Path("partial_index" + str(self.current_index_part) + ".mpk")
            )
            self.index_file_io.write_index(self.index, path_to_index)
            print(f"Finished creating index {self.current_index_part}")
            self.current_index_part += 1

            terms = self.index.term_postings.keys()
            postings = self.index.num_postings + self.index.num_important_postings
            unique_terms |= terms
            total_postings += postings
            self.index = Index()
            current_page_count = 0

        for doc_id, (frequencies, important_frequencies) in islice(
            self.data_processor.pages(self.mapping_file), self.page_limit
        ):
            for stem, frequency in frequencies.items():
                self.index.add_posting(
                    stem, Posting(document_id=doc_id, term_frequency=frequency)
                )

            for stem, frequency in important_frequencies.items():
                self.index.add_posting(
                    stem,
                    Posting(document_id=doc_id, term_frequency=frequency),
                    important=True,
                )

            current_page_count += 1
            # If pages counted exceeds page limit, write current index to file and reset
            if current_page_count == self.index_page_limit:
                offload_index()

        # After all pages have been processed, check to see if there are any leftover pages
        if current_page_count != 0:
            offload_index()

        print(f"Number of documents: {len(self.data_processor.id_to_path)}")
        print(f"Number of terms: {len(unique_terms)}")
        print(f"Number of postings: {total_postings}")


if __name__ == "__main__":
    pass
