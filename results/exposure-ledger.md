# Exposure ledger

Which seeds and outputs were seen, and when, before the protocol was sealed. All dates 2026-12-01.

| When | What ran | Seeds | Targets | Seen |
|---|---|---|---|---|
| Before BASELINE_FIDELITY.md was written | Debugging smoke test of src/ksubset.py | 1234 (a paper seed) | abs | All 7 estimators' metrics at 2,000 and then 10,000 samples, plus the SIMPLE closed-form bias. This run is not the baseline. |
| Before BASELINE_FIDELITY.md was written | Unit tests in tests/ (temporary directories, deleted by pytest) | 1, 2, 3, 5, 7, 11 | abs and normal | Pass or fail only; no metric values were printed. |
| After BASELINE_FIDELITY.md was written | Baseline, results/baseline | 1234, 1067, 9198, 9453, 6240, 7044, 1755, 7898, 3131, 1277 | abs | Full metrics. |
| After the baseline | Development check, results/devcheck | 501 to 510 | abs and normal | Full metrics and the paired difference. |

The evaluation cohort (seeds 2001 onward, see PROTOCOL.md) has not been drawn or run.

Update, 2026-12-01 23:12: after the seal, the extension ran on seeds 2001 to 2021 with both targets (42 rows) into results/extension, with receipt results/receipts/extension.json.gz. The runner refuses to start when results/extension already exists, so this is the first run written there.
