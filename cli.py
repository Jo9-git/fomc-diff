"""Command-line interface for exploring FOMC statement changes.

Run: python3 cli.py
"""

from datetime import date

from archive import StatementArchive

from diff import set_diff

DATA_PATH = "data/statements.json"


def render_diff(ops: list[tuple[str, str]]) -> str:
    """Show a word diff as one line of text: [-deleted-] and {+inserted+}."""
    parts = []
    for op, word in ops:
        if op == "equal":
            parts.append(word)
        elif op == "delete":
            parts.append(f"[-{word}-]")
        else:
            parts.append(f"{{+{word}+}}")
    return " ".join(parts)


def ask_date(prompt: str) -> date | None:
    """Read a YYYY-MM-DD date from the user; return None if it is not valid."""
    raw = input(prompt).strip()
    try:
        return date.fromisoformat(raw)
    except ValueError:
        print(f"  '{raw}' is not a date in YYYY-MM-DD form.")
        return None


def show_dates(archive: StatementArchive) -> None:
    """List every meeting date in the archive."""
    for s in archive.statements:
        print(" ", s.release_date)


def compare_meetings(archive: StatementArchive) -> None:
    """Mode 1: LCS diff between two meetings."""
    old_date = ask_date("Older meeting date (YYYY-MM-DD): ")
    new_date = ask_date("Newer meeting date (YYYY-MM-DD): ")
    if old_date is None or new_date is None:
        return
    try:
        ops = archive.compare(old_date, new_date)
    except ValueError as error:
        print(" ", error, "- choose option 4 to list the dates.")
        return
    changed = sum(1 for op, word in ops if op != "equal")
    print(f"\n{changed} words changed. [-removed-] {{+added+}}\n")
    print(render_diff(ops))
    old_text = archive.get(old_date).text
    new_text = archive.get(new_date).text
    removed, added = set_diff(old_text, new_text)
    print()
    print("Set-difference baseline (ignores word order and repeats):")
    print("  only in old: " + (", ".join(sorted(removed)) or "(none)"))
    print("  only in new: " + (", ".join(sorted(added)) or "(none)"))


def phrase_history(archive: StatementArchive) -> None:
    """Mode 2: which meetings used a phrase."""
    phrase = input("Phrase to track (e.g. ample reserves): ")
    try:
        timeline = archive.phrase_timeline(phrase)
    except ValueError as error:
        print(" ", error)
        return
    used = [when for when, found in timeline if found]
    print(f"\n'{phrase}' appears in {len(used)} of {len(timeline)} statements.")
    if not used:
        print(f"'{phrase}' does not appear in any statement.")
        return
    print(f"  First used: {used[0]}")
    print(f"  Last used:  {used[-1]}")
    print("  Meetings:   " + ", ".join(str(d) for d in used))


def biggest_changes(archive: StatementArchive) -> None:
    """Mode 3: meetings ranked by how much the statement changed."""
    print("\nMeetings with the most changed words vs. the previous statement:")
    for rank, (when, count) in enumerate(archive.rank_by_change()[:10], start=1):
        previous = archive.previous(when).release_date
        print(f"  {rank:>2}. {when}  {count:>4} words changed (vs. {previous})")


def main() -> None:
    """Load the archive and run the menu until the user quits."""
    archive = StatementArchive.from_json(DATA_PATH)
    first = archive.statements[0].release_date
    last = archive.statements[-1].release_date
    print(f"Loaded {len(archive.statements)} FOMC statements ({first} to {last}).")

    actions = {
        "1": compare_meetings,
        "2": phrase_history,
        "3": biggest_changes,
        "4": show_dates,
    }
    while True:
        print("\n1) Compare two meetings (LCS word diff)")
        print("2) Track a phrase across meetings")
        print("3) Rank meetings by how much the statement changed")
        print("4) List meeting dates")
        print("q) Quit")
        choice = input("Choose: ").strip().lower()
        if choice == "q":
            break
        action = actions.get(choice)
        if action is None:
            print("  Please choose 1, 2, 3, 4 or q.")
        else:
            action(archive)


if __name__ == "__main__":
    main()