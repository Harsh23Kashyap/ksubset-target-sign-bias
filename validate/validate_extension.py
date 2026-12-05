"""Independent validator for the sealed extension run.

Recomputes the primary endpoint, every reported count and the secondary measures from the raw
rows in results/extension/metrics.json, using only the definitions in PROTOCOL.md (and the
ordering list in BASELINE_FIDELITY.md). It imports numpy and the standard library only, never
the package's src/ or scripts/ modules. Planted corruptions are applied to in-memory copies to
show that the content checks reject them.

Usage (from anywhere):
  environment/.venv/bin/python -B validate/validate_extension.py [--root DIR] [--out REL]
--root is a directory laid out like the package (results/extension, results/extension-secondary,
results/receipts); it defaults to the package. --out writes the record (never overwrites).
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# PROTOCOL.md: Evaluation cohort, Data, Analysis plan, Secondary measures.
COHORT = list(range(2001, 2022))
DEV_SEEDS = list(range(501, 511))
TARGETS = ["abs", "normal"]
SAMPLES = 10000
ESTIMATORS = ["Exact", "SoftSub", "IMLE", "SFE", "SIMPLE-F", "SIMPLE-B", "SIMPLE"]
FIELDS = ["bias", "variance", "distance_mean", "distance_sd"]
OTHERS = ["SoftSub", "IMLE", "SFE", "SIMPLE-F", "SIMPLE-B"]
BOOT_RESAMPLES = 10000
SIGN_FLIP_DRAWS = 200000
TIE_MARGIN = 0.01
ALPHA = 0.05
MECH_TOL = 0.01
MECH_REQUIRED = 38
FLOOR_HALF_WIDTH = 0.005
Z95 = 1.96
SIGN_TEST_FLOOR = 16
# Agreement rules: values copied from the same rows must agree to EXACT; the validator's own
# bootstrap uses a different random stream, so its interval is compared with a Monte Carlo margin.
EXACT = 1e-12
BOOT_MARGIN = 0.002


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(root):
    res = os.path.join(root, "results")
    with open(os.path.join(res, "extension", "metrics.json")) as f:
        metrics = json.load(f)
    with open(os.path.join(res, "extension", "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(res, "extension", "analysis.json")) as f:
        analysis = json.load(f)
    paired_path = os.path.join(res, "extension-secondary", "paired.json")
    paired = json.load(open(paired_path)) if os.path.exists(paired_path) else None
    run_path = os.path.join(res, "extension-run.json")
    run_record = json.load(open(run_path)) if os.path.exists(run_path) else None
    other_seeds = {}
    for name in ("baseline", "devcheck"):
        with open(os.path.join(PKG, "results", name, "metrics.json")) as f:
            other_seeds[name] = sorted({r["seed"] for r in json.load(f)["rows"]})
    return {"metrics": metrics, "progress": progress, "analysis": analysis, "paired": paired,
            "run_record": run_record, "other_seeds": other_seeds}


def close(a, b, tol=EXACT):
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol


def all_close(xs, ys, tol=EXACT):
    return xs is not None and ys is not None and len(xs) == len(ys) and all(close(x, y, tol) for x, y in zip(xs, ys))


def bootstrap_ci(d):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(d), size=(BOOT_RESAMPLES, len(d)))
    lo, hi = np.percentile(d[idx].mean(axis=1), [2.5, 97.5])
    return float(lo), float(hi)


def exact_sign_flip(d):
    """Exact two-sided sign-flip p over all 2^n sign patterns (meet in the middle)."""
    def sums(v):
        s = np.zeros(1)
        for x in v:
            s = np.concatenate([s + x, s - x])
        return s
    t = abs(float(d.sum()))
    eps = 1e-12 * max(1.0, t)
    half = len(d) // 2
    a, b = sums(d[:half]), np.sort(sums(d[half:]))
    upper = len(b) - np.searchsorted(b, t - eps - a, side="left")
    lower = np.searchsorted(b, -t + eps - a, side="right")
    count = int(upper.sum() + lower.sum())
    return count / 2.0 ** len(d), count


def sign_test_p(k, n):
    k = max(k, n - k)
    return min(1.0, 2 * sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n)


def decide(lo, hi, p):
    if lo > 0 and p < ALPHA:
        return "supported"
    if hi < 0 and p < ALPHA:
        return "failed"
    if -TIE_MARGIN <= lo and hi <= TIE_MARGIN:
        return "tie"
    return "inconclusive"


def summary(rows, target):
    out = {}
    sub = sorted((r for r in rows if r["target"] == target), key=lambda r: r["seed"])
    for e in ESTIMATORS:
        col = {f: np.array([r["metrics"][e][f] for r in sub]) for f in FIELDS}
        out[e] = {"bias_mean": col["bias"].mean(), "bias_sd": col["bias"].std(ddof=1),
                  "variance_mean": col["variance"].mean(), "variance_sd": col["variance"].std(ddof=1),
                  "distance_mean": col["distance_mean"].mean(), "distance_bar": col["distance_sd"].mean()}
    return out


def orderings(s):
    b = {e: s[e]["bias_mean"] for e in ESTIMATORS}
    v = {e: s[e]["variance_mean"] for e in ESTIMATORS}
    dm = {e: s[e]["distance_mean"] for e in ESTIMATORS}
    biased = ["SoftSub", "IMLE", "SIMPLE-F", "SIMPLE-B", "SIMPLE"]
    nonexact = ESTIMATORS[1:]
    return {
        "O1": all(b["SIMPLE"] < b[e] for e in biased if e != "SIMPLE"),
        "O2": all(v["SFE"] > v[e] for e in nonexact if e != "SFE"),
        "O3": all(v["SIMPLE"] < v[e] for e in ["SoftSub", "IMLE", "SFE", "SIMPLE-F"]),
        "O4": all(dm["SIMPLE"] < dm[e] for e in nonexact if e != "SIMPLE"),
        "O5": b["SIMPLE-F"] < b["IMLE"],
        "O6": v["SIMPLE-B"] < v["IMLE"],
    }


def content_checks(data):
    """Every check that reads the outputs' content. Returns (checks, recomputed)."""
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    m, rows, rep = data["metrics"], data["metrics"].get("rows", []), data["analysis"]
    primary = rep.get("primary", {})
    keys = [(r.get("seed"), r.get("target")) for r in rows]

    # Identities and membership.
    check("mode is extension", m.get("mode") == "extension", f"mode={m.get('mode')}")
    check("declared seeds are 2001 to 2021", m.get("seeds") == COHORT, f"{len(m.get('seeds', []))} seeds declared")
    check("declared targets are abs and normal", m.get("targets") == TARGETS, str(m.get("targets")))
    check("declared samples 10000", m.get("samples") == SAMPLES, str(m.get("samples")))
    expected = [(s, t) for s in COHORT for t in TARGETS]
    check("42 rows, one per seed and target", sorted(keys) == sorted(expected) and len(keys) == 42,
          f"{len(keys)} rows, {len(set(keys))} distinct (seed, target) pairs")
    check("every row has samples 10000", all(r.get("samples") == SAMPLES for r in rows))
    shape_ok = all(set(r.get("metrics", {})) == set(ESTIMATORS) and all(
        set(r["metrics"][e]) >= set(FIELDS) and all(math.isfinite(r["metrics"][e][f]) for f in FIELDS)
        for e in ESTIMATORS) and math.isfinite(r.get("simple_closed_form_bias", float("nan"))) for r in rows)
    check("every row has 7 estimators with 4 finite metrics and a closed-form bias", shape_ok)
    # Splits: the cohort excludes the development slice and the paper's seeds.
    dev, base = data["other_seeds"]["devcheck"], data["other_seeds"]["baseline"]
    check("development slice is seeds 501 to 510", dev == DEV_SEEDS, f"{len(dev)} seeds")
    check("paper baseline has 10 seeds", len(base) == 10, f"{len(base)} seeds")
    overlap = sorted((set(m.get("seeds", [])) | {k[0] for k in keys}) & (set(dev) | set(base)))
    check("cohort disjoint from development and baseline seeds", not overlap, f"overlap {overlap}")
    if not shape_ok or sorted(keys) != sorted(expected):
        return checks, {}

    # Ranges implied by the metric definitions (1 - cos lies in [0, 2]; variances are non-negative).
    rng_ok = all(-1e-12 <= r["metrics"][e]["bias"] <= 2 + 1e-12 and -1e-12 <= r["metrics"][e]["distance_mean"] <= 2 + 1e-12
                 and r["metrics"][e]["variance"] >= -1e-12 and r["metrics"][e]["distance_sd"] >= -1e-12
                 for r in rows for e in ESTIMATORS)
    check("bias and distance in [0, 2], variances non-negative", rng_ok)
    exact_zero = max(max(abs(r["metrics"]["Exact"]["bias"]), abs(r["metrics"]["Exact"]["distance_mean"])) for r in rows)
    check("Exact estimator has zero bias and distance on every row", exact_zero <= 1e-12, f"largest {exact_zero:.3g}")

    # Order and the independent progress log.
    check("rows in seed-major order, abs before normal", keys == expected)
    prog = [(p.get("seed"), p.get("target")) for p in data["progress"]]
    check("row order matches progress.jsonl line by line", prog == keys, f"{len(prog)} progress lines")
    check("row seconds match progress.jsonl", len(prog) == len(rows) and all(
        p.get("seconds") == r.get("seconds") for p, r in zip(data["progress"], rows)))

    by = {(r["seed"], r["target"]): r for r in rows}

    def bias(e, s, t):
        return by[(s, t)]["metrics"][e]["bias"]

    # Primary endpoint.
    d = np.array([bias("SIMPLE", s, "abs") - bias("SIMPLE", s, "normal") for s in COHORT])
    n, mean_d, sd_d = len(d), float(d.mean()), float(d.std(ddof=1))
    positive = int((d > 0).sum())
    check("n is 21", primary.get("n") == n == 21, f"reported {primary.get('n')}")
    check("per-seed D matches reported, in seed order", all_close(d, primary.get("d_per_seed")))
    check("mean D matches reported", close(mean_d, primary.get("mean_d")), f"recomputed {mean_d:.12g}, reported {primary.get('mean_d')}")
    check("sd of D (n - 1) matches reported", close(sd_d, primary.get("sd_d")), f"recomputed {sd_d:.12g}")
    check("seeds with D above 0 matches reported", positive == primary.get("seeds_with_d_positive"), f"{positive} of {n}")
    lo, hi = bootstrap_ci(d)
    rep_ci = primary.get("ci95_bootstrap") or [None, None]
    check("bootstrap 95% interval agrees with reported within 0.002", close(lo, rep_ci[0], BOOT_MARGIN) and close(hi, rep_ci[1], BOOT_MARGIN),
          f"validator [{lo:.4f}, {hi:.4f}] (default_rng(0), 10,000 resamples), reported {rep_ci}")
    p_exact, extreme = exact_sign_flip(d)
    rep_p = primary.get("sign_flip_p")
    mc_margin = 5 * math.sqrt(p_exact * (1 - p_exact) / SIGN_FLIP_DRAWS) + 1 / SIGN_FLIP_DRAWS
    check("reported sign-flip p consistent with the exact p", rep_p is not None and abs(rep_p - p_exact) <= mc_margin,
          f"exact p {p_exact:.3g} ({extreme} of 2^{n} patterns), reported {rep_p} from {SIGN_FLIP_DRAWS} draws, margin {mc_margin:.2g}")
    floor = min(k for k in range(n // 2 + 1, n + 1) if sign_test_p(k, n) < ALPHA)
    check("sign-test floor is 16 of 21 with p = 0.027", floor == SIGN_TEST_FLOOR and round(sign_test_p(floor, n), 3) == 0.027,
          f"floor {floor}, p {sign_test_p(floor, n):.4f}; 15 of 21 gives p {sign_test_p(15, n):.4f}")
    decision = decide(lo, hi, p_exact)
    decision_rep = decide(rep_ci[0], rep_ci[1], rep_p) if None not in rep_ci and rep_p is not None else None
    check("decision recomputed from the protocol rule matches reported", decision == decision_rep == primary.get("decision"),
          f"validator {decision}, rule on reported numbers {decision_rep}, reported {primary.get('decision')}")
    needed = math.ceil((Z95 * sd_d / FLOOR_HALF_WIDTH) ** 2)
    check("cohort needed for the precision floor matches reported", needed == primary.get("cohort_needed_for_precision_floor"), f"{needed}")
    check("precision floor missed (95% half-width above 0.005)", (hi - lo) / 2 > FLOOR_HALF_WIDTH,
          f"validator half-width {(hi - lo) / 2:.4f}")

    # Mechanism check and closed-form D.
    gaps = np.array([abs(r["simple_closed_form_bias"] - r["metrics"]["SIMPLE"]["bias"]) for r in rows])
    within = int((gaps <= MECH_TOL).sum())
    mech = rep.get("mechanism_check", {})
    check("mechanism rows within 0.01 matches reported", within == mech.get("rows_within_tolerance") and mech.get("rows") == len(rows),
          f"{within} of {len(rows)}; {MECH_REQUIRED} required")
    check("mechanism largest gap matches reported", close(gaps.max(), mech.get("max_abs_gap")), f"{gaps.max():.6f}")
    check("mechanism check met", within >= MECH_REQUIRED)
    cf = {(r["seed"], r["target"]): r["simple_closed_form_bias"] for r in rows}
    d_cf = np.array([cf[(s, "abs")] - cf[(s, "normal")] for s in COHORT])
    check("closed-form D per seed matches reported", all_close(d_cf, primary.get("d_closed_form_per_seed")))
    cf_gap = float(np.abs(d_cf - d).max())
    check("closed-form D within 0.0024 of measured D on 21 of 21 seeds", int((np.abs(d_cf - d) <= 0.0024).sum()) == n, f"largest gap {cf_gap:.5f}")

    # Figure summary and orderings on 21-seed means.
    rec_orders = {}
    for t in TARGETS:
        s = summary(rows, t)
        rs = rep.get("figure_summary", {}).get(t, {})
        bad = [f"{e}.{k}" for e in ESTIMATORS for k in s[e] if not close(s[e][k], rs.get(e, {}).get(k))]
        check(f"figure summary ({t}) matches reported", not bad, f"mismatched {bad[:4]}" if bad else "42 values")
        o = orderings(s)
        rec_orders[t] = o
        ro = {k.split()[0]: v for k, v in rep.get("orderings", {}).get(t, {}).items()}
        check(f"orderings O1 to O6 ({t}) match reported", o == ro, f"failed {[k for k, v in o.items() if not v]}")
        if t == "abs":
            check("abs target: SoftSub bias and distance below SIMPLE (O1 and O4 fail)",
                  s["SoftSub"]["bias_mean"] < s["SIMPLE"]["bias_mean"] and s["SoftSub"]["distance_mean"] < s["SIMPLE"]["distance_mean"],
                  f"bias {s['SoftSub']['bias_mean']:.4f} vs {s['SIMPLE']['bias_mean']:.4f}, distance {s['SoftSub']['distance_mean']:.4f} vs {s['SIMPLE']['distance_mean']:.4f}")
    check("largest D at seed 2011 and smallest at seed 2019", COHORT[int(d.argmax())] == 2011 and COHORT[int(d.argmin())] == 2019,
          f"max {d.max():.4f} at {COHORT[int(d.argmax())]}, min {d.min():.4f} at {COHORT[int(d.argmin())]}")

    # Secondary paired differences (AMENDMENT-1.md).
    secondary = {}
    paired = data["paired"]
    for e in OTHERS:
        de = np.array([bias(e, s, "abs") - bias(e, s, "normal") for s in COHORT])
        secondary[e] = {"mean_d": float(de.mean()), "sd_d": float(de.std(ddof=1)), "seeds_with_d_positive": int((de > 0).sum())}
        if paired is not None:
            pe = paired.get("estimators", {}).get(e, {})
            check(f"secondary paired D ({e}) matches paired.json", all_close(de, pe.get("d_per_seed")) and close(de.mean(), pe.get("mean_d"))
                  and close(de.std(ddof=1), pe.get("sd_d")) and secondary[e]["seeds_with_d_positive"] == pe.get("seeds_with_d_positive"),
                  f"mean {de.mean():.4f}, {secondary[e]['seeds_with_d_positive']} of 21 above 0")

    # The run record repeats the analysis numbers.
    rr = data["run_record"]
    if rr is not None:
        rp = rr.get("primary", {})
        pf = rp.get("precision_floor", {})
        same = (close(rp.get("mean_d"), mean_d) and close(rp.get("sd_d"), sd_d) and all_close(rp.get("ci95_bootstrap"), rep_ci)
                and rp.get("sign_flip_p") == rep_p and rp.get("seeds_with_d_positive") == positive and rp.get("decision") == primary.get("decision")
                and rp.get("n") == n and rr.get("rows") == len(rows) and pf.get("met") is False and pf.get("cohort_needed_for_floor") == needed
                and close(pf.get("bootstrap_half_width"), (rep_ci[1] - rep_ci[0]) / 2)
                and rp.get("mechanism_check", {}).get("rows_within_tolerance") == within)
        check("extension-run.json repeats the recomputed numbers", same)

    recomputed = {"primary_endpoint": mean_d, "n": n, "sd_d": sd_d, "ci95_bootstrap_validator": [lo, hi],
                  "ci95_half_width_validator": (hi - lo) / 2, "sign_flip_p_exact": p_exact, "seeds_with_d_positive": positive,
                  "decision": decision, "cohort_needed_for_precision_floor": needed, "mechanism_rows_within_0.01": within,
                  "mechanism_max_gap": float(gaps.max()), "closed_form_d_max_gap": cf_gap, "orderings": rec_orders,
                  "secondary_paired": secondary}
    return checks, recomputed


def file_checks(root, data):
    """Hashes: the seal, the receipt inputs and the metrics file the secondary script read."""
    checks = []
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)["files"]
    changed = [rel for rel, h in seal.items() if not os.path.exists(os.path.join(root, rel)) or sha256(os.path.join(root, rel)) != h]
    checks.append({"name": "sealed files match results/freeze.json", "ok": not changed, "detail": f"{len(seal) - len(changed)} of {len(seal)} match"})
    with gzip.open(os.path.join(root, "results", "receipts", "extension.json.gz")) as f:
        receipt = json.load(f)
    rin = {os.path.relpath(p, root): h for p, h in receipt.get("input_sha256", {}).items()}
    bad = [rel for rel, h in rin.items() if seal.get(rel) != h]
    checks.append({"name": "receipt input hashes equal the seal", "ok": bool(rin) and not bad and receipt.get("returncode") == 0,
                   "detail": f"{len(rin) - len(bad)} of {len(rin)} inputs, returncode {receipt.get('returncode')}"})
    if data["paired"] is not None:
        mh = sha256(os.path.join(root, "results", "extension", "metrics.json"))
        checks.append({"name": "paired.json read the same metrics.json", "ok": data["paired"].get("source_sha256") == mh, "detail": mh})
    return checks


def corruptions(data, devrows):
    def swap_rows(x):
        r = x["metrics"]["rows"]
        r[0], r[2] = r[2], r[0]

    def permute_reported(x):
        p = x["analysis"]["primary"]["d_per_seed"]
        p[0], p[1] = p[1], p[0]

    def score_simple(x):
        x["metrics"]["rows"][8]["metrics"]["SIMPLE"]["bias"] += 0.001

    def score_softsub(x):
        x["metrics"]["rows"][19]["metrics"]["SoftSub"]["variance"] += 0.01

    def drop_seed(x):
        x["metrics"]["rows"] = [r for r in x["metrics"]["rows"] if r["seed"] != 2021]

    def swap_in_dev(x):
        keep = [r for r in x["metrics"]["rows"] if r["seed"] != 2021]
        x["metrics"]["rows"] = keep + copy.deepcopy(devrows)

    def flip_target(x):
        for r in x["metrics"]["rows"]:
            if r["seed"] == 2003:
                r["target"] = "normal" if r["target"] == "abs" else "abs"

    def flip_estimator(x):
        mm = x["metrics"]["rows"][12]["metrics"]
        mm["SIMPLE"], mm["SoftSub"] = mm["SoftSub"], mm["SIMPLE"]

    tests = [("reorder: swap the rows of seeds 2001 and 2002 (abs)", swap_rows),
             ("reorder: swap the first two entries of the reported per-seed D", permute_reported),
             ("score change: SIMPLE bias of seed 2005 abs plus 0.001", score_simple),
             ("score change: SoftSub variance of seed 2010 normal plus 0.01", score_softsub),
             ("membership change: drop seed 2021", drop_seed),
             ("membership change: replace seed 2021 with development seed 501", swap_in_dev),
             ("label flip: swap the abs and normal labels of seed 2003", flip_target),
             ("label flip: swap the SIMPLE and SoftSub labels in seed 2007 abs", flip_estimator)]
    out = []
    for name, fn in tests:
        x = copy.deepcopy(data)
        fn(x)
        checks, _ = content_checks(x)
        failed = [c["name"] for c in checks if not c["ok"]]
        out.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=PKG)
    ap.add_argument("--out", default=None, help="path relative to the package; refuses to overwrite")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    data = load(root)
    with open(os.path.join(PKG, "results", "devcheck", "metrics.json")) as f:
        devrows = [r for r in json.load(f)["rows"] if r["seed"] == 501]
    checks, recomputed = content_checks(data)
    checks = file_checks(root, data) + checks
    tests = corruptions(data, devrows)
    inputs = ["results/extension/metrics.json", "results/extension/progress.jsonl", "results/extension/analysis.json",
              "results/extension-secondary/paired.json", "results/extension-run.json", "results/receipts/extension.json.gz"]
    rel_root = os.path.relpath(root, PKG)
    record = {
        "validator": "validate/validate_extension.py",
        "root": rel_root,
        "inputs": {os.path.normpath(os.path.join(rel_root, p)): sha256(os.path.join(root, p)) for p in inputs if os.path.exists(os.path.join(root, p))},
        "reference_inputs": {p: sha256(os.path.join(PKG, p)) for p in ["PROTOCOL.md", "results/freeze.json", "results/baseline/metrics.json", "results/devcheck/metrics.json"]},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": recomputed,
        "tolerances": {"copied values": EXACT, "validator bootstrap interval endpoints": BOOT_MARGIN,
                       "sign-flip p": "5 binomial standard errors at the exact p plus 1/200000"},
        "not_checked": ["the gradient estimators themselves (that needs the producer code; the clean rerun covers it)",
                        "the producer's bootstrap stream: the validator draws its own, so the interval is compared within 0.002"],
    }
    text = json.dumps(record, indent=1, default=float)
    if a.out:
        with open(os.path.join(PKG, a.out), "x") as f:
            f.write(text + "\n")
    print(f"passed={record['passed']}  checks {sum(c['ok'] for c in checks)} of {len(checks)} ok  "
          f"corruptions rejected {sum(t['rejected'] for t in tests)} of {len(tests)}")
    for c in checks:
        if not c["ok"]:
            print("FAIL", c["name"], c["detail"])
    for t in tests:
        print("rejected" if t["rejected"] else "NOT REJECTED", t["name"], t["failed_checks"][:3])
    print("mean D", recomputed.get("primary_endpoint"), "CI", recomputed.get("ci95_bootstrap_validator"), "exact p", recomputed.get("sign_flip_p_exact"))
    sys.exit(0 if record["passed"] else 1)


if __name__ == "__main__":
    main()
