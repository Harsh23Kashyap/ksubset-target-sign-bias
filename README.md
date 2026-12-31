# SIMPLE's bias under the text's target and the code's target (Section 5.1)

[Study website](https://harsh23kashyap.github.io/ksubset-target-sign-bias/)

An independent reproduction and one-question extension of the synthetic bias and variance study (Section 5.1, Figure 1) in "SIMPLE: A Gradient Estimator for k-Subset Sampling" by Ahmed, Zeng, Niepert and Van den Broeck (ICLR 2023, arXiv 2210.01941v2), with a static site that lets a reader step through the 21 evaluation seeds.

## Question

Section 5.1 says the target is b ~ N(0, I). The released code draws b = |N(0, I)|. Does that choice change SIMPLE's bias? The setting is the paper's: n = 10, k = 5, loss ||z - b||^2 and 10,000 one-sample gradients per estimator.

## Finding

- On 21 of 21 seeds (2001 to 2021, fixed and sealed before the run), SIMPLE's bias was higher with the code's target than with the text's target.
- The mean paired difference D was 0.0408 (sd 0.0478, n = 21), with a 95% bootstrap interval of 0.0244 to 0.0640. The exact two-sided sign-flip p over all 2^21 sign patterns is 9.5e-7.
- SIMPLE's mean bias over the 21 seeds was 0.0574 with the code's target and 0.0166 with the text's target.
- The sealed rule returns "supported", but the cohort missed its precision floor: the 95% half-width was 0.0198 against the planned 0.005, and about 351 seeds would be needed. Under this study's rule that makes the size inconclusive. The direction held on every seed.
- Control: the code's own target b = |N(0, I)| on the same pipeline, seeds and Monte Carlo streams. Only the signs of b differ between the two arms.

FINDINGS.md has the full account, and CLAIMS.md and claims.json list 16 claims with their evidence.

## What was reproduced, extended and measured

- Reproduced: Figure 1 on the 10 seeds of the released plotting cell, with the code's target. Every value was within 0.003 of readings taken off the rendered figure, and the six orderings O1 to O6 held (BASELINE_FIDELITY.md).
- Extended: the text-versus-code target comparison above, written in PROTOCOL.md and sealed in results/freeze.json before the run.
- Measured: on the k-subset support this loss is linear, so SIMPLE's bias has a closed form. It matched the measured bias within 0.01 on 42 of 42 rows, with a largest gap of 0.0024.
- The application: website/ is a static page with a seed bench. A reader picks a seed, compares it with another, steps through the evidence for both targets and exports the selection as JSON, which website/tools/check_export.py checks.

## Run it

Python 3.11 and uv, CPU only:

```
cd environment && uv sync --python 3.11 --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
environment/.venv/bin/python -B validate/validate_extension.py
```

The tests print 14 passed. The validator prints passed=True with 46 of 46 checks; it uses numpy and the standard library and imports nothing from src/ or scripts/.

Runs, from this folder:

```
environment/.venv/bin/python scripts/launch.py baseline
environment/.venv/bin/python scripts/launch.py extension
environment/.venv/bin/python scripts/analyze.py extension
```

scripts/run.py and scripts/analyze.py import a small integrity helper, `prt.integrity`, from a separate toolkit that is not part of this repository; set PRT_TOOLKIT to its path. The extension refuses to start unless the seal in results/freeze.json is intact, and it will not overwrite results/extension, so the clean rerun ran in results/rerun on byte-identical copies of the sealed files. results/rerun.json records its commands and the comparison: 1,649 fields at 1e-9, timings excluded, largest difference 0. validate/compare_rerun.py made that comparison.

Site, using the checked-in public page data:

```
cd website
npm ci
npx --no-install vite build
npm run check
npm run preview
```

These commands rebuild the presentation and compare its data with the published claims and saved results. They do not rerun the scientific experiment or verify withheld receipts. `npm run build` also regenerates the page data; in this public copy that step stops at the excluded `results/rerun/results/receipts/extension.json.gz`. See PUBLICATION_SCOPE.md. The original data-generation input gate is retained unchanged; regenerating from the original package requires its receipt-bearing inputs.

SITE_BASE sets the path the site is served under (default `./`).

## Evidence labels

Each claim carries one or more of: actual local execution, separately implemented local validation, clean rerun, authored diagnostic, locally frozen, unrun.

## Limits

- One n (10), one k (5) and one loss, at the paper's sample size. Nothing here covers the L2X, discrete VAE or sparse regression experiments, other k, other losses or wall-clock cost.
- The paper prints no Figure 1 numbers. The baseline compares against readings off the rendered figure, good to about 0.01 to 0.02 on the bias axis.
- The implementation is fresh, in float64, with its own Monte Carlo streams. The released notebook was read but not run.
- The 10-seed development slice understated the spread: its sd was 0.0115 against 0.0478 on the cohort.
- With the code's target on this 21-seed cohort, orderings O1 and O4 did not hold; on the 10 seeds of the released plotting cell all six held. The only setup difference is the seed set. FINDINGS.md gives the numbers.
- The secondary paired differences in AMENDMENT-1.md were computed after the primary result was known and are descriptive only.

## Licenses and credits

- Code and text in this repository: MIT (LICENSE).
- The paper is cited, not redistributed.
- The paper's released code (https://github.com/UCLA-StarAI/SIMPLE, commit f7a9888) is under a noncommercial research-use license. None of it is copied here; src/ksubset.py is written fresh.
- Dependencies and site credits: THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

## Assistance and affiliation

Prepared by Harsh Kashyap with AI coding assistance. Every number above comes from files in results/.

This is an independent study. It is not affiliated with, reviewed by or endorsed by the paper's authors or their institutions.
