from pathlib import Path
from .index import Index
import pickle
import msgspec


class Splitter:
    def __init__(self, output_dir, index_postings_limit):
        """
        Tries to make split indices that have at most
        `index_postings_limit` postings per index
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        self.index_postings_limit = index_postings_limit

    def terms_by_postings(self, index_file):
        """
        Orders all terms in the index by the number of postings
        """
        info = []
        with open(index_file, "rb") as f:
            while line := Index.read_line(f):
                info.append((len(line.postings), line.term))
        return sorted(info)

    def split_index(self, index_file):
        """
        Writes split indices and a manifest mapping terms to the split index path
        Puts terms with the most postings in the same split index
        """
        index_map = {}
        print("Getting term order")
        info = self.terms_by_postings(index_file)
        super_map: dict[str, tuple[int, int]] = {}

        index_number = 0
        postings = 0
        for n_postings, term in info:
            index_map[term] = index_number
            postings += n_postings
            if postings >= self.index_postings_limit:
                index_number += 1
                postings = 0

        if not postings:
            index_number -= 1

        out_paths = [self.output_dir / f"{i}.mpk" for i in range(index_number + 1)]
        out_files = {i: open(path, "wb") for i, path in enumerate(out_paths)}

        print("Splitting")
        with open(index_file, "rb") as f:
            while line := Index.read_line(f):
                postings += len(line.postings)
                index = index_map[line.term]
                out_file = out_files[index]
                pos = out_file.tell()
                Index.write_line(out_file, line)
                super_map[line.term] = (index, pos)

        for file in out_files.values():
            file.close()

        with open(self.output_dir / "manifest.mpk", "wb") as f:
            f.write(msgspec.msgpack.encode(super_map))


def main():
    from .locations import SPLIT_DIR, INDEX_PATH

    print("Splitting index")
    # the line with the most postings has 39152 postings
    split_index_postings_limit = int(50000)
    splitter = Splitter(SPLIT_DIR, split_index_postings_limit)
    splitter.split_index(INDEX_PATH)
    print("Index split")


if __name__ == "__main__":
    main()
