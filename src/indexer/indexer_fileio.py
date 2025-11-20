from .index import Index, IndexLine
from pathlib import Path
import msgspec


class IndexFileIO:
    def write_line(self, file, line: IndexLine):
        data = msgspec.msgpack.encode(line)
        file.write(len(data).to_bytes(4, "big"))
        file.write(data)

    def write_index(self, index: Index, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            for line in index.lines():
                self.write_line(f, line)

    def read_line(self, file) -> IndexLine | None:
        decoder = msgspec.msgpack.Decoder(IndexLine)
        data_len = file.read(4)
        if not data_len:
            return None
        data_len = int.from_bytes(data_len, "big")
        data = file.read(data_len)
        if not data:
            return None
        return decoder.decode(data)

    def read_index(self, path) -> Index:
        index = Index()
        with open(path, "rb") as f:
            while line := self.read_line(f):
                index.add_line(line)
        return index
