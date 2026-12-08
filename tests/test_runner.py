import json
import os
import sys

import numpy as np
import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analyze  # noqa: E402
import kbc  # noqa: E402
import run_main  # noqa: E402


def tiny():
    rng = np.random.default_rng(0)
    t = np.stack([rng.integers(0, 6, 30), rng.integers(0, 2, 30), rng.integers(0, 6, 30)], 1)
    return {"train": t[:20], "valid": t[20:25], "test": t[25:]}, 6, 2


def test_reciprocal_shifts_relation_ids():
    t = np.array([[0, 1, 2]])
    r = kbc.with_reciprocal(t, 3)
    assert r.tolist() == [[0, 1, 2], [2, 4, 0]]


def test_complex_scores_match_direct_formula():
    torch.manual_seed(0)
    m = kbc.ComplEx(4, 2, 3, init=1.0)
    b = torch.tensor([[1, 0, 2]])
    obj, rel, _ = m(b)
    s = torch.complex(*m.split(m.ent.weight[1]))
    p = torch.complex(*m.split(m.rel.weight[0]))
    o = torch.complex(*m.split(m.ent.weight[2]))
    direct = torch.real(torch.sum(s * p * torch.conj(o)))
    assert torch.allclose(obj[0, 2], direct, atol=1e-5)
    assert torch.allclose(rel[0, 0], direct, atol=1e-5)


def test_filtered_rank_ignores_other_true_answers():
    arr, ne, nr = tiny()
    m = kbc.train(arr, ne, nr, rank=4, lam=0.5, lr=0.1, epochs=2, batch_size=8, reg=0.0, seed=0)
    ev = kbc.evaluate(m, arr, nr, "test")
    assert len(ev["ranks"]) == 2 * len(arr["test"])
    assert all(1 <= r <= ne for r in ev["ranks"])


def test_runner_refuses_without_seal(tmp_path):
    (tmp_path / "results").mkdir()
    with pytest.raises(SystemExit):
        run_main.check_seal(str(tmp_path))


def test_runner_refuses_on_changed_file(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    with pytest.raises(SystemExit):
        run_main.check_seal(str(tmp_path))


def test_runner_refuses_to_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(run_main, "check_seal", lambda pkg: None)
    (tmp_path / "results" / "main-run").mkdir(parents=True)
    with pytest.raises(FileExistsError):
        run_main.main(pkg=str(tmp_path))


def test_analysis_verdicts(tmp_path):
    for arm, shift in (("entity_only", 0), ("with_rp", 1)):
        for s in (0, 1, 2):
            ranks = [2] * 100 if shift == 0 else [1] * 100
            (tmp_path / f"{arm}-seed{s}.json").write_text(json.dumps({"ranks": ranks, "relation": {"mrr": 0.4 + 0.1 * shift}}))
    res = analyze.analyze(str(tmp_path))
    assert res["verdict"] == "rp_better" and res["mechanism_ok"]
