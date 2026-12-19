"""trie.py - Member 2: Autocomplete using a Trie (prefix tree)."""


class TrieNode:
    def __init__(self):
        self.children = {}   # letter -> TrieNode
        self.is_end = False  # True if a word ends here
        self.freq = 0        # how often the word appears in the dataset


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word, freq=1):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_end = True
        node.freq = freq

    def suggest(self, prefix, limit=5):
        """Return up to `limit` words that start with prefix (most frequent first)."""
        prefix = prefix.lower()
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]
        results = []
        self._collect(node, prefix, results)
        results.sort(key=lambda x: (-x[1], x[0]))
        return [w for w, _ in results[:limit]]

    def _collect(self, node, current, results):
        """Depth-first search: gather every word below this node."""
        if node.is_end:
            results.append((current, node.freq))
        for ch, child in node.children.items():
            self._collect(child, current + ch, results)
