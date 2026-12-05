"""Paired bias difference (abs target minus normal target) for the five estimators other than SIMPLE.

PROTOCOL.md lists this as a secondary measure; the sealed scripts/analyze.py computes it for SIMPLE only.
Added after the sealed run (AMENDMENT-1.md). Reads results/extension/metrics.json unchanged; no decision.
"""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402

OTHERS = ["SoftSub", "IMLE", "SFE", "SIMPLE-F", "SIMPLE-B"]


def paired(rows, name):
    bias = {(r["seed"], r["target"]): r["metrics"][name]["bias"] for r in rows}
    seeds = sorted({r["seed"] for r in rows})
    d = np.array([bias[(s, "abs")] - bias[(s, "normal")] for s in seeds])
    return {"n": len(d), "mean_d": float(d.mean()), "sd_d": float(d.std(ddof=1)),
            "seeds_with_d_positive": int((d > 0).sum()), "d_per_seed": [float(x) for x in d]}


def main():
    src = os.path.join(PKG, "results", "extension", "metrics.json")
    with open(src) as f:
        rows = json.load(f)["rows"]
    out = {"source": "results/extension/metrics.json", "source_sha256": integrity.sha256_file(src),
           "difference": "bias with the abs target minus bias with the normal target, per seed",
           "decision": "none; PROTOCOL.md reports this measure without a decision",
           "estimators": {name: paired(rows, name) for name in OTHERS}}
    with integrity.open_new(os.path.join(PKG, "results", "extension-secondary", "paired.json")) as f:
        json.dump(out, f, indent=1)
    summary = {k: {m: v[m] for m in ("n", "mean_d", "sd_d", "seeds_with_d_positive")} for k, v in out["estimators"].items()}
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
