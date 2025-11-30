"""
Does posting list merging and ranking
"""

from indexer.index_finder import IndexFinder
from indexer.math import l2_norm, calculate_tf, calculate_tfidf
from indexer.index import Index, Posting, DocumentIndex, l2_norm
from typing import Callable, List, Set, Tuple
from collections import Counter, defaultdict

IMPORTANCE_FACTOR = 2
GRAPH_FACTOR = 0.2


class Rank:
    def __init__(
        self, finder: IndexFinder, document_index: DocumentIndex, total_docs: int
    ):
        self.finder = finder
        self.document_index = document_index
        self.N = total_docs

    def get_subindex(self, query_terms: Set[str]) -> Index:
        return self.finder.get_subindex(query_terms)

    def boolean_and(self, subindex: Index) -> Set[int]:
        if not subindex:
            return set()

        docid_sets = [line.doc_ids() for line in subindex.term_postings.values()]
        docid_sets.sort(key=len)

        if not docid_sets:
            return set()

        result = set(docid_sets[0])

        for docid_set in docid_sets[1:]:
            result &= docid_set
            if not result:
                break

        return result

    def documents_match_frequency(self, subindex: Index) -> Counter[int]:
        if not subindex:
            return Counter()

        docid_sets = [line.doc_ids() for line in subindex.term_postings.values()]

        if not docid_sets:
            return Counter()

        result = Counter()

        for docid_set in docid_sets:
            result.update(docid_set)

        return result

    def get_graph_term(self, doc_id: int):
        graph_score = self.document_index.graph_scores[doc_id]
        # Relevance Weighting for Query Independent Evidence from Microsoft
        # this is default transformation in Elasticsearch
        # figuring out how to add PageRank score is difficult
        graph_term = GRAPH_FACTOR * graph_score / (1.0164239e-05 + graph_score)
        # print(graph_term)
        return graph_term

    def rank_documents(self, query: list[str]) -> List[Tuple[int, float]]:
        "Given a set of query terms, return a list of docIDs ranked by descending tf.idf score"

        if not query:
            return []

        query_terms = set(query)
        subindex = self.get_subindex(query_terms)
        matching_docs = self.documents_match_frequency(subindex)
        scores: dict[int, dict[int, float]] = defaultdict(dict)

        def add_score_for_postings(
            postings: list[Posting],
            score_function: Callable[[Posting, int], float],
        ):
            df = len(postings)
            for posting in postings:
                if posting.document_id not in matching_docs:
                    continue
                match_freq = matching_docs[posting.document_id]
                subscores = scores[match_freq]
                if posting.document_id not in subscores:
                    subscores[posting.document_id] = 0
                subscores[posting.document_id] += score_function(posting, df)

        # l_c
        query_freqs = Counter(query)

        def ltc_vector(important=False):
            query_vector = {}
            for term in query_freqs:
                if term not in subindex.term_postings:
                    continue
                line = subindex.term_postings[term]
                df = len(line.important_postings) if important else len(line.postings)
                query_vector[term] = calculate_tfidf(self.N, query_freqs[term], df)
            if not query_vector:
                return {}
            query_norm = l2_norm(query_vector.values())
            if query_norm == 0:
                return dict.fromkeys(query_vector, 0)
            query_vector = {
                term: query_vector[term] / query_norm for term in query_vector
            }
            return query_vector

        normal_query_vector = ltc_vector()
        if not normal_query_vector:
            return []

        important_query_vector = ltc_vector(True)

        def lnc_ltc_pagerank_scoring(
            term: str,
            posting: Posting,
            important: bool = False,
        ):
            doc_norm = (
                self.document_index.important_l2_norms[posting.document_id]
                if important
                else self.document_index.l2_norms[posting.document_id]
            )
            query_vector = important_query_vector if important else normal_query_vector
            lnc_ltc = (  # lnc
                calculate_tf(posting.term_frequency)
                / doc_norm
                # ltc
                * query_vector[term]
            )
            # print("lnc.ltc", lnc_ltc)
            return (
                lnc_ltc
                # PageRank
                + self.get_graph_term(posting.document_id)
            )

        for term in query_terms:
            if term not in subindex.term_postings:
                continue
            line = subindex.term_postings[term]
            add_score_for_postings(
                line.postings,
                lambda posting, df: lnc_ltc_pagerank_scoring(term, posting),
            )
            # right now inverse document frequency for important words
            # is only calculated using documents that make the word important
            # which means IDF is a lot bigger for documents in the important list
            # similarly term frequency is only based on the frequency of the word
            # that is also important, so it is smaller
            add_score_for_postings(
                line.important_postings,
                lambda posting, df: IMPORTANCE_FACTOR
                * lnc_ltc_pagerank_scoring(term, posting, True),
            )

        scores_lists = {
            match_freq: sorted(subscores.items(), key=lambda kv: kv[1], reverse=True)
            for match_freq, subscores in scores.items()
        }
        return [x for f in sorted(scores_lists, reverse=True) for x in scores_lists[f]]
