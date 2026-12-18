import json
from diff import normalize, word_diff
from datetime import date

from fetch_statements import Statement

def _contain_phrase(words, target) -> bool:
    k = len(target)
    for i in range(len(words) - k + 1):
        if words[i : i + k] == target:
            return True
    return False


class StatementArchive:
    """A collection of FOMC statements.

    Invariants:
        - self.statements is sorted by release_date, oldest first.
        - No two statements share a release_date.
        - self.by_date maps each release_date to its Statement.
    """

    def __init__(self, statements: list[Statement]) -> None:
        self.statements = sorted(statements, key=lambda s: s.release_date)
        self.by_date = {}
        for s in self.statements:
            if s.release_date in self.by_date:
                raise ValueError("Violate the rule that dates are nonredundant.")
            self.by_date[s.release_date] = s


    @classmethod
    def from_json(cls, path: str) -> "StatementArchive":
        """Load statements saved by fetch_statements.py."""
        with open(path) as f:
            items = json.load(f)
        statements = []
        for d in items:
            release_date = date.fromisoformat(d["release_date"])
            statements.append(Statement(release_date, d["url"], d["text"]))
        return cls(statements)


    def get(self, release_date: date) -> Statement | None:
        """Return the statement released on this date, or None."""
        return self.by_date.get(release_date)


    def previous(self, release_date: date) -> Statement | None:
        """Return the statement just before this date, or None if it is the first."""
        current = self.get(release_date)
        if current is None:
            return None
        index = self.statements.index(current)
        if index == 0:
             return None
        return self.statements[index - 1]


    def compare(self, old_date: date, new_date: date) -> list[tuple[str, str]]:
        """LCS word diff between the statements released on two dates.

        Raises ValueError if either date has no statement.
        """
        old = self.get(old_date)
        new = self.get(new_date)
        if old is None or new is None:
            raise ValueError(f"No statement on {old_date} or {new_date}")
        return word_diff(old.text, new.text)
            

    def phrase_timeline(self, phrase: str) -> list[tuple[date, bool]]:
        """For every statement, oldest first, whether it contains the phrase.

        The phrase is normalized the same way as statements and must appear
        as consecutive words. Raises ValueError for an empty phrase.
        """
        target = normalize(phrase)
        if not target:
            raise ValueError("Phrase is empty after normalization")
        result = []
        for s in self.statements:
            words = normalize(s.text)
            found = _contain_phrase(words, target)
            result.append((s.release_date, found))
        return result


    def rank_by_change(self) -> list[tuple[date, int]]:
        """Rank meetings by how many words changed from the previous statement.

        Returns (release_date, changed_word_count), most changed first.
        The first statement has no previous one, so it is not ranked.
        """
        result = []
        for i in range(1, len(self.statements)):
            prev = self.statements[i - 1]
            cur = self.statements[i]
            ops = word_diff(prev.text, cur.text)
            change = sum(1 for op, word in ops if op != "equal")
            result.append((cur.release_date, change))
        return sorted(result, key=lambda pair: pair[1], reverse=True)


if __name__ == "__main__":
    archive = StatementArchive.from_json("data/statements.json")
    print(len(archive.statements))                    # 48
    latest = archive.statements[-1]
    print(latest.release_date)                        # 2026-10-28
    print(archive.previous(latest.release_date).release_date)   # 2026-09-16
    print(archive.previous(archive.statements[0].release_date)) # None

    from datetime import date as d
    ops = archive.compare(d(2026, 9, 16), d(2026, 10, 28))
    print([pair for pair in ops if pair[0] != "equal"][:10])   # 前 10 个改动

    for when, found in archive.phrase_timeline("ample reserves")[-6:]:
        print(when, found)

    print(archive.rank_by_change()[:5])                        # 改动最大的 5 次会议