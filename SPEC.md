# SPEC: FOMC Statement Diff

## 1. What the system claims to do

**Why I built this.** As an applied economics student, I often hear that markets react to small wording changes in the Federal Reserve's FOMC statements. Reading two statements side by side, I found it surprisingly hard to spot what had actually changed.

 After every meeting, the Federal Open Market Committee (FOMC) releases a short policy
statement. Consecutive statements share most of their wording, so the few words that change are easy to miss. This system shows exactly which words changed.

- **Input:** the FOMC post-meeting statements from 2021 onward (48 statements,
  2021-01-27 to 2026-12-09), downloaded from the Federal Reserve website and stored in
  `data/statements.json`.
- **Output:** through a command-line menu (`cli.py`), the user can
  1. **compare two meetings:** a word-level diff that marks every removed word `[-like this-]`
     and every added word `{+like this+}`; it also shows what the set-difference baseline reports,
     so the user can compare the two methods side by side.
  2. **track a phrase:** for every meeting, whether the statement contains a phrase
     such as "ample reserves";
  3. **rank meetings by change:** meetings ordered by how many words changed from the
     previous statement.

## 2. Data contract

**Source.** The FOMC meeting calendar,
<https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm>, which covers 2021 onward.
`fetch_statements.py` collects every link of the form
`/newsevents/pressreleases/monetaryYYYYMMDDa.htm`, downloads each page, and saves
`release_date`, `url` and `text` for each statement.

**Fields used.** `release_date` (from the URL), `url`, and `text` (the statement body).

**Cleaning.**
- Pages are decoded as UTF-8 (otherwise dashes become garbled characters).
- Only `<p>` paragraphs are kept. Header lines are dropped: the date line,
  "For release at …", and "The Federal Open Market Committee approved the following
  statement …". Reading stops at "For media inquiries", "Implementation Note" or
  "Last Update".
- A page is kept only if its text contains "target range for the federal funds rate".
  Every post-meeting statement announces this range. This removes other press releases
  that share the same URL pattern, such as the 2025-08-22 update to the Statement on
  Longer-Run Goals.

**Normalization before comparing** (`diff.normalize`): lowercase; replace every character
that is not a letter, digit, `/` or `-` with a space; split on whitespace. `/` and `-` are
kept so a rate such as "3-3/4" stays one word. Normalized statements are 116 to 624 words
long (average 353).

**Assumptions.**
- One statement per release date (`StatementArchive` raises `ValueError` otherwise).
- The calendar page lists every statement from 2021 on. Earlier statements are not included.
- Statement format is not constant. From June 2026 the FOMC uses a much shorter format, and
  the vote count moved from a closing "Voting for…" paragraph into the first line, which the
  cleaning step drops. So for 2026-06-17 onward, vote counts are not part of the text.

## 3. DS&A decision

**Chosen:** a word-level diff based on the **longest common subsequence (LCS)**, computed
with a dynamic-programming table (`diff.lcs_table`) and traced back into a list of
`("equal" | "delete" | "insert", word)` operations (`diff.word_diff`).

**Alternative considered:** a **set difference** (`diff.set_diff`): the words found only in
the old statement and the words found only in the new one.

**Why the choice matters for correctness.** The set difference ignores order and repeated
words. In an FOMC statement, order carries meaning. Example:

- old: "inflation remains elevated and growth has slowed"
- new: "growth remains elevated and inflation has slowed"

The set difference reports **no change**, because both sentences use the same words. The LCS
diff reports that "inflation" and "growth" swapped places, which reverses the meaning.

**A real example (2026-10-28 → 2026-12-09).**
The opening sentence changed from "decided to maintain the target range" to "decided to raise the target range" in the December statement. LCS diff marks `[-maintain-]` `{+raise+}`; set difference lists only `4-1/4` and `today` as new words; "raise" is missing. The reason is that "raise" already appeared in the October statement, in the sentence about the two members who dissented, the set difference treats it as unchanged, so the baseline misses the most important change in the statement: a rate increase. Both failure cases of the set difference are checked in the tests: `test_set_diff_misses_swapped_words_but_lcs_finds_them` and `test_set_diff_misses_repeated_words_but_lcs_finds_them`.

**Why the choice matters for cost.** LCS is more expensive, but statements are short.

| Operation | LCS approach | Set-difference approach |
|---|---|---|
| Normalize one statement (L characters) | O(L) | O(L) |
| Diff two statements of n and m words | O(n·m) time and space | O(n + m) |
| Rebuild both statements from a diff (`apply_diff`) | O(n + m) | not possible |
| `rank_by_change` over N statements of about W words | O(N·W²) | O(N·W) |

Other archive operations: `get` is O(1) (dictionary by date); `previous` is O(N)
(`list.index`); `phrase_timeline` with a phrase of k words is O(N·W·k).

**Measured** (one run of `python3` on a laptop, 48 statements): one diff of the longest statement (624 words)
takes about 0.04 s; `rank_by_change` over all 47 consecutive pairs takes about 0.7 s;
the set difference over all 47 pairs takes about 0.004 s. LCS is roughly 150 times slower
but still fast enough for an interactive tool at this scale. The table needs n·m cells, so
for documents of tens of thousands of words (for example, meeting minutes) memory and time
would become the bottleneck. 

## 4. Falsification line

If, for any pair of statements, applying the diff does not rebuild both normalized
statements exactly, or the number of `equal` words in the diff is smaller than the LCS
length from `lcs_table`, the diff contract is broken.

This is checked by `test_diff.py::test_diff_reconstructs_both_statements`,
`test_diff.py::test_diff_is_minimal`, and, on all 47 consecutive real pairs,
`test_archive.py::test_diff_on_every_real_statement_pair`. The minimality check matters:
a broken diff that marks every old word `delete` and every new word `insert` would still
rebuild both statements, and only the minimality check catches it.

## 5. What the system does not guarantee

- **Word changes are not policy changes.** `rank_by_change` counts changed words. A format
  redesign, such as June 2026, shows up as a large change even if the policy message is similar.
- **A diff is one minimal diff, not the only one.** When several diffs have the same LCS
  length, the system returns one of them, so the exact grouping of deleted and inserted words
  may differ from how a person would describe the edit.
- **Punctuation and capitalization are ignored** by normalization, so a change that only
  moves a comma is not reported.
- **Coverage starts in 2021**, because only the current calendar page is scraped.
