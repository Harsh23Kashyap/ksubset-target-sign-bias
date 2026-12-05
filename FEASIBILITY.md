# Feasibility

## Tools

- uv 0.11.31 (Homebrew), CPython 3.11.15 (Homebrew), macOS on Apple silicon, CPU only.
- Pinned in environment/pyproject.toml: torch 2.6.0, numpy 2.2.6, pytest 9.0.2. uv resolved 31 packages into environment/uv.lock (sha256 7474c802c3e3dd30c99ec01f460c9a1af3eea12560a4a62074325246a8ad6326).
- The fresh code uses torch.func and math.comb, so the released notebook's functorch and np.math problems do not arise. The notebook's indentation error at cell line 433 does not matter because the notebook is never run.

## Install commands used

```
cd environment
uv sync --python 3.11
```

The log is in environment/uv-sync.log (2.8 s, wheels from the local uv cache).

## Pinned inputs

- Paper: arXiv 2210.01941v2, PDF sha256 a60f0871919b2c67ffad83d33b924d9aab6593d771b2d898879e17708cfa488b.
- Reference code, read only and never imported: UCLA-StarAI/SIMPLE at commit f7a9888fd7cded8c46b93562d87a95b1edbcae7d, kept in private/.
- Data: none downloaded. theta and b come from numpy RandomState(seed), and the Monte Carlo streams are seeded per seed and estimator (src/ksubset.py).

## Preflight

- tests/: 14 of 14 pass (results/pytest-presealed.log). They check that the Algorithm 1 marginals match enumeration, that their Jacobian equals Cov(z), that the exact gradient equals -2 J b, that SIMPLE's mean matches 2 J (mu - b), that SFE is unbiased, that the extension refuses to run without an intact seal, and that outputs are write-once.
- Runtime, measured: the baseline took 7.2 s for 10 seeds and 1 target, and the development check took 14.9 s for 10 seeds and 2 targets (receipts in results/receipts/). The extension (21 seeds, 2 targets) should take about 30 s. That is an estimate, not a measurement.
- Disk: under 10 MB of package outputs. The environment's .venv is outside the manifest.
