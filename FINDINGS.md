# Findings

Paper: Ahmed, Zeng, Niepert and Van den Broeck, "SIMPLE: A Gradient Estimator for k-Subset Sampling", ICLR 2023, arXiv 2210.01941v2. Experiment: Section 5.1 and Figure 1, the synthetic bias and variance study with n = 10, k = 5, loss ||z - b||^2 and 10,000 one-sample gradients per estimator.

Question: Section 5.1 says the target is b ~ N(0, I). The released code draws b = |N(0, I)|. Does that choice change SIMPLE's bias?

## Primary result

Endpoint: D = SIMPLE bias with the code's target minus SIMPLE bias with the text's target, per seed. The two arms share theta, the normal draw and the Monte Carlo streams. Cohort: seeds 2001 to 2021 (21 seeds, 42 rows), fixed and sealed before the run. Evidence: actual local execution, separately implemented local validation, clean rerun.

- Mean D 0.0408 (sd 0.0478, n = 21), 95% bootstrap interval 0.0244 to 0.0640.
- D was above 0 on 21 of 21 seeds, against a sign floor of 16 of 21. The exact two-sided sign-flip p over all 2^21 sign patterns is 9.5e-7.
- SIMPLE's mean bias over the 21 seeds: 0.0574 with the code's target and 0.0166 with the text's target.
- Per-seed D ranged from 0.0052 (seed 2019) to 0.2209 (seed 2011).

Decision: the sealed rule returns "supported": the interval lies above 0, p < 0.05, and the lower end 0.0244 also clears the 0.01 tie margin. The cohort missed its stated precision floor, though. It was sized for a 95% half-width of at most 0.005, using a development sd of 0.0115 (seeds 501 to 510). The evaluation sd was 0.0478, 4.2 times larger, so the half-width came out at 0.0198, and about 351 seeds would be needed to meet the floor. Under this study's rule a result below its precision floor is inconclusive, so the result reported here is inconclusive. The direction held on every seed. The size of the effect is not measured to the planned precision.

Mechanism: on the k-subset support this loss is linear, k + ||b||^2 - 2 b . z, so the exact gradient is -2 J b with J = Cov(z), and SIMPLE's mean gradient is 2 J (mu - b). That gives SIMPLE's bias in closed form. The closed form matched the measured bias within 0.01 on 42 of 42 rows (largest gap 0.0024; the protocol required 38 of 42), and the closed-form D matched the measured D within 0.0024 on 21 of 21 seeds.

## Control

The same pipeline, seeds and Monte Carlo streams with the code's target b = |N(0, I)|. Only the signs of b differ between the arms.

Baseline fidelity, run before the seal on the 10 seeds of the released plotting cell with the code's target: every Figure 1 value was within 0.003 of the readings taken off the rendered figure (tolerances 0.10 for bias, 0.03 for variance, 0.10 for mean distance), and orderings O1 to O6 all held. SIMPLE's 10-seed mean bias was 0.037, against a reading of about 0.035.

## Secondary results (descriptive, no decision)

- Orderings on the 21-seed means. With the text's target, O1 to O6 all hold. With the code's target, O1 (SIMPLE has the lowest bias of the 5 biased estimators) and O4 (SIMPLE has the lowest mean distance) do not hold on this cohort: SoftSub's mean bias is 0.0490 against SIMPLE's 0.0574, a gap of 0.0084 that sits inside the 0.01 tie margin and was not tested, and SoftSub's mean distance is 0.2788 against SIMPLE's 0.3054. On the 10 seeds of the released plotting cell all six held. The only setup difference between the two cohorts is the seed set.
- Paired differences for the other 5 estimators, added by AMENDMENT-1.md after the primary result was seen: mean D 0.0089 for SoftSub (14 of 21 seeds above 0), 0.1652 for IMLE (14 of 21), -0.0067 for SFE (2 of 21), 0.1111 for SIMPLE-F (16 of 21) and 0.1752 for SIMPLE-B (18 of 21).

## What failed

- The precision floor, as above: half-width 0.0198 against the planned 0.005.
- O1 and O4 with the code's target on the 21-seed cohort, as above.
- The sealed analysis script left out the protocol's paired differences for the other 5 estimators. AMENDMENT-1.md records that, and a new unsealed script computed them into results/extension-secondary/paired.json.
- The first baseline analysis attempt failed on a JSON type error before writing a complete file. It is kept in results/baseline/, and a bool cast fixed it before the seal.

## Checks on the result

- Separately implemented local validation: validate/validate_extension.py uses numpy and the standard library and imports nothing from src/ or scripts/. Working from the raw rows, it passed 46 of 46 checks and rejected 8 of 8 planted corruptions.
- Clean rerun: byte-identical copies of the 9 sealed files, the same locked environment, bytecode off. It compared 1,649 fields at 1e-9 with timings excluded, and the largest absolute difference was 0.

## Limits

- One n (10), one k (5) and one loss, at the paper's sample size. Nothing here covers the L2X, discrete VAE or sparse regression experiments, other k, other losses or wall-clock cost.
- The paper prints no Figure 1 numbers. The baseline compares against readings off the rendered figure, good to about 0.01 to 0.02 on the bias axis.
- The implementation is fresh, in float64, with its own Monte Carlo streams. The released notebook was read but not run; its license allows noncommercial research use only.
- The validator does not check the gradient estimators themselves. The bit-exact clean rerun is the evidence for them.
- The 10-seed development slice understated the spread: its sd was 0.0115 against 0.0478 on the cohort, and seed 2011 alone has D 0.2209.
- The secondary paired differences were computed after the primary result was known, so they are descriptive only.

## Unrun

- A cohort large enough for the precision floor (about 351 seeds). No command exists yet: scripts/run.py fixes seeds 2001 to 2021, so this needs a new protocol, a new seal and a new run directory.
- A paired test of the SoftSub and SIMPLE gap with the code's target. No command exists yet.
- IDEAS.md candidates 2 and 3: varying k, and a loss that is not linear on the support.
- A novelty search for the closed-form bias. The closest paper met so far is I-MLE (Niepert, Minervini and Franceschi, NeurIPS 2021).
