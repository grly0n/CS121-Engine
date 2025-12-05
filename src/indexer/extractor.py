from bs4 import BeautifulSoup
from collections import Counter
import Stemmer
import re
from urllib.parse import urlparse, urljoin
import msgspec
from .lines_fileio import LineFileIO


def normalize_url(url: str) -> str:
    """
    Removes fragment and query parameters from URL
    """
    url = url.strip()
    scheme, netloc, path, params, query, fragment = urlparse(url)
    return str(scheme) + "://" + str(netloc) + str(path) + str(params) + str(query)


class ExtractionEntry(msgspec.Struct, array_like=True):
    stems: list[str]
    important_stems: list[str]
    links: set[str]

    def frequencies(self):
        return Counter(self.stems)

    def important_frequencies(self):
        return Counter(self.important_stems)

    def positions(self) -> dict[str, list[int]]:
        pos = {}
        for i, stem in enumerate(self.stems):
            pos.setdefault(stem, []).append(i)
        return pos


class ExtractionEntries(msgspec.Struct, LineFileIO[ExtractionEntry], array_like=True):
    line_type = ExtractionEntry
    entries: list[ExtractionEntry] = []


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

    def extract(self, html: str, url: str) -> ExtractionEntry:
        soup = BeautifulSoup(html, "lxml")
        important_words = ""
        links = set()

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

            for link in soup.find_all("a"):
                try:
                    linked_url: str | None = urljoin(url, link.get("href"))  # type: ignore
                    if linked_url:
                        links.add(normalize_url(linked_url))
                except Exception as e:
                    print(e)

        tokens = self.TOKEN_RE.findall(text)
        stems = self.stemmer.stemWords(tokens)

        important_tokens = self.TOKEN_RE.findall(important_words)
        important_stems = self.stemmer.stemWords(important_tokens)

        return ExtractionEntry(stems, important_stems, links)
