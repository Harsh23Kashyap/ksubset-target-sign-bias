"""Check a seed-bench export against the site's data.json and, when present, the raw extension rows.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when every exported value, the provenance block and the claim ids match; exit 1 otherwise.
"""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
FIELDS = ("bias_code", "bias_text", "closed_form_code", "closed_form_text", "d", "d_closed_form")


def find_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return path
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def main(path):
    export = json.load(open(path))
    data = json.load(open(find_data()))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if export.get("schema") != 1 or export.get("kind") != "seed-evidence":
        problems.append("not a seed-evidence export (schema 1)")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("export was made from different data (data_sha256 differs)")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not export.get("claim_ids") or not set(export["claim_ids"]) <= known:
        problems.append(f"claim ids missing or unknown: {export.get('claim_ids')}")
    cases = {c["seed"]: c for c in data["cases"]}
    exported = export.get("cases") or []
    if not exported:
        problems.append("export holds no cases")
    rows = {}
    metrics_path = os.path.join(PKG, "results", "extension", "metrics.json")
    if os.path.exists(metrics_path):
        rows = {(r["seed"], r["target"]): r for r in json.load(open(metrics_path))["rows"]}
    for case in exported:
        ref = cases.get(case.get("seed"))
        if ref is None:
            problems.append(f"seed {case.get('seed')} is not one of the 21 sealed seeds")
            continue
        for key in FIELDS:
            if case.get(key) != ref[key]:
                problems.append(f"seed {ref['seed']} {key}: {case.get(key)} != {ref[key]}")
        if abs(case.get("d", 0) - (case.get("bias_code", 0) - case.get("bias_text", 0))) > 1e-12:
            problems.append(f"seed {ref['seed']}: d is not bias_code minus bias_text")
        if rows:
            raw = (rows[(ref["seed"], "abs")]["metrics"]["SIMPLE"]["bias"], rows[(ref["seed"], "normal")]["metrics"]["SIMPLE"]["bias"])
            if (case.get("bias_code"), case.get("bias_text")) != raw:
                problems.append(f"seed {ref['seed']}: bias values differ from results/extension/metrics.json")
    if export.get("source", {}).get("metrics_sha256") != data["source"]["metrics_sha256"]:
        problems.append("source metrics hash differs")
    for p in problems:
        print("FAIL", p)
    seeds = ", ".join(str(c.get("seed")) for c in exported)
    print("export check", "FAIL" if problems else f"PASS ({len(exported)} case(s): {seeds})")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
