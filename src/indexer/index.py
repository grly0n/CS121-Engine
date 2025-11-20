from typing import Any, Generator, Iterable
from pydantic import BaseModel, model_serializer, model_validator
from pydantic.main import TupleGenerator
import flatbuffers
from indexer.fbs.Posting import CreatePosting
import indexer.fbs.IndexLine as FbsIndexLine 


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

    @model_validator(mode="before")
    @classmethod
    def validate_list(cls, data):
        if isinstance(data, list):
            return dict(document_id=data[0], term_frequency=data[1])
        return data


class IndexLine(BaseModel):
    term: str
    postings: list[Posting]

    def __lt__(self, other):
        return self.term < other.term

    def __eq__(self, other):
        return self.term == other.term

    @model_serializer
    def serialize(self):
        return [self.term, self.postings]

    @model_validator(mode="before")
    @classmethod
    def validate_list(cls, data):
        if isinstance(data, list):
            return dict(term=data[0], postings=data[1])
        return data
    
    def to_flatbuffer(self) -> bytearray:
        builder = flatbuffers.Builder()
        FbsIndexLine.Start(builder)
        FbsIndexLine.AddTerm(builder, self.term)
        FbsIndexLine.StartPostingsVector(builder, len(self.postings))
        for posting in self.postings:
            CreatePosting(builder, posting.document_id, posting.term_frequency)
        FbsIndexLine.End(builder)
        return builder.Output()


class Index(BaseModel):
    term_postings: dict[str, list[Posting]] = {}

    def lines(self):
        for term, postings in sorted(self.term_postings.items()):
            yield IndexLine(term=term, postings=postings)

    def add_line(self, line: IndexLine):
        self.term_postings[line.term] = line.postings

    def add_posting(self, term: str, posting: Posting):
        self.term_postings.setdefault(term, []).append(posting)

    @classmethod
    def from_lines(cls, lines: Iterable[IndexLine]):
        index = Index()
        for line in lines:
            index.add_line(line)
        return index

    def diagnostics(self):
        num_postings = sum(len(posting) for posting in self.term_postings.values())
        return self.term_postings.keys(), num_postings

    def diagnostics_slow(self):
        n_documents = 0
        for postings in self.term_postings.values():
            for posting in postings:
                n_documents = max(n_documents, posting.document_id + 1)
        return *self.diagnostics(), n_documents

    
    def print_diagnostics(self):
        terms, postings, documents = self.diagnostics_slow()
        print(f"Number of documents: {documents}")
        print(f"Number of terms: {len(terms)}")
        print(f"Number of postings: {postings}")
