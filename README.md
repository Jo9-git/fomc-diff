# FOMC Statement Diff

Tracks exactly what changes between consecutive FOMC post-meeting statements,
comparing a set-difference baseline with a longest-common-subsequence (LCS) word diff.

## Setup

```bash
pip install -r requirements.txt
python3 fetch_statements.py
```

`fetch_statements.py` downloads the statements linked from the
[FOMC meeting calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)
and saves them to `data/statements.json`.

## Run the tests

```bash
pytest
```

## Start the interface

```bash
python3 cli.py
```

The menu offers three ways to explore the data: compare two meetings (LCS word diff),
track a phrase across meetings, and rank meetings by how much the statement changed.

`data/statements.json` is already included, so fetching is optional.
See `SPEC.md` for the design and `AI_LOG.md` for how AI tools were used.
