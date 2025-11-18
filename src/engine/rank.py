"""
Does posting list merging and ranking
"""
import math
import pickle
from indexer import index, index_cache
from typing import List, Set, Dict

class Rank:
    def __init__(self, cached_index: index_cache.IndexCache, total_docs: int):
        self.index = cached_index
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

    def get_term_postings(self, query_terms: Set[str]) -> Dict[str, List[index.Posting]]:
        term_postings: Dict[str, List[index.Posting]] = {}
        for term in query_terms:
            index: index = self.index_cache.get_index(term)
            postings = index.term_postings.get(term)
            if posting:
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

    def rank_documents(self, query_terms: Set[str], top_k: int = 5) -> List[Tuple[int, float]]:
        if not query_terms:
            return []
        
        term_postings = self.get_term_postings(query_terms)

        if set(term_postings.keys()) != query_terms:
            return []

        term_postings = self.get_term_postings(query_terms)

if __name__ == '__main__':