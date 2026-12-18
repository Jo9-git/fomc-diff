import re

def normalize(text) -> list[str]:
    """Split a statement into comparable words.

    Rules: lowercase everything; 
    Replace every character that is not a letter, digit, "/" or "-" with a space; 
    split on whitespace. 
    "/" and "-" are kept so rates like "3-3/4" stay one word.
    """
    text = text.lower()
    text = re.sub(r"[^a-z0-9/-]", " ", text)
    return text.split()


def set_diff(old_text, new_text) -> tuple[set, set]:
    """Compare two statements as unordered sets of words.

    return remove, add: words that only appear in old statements, 
    and words that only appear in new statements.

    limitation: it ignores the word order and repetitive words.
    """
    old = set(normalize(old_text))
    new = set(normalize(new_text))
    remove = old - new
    add = new - old
    return remove, add


def lcs_table(old, new) -> list[list[int]]:
    """Create a dynamic-programming table for the longest common subsequence(LCS).
    
    dp[i][j] means length of the LCS of old[:i] and new[:j]
    """
    n = len(old)
    m = len(new)
    dp = [[0] * (m+1) for _ in range(n+1)]

    for i in range(1, n+1):
        for j in range(1, m+1):
            if old[i-1] == new[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    return dp

def word_diff(old_text, new_text) -> list[tuple[str, str]]:
    """Using LCS table to get the word diff of two statements.

    Return a list of (op, word) in reading order.
    op is "equal" (in both), "delete' (only in old) or "insert" (only in new).
    """
    old = normalize(old_text)
    new = normalize(new_text)
    dp = lcs_table(old, new)
    i = len(old)
    j = len(new)
    ops = []

    while i > 0 or j > 0:
        if i > 0 and j > 0 and old[i-1] == new[j-1]:
            ops.append(("equal", old[i-1]))
            i -= 1
            j -= 1
        elif j > 0 and (i == 0 or dp[i][j-1]>= dp[i-1][j]):
            ops.append(("insert", new[j-1]))
            j -= 1
        else:
            ops.append(("delete", old[i-1]))
            i -= 1

    ops.reverse()
    return ops


def apply_diff(ops) -> tuple[list[str], list[str]]:
    """Rebuild both word lists from a diff.

    Return (old, new): "equal" and "delete" words rebuild the old statement;
    "equal" and "insert" words rebuild the new.
    """
    old = []
    new = []
    for op, word in ops:
        if op == "equal" or op == "delete":
            old.append(word)
        if op == "equal" or op == "insert":
            new.append(word)
    return (old, new)


if __name__ == "__main__":
    print(normalize("The Committee decided to maintain the target range at 3-3/4 to 4 percent."))
    
    old = "inflation remains elevated and growth has slowed"
    new = "growth remains elevated and inflation has slowed"
    print(set_diff(old, new))

    table = lcs_table(["rates", "rise", "slowly"], ["rates", "fall", "slowly"])
    for row in table: 
        print(row)

    print(word_diff("rates rise slowly", "rates fall slowly"))
    print(word_diff(old, new))

    ops = word_diff(old, new)
    print(apply_diff(ops) == (normalize(old), normalize(new)))   