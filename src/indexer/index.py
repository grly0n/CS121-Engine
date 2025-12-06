from collections import Counter
from typing import Iterable
import msgspec
from .math import l2_norm, calculate_tf, calculate_idf, calculate_tfidf
from .lines_fileio import LineFileIO


class Posting(msgspec.Struct, array_like=True):
    document_id: int
    term_frequency: int = 0

    def __lt__(self, other):
        return self.document_id < other.document_id

    def __eq__(self, other):
        return self.document_id == other.document_id


class IndexLine(msgspec.Struct, array_like=True):
    term: str
    postings: list[Posting]
    important_postings: list[Posting]

    def __lt__(self, other):
        return self.term < other.term

    def __eq__(self, other):
        return self.term == other.term

    def doc_ids(self) -> set[int]:
        return {p.document_id for p in self.postings} | {
            p.document_id for p in self.important_postings
        }

    def total_postings(self):
        return len(self.postings) + len(self.important_postings)

    def sort_by_tfidf_and_graph(self, n, graph_scores: dict[int, float]):
        "Makes the posting list a champion list based on tfidf + pagerank"
        self.postings.sort(
            key=lambda posting: calculate_tfidf(
                n, posting.term_frequency, len(self.postings)
            )
            + graph_scores[posting.document_id],
            reverse=True,
        )
        self.postings.sort(
            key=lambda posting: calculate_tfidf(
                n, posting.term_frequency, len(self.important_postings)
            )
            + graph_scores[posting.document_id],
            reverse=True,
        )

    def idf(self, n):
        return calculate_idf(n, len(self.postings))

    def important_idf(self, n):
        return calculate_idf(n, len(self.important_postings))


class Index(msgspec.Struct, LineFileIO[IndexLine]):
    line_type = IndexLine
    term_postings: dict[str, IndexLine] = {}

    # warning: these always assume that new postings, lines or indices are disjoint
    num_postings: int = 0
    num_important_postings: int = 0

    def lines(self):
        for line in sorted(self.term_postings.values()):
            yield line

    def add_line(self, line: IndexLine):
        "Assumes line does not exist in index"
        self.term_postings[line.term] = line
        self.num_postings += len(line.postings)
        self.num_important_postings += len(line.important_postings)

    def add_posting(self, term: str, posting: Posting, important=False):
        "Assumes posting does not exist in index"
        line = self.term_postings.setdefault(
            term, IndexLine(term=term, postings=[], important_postings=[])
        )
        if important:
            line.important_postings.append(posting)
            self.num_important_postings += 1
        else:
            line.postings.append(posting)
            self.num_postings += 1

    def __ior__(self, other_index):
        "Assumes other index is disjoint"
        self.term_postings |= other_index
        self.num_postings += other_index.num_postings
        self.num_important_postings += other_index.num_important_postings

    @classmethod
    def from_lines(cls, lines: Iterable[IndexLine]):
        index = Index()
        for line in lines:
            index.add_line(line)
        return index


class DocumentIndex(msgspec.Struct):
    l2_norms: dict[int, float] = {}
    important_l2_norms: dict[int, float] = {}
    graph_scores: dict[int, float] = {}

    def process_document_info(
        self, doc_id: int, frequencies: Counter, important_frequencies: Counter
    ):
        def tfs(frequencies):
            return [calculate_tf(freq) for freq in frequencies.values()]

        self.l2_norms[doc_id] = l2_norm(tfs(frequencies))
        self.important_l2_norms[doc_id] = l2_norm(tfs(important_frequencies))

    @classmethod
    def read(cls, input_path):
        with open(input_path, "rb") as f:
            return msgspec.msgpack.decode(f.read(), type=cls)

    def write(self, output_path):
        with open(output_path, "wb") as f:
            f.write(msgspec.msgpack.encode(self))
