"""Compare the clean rerun (results/rerun) with the sealed run, field by field, by PROTOCOL.md's rule.

Rule (PROTOCOL.md, Rerun tolerance): every metric reproduces to 1e-9; a difference above 1e-6 needs
its cause recorded. Timings are excluded. Writes results/rerun.json and refuses to overwrite it.
"""
import gzip
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 1e-9
PAIRS = ["results/extension/metrics.json", "results/extension/analysis.json", "results/extension-secondary/paired.json"]
EXCLUDED = {"seconds", "source_sha256"}


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def compare(a, b, label):
    la, lb = dict(leaves(a)), dict(leaves(b))
    diffs, n, worst = [], 0, 0.0
    for p in sorted(set(la) | set(lb)):
        if p.split(".")[-1] in EXCLUDED:
            continue
        n += 1
        x, y = la.get(p), lb.get(p)
        if isinstance(x, bool) or isinstance(y, bool) or not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            if x != y:
                diffs.append({"field": f"{label}:{p}", "original": x, "rerun": y})
        else:
            gap = abs(x - y) if math.isfinite(x) and math.isfinite(y) else (0.0 if x == y else math.inf)
            worst = max(worst, gap)
            if gap > TOL:
                diffs.append({"field": f"{label}:{p}", "original": x, "rerun": y, "abs_diff": gap})
    return n, worst, diffs


def main():
    out = os.path.join(PKG, "results", "rerun.json")
    rr = os.path.join(PKG, "results", "rerun")
    fields, worst_all, differences, per_file = 0, 0.0, [], {}
    for rel in PAIRS:
        a, b = json.load(open(os.path.join(PKG, rel))), json.load(open(os.path.join(rr, rel)))
        n, worst, diffs = compare(a, b, rel)
        fields, worst_all, differences = fields + n, max(worst_all, worst), differences + diffs
        per_file[rel] = {"fields_compared": n, "max_abs_diff": worst, "differences": len(diffs)}
    prog = [json.loads(line) for line in open(os.path.join(PKG, "results/extension/progress.jsonl"))]
    prog_r = [json.loads(line) for line in open(os.path.join(rr, "results/extension/progress.jsonl"))]
    order_same = [(p["seed"], p["target"]) for p in prog] == [(p["seed"], p["target"]) for p in prog_r]
    if not order_same:
        differences.append({"field": "results/extension/progress.jsonl:(seed, target) order", "original": len(prog), "rerun": len(prog_r)})
    rec = json.load(gzip.open(os.path.join(PKG, "results/receipts/extension.json.gz")))
    rec_r = json.load(gzip.open(os.path.join(rr, "results/receipts/extension.json.gz")))
    hashes = sorted(rec["input_sha256"].values()) == sorted(rec_r["input_sha256"].values())
    if not hashes or rec_r["returncode"] != 0:
        differences.append({"field": "receipt input hashes or returncode", "original": rec["returncode"], "rerun": rec_r["returncode"]})
    record = {
        "label": "clean rerun",
        "environment": ("the same locked venv (environment/.venv, built from environment/uv.lock; no new environment build); "
                        "PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONPYCACHEPREFIX set to a directory that did not exist "
                        "(so no cached bytecode was read; it was never created and 0 .pyc files appeared), PYTHONNOUSERSITE=1; "
                        "byte-identical copies in results/rerun of the 9 sealed files, results/freeze.json and scripts/secondary_paired.py; seal check PASS there"),
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- env PYTHONDONTWRITEBYTECODE=1 "
            "PYTHONPYCACHEPREFIX=<pkg>/results/rerun/no-pycache PYTHONNOUSERSITE=1 PRT_TOOLKIT=../../toolkit "
            "sh -c \"<pkg>/environment/.venv/bin/python -B <pkg>/results/rerun/scripts/launch.py extension > <pkg>/results/rerun/launch.log 2>&1 "
            "&& <pkg>/environment/.venv/bin/python -B <pkg>/results/rerun/scripts/analyze.py extension > <pkg>/results/rerun/results/extension/analysis.log 2>&1 "
            "&& <pkg>/environment/.venv/bin/python -B <pkg>/results/rerun/scripts/secondary_paired.py > <pkg>/results/rerun/secondary.log 2>&1\"",
            "<pkg>/environment/.venv/bin/python -B <pkg>/validate/compare_rerun.py",
        ],
        "package": ". (written <pkg> above)",
        "ran": "2026-12-01, 23:20:47 to 23:22:59 +0530 including the heavy-queue wait; receipt time %.3f s (sealed run 18.131 s)" % rec_r["seconds"],
        "methods_rerun": ["Exact", "SoftSub", "IMLE", "SFE", "SIMPLE-F", "SIMPLE-B", "SIMPLE"],
        "controls_rerun": ["abs target b = |N(0, I)| on seeds 2001 to 2021 (the protocol's control arm)", "normal target b ~ N(0, I) on the same seeds"],
        "compared": PAIRS + ["results/extension/progress.jsonl (seed, target) order", "results/receipts/extension.json.gz input hashes and returncode"],
        "excluded_fields": ["seconds (timings, in metrics.json rows and progress.jsonl)",
                            "source_sha256 in paired.json (hash of a metrics.json that contains timings)", "receipt cmd, cwd and seconds"],
        "tolerances": {"numeric": TOL, "strings, booleans, counts and decisions": "exact"},
        "fields_compared": fields,
        "per_file": per_file,
        "max_abs_diff": worst_all,
        "matched": not differences,
        "differences": differences,
    }
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"matched={record['matched']} fields {fields} max_abs_diff {worst_all:.3g} differences {len(differences)}")
    print(json.dumps(per_file, indent=1))
    sys.exit(0 if record["matched"] else 1)


if __name__ == "__main__":
    main()
