from index import Posting, IndexLine, Index
import bisect

class PartialIndexer:
  def __init__(self):
    self.index = Index()

  def create_posting(self, docID: int, frequency: int) -> Posting:
    return Posting(document_id=docID, term_frequency=frequency)
    
  def add_posting_to_line(self, posting: Posting, line: IndexLine) -> None:
    bisect.insort(line.postings, posting)

  def add_to_index(self, docID: int, mapping: dict[str, int]) -> None:
    for stem, frequency in mapping.items():
      posting = self.create_posting(docID, frequency)

      if stem not in self.index.term_postings.keys():
        new_line = IndexLine(term=stem, postings=[posting])
        self.index.add_line(new_line)
      else:
        self.index.add_posting(stem, posting)

    # print(f'Index after parsing docID {docID}')
    # for key in self.index.keys:
    #   print(f'{key}: {self.index.term_postings[key]}')