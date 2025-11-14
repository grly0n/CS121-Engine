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
        soup = BeautifulSoup(content, "lxml")

        if soup.find() is None:
            text = content.lower()
        else:
            # Remove noise
            for tag in soup(["script", "style", "noscript", "iframe", "template"]):
                tag.decompose()

            # Main content
            main = soup.find("main") or soup.find("article")
            if not main:
                main = soup.body or soup

            text = main.get_text(separator=" ", strip=True).lower()

        tokens = self.TOKEN_RE.findall(text)
        stems = (self.stemmer.stem(tok) for tok in tokens)
        freqs = Counter(stems)

        return dict(freqs)

