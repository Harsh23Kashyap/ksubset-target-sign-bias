# Amendment 1: paired differences for the other five estimators

Written on 2026-12-01, after the sealed extension run and after its primary result was seen.

## What was missing

Under Secondary measures, PROTOCOL.md promises "the same paired difference for the other 5 estimators, reported without a decision". The sealed scripts/analyze.py computes the paired difference for SIMPLE only, so results/extension/analysis.json does not contain it.

## What was added

scripts/secondary_paired.py is new and not sealed. It reads results/extension/metrics.json without changing it and writes results/extension-secondary/paired.json. For SoftSub, IMLE, SFE, SIMPLE-F and SIMPLE-B it gives, per seed, the bias with the abs target minus the bias with the normal target, plus the mean, the standard deviation and the number of seeds out of 21 where the difference is above 0. No decision rule is applied.

Command: `cd . && environment/.venv/bin/python scripts/secondary_paired.py`

## What did not change

No sealed file was edited, and `python3 -m prt check-seal` printed PASS before the run. The primary endpoint, its decision and every file in results/extension are as the sealed scripts wrote them. Because the script was written after the primary result was known, its numbers are descriptive only.
