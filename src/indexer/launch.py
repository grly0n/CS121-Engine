from data_processor import DataProcessor
from extractor import Extractor
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / 'raw_data' / 'DEV'

def main():
  print('Starting processing')
  extractor = Extractor()
  processor = DataProcessor(DATA_DIR, extractor)
  processor.read_all_files()
  print(processor.mapping)

if __name__ == '__main__':
  main()