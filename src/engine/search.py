from argparse import ArgumentParser
from pathlib import Path
from rank import Rank
import re
import Stemmer
import time
import json
import pickle

ROOT_PATH = Path(__file__).resolve().parents[2]
MAP_PATH = ROOT_PATH / "map.pkl"
INDEX_PATH = ROOT_PATH / "full_index.jsonl"
TOKEN_RE = re.compile(r"[A-Za-z0-9]+")
stemmer = Stemmer.Stemmer('english')


with open(MAP_PATH, 'rb') as f:
  mappings = dict(pickle.load(f))
print(f'Loaded {len(mappings['id_to_url'])} docID mappings')

def normalize_query(query: str) -> set[str]:
  parsed_query = TOKEN_RE.findall(query)
  parsed_query = stemmer.stemWords(parsed_query)
  return set(token.lower() for token in parsed_query)


def main():
  # parser = ArgumentParser()
  # parser.add_argument('query', type=str)
  # args = parser.parse_args()

  ranker = Rank(INDEX_PATH, total_docs)
  user_input = input("Enter your query (enter to end): ")

  while user_input:
    start_time = time.time()
    parsed_query = normalize_query(user_input)
    print(f'Searching for "{user_input}"...')

    docIDs = []
    with open(INDEX_PATH, "r") as f:
      for line in f:
        loaded_line = json.loads(line)    # Biggest time sink!
        if loaded_line[0] in parsed_query:
          docIDs.append({doc[0] for doc in loaded_line[1]})
    
    if (not docIDs):
      print("No results found")
    else:
      results = list(set.intersection(*docIDs))
      print(f'Found {len(results)} results')

      for result in results[:5]: 
        print(mappings['id_to_url'][result]) 
      
    print(f'Finished search in {(time.time()-start_time)*1000} milliseconds')
    user_input = input("Enter your query (enter to end): ")


if __name__ == '__main__':
  main()