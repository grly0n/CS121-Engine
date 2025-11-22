from .indexer_fileio import IndexFileIO
from collections import OrderedDict
from .index import Index
from .index_finder import IndexFinder
from threading import Lock, Thread
import asyncio


class IndexCache:
    def __init__(self, index_finder: IndexFinder, max_indices: int):
        """
        LRU Cache for indices in memory
        Will store up to `max_indices` indexes in memory
        `max_indices` must be at least 2 otherwise you might not be able to do intersection
        """
        assert (
            max_indices >= 2
        ), "Must use at least 2 `max_indices` otherwise you might not be able to do intersection"

        self.index_finder = index_finder
        self.max_indices = max_indices
        self.cache = OrderedDict()
        self.lock = Lock()

    def warmup(self, index_paths=None):
        """
        Loads all the indices in `index_paths` asynchronously
        If `index_paths` is None, use the last `max_indices` paths from `self.index_finder`
        Doesn't seem to be very useful, can even slow down the search
        """
        if index_paths is None:
            index_paths = self.index_finder.get_paths()[-self.max_indices:]
        for index_path in index_paths:
            Thread(target=lambda: self.add_index(index_path)).start()

    def add_index(self, index_path) -> Index:
        "Adds an index to the cache"
        io = IndexFileIO()
        index = io.read_index(index_path)
        with self.lock:
            self.cache[index_path] = index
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
