from pathlib import Path
import pickle
from .indexer_fileio import IndexFileIO
from .index import Index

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
        return self.shards_path / f"{self.query_dict[term][0]}.mpk"

    def find_subindex_paths(self, query: str):
        terms = query.split()
        subindices_paths = []
        for term in terms:
            subindices_paths.append(self.get_subindex_path(term))
        return subindices_paths

    def open_subindices(self, subindices_paths):
        reader = IndexFileIO()
        indices = []
        for subindex_path in subindices_paths:
            indices.append(reader.read_index(subindex_path))
        return indices
    
    def get_subindex(self, terms: set[str]):
        """
        Returns an Index containing an IndexLine for each term
        The Index is constructed by reading only the lines for each term
        from possibly multiple files
        It is very fast because it reads only the required lines in order
        """
        term_paths = {term: self.get_subindex_path(term) for term in terms}

        path_terms = {}
        for term in terms:
            path_terms.setdefault(term_paths[term], []).append(term)

        files = {path: open(path, "rb") for path in term_paths.values() if path}

        io = IndexFileIO()
        index = Index()

        for path, file in files.items():
            file_terms = path_terms[path]
            term_positions = [(self.query_dict[term][1], term) for term in file_terms]
            term_positions.sort()
            for position, term in term_positions:
                file.seek(position)
                line = io.read_line(file)
                assert line
                index.add_line(line)
        
        return index