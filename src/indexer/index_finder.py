from pathlib import Path
import pickle
from indexer_fileio import IndexFileIO

ROOT_PATH = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT_PATH / "full_index.jsonl"


class IndexFinder:
    def __init__(self, query_mapping):
        self.query_dict = pickle.loads(query_mapping)
    
    def get_subindex_path(self, term: str):
        return self.query_dict[term]

    def find_subindex_paths(self, query: str):
        terms = query.split()
        subindices_paths = []
        for term in terms:
            subindices_paths.append(Path(self.query_dict[term])) # assuming query_dict[term] = the subindex
        return subindices_paths
    
    def open_subindices(self, subindices_paths):
        reader = IndexFileIO()
        indices = []
        for subindex_path in subindices_paths:
            indices.append(reader.read_index(subindex_path))
        return indices