from pathlib import Path
import msgspec
from typing import TypeVar, Iterable, Generic


T = TypeVar("T")


class LineFileIO(Generic[T]):
    line_type: type[T]

    def lines(self) -> Iterable[T]: ...
    def add_line(self, line: T): ...

    @staticmethod
    def write_line(file, line: T):
        data = msgspec.msgpack.encode(line)
        file.write(len(data).to_bytes(4, "big"))
        file.write(data)

    def write_lines(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            for line in self.lines():
                self.write_line(f, line)

    @classmethod
    def read_line(cls, file) -> T | None:
        decoder = msgspec.msgpack.Decoder(cls.line_type)
        data_len = file.read(4)
        if not data_len:
            return None
        data_len = int.from_bytes(data_len, "big")
        data = file.read(data_len)
        if not data:
            return None
        return decoder.decode(data)

    @classmethod
    def read_lines(cls, path):
        lines = cls()
        with open(path, "rb") as f:
            while line := cls.read_line(f):
                lines.add_line(line)
        return lines
