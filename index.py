"""index.py - Member 1: Search & Ranking
Inverted index + TF-IDF ranking + result snippets."""
import os
import re
import math


def tokenize(text):
    """Lowercase the text and split it into words (letters and digits only)."""
    return re.findall(r"[a-z0-9]+", text.lower())


class SearchIndex:
    def __init__(self, folder):
        self.folder = folder
        self.docs = {}        # filename -> original text
        self.doc_len = {}     # filename -> number of words
        self.index = {}       # word -> {filename: term frequency}
        self.word_freq = {}   # word -> total count in all documents
        self.load_documents()

    def load_documents(self):
        """Read every .txt file and build the inverted index."""
        for name in sorted(os.listdir(self.folder)):
            if not name.endswith(".txt"):
                continue
            with open(os.path.join(self.folder, name), encoding="utf-8") as f:
                text = f.read()
            self.docs[name] = text
            words = tokenize(text)
            self.doc_len[name] = len(words)
            for w in words:
                if w not in self.index:
                    self.index[w] = {}
                self.index[w][name] = self.index[w].get(name, 0) + 1
                self.word_freq[w] = self.word_freq.get(w, 0) + 1

    def idf(self, word):
        """Rare words get a higher weight than common words."""
        df = len(self.index.get(word, {}))
        if df == 0:
            return 0.0
        return math.log(len(self.docs) / df) + 1

    def search(self, query):
        """Return a list of (filename, score, snippet), best match first."""
        terms = tokenize(query)
        if not terms:
            return []
        scores = {}
        matched = {}
        for t in terms:
            for doc, tf in self.index.get(t, {}).items():
                weight = (tf / self.doc_len[doc]) * self.idf(t)
                scores[doc] = scores.get(doc, 0) + weight
                matched[doc] = matched.get(doc, 0) + 1
        # documents that contain ALL query words get a bonus
        unique_terms = len(set(terms))
        for doc in scores:
            if matched[doc] == unique_terms and unique_terms > 1:
                scores[doc] *= 2
        ranked = sorted(scores.items(), key=lambda x: (-x[1], x[0]))
        return [(d, round(s, 4), self.snippet(d, terms)) for d, s in ranked]

    def snippet(self, doc, terms, length=150):
        """Short piece of text around the first matching query word."""
        text = " ".join(self.docs[doc].split())
        lower = text.lower()
        pos = -1
        for t in terms:
            pos = lower.find(t)
            if pos != -1:
                break
        if pos == -1:
            return text[:length] + "..."
        start = max(0, pos - 40)
        return "..." + text[start:start + length] + "..."
