from typing import Any, Generator
from pydantic import BaseModel, model_serializer
from pydantic.main import TupleGenerator
import bisect


class Posting(BaseModel):
    document_id: int
    term_frequency: int = 0

    def __lt__(self, other):
        return self.document_id < other.document_id
    
    def __eq__(self, other):
        return self.document_id == other.document_id

    @model_serializer
    def serialize(self):
        return [self.document_id, self.term_frequency]


class IndexLine(BaseModel):
    term: str
    postings: list[Posting]

    def __lt__(self, other):
        return self.term < other.term
    
    def __eq__(self, other):
        return self.term == other.term


class Index(BaseModel):
    term_postings: dict[str, list[Posting]] = {}
    keys: list[str] = []

    def lines(self):
        for term, postings in self.term_postings.items():
            yield IndexLine(term=term, postings=postings)

    def add_line(self, line: IndexLine):
        self.term_postings[line.term] = line.postings
        bisect.insort(self.keys, line.term)

    def add_posting(self, term: str, posting: Posting):
        bisect.insort(self.term_postings[term], posting)

    @classmethod
    def from_lines(cls, lines: list[IndexLine]):
        index = Index()
        for line in lines:
            index.add_line(line)
        return index
