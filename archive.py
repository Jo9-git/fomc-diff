import json
from datetime import date

from fetch_statements import Statement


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


if __name__ == "__main__":
    archive = StatementArchive.from_json("data/statements.json")
    print(len(archive.statements))                    # 48
    latest = archive.statements[-1]
    print(latest.release_date)                        # 2026-10-28
    print(archive.previous(latest.release_date).release_date)   # 2026-09-16
    print(archive.previous(archive.statements[0].release_date)) # None