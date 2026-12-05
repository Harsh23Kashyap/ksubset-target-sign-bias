"""Run one mode of run.py as a single receipted call, kept at results/receipts/<mode>.json.gz."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402

INPUTS = ["src/ksubset.py", "scripts/run.py", "scripts/analyze.py", "environment/uv.lock"]


def main():
    mode = sys.argv[1]
    receipt = integrity.run_with_receipt(
        [sys.executable, os.path.join(PKG, "scripts", "run.py"), mode],
        os.path.join(PKG, "results", "receipts", f"{mode}.json.gz"),
        cwd=PKG, timeout=3600, inputs=[os.path.join(PKG, p) for p in INPUTS],
    )
    print(receipt["stdout"], receipt["stderr"], f"returncode {receipt['returncode']}, {receipt['seconds']} s", sep="\n")
    sys.exit(0 if receipt["returncode"] == 0 else 1)


if __name__ == "__main__":
    main()
