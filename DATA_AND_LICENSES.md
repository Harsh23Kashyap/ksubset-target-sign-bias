# Data and licenses

## Data

- No external dataset. Every input is synthetic: src/ksubset.py draws theta, b and the Monte Carlo streams from fixed seeds that scripts/run.py lists (seeds 2001 to 2021 for the evaluation cohort, 501 to 510 for the development check, and the 10 seeds of the released plotting cell for the baseline).
- All outputs in results/ were produced by this package's code and are released under the MIT license with it.
- Figure 1 readings in BASELINE_FIDELITY.md were taken by eye off the paper's rendered figure, because the paper prints no Figure 1 numbers.

## The paper

Ahmed, Zeng, Niepert and Van den Broeck, "SIMPLE: A Gradient Estimator for k-Subset Sampling", ICLR 2023, arXiv 2210.01941v2 (https://arxiv.org/abs/2210.01941). Cited, not redistributed.

## The paper's code

https://github.com/UCLA-StarAI/SIMPLE at commit f7a9888, under a noncommercial research-use license. It was read, not run, and no part of it is in this repository.

## Our code

MIT (LICENSE): src/, scripts/, tests/, validate/, environment/ and website/.

## Dependencies

| Package | Version | License | Use |
|---|---|---|---|
| torch | 2.6.0 | BSD-3-Clause | estimators, from environment/uv.lock |
| numpy | 2.2.6 | BSD-3-Clause | estimators and validator, from environment/uv.lock |
| pytest | 9.0.2 | MIT | tests, from environment/uv.lock |
| Vite | 7.3.8 | MIT | site build |
| TypeScript | 5.9.3 | Apache-2.0 | site type check |

The license fields for torch, numpy and pytest were read from their installed package metadata. None of these packages is copied into the repository except the short Vite module-preload helper in website/dist/ (THIRD_PARTY_NOTICES.md).
