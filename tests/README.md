# tests

`test_ksubset.py` covers the estimators and the closed-form bias in src/ksubset.py, and `test_runner.py` covers the runner's seal checks, its write-once outputs, the decision rules and the exact sign-flip p. From the package folder:

```
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

14 of 14 passed at the seal (results/pytest-at-seal.log). Both test files are sealed in results/freeze.json.
