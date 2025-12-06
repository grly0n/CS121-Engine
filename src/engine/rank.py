"""
Does posting list merging and ranking
"""

from indexer.index_finder import IndexFinder
from indexer.math import l2_norm, calculate_tf, calculate_tfidf
from indexer.index import Index, Posting, DocumentIndex, l2_norm
from typing import List, Set, Tuple
from collections import Counter
from sortedcollections import ValueSortedDict

IMPORTANCE_FACTOR = 2
GRAPH_FACTOR = 0.2
# how many candidates to get before early termination
TERMINATION_THRESHOLD = 100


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
        nonexistent_terms = query_terms - subindex.term_postings.keys()
        query_terms &= subindex.term_postings.keys()

        matching_docs = self.documents_match_frequency(subindex)

        # l_c
        query_freqs = Counter(query)
        for term in nonexistent_terms:
            del query_freqs[term]

        def ltc_vector(important=False):
            query_vector = {}
            for term in query_freqs:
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

        rankings = ValueSortedDict()

        query_terms_by_idf = sorted(
            query_terms,
            key=lambda term: subindex.term_postings[term].idf(self.N),
            reverse=True,
        )

        # only check the match frequencies necessary to get to TERMINATION_THRESHOLD results (soft conjunction)
        docs_per_match_freq = Counter()
        for _, match_freq in matching_docs.items():
            docs_per_match_freq[match_freq] += 1

        total = 0
        match_freqs = set()
        for match_freq, n_documents in sorted(
            docs_per_match_freq.items(), reverse=True
        ):
            match_freqs.add(match_freq)
            total += n_documents
            if total >= TERMINATION_THRESHOLD:
                break

        for term in query_terms_by_idf:
            line = subindex.term_postings[term]
            for posting in line.important_postings:
                if matching_docs[posting.document_id] in match_freqs:
                    # right now inverse document frequency for important words
                    # is only calculated using documents that make the word important
                    # which means IDF is a lot bigger for documents in the important list
                    # similarly term frequency is only based on the frequency of the word
                    # that is also important, so it is smaller
                    score = IMPORTANCE_FACTOR * lnc_ltc_pagerank_scoring(
                        term, posting, True
                    )

                    if posting.document_id not in rankings:
                        rankings[posting.document_id] = score
                    else:
                        rankings[posting.document_id] += score
                    if len(rankings) == TERMINATION_THRESHOLD:
                        return rankings.items()[::-1]  # type: ignore
            for posting in line.postings:
                if matching_docs[posting.document_id] in match_freqs:
                    score = lnc_ltc_pagerank_scoring(term, posting)

                    if posting.document_id not in rankings:
                        rankings[posting.document_id] = score
                    else:
                        rankings[posting.document_id] += score
                    if len(rankings) == TERMINATION_THRESHOLD:
                        return rankings.items()[::-1]  # type: ignore

        return rankings.items()[::-1]  # type: ignore
