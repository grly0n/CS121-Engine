from pathlib import Path
from urllib.parse import urlparse
from extractor import Extractor
from partial_indexer import PartialIndexer
import json


def normalize_url(url: str) -> str:
    """
    Removes fragment and query parameters from URL
    """
    url = url.strip()
    scheme, netloc, path, params, query, fragment = urlparse(url)
    return str(scheme) + "://" + str(netloc) + str(path)



class DataProcessor:
    def __init__(self, pages_path: Path, extractor: Extractor, partial_indexer: PartialIndexer):
        self.mapping = dict()
        self.current_doc_ID = 0
        self.pages_path = pages_path
        self.extractor = extractor
        self.partial_indexer = partial_indexer
        self.page_limit = 3

    def read_map_from_file(self) -> None:
        with open("mapping.txt", "r") as map_file:
            for line in map_file:
                doc_id, url = line.split(" ")
                self.mapping[doc_id] = url
    
    def save_map_to_file(self) -> None:
        with open("mapping.txt", "w") as map:
            for doc_id in self.mapping:
                map.write(f"{doc_id} {self.mapping[doc_id]}")

    def make_mapping(self, url: str) -> int:
        self.mapping[self.current_doc_ID] = url
        self.current_doc_ID += 1
        return self.current_doc_ID

    def read_file(self, path: Path) -> dict[str, str]:
        page_info = None
        with open(path) as file:
            page_info = json.loads(file.readline())
        return page_info
    
    def extract_content(self, path: Path) -> tuple[int, dict[str, int]]:
        content = self.read_file(path)
        normalized_url = normalize_url(content["url"])
        if normalized_url not in self.mapping.values():
            docID = self.make_mapping(normalized_url)
            return docID, self.extractor.extract(content["content"])
        else:
            return -1, {}
        
    # Main function for DataProcessor object
    def read_all_files(self) -> None:
        page_count = 0
        for directory in Path.iterdir(self.pages_path):
            for file in Path.iterdir(directory):
                if page_count >= self.page_limit and self.page_limit >= 0: return
                docID, frequencies = self.extract_content(file)
                if docID < 0: continue
                page_count += 1
                self.partial_indexer.add_to_index(docID, frequencies)
        