from .index import IndexLine, Index
from pathlib import Path


class Merger:
    def merge_partial_indices(self, partial_index_paths: list, output_path: Path):
        files = [
            open(path, "rb")
            for path in partial_index_paths
            if Path(path).suffix == ".mpk"
        ]

        file_heads = {file: Index.read_line(file) for file in files}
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
                        if next_line := Index.read_line(file):
                            file_heads[file] = next_line
                        else:
                            file.close()
                            del file_heads[file]

                Index.write_line(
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
    from .locations import SUBINDICES_DIR, INDEX_PATH

    def main():
        subindices_list = list(SUBINDICES_DIR.iterdir())

        print("Starting index merging")
        merger = Merger()
        merger.merge_partial_indices(subindices_list, INDEX_PATH)

        print("Full index created")

    main()
