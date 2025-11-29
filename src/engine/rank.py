"""
Does posting list merging and ranking
"""

import math
from indexer.index_finder import IndexFinder
from indexer.index import Index, Posting
from typing import List, Set, Tuple
from collections import Counter, defaultdict


class Rank:
    def __init__(self, finder: IndexFinder, total_docs: int):
        self.finder = finder
        self.N = total_docs

    def calculate_idf(self, document_frequency: int) -> float:
        if document_frequency == 0:
            return 0.0
        return math.log10(self.N / document_frequency)

    def calculate_tf(self, term_frequency: int) -> float:
        if term_frequency == 0:
            return 0.0
        return 1 + math.log10(term_frequency)

    def calculate_tfidf(self, tf: int, df: int) -> float:
        tf_score = self.calculate_tf(tf)
        idf_score = self.calculate_idf(df)
        return tf_score * idf_score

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

    def rank_documents(self, query_terms: Set[str]) -> List[Tuple[int, float]]:
        "Given a set of query terms, return a list of docIDs ranked by descending tf.idf score"
        IMPORTANCE_FACTOR = 2

        if not query_terms:
            return []

        subindex = self.get_subindex(query_terms)
        matching_docs = self.documents_match_frequency(subindex)
        scores: dict[int, dict[int, float]] = defaultdict(dict)

        def add_score_for_postings(postings: list[Posting], score_function):
            df = len(postings)
            for posting in postings:
                if posting.document_id not in matching_docs:
                    continue
                match_freq = matching_docs[posting.document_id]
                subscores = scores[match_freq]
                if posting.document_id not in subscores:
                    subscores[posting.document_id] = 0
                subscores[posting.document_id] += score_function(posting, df)
                subscores[posting.document_id] += self.calculate_tfidf(
                    posting.term_frequency, df
                )

        for term in query_terms:
            if term not in subindex.term_postings:
                continue
            line = subindex.term_postings[term]
            add_score_for_postings(
                line.postings,
                lambda posting, df: self.calculate_tfidf(posting.term_frequency, df),
            )
            # right now inverse document frequency for important words
            # is only calculated using documents that make the word important
            # which means IDF is a lot bigger for documents in the important list
            # similarly term frequency is only based on the frequency of the word
            # that is also important, so it is smaller
            add_score_for_postings(
                line.important_postings,
                lambda posting, df: IMPORTANCE_FACTOR
                * self.calculate_tfidf(posting.term_frequency, df),
            )

        scores_lists = {
            match_freq: sorted(subscores.items(), key=lambda kv: kv[1], reverse=True)
            for match_freq, subscores in scores.items()
        }
        return [x for f in sorted(scores_lists, reverse=True) for x in scores_lists[f]]
