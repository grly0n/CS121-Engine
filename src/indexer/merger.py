from .index import IndexLine
from .indexer_fileio import IndexFileIO
from pathlib import Path


class Merger:
    def merge_partial_indices(self, partial_index_paths: list, output_path: Path):
        files = [
            open(path, "rb")
            for path in partial_index_paths
            if Path(path).suffix == ".mpk"
        ]

        io = IndexFileIO()

        file_heads = {file: io.read_line(file) for file in files}
        file_heads = {
            file: line for file, line in file_heads.items() if line is not None
        }

        with open(output_path, "wb") as out:
            while file_heads:
                # choose smallest current term and combine all lines for it
                # this will write merged index in sorted order
                # this assumes partial indices were already sorted
                next_term = min(file_heads.values()).term
                postings = []
                important_postings = []

                for file, line in list(file_heads.items()):
                    if line.term == next_term:
                        # each posting should be from a different document
                        postings.extend(line.postings)
                        important_postings.extend(line.important_postings)
                        if next_line := io.read_line(file):
                            file_heads[file] = next_line
                        else:
                            file.close()
                            del file_heads[file]

                io.write_line(
                    out,
                    IndexLine(
                        term=next_term,
                        postings=postings,
                        important_postings=important_postings,
                    ),
                )

        for file in file_heads:
            # shouldn't do anything
            file.close()


if __name__ == "__main__":
    import pathlib

    BASE_DIR = pathlib.Path(__file__).resolve().parents[2]

    def main():
        subindices_dir = BASE_DIR / "subindices"
        subindices_list = list(subindices_dir.iterdir())
        full_index_path = BASE_DIR / "full_index.mpk"

        print("Starting index merging")
        merger = Merger()
        merger.merge_partial_indices(subindices_list, full_index_path)

        print("Full index created")

    main()
