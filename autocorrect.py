"""autocorrect.py - Member 2: Autocorrect using Levenshtein edit distance."""


def edit_distance(a, b):
    """Minimum number of insertions, deletions, or substitutions to turn a into b
    (dynamic programming)."""
    rows, cols = len(a) + 1, len(b) + 1
    dp = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        dp[i][0] = i
    for j in range(cols):
        dp[0][j] = j
    for i in range(1, rows):
        for j in range(1, cols):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1,         # delete
                           dp[i][j - 1] + 1,         # insert
                           dp[i - 1][j - 1] + cost)  # substitute
    return dp[-1][-1]


def correct(word, word_freq, max_dist=2):
    """Return (best_word, distance), or None if the word is already correct
    or nothing is close enough. word_freq is {word: count}."""
    word = word.lower()
    if word in word_freq:
        return None
    # short words allow only 1 edit, otherwise unrelated words look "close"
    # (e.g. "sql" -> "so", "react" -> "each")
    if len(word) <= 5:
        max_dist = min(max_dist, 1)
    best = None
    for candidate, freq in word_freq.items():
        if abs(len(candidate) - len(word)) > max_dist:
            continue
        d = edit_distance(word, candidate)
        if d > max_dist:
            continue
        # smaller distance wins; ties go to the more frequent word
        key = (d, -freq, candidate)
        if best is None or key < best[0]:
            best = (key, candidate, d)
    return (best[1], best[2]) if best else None