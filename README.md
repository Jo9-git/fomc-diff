# FOMC Statement Diff

Tracks exactly what changes between consecutive FOMC post-meeting statements,
comparing a set-difference baseline with a longest-common-subsequence (LCS) word diff.

## Setup

```bash
pip install -r requirements.txt
python fetch_statements.py
```

`fetch_statements.py` downloads the statements linked from the
[FOMC meeting calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)
and saves them to `data/statements.json`.
