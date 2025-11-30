from pathlib import Path
from .rank import Rank
from indexer.index_finder import IndexFinder
from indexer.index import DocumentIndex
import re
import Stemmer
import time
import pickle

ROOT_PATH = Path(__file__).resolve().parents[2]
DOC_MAP_PATH = ROOT_PATH / "map.pkl"
DOCUMENT_INDEX_PATH = ROOT_PATH / "docidx.mpk"
SHARDS_PATH = ROOT_PATH / "shards"
QUERY_MAP_PATH = SHARDS_PATH / "manifest.pkl"
INDEX_PATH = ROOT_PATH / "full_index.mpk"
TOKEN_RE = re.compile(r"[A-Za-z0-9]+")
stemmer = Stemmer.Stemmer("english")


with open(DOC_MAP_PATH, "rb") as f:
    mappings = dict(pickle.load(f))
    total_docs = len(mappings["id_to_url"])
print(f"Loaded {total_docs} docID mappings")


def normalize_query(query: str) -> list[str]:
    parsed_query = TOKEN_RE.findall(query)
    parsed_query = stemmer.stemWords(parsed_query)
    return [token.lower() for token in parsed_query]


def main():
    finder = IndexFinder(SHARDS_PATH, QUERY_MAP_PATH)
    document_index = DocumentIndex.read(DOCUMENT_INDEX_PATH)
    ranker = Rank(finder, document_index, total_docs)
    user_input = input("Enter your query (enter to end): ")

    while user_input:
        start_time = time.time()
        parsed_query = normalize_query(user_input)
        print(f'Searching for "{user_input}"...')

        results = ranker.rank_documents(parsed_query)

        if not results:
            print("No results found")
            print(f"{(time.time() - start_time) * 1000} milliseconds")
        else:
            print(
                f"Found {len(results)} results in {(time.time() - start_time) * 1000} milliseconds"
            )

            for result in results[:5]:
                # Just result
                print(mappings["id_to_url"][result[0]])
                # Result with score
                # print(mappings['id_to_url'][result[0]], result[1])

        user_input = input("Enter your query (enter to end): ")


def single_search(query: str):
    finder = IndexFinder(SHARDS_PATH, QUERY_MAP_PATH)
    document_index = DocumentIndex.read(DOCUMENT_INDEX_PATH)
    ranker = Rank(finder, document_index, total_docs)
    start_time = time.time()
    parsed_query = normalize_query(query)
    output = {}

    results = ranker.rank_documents(parsed_query)

    if not results:
        output["number_results"] = 0
        output["time"] = '{:.2f}'.format((time.time() - start_time))
    else:
        output["number_results"] = len(results)
        output["time"] = '{:.2f}'.format((time.time() - start_time))
        output["results"] = [mappings["id_to_url"][result[0]] for result in results[:5]]

    return output


if __name__ == "__main__":
    main()
