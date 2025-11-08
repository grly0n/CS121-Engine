from bs4 import BeautifulSoup
from collections import Counter
from typing import Dict, List
from nltk.stem import PorterStemmer
import re

class Extractor:
    """
    - Tokens: letters and numbers (alphanumeric)
    - Stop words: NO STOPPING (we keep every token)
    - Stemming: Porter stemming
    - Importants: title, h1, h2, h3, em
    - Output for MS1: dictionary of frequencies {stemmed_token -> tf}
    """

    TOKEN_RE = re.compile(r"[A-Za-z0-9]+")

    def __init__(self) -> None:
        self.stemmer = PorterStemmer()

    def extract(self, html: str) -> Dict[str, int]:
        soup = BeautifulSoup(html, "lxml")

        important_tags = {"title", "h1", "h2", "h3", "strong", "b", "em"}
        important_words: list[str] = []
        normal_words: list[str] = []

        for word in soup.find_all(True):
            text = word.get_text(separator=" ", strip=True)
            if not text:
                continue
            if word.name in important_tags:
                important_words.append(text)
            else:
                normal_words.append(text)

            collected_text = important_words + normal_words
            text = " ".join(collected_text).lower()
            tokens = self.TOKEN_RE.findall(text)
            stems = (self.stemmer.stem(tok) for tok in tokens)
            freqs = Counter(stem)
            return dict(freqs)


