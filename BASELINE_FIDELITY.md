# Baseline fidelity: SIMPLE Figure 1 (synthetic bias and variance)

Written on 2026-12-01 before the baseline run. Reported, Ours and Tolerance were not edited after the run; Verdict was added after it.

## Reported

- Source: Ahmed, Zeng, Niepert, Van den Broeck, ICLR 2023, arXiv 2210.01941v2, Section 5.1 and Figure 1 (left: bias and variance; right: mean cosine distance of one-sample gradients to the exact gradient). Setting: n = 10, k = 5, loss ||z - b||^2, 10,000 one-sample gradients per estimator, 10 seeds in the released plotting cell.
- The paper prints no numbers for Figure 1. These are readings off the rendered image, good to about 0.01 to 0.02 on the left axis:

| Estimator | Bias | Variance | Mean distance |
|---|---|---|---|
| SoftSub | about 0.08 | about 0.03 | about 0.27 |
| IMLE | about 0.46 | about 0.03 | about 0.58 |
| SFE | about 0.005 | about 0.13 | about 1.00 |
| SIMPLE-F | about 0.29 | about 0.075 | about 0.68 |
| SIMPLE-B | about 0.375 | about 0.007 | about 0.42 |
| SIMPLE | about 0.035 | about 0.013 | about 0.25 |

- The authors release no gradient files, logs or numeric outputs for this figure (the notebook's compute cell has no saved output), so this baseline is a fresh run, not a released-output replay.

## Ours

- Fresh implementation in src/ksubset.py, written from the paper's text. The released notebook stays in private/ under its noncommercial license.
- Same: n, k, loss, sample count, the 10 seeds, theta and b drawn from numpy RandomState(seed) in the released order (theta, then |randn| for b), lambda 2.5 for IMLE, SIMPLE-F and SIMPLE-B, sum-of-gamma noise with kappa 5 and 10 terms, SoftSub temperature 2 on log sigmoid(theta).
- Different:
  - float64 instead of float32.
  - Vectorized sampling with torch.Generator and numpy streams seeded per estimator, so the Monte Carlo draws differ from the notebook's even where theta and b are identical.
  - SIMPLE uses the Jacobian of the Algorithm 1 marginals (computed once per theta) times the loss gradient. That is the same linear map as the notebook's per-sample JVP.
  - SIMPLE-B takes the marginals of the perturbed logits by enumerating the 252 states. A unit test checks that enumeration and the Algorithm 1 recurrence agree to 1e-12.
  - Exact sampling enumerates the 252 states, as the notebook does. Algorithm 2 is not used.
- Slice: the paper's 10 seeds with the code's target b = |N(0, I)|. These seeds are outside the development slice and the evaluation cohort.

## Tolerance

Fixed before the run, on the 10-seed means:
- T1. Every bias and mean-distance value within 0.10 absolute of the reading above, and every variance within 0.03.
- T2. Orderings that must hold: O1 SIMPLE has the lowest bias of the 5 biased estimators (SoftSub, IMLE, SIMPLE-F, SIMPLE-B, SIMPLE); O2 SFE has the highest variance; O3 SIMPLE's variance is below SoftSub, IMLE, SFE and SIMPLE-F; O5 SIMPLE-F's bias is below IMLE's; O6 SIMPLE-B's variance is below IMLE's.
- O4 (SIMPLE has the lowest mean distance) is reported but not required. The readings put SIMPLE at 0.25 and SoftSub at 0.27, a gap inside the reading error.
- Within tolerance means T1 and T2 both hold. Otherwise the discrepancy is recorded here and the extension design is revisited before the seal.

## Verdict

Filled after the run, below.

Run on 2026-12-01: results/baseline/metrics.json, receipt results/receipts/baseline.json.gz (7.2 s wall time, return code 0), analysis results/baseline/analysis.json. Evidence label: actual local execution. The first analysis attempt failed on a JSON type error before writing a complete file; it is kept as results/baseline/analysis-attempt-1-failed.json and .log, and the fix was a bool cast in scripts/analyze.py.

10-seed means, ours against the reading:

| Estimator | Bias | Variance | Mean distance |
|---|---|---|---|
| SoftSub | 0.083 (about 0.08) | 0.031 (about 0.03) | 0.271 (about 0.27) |
| IMLE | 0.460 (about 0.46) | 0.031 (about 0.03) | 0.579 (about 0.58) |
| SFE | 0.006 (about 0.005) | 0.131 (about 0.13) | 0.998 (about 1.00) |
| SIMPLE-F | 0.293 (about 0.29) | 0.076 (about 0.075) | 0.681 (about 0.68) |
| SIMPLE-B | 0.373 (about 0.375) | 0.006 (about 0.007) | 0.417 (about 0.42) |
| SIMPLE | 0.037 (about 0.035) | 0.012 (about 0.013) | 0.247 (about 0.25) |

- T1 holds: the largest gap is 0.003 on bias, 0.0014 on variance and 0.003 on mean distance, against limits of 0.10, 0.03 and 0.10.
- T2 holds: O1, O2, O3, O5 and O6 are all true. O4 is also true (SIMPLE 0.247, SoftSub 0.271).
- Verdict: within tolerance. The fresh pipeline reproduces the Figure 1 ordering and values on the paper's 10 seeds.
- Extra check, not in the tolerance: SIMPLE's closed-form bias 1 - cos(-J b, J (mu - b)) matches the measured 10,000-sample bias within 0.0023 on all 10 of 10 seeds.
