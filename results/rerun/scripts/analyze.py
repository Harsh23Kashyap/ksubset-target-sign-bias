"""Aggregate a run the way Figure 1 does and apply the decision rules of PROTOCOL.md. Output is write-once."""
import itertools
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402

BIASED = ["SoftSub", "IMLE", "SIMPLE-F", "SIMPLE-B"]
TIE_MARGIN = 0.01
PRECISION_HALF_WIDTH = 0.005
MECHANISM_TOLERANCE = 0.01
MIN_COHORT = 10


def figure_summary(rows):
    names = list(rows[0]["metrics"])
    out = {}
    for name in names:
        bias = np.array([r["metrics"][name]["bias"] for r in rows])
        var = np.array([r["metrics"][name]["variance"] for r in rows])
        dist = np.array([r["metrics"][name]["distance_mean"] for r in rows])
        dist_sd = np.array([r["metrics"][name]["distance_sd"] for r in rows])
        out[name] = {"bias_mean": bias.mean(), "bias_sd": bias.std(ddof=1) if len(rows) > 1 else 0.0,
                     "variance_mean": var.mean(), "variance_sd": var.std(ddof=1) if len(rows) > 1 else 0.0,
                     "distance_mean": dist.mean(), "distance_bar": dist_sd.mean()}
    return out


def orderings(s):
    return {
        "O1 SIMPLE lowest bias among biased estimators": all(s["SIMPLE"]["bias_mean"] < s[e]["bias_mean"] for e in BIASED),
        "O2 SFE highest variance": all(s["SFE"]["variance_mean"] > s[e]["variance_mean"] for e in BIASED + ["SIMPLE"]),
        "O3 SIMPLE variance below SoftSub, IMLE, SFE, SIMPLE-F":
            all(s["SIMPLE"]["variance_mean"] < s[e]["variance_mean"] for e in ["SoftSub", "IMLE", "SFE", "SIMPLE-F"]),
        "O4 SIMPLE lowest mean distance": all(s["SIMPLE"]["distance_mean"] < s[e]["distance_mean"] for e in BIASED + ["SFE"]),
        "O5 SIMPLE-F bias below IMLE": bool(s["SIMPLE-F"]["bias_mean"] < s["IMLE"]["bias_mean"]),
        "O6 SIMPLE-B variance below IMLE": bool(s["SIMPLE-B"]["variance_mean"] < s["IMLE"]["variance_mean"]),
    }


def sign_flip_p(d, draws=200000, seed=0):
    d = np.asarray(d)
    observed = abs(d.mean())
    if len(d) <= 20:
        signs = np.array(list(itertools.product([-1.0, 1.0], repeat=len(d))))
    else:
        signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(draws, len(d)))
    return float((np.abs((signs * d).mean(1)) >= observed - 1e-15).mean())


def bootstrap_ci(d, resamples=10000, seed=0):
    d = np.asarray(d)
    idx = np.random.default_rng(seed).integers(0, len(d), size=(resamples, len(d)))
    means = d[idx].mean(1)
    return [float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))]


def decide(mean, ci, p):
    if ci[0] > 0 and p < 0.05:
        return "supported"
    if ci[1] < 0 and p < 0.05:
        return "failed"
    if -TIE_MARGIN < ci[0] and ci[1] < TIE_MARGIN:
        return "tie"
    return "inconclusive"


def analyze(rows):
    targets = sorted({r["target"] for r in rows})
    result = {"figure_summary": {}, "orderings": {}}
    for target in targets:
        summary = figure_summary([r for r in rows if r["target"] == target])
        result["figure_summary"][target] = {e: {k: float(v) for k, v in m.items()} for e, m in summary.items()}
        result["orderings"][target] = orderings(summary)
    gaps = [abs(r["metrics"]["SIMPLE"]["bias"] - r["simple_closed_form_bias"]) for r in rows]
    result["mechanism_check"] = {"max_abs_gap": float(max(gaps)), "rows": len(gaps),
                                 "rows_within_tolerance": int(sum(g <= MECHANISM_TOLERANCE for g in gaps)),
                                 "tolerance": MECHANISM_TOLERANCE}
    if targets == ["abs", "normal"]:
        by = {(r["seed"], r["target"]): r for r in rows}
        seeds = sorted({r["seed"] for r in rows})
        d = [by[(s, "abs")]["metrics"]["SIMPLE"]["bias"] - by[(s, "normal")]["metrics"]["SIMPLE"]["bias"] for s in seeds]
        d_closed = [by[(s, "abs")]["simple_closed_form_bias"] - by[(s, "normal")]["simple_closed_form_bias"] for s in seeds]
        sd = float(np.std(d, ddof=1))
        ci = bootstrap_ci(d)
        p = sign_flip_p(d)
        result["primary"] = {
            "unit": "seed (one theta and one target draw, paired across the two targets)",
            "n": len(d), "d_per_seed": [float(x) for x in d], "d_closed_form_per_seed": [float(x) for x in d_closed],
            "mean_d": float(np.mean(d)), "sd_d": sd, "ci95_bootstrap": ci, "sign_flip_p": p,
            "seeds_with_d_positive": int(sum(x > 0 for x in d)), "decision": decide(float(np.mean(d)), ci, p),
            "cohort_needed_for_precision_floor": max(MIN_COHORT, math.ceil((1.96 * sd / PRECISION_HALF_WIDTH) ** 2)),
        }
    return result


def main():
    mode = sys.argv[1]
    with open(os.path.join(PKG, "results", mode, "metrics.json")) as f:
        rows = json.load(f)["rows"]
    result = analyze(rows)
    with integrity.open_new(os.path.join(PKG, "results", mode, "analysis.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
