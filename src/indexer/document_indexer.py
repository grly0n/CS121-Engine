from .index import DocumentIndex
from .data_processor import DataProcessor
from rustworkx import PyDiGraph, pagerank
import pickle
import pathlib
from .locations import (
    BASE_DIR,
    DATA_DIR,
    DOC_MAP_FILE,
    PROCESSED_FILE,
    DOCUMENT_INDEX_FILE,
)


class DocumentIndexer:
    def __init__(self, data_processor: DataProcessor) -> None:
        self.data_processor = data_processor

    def create_index(self, output_path):
        document_index = DocumentIndex()

        doc_node_ids = {}
        node_doc_ids = {}
        graph = PyDiGraph()

        def add_doc(doc_id: int):
            if doc_id not in doc_node_ids:
                node_id = doc_node_ids[doc_id] = graph.add_node(doc_id)
                node_doc_ids[node_id] = doc_id
            return doc_node_ids[doc_id]

        for doc_id, entry in self.data_processor.pages():
            frequencies = entry.frequencies()
            important_frequencies = entry.important_frequencies()
            links = entry.links

            node_id = add_doc(doc_id)
            for link in set(links):
                if link in self.data_processor.url_to_id:
                    other_doc_id = self.data_processor.url_to_id[link]
                    assert isinstance(other_doc_id, int)
                    other_node_id = add_doc(other_doc_id)
                    graph.add_edge(node_id, other_node_id, 1)

            document_index.process_document_info(
                doc_id=doc_id,
                frequencies=frequencies,
                important_frequencies=important_frequencies,
            )

        scores = pagerank(graph, alpha=0.85)
        document_index.graph_scores = {
            node_doc_ids[node_id]: score for node_id, score in scores.items()
        }
        document_index.write(output_path)

        for node_id, score in scores.items():
            doc_id = node_doc_ids[node_id]
            url = self.data_processor.id_to_url[doc_id]
            graph[node_id] = {
                "url": url,
                "score": score,
            }

        with open(BASE_DIR / "graph.pkl", "wb") as f:
            pickle.dump({"graph": graph, "scores": scores}, f)


def main():
    from .data_processor import DataProcessor
    from .extractor import Extractor

    print("Starting mapping")
    extractor = Extractor()
    processor = DataProcessor(DATA_DIR, DOC_MAP_FILE, PROCESSED_FILE, extractor)

    if not pathlib.Path(DOC_MAP_FILE).exists():
        print("Preprocessing data")
        list(processor.pages())
        print("Preprocessed data")

    indexer = DocumentIndexer(processor)
    print("Creating document index")
    indexer.create_index(DOCUMENT_INDEX_FILE)
    print("Document index created")


if __name__ == "__main__":
    main()
