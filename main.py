"""main.py - Member 3: Starts the search engine.

Loads the documents, builds the inverted index and the Trie,
then opens the GUI.
"""
import sys
from pathlib import Path

from gui import SearchApp
from index import SearchIndex
from trie import Trie

DOCS_FOLDER = Path(__file__).parent / "dataset" / "docs"


def build_engine():
    """Load the documents once and build every data structure."""
    index = SearchIndex(str(DOCS_FOLDER))
    trie = Trie()
    for word, freq in index.word_freq.items():
        trie.insert(word, freq)
    return index, trie


def main():
    if not DOCS_FOLDER.is_dir():
        print(f"Cannot find the dataset folder: {DOCS_FOLDER}")
        print("Make sure the 'dataset/docs' folder is next to main.py.")
        sys.exit(1)
    index, trie = build_engine()
    app = SearchApp(index, trie)
    app.mainloop()


if __name__ == "__main__":
    main()
