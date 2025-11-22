from pathlib import Path
from .indexer_fileio import IndexFileIO
import pickle

ROOT_PATH = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT_PATH / "full_index.mpk"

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
        io = IndexFileIO()
        info = []
        with open(index_file, "rb") as f:
            while line := io.read_line(f):
                info.append((len(line.postings), line.term))
        return sorted(info)

    def split_index(self, index_file):
        """
        Writes split indices and a manifest mapping terms to the split index path
        Puts terms with the most postings in the same split index
        """
        io = IndexFileIO()
        index_map = {}
        print("Getting term order")
        info = self.terms_by_postings(index_file)
        super_map = {}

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
            while line := io.read_line(f):
                postings += len(line.postings)
                index = index_map[line.term]
                out_file = out_files[index]
                pos = out_file.tell()
                io.write_line(out_file, line)
                super_map[line.term] = (index, pos)
        
        for file in out_files.values():
            file.close()

        with open(self.output_dir / "manifest.pkl", "wb") as f:
            pickle.dump(super_map, f)

def main():
    import pathlib

    BASE_DIR = pathlib.Path(__file__).resolve().parents[2]
    SPLIT_DIR = BASE_DIR / "shards"

    full_index_path = BASE_DIR / "full_index.mpk"

    print("Splitting index")
    # the line with the most postings has 39152 postings
    split_index_postings_limit = int(50000)
    splitter = Splitter(SPLIT_DIR, split_index_postings_limit)
    splitter.split_index(full_index_path)
    print("Index split")

if __name__ == "__main__":
    main()