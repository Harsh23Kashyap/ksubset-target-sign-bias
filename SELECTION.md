# Paper selection

Depth: express. The shortlist is capped at 2 candidates, and the first one that passes the gate wins.

## Gate used

- CPU-only Apple laptop, free tools, no Docker, no compile-from-source toolchain.
- Code installs with pip or npm, and the data is public.
- The primary experiment plus its clean rerun fits in 30 minutes on a CPU, so about 15 minutes per run, estimated conservatively.
- Scale: the effect must still show at the scale we can run.
- Not a wall-clock timing study.

## Candidate 1: Probabilistic Circuits for Cumulative Distribution Functions

- Venue and year: UAI Workshop on Tractable Probabilistic Modeling (TPM), 2024. arXiv 2408.04229v1, 8 Aug 2024.
- Authors (from the arXiv source author block): Oliver Broadrick, William Cao, Benjie Wang (UCLA Computer Science), Martin Trapp (Aalto University), Guy Van den Broeck (UCLA Computer Science, 5th of 5).
- Open access: https://arxiv.org/abs/2408.04229v1 (arXiv non-exclusive distribution license 1.0).
- Code: none. The source (main.tex, 386 lines) has no experiment section and no code link.
- Data: none.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: fail, no code.
  - Data: fail, no experiment.
  - Compute fit and scale: not applicable.
- Result: FAIL. The paper proves polynomial-time transformations between PMF and CDF circuits and runs no experiment, so there is no result to reproduce.
- Substance scores: not scored, because the paper failed the gate.

## Candidate 2: SIMPLE: A Gradient Estimator for k-Subset Sampling

- Venue and year: ICLR 2023. arXiv 2210.01941v2, 6 Jun 2024 (comment: "fixed typo in Theorem 1").
- Authors (from the arXiv v2 author block): Kareem Ahmed and Zhe Zeng (equal contribution, UCLA Computer Science), Mathias Niepert (Stuttgart University), Guy Van den Broeck (UCLA Computer Science, 4th of 4).
- Open access: https://arxiv.org/abs/2210.01941v2 (arXiv non-exclusive distribution license 1.0).
- Code: https://github.com/UCLA-StarAI/SIMPLE, commit f7a9888fd7cded8c46b93562d87a95b1edbcae7d (7 Aug 2024).
  - LICENSE: a NEC Laboratories Europe GmbH "Software License Agreement" for "Academic or Non-profit Organization Noncommercial Research Use Only". It is personal, non-exclusive and non-transferable, with no right to sublicense.
  - This is not an open-source license. The clone stays in private/, and any public code is written fresh.
- Data: the primary experiment downloads nothing. A seeded generator draws the logits and the target vector, with n = 10 and k = 5, which gives 252 subsets. The other experiments use data we do not need here:
  - L2X: BeerAdvocate, an external download.
  - DVAE: MNIST.
  - Sparse regression: a Kuramoto-Sivashinsky .mat file in the repo.
- Primary experiment (Figure 1): bias and variance of 7 gradient estimators against the exact gradient, measured as 1 minus cosine similarity. Each estimator gets 10,000 single-sample gradients per seed, over 10 seeds. Code: tractable_dist/k-subset_distribution.ipynb.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: pass, with fixes needed. It is a Python notebook on pip packages (torch, numpy, matplotlib, seaborn) and needs no compile step.
    - It imports functorch, so it needs either a torch that still ships functorch or a switch to torch.func.
    - It calls np.math.factorial, so it needs NumPy below 2.0 or a switch to math.factorial.
    - Authored diagnostic: ast.parse rejects the main cell as released. It reports an indentation error at cell line 433, the loop body in log_pr_exactly_k, and a one-line indentation fix is needed.
  - Data: pass (synthetic and seeded).
  - Compute fit: pass, estimated and not measured.
    - Each seed runs 7 x 10,000 small autograd calls on 10-dimensional tensors. The SIMPLE estimator adds a Jacobian-vector product through an O(nk) loop.
    - Estimate: a few minutes per seed on CPU, so 10 seeds could take 10 to 30 minutes.
    - A 1-seed timing probe decides the seed count. If 10 seeds would exceed 15 minutes, we run fewer seeds at the full 10,000 samples and report the count.
  - Scale: the paper's own setting already runs on a laptop. The only possible reduction is the seed count.
  - Not a wall-clock timing study.
- Result: PASS.
- Substance scores (100 points):

| Criterion | Score | Reason |
|---|---|---|
| Scientific value | 22 / 30 | A new estimator built on exact marginals; the synthetic test isolates the estimator from any model. |
| Centrality | 20 / 25 | Exact conditional marginals come from a tractable dynamic program, which is the lab's tractable-reasoning theme. |
| Headroom | 14 / 20 | The text says the target vector is drawn from N(0, I), but the code takes absolute values; only one loss, one n and one k are tested. |
| Scale invariance | 14 / 15 | Runs at the paper's own scale. |
| Application and fit | 7 / 10 | Gradient estimation for sparse discrete latent models; the evidence here is synthetic only. |
| Total | 77 / 100 | |

## Chosen paper

Chosen paper: SIMPLE: A Gradient Estimator for k-Subset Sampling (Ahmed, Zeng, Niepert, Van den Broeck, ICLR 2023, arXiv 2210.01941v2).

It is the first candidate of the 2 that passes the gate. It has pip-installable code, seeded synthetic data and a primary experiment that runs on a CPU at the paper's own scale. Candidate 1 has neither an experiment nor code.
