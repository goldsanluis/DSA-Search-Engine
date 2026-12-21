# DSA Search Engine

A desktop search engine that indexes 30 documents and gives you **live autocomplete**, **"Did you mean?" autocorrect**, and **ranked results**. Every data structure and algorithm is written from scratch.

> **CMPE 201: Data Structures and Algorithms** · Final Project
> Polytechnic University of the Philippines · 1st Semester, AY 2026-2027

## Screenshots

### Ranked search
<img width="820" alt="Ranked search results with highlighted words" src="https://github.com/user-attachments/assets/3dd8fda4-cd61-47ff-b6e8-936afa1a348b" />

### Autocomplete
<img width="820" alt="Autocomplete suggestions while typing" src="https://github.com/user-attachments/assets/765b893c-021b-47a7-bb20-96534c8bb755" />

### Autocorrect
<img width="820" alt="Did you mean prompt for a misspelled word" src="https://github.com/user-attachments/assets/3ef13f3c-0991-4f2b-acdd-c2d48de41652" />



## Features

- **Ranked search** for single-word and multi-word queries
- **Live autocomplete** while you type
- **Autocorrect** ("Did you mean?") for misspelled words
- **Result snippets** with the matching words highlighted
- **Click a result title** to read the full document

## How It Works

| Feature | Algorithm / Data Structure | File |
| :-- | :-- | :-- |
| Search | Inverted index (hash map: word → documents) | [`index.py`](index.py) |
| Ranking | TF-IDF scoring | [`index.py`](index.py) |
| Autocomplete | Trie (prefix tree) | [`trie.py`](trie.py) |
| Autocorrect | Levenshtein edit distance (dynamic programming) | [`autocorrect.py`](autocorrect.py) |
| Interface | Tkinter GUI | [`gui.py`](gui.py) |

> [!IMPORTANT]
> No external search or spellcheck libraries are used. Only Python's standard library.

## Getting Started

### Prerequisites

- **Python 3.9 or newer**: download from [python.org](https://www.python.org/downloads/). Tkinter is included on Windows and macOS.
- No `pip install` is needed.

> [!NOTE]
> On Linux, Tkinter may need to be installed separately: `sudo apt install python3-tk`

### Installation

1. Click the green **Code** button, then **Download ZIP**, and unzip it.
2. Open a terminal in the unzipped folder.

### Run the App

```bash
python main.py
```

> [!NOTE]
> If `python` is not found, use `py main.py` on Windows or `python3 main.py` on macOS and Linux.

## Usage Example

Type a query in the search bar:

| You type | What happens |
| :-- | :-- |
| `alg` | Suggestions appear: `algorithms`, `algorithm`, `algebra` |
| `algoritm` | The app asks: **Did you mean "algorithm"?** |
| `binary search` | Ranked results, with `doc08_binary_search_algorithm.txt` first |

Example ranking for `binary search`:

```text
1. doc08_binary_search_algorithm.txt   (score 0.6317)
2. doc04_binary_search_trees.txt       (score 0.4946)
3. doc06_heaps_priority_queues.txt     (score 0.2018)
```

## Testing

Check the engine against the standard test cases in [`dataset/STANDARD_TEST_CASES.md`](dataset/STANDARD_TEST_CASES.md):

```bash
python test_cases.py
```

> [!NOTE]
> Use `py test_cases.py` if `python` is not found.

Expected output ends with:

```text
16/16 tests passed
```

The 16 tests cover 5 search queries, 4 autocomplete prefixes, and 7 autocorrect typos.

## Project Structure

```text
├── main.py            Starts the GUI
├── gui.py             Search bar, suggestions, "Did you mean?", results
├── index.py           Inverted index, TF-IDF ranking, snippets
├── trie.py            Autocomplete
├── autocorrect.py     Edit distance and spelling correction
├── test_cases.py      Checks results against the standard test cases
└── dataset/docs/      The 30 shared documents (unmodified)
```

## Group Members

| Member | Role | Files |
| :-- | :-- | :-- |
| Tatlonghari, Jan Druelle P. | Search and Ranking | `index.py` |
| Mejia, Aayel Dimakuta | Autocomplete and Autocorrect | `trie.py`, `autocorrect.py` |
| San Luis, Ghani Regina Gold Bernal | GUI and Integration | `gui.py`, `main.py`, `README.md` |

## License

Created for academic purposes as a course requirement. The documents in `dataset/docs/` are provided by the course instructor.
