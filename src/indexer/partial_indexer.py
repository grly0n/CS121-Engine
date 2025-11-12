from index import Posting, IndexLine, Index
import bisect

class PartialIndexer:
  def __init__(self):
    self.index = Index()

  def add_to_index(self, docID: int, mapping: dict[str, int]) -> None:
    for stem, frequency in mapping.items():
      posting = Posting(document_id=docID, term_frequency=frequency)
      self.index.add_posting(stem, posting)