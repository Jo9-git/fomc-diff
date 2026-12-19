"""Tests for archive.py: StatementArchive invariants and the three interaction modes."""

import json
from datetime import date

import pytest

from archive import StatementArchive
from diff import apply_diff, lcs_table, normalize, word_diff
from fetch_statements import Statement


def make_statements():
    """Three tiny statements, deliberately out of date order."""
    return [
        Statement(date(2024, 3, 20), "u2", "Rates stay put. Reserves are ample."),
        Statement(date(2024, 1, 31), "u1", "Rates stay put."),
        Statement(date(2024, 5, 1), "u3", "Rates rise. We maintain ample reserves."),
    ]

def test_statements_are_sorted_by_date():
    archive = StatementArchive(make_statements())
    assert [s.release_date for s in archive.statements] == [date(2024, 1, 31), date(2024, 3, 20), date(2024, 5, 1)]

def test_duplicate_dates_raise():
    same_day = date(2024, 1, 31)
    with pytest.raises(ValueError):
        StatementArchive([
            Statement(same_day, "a", "Rates stay put."),
            Statement(same_day, "b", "Rates rise."),])

def test_previous():
    archive = StatementArchive(make_statements())
    assert archive.previous(date(2024, 1, 31)) is None
    assert archive.previous(date(2024, 3, 20)).release_date == date(2024, 1, 31)
    assert archive.previous(date(2000, 1, 1)) is None

def test_phrase_timeline_needs_consecutive_words():
    archive = StatementArchive(make_statements())
    assert archive.phrase_timeline("ample reserves") == [
        (date(2024, 1, 31), False),
        (date(2024, 3, 20), False),
        (date(2024, 5, 1), True),
    ]

def test_empty_phrase_and_unknown_date_raise():
    archive = StatementArchive(make_statements())
    with pytest.raises(ValueError):
        archive.phrase_timeline("!!!")
    with pytest.raises(ValueError):
        archive.compare(date(2000, 1, 1), date(2024, 1, 31))

def test_rank_by_change_orders_most_changed_first():
    archive = StatementArchive(make_statements())
    ranking = archive.rank_by_change()
    # The first statement has no predecessor, so only two meetings are ranked.
    assert [when for when, _ in ranking] == [date(2024, 5, 1), date(2024, 3, 20)]
    counts = [count for _, count in ranking]
    assert counts == sorted(counts, reverse=True)


def test_diff_on_every_real_statement_pair():
    """The LCS diff is correct and minimal on all consecutive real statements."""
    archive = StatementArchive.from_json("data/statements.json")
    assert len(archive.statements) > 1
    for i in range(1, len(archive.statements)):
        old = archive.statements[i - 1].text
        new = archive.statements[i].text
        ops = word_diff(old, new)
        assert apply_diff(ops) == (normalize(old), normalize(new))
        equal_count = sum(1 for op, word in ops if op == "equal")
        assert equal_count == lcs_table(normalize(old), normalize(new))[-1][-1]