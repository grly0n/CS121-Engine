from .index import Index
from marisa_trie import RecordTrie


class IndexFinder:
    def __init__(self, index_path, query_map_path):
        self.index_path = index_path
        self.query_mapping = RecordTrie("I")
        self.query_mapping.load(query_map_path)

    def get_subindex(self, terms: set[str]):
        """
        Returns an Index containing an IndexLine for each term
        The Index is constructed by reading only the lines for each term
        from possibly multiple files
        It is very fast because it reads only the required lines in order
        """
        index = Index()

        with open(self.index_path, "rb") as f:
            term_positions = [
                self.query_mapping[term][0][0]
                for term in terms
                if term in self.query_mapping
            ]
            term_positions.sort()
            for position in term_positions:
                f.seek(position)
                line = Index.read_line(f)
                assert line
                index.add_line(line)

        return index


if __name__ == "__main__":
    from .locations import INDEX_PATH, QUERY_MAP_FILE
    import sys

    finder = IndexFinder(INDEX_PATH, QUERY_MAP_FILE)
    print(sys.getsizeof(finder.query_mapping))
