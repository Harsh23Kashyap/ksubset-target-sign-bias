# Environment

Fresh machine with uv and Python 3.11 available:

```
cd environment
uv sync --python 3.11 --frozen
.venv/bin/python -m pytest -q ../tests
```

`--frozen` installs exactly what uv.lock lists. Everything runs on a CPU, and nothing is downloaded at run time.

Runs (from the package root; the toolkit's heavy lock serializes jobs on a shared machine):

```
PY=environment/.venv/bin/python
$PY scripts/launch.py baseline      # paper seeds, code's target
$PY scripts/launch.py devcheck      # development seeds 501 to 510, both targets
$PY scripts/launch.py extension     # sealed evaluation cohort; refuses without an intact seal
$PY scripts/analyze.py <mode>
```

scripts/run.py and scripts/analyze.py import `prt.integrity` from the toolkit at ../../toolkit, or from the path in PRT_TOOLKIT.
