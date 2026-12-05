# Protocol: does SIMPLE's Figure 1 bias depend on the target distribution?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal`, with the files listed in results/freeze.json. The baseline (paper seeds 1234 to 1277, the code's target) and the development check (seeds 501 to 510, both targets) ran before the seal. The evaluation cohort has not been run.

## Question

Section 5.1 of SIMPLE (arXiv 2210.01941v2) says the target is b ~ N(0, I), and the released code uses b = |N(0, I)|. Does the choice change SIMPLE's cosine bias, and does the Figure 1 ordering still hold under the text's target?

## Hypothesis

H1: SIMPLE's bias is lower with b ~ N(0, I) than with b = |N(0, I)|, paired on the same theta and the same normal draw. The mechanism is in GAP.md: on the support the loss equals k + ||b||^2 - 2 b . z, the exact gradient is -2 J b, the SIMPLE mean is 2 J (mu - b), and J removes the mean of b, so a target with a larger spread gives a larger signal against the same bias term.

## Data

Synthetic, with nothing downloaded. For seed s, numpy RandomState(s) draws theta (10 values) and then one more N(0, I) vector. The "abs" target is the absolute value of that vector and the "normal" target is the vector itself, so the two targets share theta and the draw. Monte Carlo streams are seeded by seed and estimator, so both targets also share their random numbers. n = 10, k = 5, 10,000 one-sample gradients per estimator.

## Evaluation cohort

- Rule: seeds 2001 to 2021 (21 seeds), each run with both targets, giving 42 rows. The seeds are fixed in scripts/run.py.
- Size: the development check (seeds 501 to 510, 10 seeds) gave a paired-difference standard deviation of 0.0115. The smallest cohort whose 95% half-width 1.96 x 0.0115 / sqrt(n) is at most 0.005 is n = 21.
- The development slice and the paper's 10 seeds are excluded from the cohort. The exposure ledger is results/exposure-ledger.md.

## Methods

- src/ksubset.py: the exact gradient by enumerating the 252 states, then SoftSub, IMLE, SFE, SIMPLE-F, SIMPLE-B and SIMPLE as in BASELINE_FIDELITY.md (Ours). SIMPLE takes the Jacobian of the Algorithm 1 marginals times 2 (z - b) for an exact sample z.
- Metrics, as in Figure 1: bias 1 - cos(exact, mean of the estimates); variance, the variance of cos(estimate, mean); and the mean of 1 - cos(exact, estimate).
- Run: `cd toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/launch.py extension`, then `<pkg>/environment/.venv/bin/python <pkg>/scripts/analyze.py extension`.

## Control

The same pipeline, seeds and Monte Carlo streams with the code's target b = |N(0, I)|. That is the strongest equally informed comparison: only the signs of b differ between arms.

## Primary endpoint

D = SIMPLE bias (abs target) minus SIMPLE bias (normal target), per seed. Target: mean D above 0. On the development slice the mean was 0.0197, with 10 of 10 seeds positive.

## Analysis plan

- Independent unit: the seed. The two targets of one seed are paired, and there is no other clustering.
- Method: mean D with a 95% percentile bootstrap interval (10,000 resamples, numpy seed 0) and a two-sided sign-flip test (200,000 random sign draws at numpy seed 0 when n is above 20).
- Minimum detectable effect: the precision floor is a 95% half-width of 0.005, so with n = 21 a mean D of about 0.005 is resolved. The development mean is about 4 times that.
- Discordant-pair floor: with 21 pairs, an exact two-sided sign test reaches p < 0.05 only when at least 16 of 21 seeds share the sign of D (p = 0.027). The count of seeds with D above 0 is reported against that floor; on the development slice it was 10 of 10. The bootstrap interval and the sign-flip test make the decision.
- Tie margin: plus or minus 0.01 in cosine distance.
- Decision (scripts/analyze.py, decide): supported if the interval lies above 0 and p < 0.05; failed if the interval lies below 0 and p < 0.05; tie if the interval lies inside plus or minus 0.01; otherwise inconclusive.
- Seeds: listed above. Nothing else is random.

## Secondary measures

- Orderings O1 to O6 (BASELINE_FIDELITY.md) on 21-seed means for each target.
- The same paired difference for the other 5 estimators, reported without a decision.
- Mechanism check: the gap between the closed-form SIMPLE bias and the measured bias must be at most 0.01 on at least 90% of the 42 rows (38 of 42). If it fails, H1 is reported as not interpretable.
- The closed-form difference per seed, next to the measured D.

## Costs

About 30 s of CPU for the extension (estimated from 14.9 s for 20 development rows), no GPU, no downloads and under 10 MB of outputs.

## Rerun tolerance

A clean rerun with the same lockfile and seeds should reproduce every metric to 1e-9. If any metric differs by more than 1e-6, the cause is recorded before the result is used.

## Failure handling

- The runner refuses to start if results/freeze.json is missing or a sealed file has changed, and it refuses to overwrite results/extension.
- A crash or timeout keeps its receipt (results/receipts/extension.json.gz) and partial progress.jsonl. Any correction is written as AMENDMENT-1.md and run into a new directory, and the first attempt is not deleted.

## Validation scope

This covers one n (10), one k (5) and one loss, at the paper's sample size. It says nothing about the L2X, discrete VAE or sparse regression experiments, nothing about other k or losses, and nothing about wall-clock cost. A separate validator from the raw metrics.json is not written yet.

## Unrun

- The extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/launch.py extension`
- Its analysis: `./environment/.venv/bin/python ./scripts/analyze.py extension`
- Candidates 2 and 3 in IDEAS.md (vary k, a loss that is not linear on the support).
