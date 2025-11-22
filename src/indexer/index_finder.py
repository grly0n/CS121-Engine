from pathlib import Path
import pickle
from .indexer_fileio import IndexFileIO

ROOT_PATH = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT_PATH / "full_index.mpk"


class IndexFinder:
    def __init__(self, shards_path, query_mapping):
        self.shards_path = Path(shards_path)
        with open(query_mapping, "rb") as f:
            self.query_dict = pickle.load(f)

    def get_paths(self):
        return sorted(x for x in self.shards_path.iterdir() if Path(x).suffix == ".mpk")

    def get_subindex_path(self, term: str):
        if term not in self.query_dict:
            return None
        return self.shards_path / f"{self.query_dict[term]}.mpk"

    def find_subindex_paths(self, query: str):
        terms = query.split()
        subindices_paths = []
        for term in terms:
            subindices_paths.append(
                Path(self.query_dict[term])
            )  # assuming query_dict[term] = the subindex
        return subindices_paths

    def open_subindices(self, subindices_paths):
        reader = IndexFileIO()
        indices = []
        for subindex_path in subindices_paths:
            indices.append(reader.read_index(subindex_path))
        return indices
