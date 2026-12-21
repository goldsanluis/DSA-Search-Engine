"""main.py - Member 3: Starts the search engine.

Loads the documents, builds the inverted index and the Trie,
then opens the GUI.
"""
import sys
from pathlib import Path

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
    """Check the dataset exists, build the engine, and open the window."""
    if not DOCS_FOLDER.is_dir():
        print(f"Cannot find the dataset folder: {DOCS_FOLDER}")
        print("Make sure the 'dataset/docs' folder is next to main.py.")
        sys.exit(1)
    try:
        from gui import SearchApp
    except ModuleNotFoundError as error:
        print(f"Cannot start the GUI: {error}")
        if error.name in ("tkinter", "_tkinter"):
            print("Tkinter is missing. On Linux, install it with: sudo apt install python3-tk")
        else:
            print("A project file is missing. Keep all the .py files in the same folder as main.py.")
        sys.exit(1)
    index, trie = build_engine()
    SearchApp(index, trie).mainloop()


if __name__ == "__main__":
    main()