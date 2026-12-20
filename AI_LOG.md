# AI Log

## 2026-12-07 / 12-08
- Asked: Claude to write a script that downloads FOMC statements.
- Kept: the scraping logic and the Statement class.
- Changed: after running it, I found garbled dashes and header lines mixed into the text; asked Claude to fix the encoding and filter the headers.

## 2026-12-18
- Asked: Claude to explain the LCS algorithm.
- Kept: the dynamic-programming approach and the (op, word) output format.
- Changed: fixed my own bugs that Claude pointed out (off-by-one in range, missing i/j updates, `op == "equal" or "delete"` always being true).

## 2026-12-18 (continued)
- Asked: Claude to explain how to build StatementArchive and the three interaction modes; I wrote the code.
- Changed: found and fixed a data problem with Claude's help: the 2025-08-22 page was not a post-meeting statement, so I added a filter in fetch_statements.py. Also checked that the June 2026 statements are really shorter (format change), not cut off.

## 2026-12-19
- Asked: Claude to generate test_archive.py, cli.py, and a first draft of SPEC.md.
- Kept: the tests, the menu structure, and the SPEC sections.
- Checked: ran pytest (15 passed), ran every menu option, and read SPEC.md against the code.
- Changed: added the set-difference result to the CLI's compare mode; simplified the phrase-tracking output to show only the first use, the last use, and the meeting where the phrase appears; added a test showing that the set difference misses repeated words; added my motivation and a real example where the set difference misses "raise" in SPEC.md.