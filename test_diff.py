"""Tests for diff.py: normalization, the set-difference baseline, and the LCS diff."""

from diff import normalize, set_diff, lcs_table, word_diff, apply_diff


def test_normalize_keeps_rate_ranges_as_one_word():
    assert normalize("Rate at 3-3/4 to 4 Percent.") == ["rate", "at", "3-3/4", "to", "4", "percent"]


def test_set_diff_misses_swapped_words_but_lcs_finds_them():
    old = "inflation remains elevated and growth has slowed"
    new = "growth remains elevated and inflation has slowed"
    assert set_diff(old, new) == (set(), set())
    changed = [pair for pair in word_diff(old, new) if pair[0] != "equal"]
    assert len(changed) > 0


def test_lcs_table_length():
    assert lcs_table(["rates", "rise", "slowly"], ["rates", "fall", "slowly"])[-1][-1] == 2


def test_diff_reconstructs_both_statements():
    old = "inflation remains elevated and growth has slowed"
    new = "growth remains elevated and inflation has slowed"
    assert apply_diff(word_diff(old, new)) == (normalize(old), normalize(new))


def test_diff_is_minimal():
    old = "inflation remains elevated and growth has slowed"
    new = "growth remains elevated and inflation has slowed"
    old_words = normalize(old)
    new_words = normalize(new)
    ops = word_diff(old, new)
    equal_count = sum(1 for op, word in ops if op == "equal")
    assert equal_count == lcs_table(old_words, new_words)[-1][-1]


def test_identical_statements_have_no_changes():
    text = "The Committee decided to maintain the target range"
    ops = word_diff(text, text)
    assert all(op == "equal" for op, word in ops)


def test_empty_old_statement_is_all_inserts():
    assert word_diff("", "rates rose") == [("insert", "rates"), ("insert", "rose")]


def test_set_diff_misses_repeated_words_but_lcs_finds_them():
    old = "rates rise rates rise"
    new = "rates rise"
    assert set_diff(old, new) == (set(), set())
    assert sum(1 for op, word in word_diff(old, new) if op == "delete") == 2