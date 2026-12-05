"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} claims projected, claims.json has {len(claims)}")

    metrics, primary = load("results/extension/metrics.json"), load("results/extension/analysis.json")["primary"]
    rows = {(r["seed"], r["target"]): r for r in metrics["rows"]}
    if [c["seed"] for c in data["cases"]] != metrics["seeds"]:
        problems.append("case seeds differ from metrics.json seeds")
    for i, case in enumerate(data["cases"]):
        code, text = rows.get((case["seed"], "abs")), rows.get((case["seed"], "normal"))
        if code is None or text is None:
            problems.append(f"seed {case['seed']} has no rows in metrics.json")
            continue
        expected = {"bias_code": code["metrics"]["SIMPLE"]["bias"], "bias_text": text["metrics"]["SIMPLE"]["bias"],
                    "closed_form_code": code["simple_closed_form_bias"], "closed_form_text": text["simple_closed_form_bias"],
                    "d": primary["d_per_seed"][i], "d_closed_form": primary["d_closed_form_per_seed"][i]}
        for key, value in expected.items():
            if case.get(key) != value:
                problems.append(f"seed {case['seed']} {key}: {case.get(key)} != {value}")
        if set(case) != set(expected) | {"seed"}:
            problems.append(f"seed {case['seed']} has unexpected fields {sorted(set(case) - set(expected) - {'seed'})}")

    expected_cohort = {"n": primary["n"], "mean_d": primary["mean_d"], "ci95": primary["ci95_bootstrap"], "tie_margin": 0.01,
                       "seeds_with_d_positive": primary["seeds_with_d_positive"]}
    if data["cohort"] != expected_cohort:
        problems.append(f"cohort differs: {data['cohort']} != {expected_cohort}")
    if "Tie margin: plus or minus 0.01" not in open(os.path.join(PKG, "PROTOCOL.md")).read():
        problems.append("PROTOCOL.md no longer states the 0.01 tie margin")

    digest = hashlib.sha256(open(os.path.join(PKG, "results/extension/metrics.json"), "rb").read()).hexdigest()
    if data["source"] != {"metrics": "results/extension/metrics.json", "metrics_sha256": digest, "validation": "results/extension-validation.json"}:
        problems.append("source block differs from the metrics file on disk")
    if not load("results/extension-validation.json")["passed"]:
        problems.append("results/extension-validation.json did not pass")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
