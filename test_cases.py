"""test_cases.py - Checks the search engine against the prof's STANDARD_TEST_CASES.md.

Run with:  python test_cases.py
"""
import sys
from pathlib import Path

from autocorrect import correct
from index import SearchIndex
from trie import Trie

DOCS_FOLDER = Path(__file__).parent / "dataset" / "docs"

# query -> (expected #1 document, other documents that should be near the top)
SEARCH_CASES = {
    "dijkstra": ("doc10_dijkstra_shortest_path.txt",
                 ["doc24_routing_protocols.txt", "doc06_heaps_priority_queues.txt"]),
    "binary search": ("doc08_binary_search_algorithm.txt",
                      ["doc04_binary_search_trees.txt", "doc09_graph_traversal_bfs_dfs.txt"]),
    "cache memory": ("doc15_cache_memory_hierarchy.txt",
                     ["doc20_virtual_memory_paging.txt", "doc14_cpu_architecture_pipelining.txt"]),
    "inverted index": ("doc28_search_engines_inverted_index.txt",
                       ["doc03_hash_tables.txt", "doc27_relational_databases_sql.txt"]),
    "microcontroller": ("doc13_microcontrollers_and_arduino.txt",
                        ["doc17_fpga_and_verilog.txt"]),
}

AUTOCOMPLETE_CASES = {
    "alg": ["algorithms", "algorithm", "algebra"],
    "bin": ["binary"],
    "net": ["network", "networks", "networking"],
    "mem": ["memory", "memoization"],
}

AUTOCORRECT_CASES = {
    "algoritm": "algorithm",
    "dijksta": "dijkstra",
    "binaary": "binary",
    "microcontroler": "microcontroller",
    "databse": "database",
    "compilor": "compiler",
    "netwrok": "network",
}

TOP_N = 5  # "other expected matches" must appear within the top N results


def report(passed: bool, label: str, detail: str) -> bool:
    """Print one PASS/FAIL line and return the result."""
    print(f"  [{'PASS' if passed else 'FAIL'}] {label}: {detail}")
    return passed


def test_search(index: SearchIndex) -> list[bool]:
    print("SEARCH & RANKING")
    results = []
    for query, (top, others) in SEARCH_CASES.items():
        ranked = [doc for doc, _score, _snippet in index.search(query)]
        top_ok = bool(ranked) and ranked[0] == top
        others_ok = all(doc in ranked[:TOP_N] for doc in others)
        results.append(report(top_ok and others_ok, query,
                              f"top = {ranked[0][:6] if ranked else None}, "
                              f"expected {top[:6]}"))
    return results


def test_autocomplete(trie: Trie) -> list[bool]:
    print("AUTOCOMPLETE")
    results = []
    for prefix, expected in AUTOCOMPLETE_CASES.items():
        got = trie.suggest(prefix, limit=len(expected))
        results.append(report(got == expected, prefix, str(got)))
    return results


def test_autocorrect(word_freq: dict[str, int]) -> list[bool]:
    print("AUTOCORRECT")
    results = []
    for typo, expected in AUTOCORRECT_CASES.items():
        match = correct(typo, word_freq)
        got = match[0] if match else None
        distance = match[1] if match else "-"
        results.append(report(got == expected, typo,
                              f"{got} (edit distance {distance})"))
    return results


def main() -> int:
    index = SearchIndex(str(DOCS_FOLDER))
    trie = Trie()
    for word, freq in index.word_freq.items():
        trie.insert(word, freq)

    results = (test_search(index)
               + test_autocomplete(trie)
               + test_autocorrect(index.word_freq))

    print(f"\n{sum(results)}/{len(results)} tests passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
