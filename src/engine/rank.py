"""
Does posting list merging and ranking
"""
import math
import pickle
from indexer.index_cache import IndexCache
from indexer.index import Index, Posting
from typing import List, Set, Dict, Tuple

class Rank:
    def __init__(self, cached_index: IndexCache, total_docs: int):
        self.cached_index = cached_index
        self.N = total_docs

    def calculate_idf(self, document_frequency:int) -> float:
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

    def get_term_postings(self, query_terms: Set[str]) -> Dict[str, List[Posting]]:
        term_postings: Dict[str, List[Posting]] = {}
        for term in query_terms:
            term_index: Index | None = self.cached_index.get_index(term)
            if not term_index: continue
            postings = term_index.term_postings.get(term)
            if postings:
                term_postings[term] = postings
            
        return term_postings

    def boolean_and(self, term_postings: Dict[str, List[Posting]]) -> Set[int]:
        if not term_postings:
            return set()

        docid_sets: List[Set[int]] = []

        for postings in term_postings.values():
            docid_sets.append({p.document_id for p in postings})
        
        docid_sets.sort(key=len)
        result = set(docid_sets[0])
        
        for docid_set in docid_sets[1:]:
            result &= docid_set
            if not result:
                break
                
        return result

    def rank_documents(self, query_terms: Set[str]) -> List[Tuple[int, float]]:
        if not query_terms:
            return []

        term_postings = self.get_term_postings(query_terms)
        matching_docs: Set[int] = self.boolean_and(term_postings)
        scores = {}
        # scores[document_id] += self.calculate_tfidf(tf, df)

        # for doc in matching_docs:
        #     score = 0
        #     for term in query_terms:
        #         tf = 0
        #         df = len(term_postings[term])
        #         for posting in term_postings[term]:
        #             if posting.document_id == doc:
        #                 tf = posting.term_frequency
        #         score += self.calculate_tfidf(tf, df)
            # scores.append((doc, score))


        for term in query_terms:
            if term not in term_postings:
                continue
            df = len(term_postings[term])
            for posting in term_postings[term]:
                if posting.document_id in matching_docs:
                    if posting.document_id not in scores:
                        scores[posting.document_id] = 0
                    scores[posting.document_id] += self.calculate_tfidf(posting.term_frequency, df)
    
        return sorted(scores.items(), key=lambda a: a[1], reverse=True)