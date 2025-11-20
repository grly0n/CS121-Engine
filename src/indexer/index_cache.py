from .indexer_fileio import IndexFileIO
from collections import OrderedDict
from .index import Index
from .index_finder import IndexFinder

class IndexCache:
    def __init__(self, index_finder: IndexFinder, max_indices: int):
        """
        LRU Cache for indices in memory
        Will store up to `max_indices` indexes in memory
        `max_indices` must be at least 2 otherwise you might not be able to do intersection
        """
        assert max_indices >= 2, "Must use at least 2 `max_indices` otherwise you might not be able to do intersection"

        self.index_finder = index_finder
        self.max_indices = max_indices
        self.cache = OrderedDict()
    
    def add_index(self, index_path) -> Index:
        "Adds an index to the cache"
        io = IndexFileIO()
        self.cache[index_path] = io.read_index_json(index_path)
        if len(self.cache) > self.max_indices:
            self.cache.popitem(last=False)
        return self.cache[index_path]
        
    def get_index(self, term: str) -> Index | None:
        "Returns the index that contains a term"
        index_path = self.index_finder.get_subindex_path(term)
        if index_path is None:
            return None
        if index_path in self.cache:
            self.cache.move_to_end(index_path)
            return self.cache[index_path]
        return self.add_index(index_path)