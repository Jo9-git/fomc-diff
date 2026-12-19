# FOMC Statement Diff

Tracks exactly what changes between consecutive FOMC post-meeting statements,
comparing a set-difference baseline with a longest-common-subsequence (LCS) word diff.

## Setup

```bash
pip install -r requirements.txt
python3 fetch_statements.py
```
