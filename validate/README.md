# validate

- `validate_extension.py` recomputes the primary endpoint and the checks in PROTOCOL.md from the raw rows in results/extension, using numpy and the standard library only. It imports nothing from src/ or scripts/. It also plants 8 corruptions and expects each to be rejected. Run it from the package folder with `environment/.venv/bin/python -B validate/validate_extension.py`; it prints passed=True and 46 of 46 checks for the saved outputs. `--out <path relative to the package>` writes the record and refuses to overwrite one.
- `compare_rerun.py` compares the clean rerun in results/rerun with the sealed run, field by field at 1e-9 with timings excluded, and writes results/rerun.json (it refuses to overwrite it).

The validator does not check the gradient estimators themselves; the bit-exact clean rerun is the evidence for them.
