from .index import IndexLine, Index
from pathlib import Path
from marisa_trie import RecordTrie


class Merger:
    def merge_partial_indices(
        self, partial_index_paths: list, output_path, query_map_path
    ):
        files = [
            open(path, "rb")
            for path in partial_index_paths
            if Path(path).suffix == ".mpk"
        ]

        file_heads = {file: Index.read_line(file) for file in files}
        file_heads = {
            file: line for file, line in file_heads.items() if line is not None
        }

        term_offsets = {}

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

                term_offsets[next_term] = (out.tell(),)

                merged_line = IndexLine(
                    term=next_term,
                    postings=postings,
                    important_postings=important_postings,
                )
                Index.write_line(out, merged_line)

        for file in file_heads:
            # shouldn't do anything
            file.close()

        term_offsets = RecordTrie("I", term_offsets.items())
        term_offsets.save(query_map_path)


def main():
    from .locations import SUBINDICES_DIR, INDEX_PATH, QUERY_MAP_FILE

    subindices_list = list(SUBINDICES_DIR.iterdir())

    print("Starting index merging")
    merger = Merger()
    merger.merge_partial_indices(subindices_list, INDEX_PATH, QUERY_MAP_FILE)

    print("Full index created")


if __name__ == "__main__":
    main()
