"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
METRICS = "results/extension/metrics.json"
ANALYSIS = "results/extension/analysis.json"
VALIDATION = "results/extension-validation.json"
TIE_MARGIN_LINE = "Tie margin: plus or minus 0.01"


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def seed_cases():
    """One case per sealed seed: SIMPLE's measured and closed-form bias under both targets, and the paired differences."""
    metrics, primary = load(METRICS), load(ANALYSIS)["primary"]
    rows = {(r["seed"], r["target"]): r for r in metrics["rows"]}
    assert len(rows) == 42 and metrics["targets"] == ["abs", "normal"], "unexpected extension layout"
    cases = []
    for i, seed in enumerate(metrics["seeds"]):
        code, text = rows[(seed, "abs")], rows[(seed, "normal")]
        case = {
            "seed": seed,
            "bias_code": code["metrics"]["SIMPLE"]["bias"],
            "bias_text": text["metrics"]["SIMPLE"]["bias"],
            "closed_form_code": code["simple_closed_form_bias"],
            "closed_form_text": text["simple_closed_form_bias"],
            "d": primary["d_per_seed"][i],
            "d_closed_form": primary["d_closed_form_per_seed"][i],
        }
        assert abs(case["d"] - (case["bias_code"] - case["bias_text"])) < 1e-12, f"seed {seed}: D does not match its rows"
        assert abs(case["d_closed_form"] - (case["closed_form_code"] - case["closed_form_text"])) < 1e-12, f"seed {seed}: closed-form D does not match"
        cases.append(case)
    return cases


def cohort():
    primary = load(ANALYSIS)["primary"]
    protocol = open(os.path.join(PKG, "PROTOCOL.md")).read()
    assert TIE_MARGIN_LINE in protocol, "PROTOCOL.md no longer states the tie margin"
    return {"n": primary["n"], "mean_d": primary["mean_d"], "ci95": primary["ci95_bootstrap"], "tie_margin": 0.01,
            "seeds_with_d_positive": primary["seeds_with_d_positive"]}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["cases"] = seed_cases()
    data["cohort"] = cohort()
    data["source"] = {"metrics": METRICS, "metrics_sha256": sha256(os.path.join(PKG, METRICS)), "validation": VALIDATION}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
