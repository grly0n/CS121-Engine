import json
from pathlib import Path, iterdir
import os

from extractor import Extractor

class DataProcessor:
    def __init__(self):
        self.mapping = dict()
        self.current_doc_ID = 0

    def read_map_from_file(self) -> None:
        with open("mapping.txt", "r") as map_file:
            for line in map_file:
                doc_id, url = line.split(" ")
                self.mapping[doc_id] = url
    
    def save_map_to_file(self) -> None:
        with open("mapping.txt", "w") as map:
            for doc_id in self.mapping:
                map.write(f"{doc_id} {self.mapping[doc_id]}")

    def read_JSON_file_to_make_map(self, JSON_file: Path):
        with open(JSON_file) as JSON_input:
            for line in JSON_input:
                line_contents = json.loads(line)
                self.mapping[current_doc_ID] = line_contents["url"]
                current_doc_ID += 1

    def make_map(self, JSON_dir: str) -> None:
        JSON_dir_path = Path(JSON_dir)
        for subdir in JSON_dir_path.iterdir():
            subdir_path = Path(subdir)
            for JSON_file in subdir_path.iterdir():
                self.read_JSON_file_to_make_map(JSON_file)

                
    def read_all_files(self):
        page_path = '/path/to/'page
 e s/root     for directory in os.listdir('path/to/files/root'):
            for 

    def read_file(self, path: str) -> dict[str, str]:
        page_info = None
        with open(path) as file:
            page_info = json.loads(file.readline())
        return page_info
    
    def extract_content(self, path: str):
        content = self.read_file(path)
        e = Extractor() # temporary: pass as parameter to DataProcessor (or global Extractor instance?)
        mappings = e.extract(content['content'])
        # Next steps: add Posting to index
        