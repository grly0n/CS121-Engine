from .index import Index, IndexLine
import flatbuffers
from pathlib import Path


class IndexFileIO:
    def __init__(self) -> None:
        pass

    def write_index_json(self, index: Index, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            for line in index.lines():
                self.write_line_json(f, line)

    def read_index_json(self, path) -> Index:
        index = Index()
        with open(path) as f:
            for line in f:
                index.add_line(IndexLine.model_validate_json(line))
        return index

    def read_line_json(self, file) -> IndexLine | None:
        try:
            line = next(file)
            return IndexLine.model_validate_json(line)
        except StopIteration:
            return None

    def write_line_json(self, file, line: IndexLine):
        file.write(line.model_dump_json())
        file.write("\n")

    def write_index(self, index: Index, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            for line in index.lines():
                self.write_line(f, line)

    def read_index(self, path) -> Index:
        index = Index()
        with open(path) as f:
            for line in f:
                index.add_line(IndexLine.model_validate_json(line))
        return index

    def read_line(self, file) -> IndexLine | None:
        try:
            line = next(file)
            return IndexLine.model_validate_json(line)
        except StopIteration:
            return None

    def write_line(self, file, line: IndexLine):
        file.write(line.model_dump_json())
        file.write("\n")
