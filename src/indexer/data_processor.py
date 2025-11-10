from pathlib import Path
from extractor import Extractor
import json

class DataProcessor:
    def __init__(self, pages_path: str, extractor: Extractor):
        self.mapping = dict()
        self.current_doc_ID = 0
        self.pages_path = Path(pages_path)
        self.extractor = extractor
        self.page_limit = 10

    def read_map_from_file(self) -> None:
        with open("mapping.txt", "r") as map_file:
            for line in map_file:
                doc_id, url = line.split(" ")
                self.mapping[doc_id] = url
    
    def save_map_to_file(self) -> None:
        with open("mapping.txt", "w") as map:
            for doc_id in self.mapping:
                map.write(f"{doc_id} {self.mapping[doc_id]}")

    def make_mapping(self, url: str):
        self.mapping[self.current_doc_ID] = url
        self.current_doc_ID += 1
                
    def read_all_files(self):
        page_count = 0
        for directory in Path.iterdir(self.pages_path):
            for file in Path.iterdir(directory):
                if page_count >= self.page_limit and self.page_limit >= 0: return
                frequencies = self.extract_content(file)
                print(file, frequencies)
                page_count += 1

    def read_file(self, path: Path) -> dict[str, str]:
        page_info = None
        with open(path) as file:
            page_info = json.loads(file.readline())
        return page_info
    
    def extract_content(self, path: Path):
        content = self.read_file(path)
        self.make_mapping(content["url"])
        return self.extractor.extract(content["content"])
        # Next steps: add Posting to index


    # Deprecated methods

    # def read_JSON_file_to_make_map(self, JSON_file: Path):
    #     with open(JSON_file) as JSON_input:
    #         for line in JSON_input:
    #             line_contents = json.loads(line)
    #             self.mapping[self.current_doc_ID] = line_contents["url"]
    #             self.current_doc_ID += 1

    # def make_map(self, JSON_dir: str) -> None:
    #     JSON_dir_path = Path(JSON_dir)
    #     for subdir in JSON_dir_path.iterdir():
    #         subdir_path = Path(subdir)
    #         for JSON_file in subdir_path.iterdir():
    #             self.read_JSON_file_to_make_map(JSON_file)
        