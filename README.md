# DSA Search Engine

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Tests](https://img.shields.io/badge/tests-16%2F16%20passing-brightgreen)
![Dependencies](https://img.shields.io/badge/dependencies-none-lightgrey)
![GUI](https://img.shields.io/badge/GUI-Tkinter-maroon)

A desktop search engine that indexes 30 documents and gives you **live autocomplete**, **"Did you mean?" autocorrect**, and **ranked results**. Every data structure and algorithm is written from scratch, using only Python's standard library.

> **CMPE 201: Data Structures and Algorithms** · Final Project
> Polytechnic University of the Philippines · 1st Semester, AY 2026-2027

📄 **[Read the Documentation Paper](docs/DSA_Search_Engine_Documentation_Paper.pdf)**

## Table of Contents

- [Screenshots](#screenshots)
- [Features](#features)
- [How It Works](#how-it-works)
- [Why These Data Structures?](#why-these-data-structures)
- [Getting Started](#getting-started)
- [Usage Example](#usage-example)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Limitations and Future Work](#limitations-and-future-work)
- [Group Members](#group-members)

## Screenshots

### Ranked search
<img width="820" alt="Ranked search results with highlighted words" src="https://github.com/user-attachments/assets/3dd8fda4-cd61-47ff-b6e8-936afa1a348b" />

### Autocomplete
<img width="820" alt="Autocomplete suggestions while typing" src="https://github.com/user-attachments/assets/765b893c-021b-47a7-bb20-96534c8bb755" />

### Autocorrect
<img width="820" alt="Did you mean prompt for a misspelled word" src="https://github.com/user-attachments/assets/3ef13f3c-0991-4f2b-acdd-c2d48de41652" />

## Features

- **Ranked search** for single-word and multi-word queries
- **Live autocomplete**: up to 5 suggestions for the word you are typing, ordered by how often each word appears. Pick one with the mouse, or with the Down arrow and Enter keys
- **Autocorrect** ("Did you mean?"): a clickable prompt that re-runs the search with the corrected query
- **Result snippets** with the matching words highlighted
- **Click a result title** to read the full document
- **Friendly handling** of empty input, symbols-only input, and searches with no results

## How It Works

```text
        User types a query
               │
   ┌───────────┼─────────────────┐
   ▼           ▼                 ▼
 Trie       Autocorrect      Inverted Index
(suggest    (Did you mean?)  + TF-IDF ranking
 words)                      (ranked results)
   └───────────┬─────────────────┘
               ▼
       Results shown in the GUI
```

`main.py` loads the 30 documents once, builds the inverted index and the Trie, and opens the window. While you type, the GUI asks the Trie for suggestions. When you press **Search**, it checks the spelling and asks the index for ranked results.

| Feature | Algorithm / Data Structure | File |
| :-- | :-- | :-- |
| Search | Inverted index (hash map: word → documents) | [`index.py`](index.py) |
| Ranking | TF-IDF scoring | [`index.py`](index.py) |
| Autocomplete | Trie (prefix tree) | [`trie.py`](trie.py) |
| Autocorrect | Levenshtein edit distance (dynamic programming) | [`autocorrect.py`](autocorrect.py) |
| Interface | Tkinter GUI | [`gui.py`](gui.py) |

> [!IMPORTANT]
> No external search or spellcheck libraries are used. Only Python's standard library.

## Why These Data Structures?

| Structure | Why we chose it | Time complexity |
| :-- | :-- | :-- |
| **Inverted index** (hash map) | Looks up which documents contain a word without reading the other files | Build: O(W) · Lookup: O(1) average |
| **TF-IDF** | Ranks rare, meaningful words above common ones like "the", and does not favor long documents | Whole search: O(k × m + m log m) |
| **Trie** | Finds every word with a given prefix on each keystroke. A hash table cannot search by prefix, and scanning a list costs O(V) per keystroke | Find prefix: O(p) · Insert: O(L) |
| **Edit distance** (dynamic programming) | Matches how people mistype: a missing, extra, or wrong letter. Avoids the repeated work of plain recursion | One pair: O(m × n) · One word: O(V × m × n) |

*W = total words, k = query words, m = matching documents, p = prefix length, L = word length, V = vocabulary size, m and n in edit distance = word lengths.*

**TF-IDF formulas used:**

- `TF = (times the word occurs in the document) / (words in the document)`
- `IDF = ln(N / df) + 1`, where N = 30 documents and df = documents containing the word
- `Score = sum of TF × IDF` for every query word, doubled when a document contains **all** the query words

**Autocorrect rules:** a word already in the vocabulary is left alone. Otherwise the closest word within 2 edits is chosen (smallest distance, then most frequent, then alphabetical). Words of 5 letters or fewer allow only 1 edit, so "sql" does not become "so" and "react" does not become "each".

For the full explanations, worked examples, and reasoning, see the [Documentation Paper](docs/DSA_Search_Engine_Documentation_Paper.pdf).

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

| Category | Tests | Examples |
| :-- | :--: | :-- |
| Search and ranking | 5 | `dijkstra`, `binary search`, `cache memory`, `inverted index`, `microcontroller` |
| Autocomplete | 4 | `alg`, `bin`, `net`, `mem` |
| Autocorrect | 7 | `algoritm`, `dijksta`, `binaary`, `microcontroler`, `databse`, `compilor`, `netwrok` |

The GUI was also tested manually. Saved outputs are in [`results/`](results/).

## Project Structure

```text
├── main.py            Starts the GUI
├── gui.py             Search bar, suggestions, "Did you mean?", results
├── index.py           Inverted index, TF-IDF ranking, snippets
├── trie.py            Autocomplete
├── autocorrect.py     Edit distance and spelling correction
├── test_cases.py      Checks results against the standard test cases
├── dataset/docs/      The 30 shared documents (unmodified)
├── docs/              Documentation Paper (PDF)
└── results/           Saved test and top-3 result outputs
```

## Limitations and Future Work

- No stemming, so "network" and "networks" are treated as different words
- Only one corrected query is offered
- Swapped letters count as two edits, so some typos in short words may not be corrected
- Only the 30 provided documents are searched

Possible improvements: stemming, several correction suggestions, treating swapped letters as a single edit, a BK-tree for faster autocorrect, and support for more documents.

## Group Members

**BSCpE 2-4**

| Member | Role | Files |
| :-- | :-- | :-- |
| Tatlonghari, Jan Druelle P. | Indexing and Ranking Lead | `index.py` |
| Mejia, Aayel Dimakuta | Autocomplete and Autocorrect Lead | `trie.py`, `autocorrect.py` |
| San Luis, Ghani Regina Gold Bernal | GUI Developer; Documentation and Testing Lead | `gui.py`, `main.py`, `README.md` |

## License

Created for academic purposes as a course requirement. The documents in `dataset/docs/` are provided by the course instructor.
