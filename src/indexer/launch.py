from data_processor import DataProcessor
from extractor import Extractor

PAGES_PATH = '../../developer/DEV'

def main():
  print('Starting processing')
  extractor = Extractor()
  processor = DataProcessor(PAGES_PATH, extractor)
  processor.read_all_files()
  print(processor.mapping)

if __name__ == '__main__':
  main()