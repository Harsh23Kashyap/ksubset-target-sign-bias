# scripts

- `launch.py <mode>` runs `run.py` for one mode as a single call and keeps its receipt at results/receipts/<mode>.json.gz. Modes: `baseline` (the 10 seeds of the released plotting cell, code's target), `devcheck` (seeds 501 to 510, both targets) or `extension` (the sealed cohort, seeds 2001 to 2021, both targets). The extension checks the seal first and will not overwrite an existing results/extension.
- `run.py` writes metrics.json and progress.jsonl for the chosen mode.
- `analyze.py <mode>` applies the decision rules in PROTOCOL.md and writes analysis.json.
- `secondary_paired.py` computes the paired differences for the other 5 estimators (AMENDMENT-1.md). It is not sealed and was written after the primary result was seen.

`run.py`, `analyze.py` and `launch.py` are sealed in results/freeze.json. `run.py` and `analyze.py` import `prt.integrity` from the toolkit at ../../toolkit, or from the path in PRT_TOOLKIT.
