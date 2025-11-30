from pathlib import Path
import json
import pickle
from .extractor import Extractor, normalize_url, ExtractionEntries
from hashlib import sha256


class DataProcessor:
    "Responsible for getting IDs and raw information for all unique pages"

    def __init__(
        self,
        pages_path: Path,
        mapping_file,
        processed_file,
        extractor: Extractor,
    ):
        """
        If mapping file exists, will reuse the mapping data
        If mapping file is specified but doesn't exist, will make the mapping file in pages()
        If processed_file exists, will read extraction output directly from it
        Otherwise, will create it with Extractor in pages()
        You should always specify a mapping file and processed_file
        """
        self.id_to_url = []
        self.id_to_path = []
        self.url_to_id = {}
        self.pages_path = pages_path

        self.extractor = extractor
        self.content_hashes = {}
        self.mapping_file = mapping_file
        self.processed_file = processed_file
        self.read_map_from_file()

    def read_map_from_file(self) -> None:
        if Path(self.mapping_file).exists():
            with open(self.mapping_file, "rb") as f:
                map_data = pickle.load(f)
                self.id_to_path = map_data["id_to_path"]
                self.id_to_url = map_data["id_to_url"]
                self.url_to_id = map_data["url_to_id"]

    def save_map_to_file(self) -> None:
        with open(self.mapping_file, "wb") as f:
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

    def hash_freqs(self, freqs):
        rep = json.dumps(freqs, sort_keys=True)
        return sha256(rep.encode("utf-8")).digest()

    def pages(self):
        """
        Iterator over id and word frequencies
        """
        if Path(self.mapping_file).exists() and Path(self.processed_file).exists():
            with open(self.processed_file, "rb") as f:
                for doc_id in range(len(self.id_to_path)):
                    page_info = ExtractionEntries.read_line(f)
                    assert page_info
                    yield doc_id, page_info
            return

        with open(self.processed_file, "wb") as f:
            for directory in Path.iterdir(self.pages_path):
                for path in Path.iterdir(directory):
                    page_info = self.read_file(path)
                    normalized_url = normalize_url(page_info["url"])
                    if normalized_url not in self.url_to_id:
                        content = self.extractor.extract(
                            page_info["content"], normalized_url
                        )
                        content_hash = self.hash_freqs(
                            (content.frequencies(), content.important_frequencies())
                        )
                        if content_hash not in self.content_hashes:
                            doc_id = self.make_mapping(normalized_url, str(path))
                            self.content_hashes[content_hash] = doc_id
                            ExtractionEntries.write_line(f, content)
                            yield doc_id, content
                        else:
                            self.url_to_id[normalized_url] = self.content_hashes[
                                content_hash
                            ]

        self.save_map_to_file()

    def read_file(self, path: Path) -> dict[str, str]:
        page_info = None
        with open(path) as file:
            page_info = json.loads(file.readline())
        return page_info


def verify_processed_file():
    from .locations import DATA_DIR, DOC_MAP_FILE, PROCESSED_FILE
    from .extractor import Extractor

    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, DOC_MAP_FILE, PROCESSED_FILE, extractor)
    if processor.id_to_url:
        print("Verifying processed file is correct")
        for doc_id, entry in processor.pages():
            path = processor.id_to_path[doc_id]
            page_info = processor.read_file(path)
            normalized_url = normalize_url(page_info["url"])
            content = extractor.extract(page_info["content"], normalized_url)
            if entry != content:
                print(doc_id)
                print("In processed", entry)
                print("Real", content)
                exit(1)


def preprocess():
    from .locations import DATA_DIR, DOC_MAP_FILE, PROCESSED_FILE
    from .extractor import Extractor
    from tqdm import tqdm

    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, DOC_MAP_FILE, PROCESSED_FILE, extractor)
    list(tqdm(processor.pages(), total=50000))


if __name__ == "__main__":
    verify_processed_file()
