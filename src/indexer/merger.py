from index import IndexLine
from indexer_fileio import IndexFileIO
from pathlib import Path


class Merger:
    def merge_partial_indices(self, partial_index_paths: list, output_path: Path):
        files = [open(path) for path in partial_index_paths]

        io = IndexFileIO()

        file_heads = {file: io.read_line(file) for file in files}
        file_heads = {
            file: line for file, line in file_heads.items() if line is not None
        }


        with open(output_path, "w") as out:
            while file_heads:
                # choose smallest current term and combine all lines for it
                # this will write merged index in sorted order
                # this assumes partial indices were already sorted
                next_term = min(file_heads.values()).term
                postings = []

                iter_dict = dict(file_heads.items())

                for file, line in iter_dict.items():
                    if line.term == next_term:
                        # each posting should be from a different document
                        postings.extend(line.postings)
                        try:
                            if next_line := io.read_line(file):
                                file_heads[file] = next_line
                        except StopIteration:
                            file.close()
                            del file_heads[file]
                        except Exception as e:
                            raise e

                io.write_line(out, IndexLine(term=next_term, postings=postings))

        for file in file_heads:
            # shouldn't do anything
            file.close()
