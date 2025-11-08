from index import Index, IndexLine


class IndexFileIO:
    def __init__(self) -> None:
        pass

    def write_index(self, index: Index, path):
        with open(path, "w") as f:
            for line in index.lines():
                self.write_line(f, line)

    def read_index(self, path) -> Index:
        index = Index()
        with open(path) as f:
            for line in f:
                index.add_line(IndexLine.model_validate_json(line))
        return index

    def read_line(self, file) -> IndexLine | None:
        line = next(file)
        if line:
            return IndexLine.model_validate_json(line)
        return None

    def write_line(self, file, line: IndexLine):
        file.write(line.model_dump_json())
        file.write("\n")
