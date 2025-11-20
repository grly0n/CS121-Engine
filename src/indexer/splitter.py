from pathlib import Path
from .indexer_fileio import IndexFileIO
import pickle

ROOT_PATH = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT_PATH / "full_index.jsonl"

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
        with open(index_file) as f:
            while line := io.read_line_json(f):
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

        out_paths = [self.output_dir / f"{i}.jsonl" for i in range(index_number + 1)]
        out_files = {i: open(path, "w") for i, path in enumerate(out_paths)}

        print("Splitting")
        with open(index_file) as f:
            while line := io.read_line_json(f):
                postings += len(line.postings)
                io.write_line_json(out_files[index_map[line.term]], line)
        
        for file in out_files.values():
            file.close()

        with open(self.output_dir / "manifest.pkl", "wb") as f:
            pickle.dump(index_map, f)

if __name__ == "__main__":
    import pathlib

    BASE_DIR = pathlib.Path(__file__).resolve().parents[2]
    DATA_DIR = BASE_DIR / "raw_data" / "DEV"
    DOC_MAP_FILE = BASE_DIR / "map.pkl"
    SPLIT_DIR = BASE_DIR / "shards"
    QUERY_MAP_FILE = SPLIT_DIR / "manifest.pkl"

    full_index_path = BASE_DIR / "full_index.jsonl"

    def main():
        print("Splitting index")
        split_index_postings_limit = int(1e5)
        splitter = Splitter(SPLIT_DIR, split_index_postings_limit)
        splitter.split_index(full_index_path)
        print("Index split")
    
    main()