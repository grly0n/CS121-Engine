from pathlib import Path
from urllib.parse import urlparse
import json
import pickle
from .extractor import Extractor
from hashlib import sha256


def normalize_url(url: str) -> str:
    """
    Removes fragment and query parameters from URL
    """
    url = url.strip()
    scheme, netloc, path, params, query, fragment = urlparse(url)
    return str(scheme) + "://" + str(netloc) + str(path) + str(params) + str(query)


class DataProcessor:
    "Responsible for getting IDs and raw information for all unique pages"

    def __init__(self, pages_path: Path, extractor: Extractor):
        self.id_to_url = []
        self.id_to_path = []
        self.url_to_id = dict()
        self.pages_path = pages_path

        self.extractor = extractor
        self.content_hashes = set()

    def read_map_from_file(self, mapping_file) -> None:
        with open(mapping_file, "rb") as f:
            map_data = pickle.load(f)
            self.id_to_path = map_data["id_to_path"]
            self.id_to_url = map_data["id_to_url"]
            self.url_to_id = map_data["url_to_id"]

    def save_map_to_file(self, mapping_file) -> None:
        with open(mapping_file, "wb") as f:
            pickle.dump(
                dict(
                    id_to_url=self.id_to_url,
                    id_to_path=self.id_to_path,
                    url_to_id=self.url_to_id,
                ),
                f,
            )

    def make_mapping(self, url: str, path: str) -> int:
        if url not in self.url_to_id:
            self.url_to_id[url] = len(self.id_to_url)
            self.id_to_url.append(url)
            self.id_to_path.append(path)
        return self.url_to_id[url]
    
    def hash_freqs(self, freqs: dict[str, int]):
        rep = json.dumps(freqs, sort_keys=True)
        return sha256(rep.encode('utf-8')).digest()

    def pages(self, mapping_file):
        """
        Iterator over id and word frequencies

        If mapping file exists, will reuse the mapping data
        If mapping file is specified but doesn't exist, will make the mapping file
        You should always specify a mapping file
        """
        if Path(mapping_file).exists():
            self.read_map_from_file(mapping_file)
            for doc_id in range(len(self.id_to_path)):
                page_info = self.read_file(self.id_to_path[doc_id])
                yield doc_id, self.extractor.extract(page_info['content'])
            return
        for directory in Path.iterdir(self.pages_path):
            for path in Path.iterdir(directory):
                page_info = self.read_file(path)
                normalized_url = normalize_url(page_info['url'])
                if normalized_url not in self.url_to_id:
                    freqs = self.extractor.extract(page_info['content'])

                    content_hash = self.hash_freqs(freqs)
                    if content_hash not in self.content_hashes:
                        self.content_hashes.add(content_hash)
                        doc_id = self.make_mapping(normalized_url, str(path))
                        yield doc_id, freqs
        self.save_map_to_file(mapping_file)

    def read_file(self, path: Path) -> dict[str, str]:
        page_info = None
        with open(path) as file:
            page_info = json.loads(file.readline())
        return page_info