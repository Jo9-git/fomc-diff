# AI Log

## 2026-12-07 / 12-08
- Asked: Claude to write a script that downloads FOMC statements.
- Kept: the scraping logic and the Statement class.
- Changed: after running it, I found garbled dashes and header lines mixed into the text; asked Claude to fix the encoding and filter the headers.

## 2026-12-18
- Asked: Claude to explain the LCS algorithm and give pseudocode; I wrote the code myself.
- Kept: the dynamic-programming approach and the (op, word) output format.
- Changed: fixed my own bugs that Claude pointed out (off-by-one in range, missing i/j updates, `op == "equal" or "delete"` always being true).