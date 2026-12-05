import os
import sys

import numpy as np
import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import ksubset as ks  # noqa: E402


@pytest.fixture(scope="module")
def task():
    theta, b = ks.draw_task(7, "abs")
    return theta, b, ks.all_states()


def test_state_count(task):
    assert task[2].shape == (252, 10)
    assert torch.all(task[2].sum(1) == 5)


def test_dp_marginals_match_enumeration(task):
    theta, _, states = task
    assert torch.allclose(ks.marginals(theta), ks.marginals_by_enumeration(theta[None], states)[0], atol=1e-12)


def test_jacobian_is_covariance(task):
    theta, _, states = task
    p = ks.pmf(theta, states)
    mu = p @ states
    cov = (states - mu).T @ ((states - mu) * p[:, None])
    assert torch.allclose(ks.marginals_jacobian(theta), cov, atol=1e-10)


def test_exact_gradient_is_linear_form(task):
    theta, b, states = task
    assert torch.allclose(ks.exact_gradient(theta, b, states), -2.0 * ks.marginals_jacobian(theta) @ b, atol=1e-10)


def test_targets_share_draw():
    t_abs, b_abs = ks.draw_task(11, "abs")
    t_norm, b_norm = ks.draw_task(11, "normal")
    assert torch.equal(t_abs, t_norm)
    assert torch.equal(b_abs, b_norm.abs())
    rng = np.random.RandomState(11)
    assert np.allclose(t_abs.numpy(), rng.randn(10))


def test_top_k_and_noise_shapes():
    z = ks.top_k(torch.tensor([[0.1, 3.0, -1.0, 2.0]], dtype=ks.DTYPE), k=2)
    assert z.tolist() == [[0.0, 1.0, 0.0, 1.0]]
    assert ks.sum_of_gamma_noise(4, 10, np.random.RandomState(0)).shape == (4, 10)


def test_exact_metrics_are_zero(task):
    theta, b, states = task
    exact = ks.exact_gradient(theta, b, states)
    m = ks.metrics(exact.expand(100, -1), exact)
    assert abs(m["bias"]) < 1e-12 and abs(m["variance"]) < 1e-12 and abs(m["distance_mean"]) < 1e-12


def test_estimators_run_and_simple_mean_matches_closed_form(task):
    theta, b, _ = task
    exact, grads = ks.gradients(theta, b, 4000, 3)
    for name in ks.ESTIMATORS:
        assert grads[name].shape == (4000, 10)
        assert torch.isfinite(grads[name]).all()
    jac, mu = ks.marginals_jacobian(theta), ks.marginals(theta)
    assert torch.allclose(grads["SIMPLE"].mean(0), 2.0 * jac @ (mu - b), atol=0.05)
    assert abs(ks.metrics(grads["SIMPLE"], exact)["bias"] - ks.simple_closed_form(theta, b)) < 0.02


def test_sfe_is_unbiased_in_expectation(task):
    theta, b, states = task
    exact, grads = ks.gradients(theta, b, 20000, 5)
    assert ks.metrics(grads["SFE"], exact)["bias"] < 0.05
