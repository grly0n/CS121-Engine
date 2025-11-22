from bs4 import BeautifulSoup
from collections import Counter
from typing import Dict, List, Tuple
import Stemmer
import re

class Extractor:
    """
    - Tokens: letters and numbers (alphanumeric)
    - Stop words: NO STOPPING (we keep every token)
    - Stemming: Snowball stemming
    - Importants: title, h1, h2, h3, em
    - Output for MS1: dictionary of frequencies {stemmed_token -> tf}
    """

    TOKEN_RE = re.compile(r"[A-Za-z0-9]+")

    def __init__(self) -> None:
        self.stemmer = Stemmer.Stemmer("english")

    def extract(self, html: str) -> Tuple[Dict[str, int], Dict[str, int]]:
        soup = BeautifulSoup(html, "lxml")
        important_words = ""

        if soup.find() is None:
            text = html.lower()
        else:
            # Remove noise
            for tag in soup(["script", "style", "noscript", "iframe", "template"]):
                tag.decompose()

            # Main content
            main = soup.find("main") or soup.find("article")
            if not main:
                main = soup.body or soup

            for tag in soup(["title", "h1", "h2", "h3", "b", "strong"]):
                important_words += tag.get_text(separator=" ", strip=True).lower() + " "

            text = main.get_text(separator=" ", strip=True).lower()

        tokens = self.TOKEN_RE.findall(text)
        stems = self.stemmer.stemWords(tokens)
        freqs = Counter(stems)

        important_tokens = self.TOKEN_RE.findall(important_words)
        important_stems = self.stemmer.stemWords(important_tokens)
        important_freqs = Counter(important_stems)

        freqs -= important_freqs

        return (dict(freqs), dict(important_freqs))