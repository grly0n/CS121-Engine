from typing import Any, Generator
from pydantic import BaseModel, model_serializer
from pydantic.main import TupleGenerator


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


class Index(BaseModel):
    term_postings: dict[str, list[Posting]] = {}

    def lines(self):
        for term, postings in self.term_postings.items():
            yield IndexLine(term=term, postings=postings)

    def add_line(self, line: IndexLine):
        self.term_postings[line.term] = line.postings

    @classmethod
    def from_lines(cls, lines: list[IndexLine]):
        index = Index()
        for line in lines:
            index.add_line(line)
        return index
