from .index import Index
import tempfile
import shutil


class IndexOptimizer:
    def __init__(self, N: int, graph_scores: dict[int, float]) -> None:
        self.N = N
        self.graph_scores = graph_scores

    """Optimizes the index by making champion lists"""

    def optimize(self, index_path):
        with open(index_path, "rb+") as index, tempfile.NamedTemporaryFile() as out:
            while line := Index.read_line(index):
                line.sort_by_tfidf_and_graph(self.N, self.graph_scores)
                Index.write_line(out, line)
            shutil.move(out.name, index_path)


def main():
    from .locations import DOC_MAP_FILE, INDEX_PATH, DOCUMENT_INDEX_FILE
    from .index import DocumentIndex
    import pickle

    with open(DOC_MAP_FILE, "rb") as f:
        N = len(pickle.load(f)["id_to_url"])

    document_index = DocumentIndex.read(DOCUMENT_INDEX_FILE)

    optimizer = IndexOptimizer(N, document_index.graph_scores)
    print("Optimizing index")
    optimizer.optimize(INDEX_PATH)
    print("Index optimized")


if __name__ == "__main__":
    main()
