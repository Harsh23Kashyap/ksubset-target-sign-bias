"""Baseline, development check and sealed extension runs. Every output directory is write-once."""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))

import ksubset as ks  # noqa: E402
from prt import integrity  # noqa: E402

SAMPLES = 10000
PAPER_SEEDS = [1234, 1067, 9198, 9453, 6240, 7044, 1755, 7898, 3131, 1277]
DEV_SEEDS = list(range(501, 511))
EVAL_FIRST_SEED = 2001
EVAL_SIZE = 21
EVAL_SEEDS = list(range(EVAL_FIRST_SEED, EVAL_FIRST_SEED + EVAL_SIZE))

MODES = {
    "baseline": (PAPER_SEEDS, ["abs"], "results/baseline"),
    "devcheck": (DEV_SEEDS, ["abs", "normal"], "results/devcheck"),
    "extension": (EVAL_SEEDS, ["abs", "normal"], "results/extension"),
}


class Refused(RuntimeError):
    pass


def run(mode, pkg=PKG, seeds=None, samples=SAMPLES):
    default_seeds, targets, outdir = MODES[mode]
    seeds = default_seeds if seeds is None else seeds
    if mode == "extension":
        if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
            raise Refused("no seal at results/freeze.json; the extension runs only after the protocol is sealed")
        changed = integrity.check_seal(pkg)
        if changed:
            raise Refused(f"sealed files changed: {changed}")
    out = os.path.join(pkg, outdir)
    if os.path.exists(out):
        raise Refused(f"{outdir} exists; results are never overwritten (write an AMENDMENT and use a new directory)")
    os.makedirs(out)
    progress = os.path.join(out, "progress.jsonl")
    rows = []
    for seed in seeds:
        for target in targets:
            started = time.time()
            theta, b = ks.draw_task(seed, target)
            exact, grads = ks.gradients(theta, b, samples, seed)
            row = {
                "seed": seed, "target": target, "samples": samples,
                "metrics": {name: ks.metrics(grads[name], exact) for name in ks.ESTIMATORS},
                "simple_closed_form_bias": ks.simple_closed_form(theta, b),
                "seconds": round(time.time() - started, 3),
            }
            integrity.append_progress(progress, {"seed": seed, "target": target, "seconds": row["seconds"]})
            rows.append(row)
    with integrity.open_new(os.path.join(out, "metrics.json")) as f:
        json.dump({"mode": mode, "seeds": seeds, "targets": targets, "samples": samples, "rows": rows}, f, indent=1)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=sorted(MODES))
    args = parser.parse_args()
    try:
        rows = run(args.mode)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        sys.exit(2)
    print(f"{args.mode}: {len(rows)} rows written")


if __name__ == "__main__":
    main()
