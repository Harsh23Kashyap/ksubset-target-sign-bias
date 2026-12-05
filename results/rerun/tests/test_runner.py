import json
import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analyze  # noqa: E402
import run  # noqa: E402


def test_extension_refuses_without_seal(tmp_path):
    with pytest.raises(run.Refused, match="no seal"):
        run.run("extension", pkg=str(tmp_path), seeds=[1], samples=10)
    assert not (tmp_path / "results" / "extension").exists()


def test_extension_refuses_when_sealed_file_changed(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("sealed text")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(run.Refused, match="changed"):
        run.run("extension", pkg=str(tmp_path), seeds=[1], samples=10)


def test_run_is_write_once_and_analysis_runs(tmp_path):
    rows = run.run("devcheck", pkg=str(tmp_path), seeds=[1, 2, 3], samples=200)
    assert len(rows) == 6
    assert (tmp_path / "results" / "devcheck" / "metrics.json").exists()
    with pytest.raises(run.Refused, match="never overwritten"):
        run.run("devcheck", pkg=str(tmp_path), seeds=[1], samples=10)
    result = analyze.analyze(rows)
    assert result["primary"]["n"] == 3
    assert result["primary"]["decision"] in {"supported", "failed", "tie", "inconclusive"}
    assert set(result["orderings"]) == {"abs", "normal"}


def test_decision_rules():
    assert analyze.decide(0.03, [0.02, 0.04], 0.001) == "supported"
    assert analyze.decide(-0.03, [-0.04, -0.02], 0.001) == "failed"
    assert analyze.decide(0.001, [-0.005, 0.006], 0.6) == "tie"
    assert analyze.decide(0.01, [-0.01, 0.03], 0.2) == "inconclusive"


def test_sign_flip_p_exact_small():
    assert analyze.sign_flip_p([1.0, 1.0, 1.0]) == pytest.approx(0.25)
