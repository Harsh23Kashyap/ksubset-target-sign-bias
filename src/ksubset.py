"""Synthetic k-subset gradient task from SIMPLE (Ahmed, Zeng, Niepert, Van den Broeck, ICLR 2023, arXiv 2210.01941v2, Section 5.1).

Written fresh from the paper's text for this package. The authors' notebook is under a noncommercial
license with no right to sublicense, so none of it is copied here.

Task: p(z) is proportional to exp(theta . z) over the C(n, k) binary vectors with exactly k ones, and the
loss is f(z) = ||z - b||^2. Each estimator returns one gradient per sample, shape (samples, n).
"""
import itertools
import math

import numpy as np
import torch
import torch.nn.functional as F

N, K = 10, 5
LAMBDA = 2.5
SOFTSUB_TEMPERATURE = 2.0
GAMMA_KAPPA, GAMMA_TAU, GAMMA_TERMS = 5.0, 1.0, 10
DTYPE = torch.float64
ESTIMATORS = ["Exact", "SoftSub", "IMLE", "SFE", "SIMPLE-F", "SIMPLE-B", "SIMPLE"]


def all_states(n=N, k=K):
    combs = list(itertools.combinations(range(n), k))
    assert len(combs) == math.comb(n, k)
    x = torch.zeros(len(combs), n, dtype=DTYPE)
    for row, comb in enumerate(combs):
        x[row, list(comb)] = 1.0
    return x


def draw_task(seed, target, n=N):
    """theta ~ N(0, I) and then one more N(0, I) draw from the same stream, as the released code orders them.

    target "abs" takes |draw| (what the released code does); "normal" keeps the draw (what Section 5.1 states).
    Both targets share the draw, so a seed gives a paired comparison that differs only in the signs of b.
    """
    rng = np.random.RandomState(seed)
    theta = rng.randn(n)
    draw = rng.randn(n)
    if target == "abs":
        b = np.abs(draw)
    elif target == "normal":
        b = draw
    else:
        raise ValueError(target)
    return torch.tensor(theta, dtype=DTYPE), torch.tensor(b, dtype=DTYPE)


def loss(z, b):
    return ((z - b) ** 2).sum(-1)


def loss_grad_z(z, b):
    return 2.0 * (z - b)


def pmf(theta, states):
    return torch.softmax(states @ theta, dim=-1)


def exact_gradient(theta, b, states):
    th = theta.clone().requires_grad_(True)
    expected = (pmf(th, states) * loss(states, b)).sum()
    (grad,) = torch.autograd.grad(expected, th)
    return grad


def log_prob_exactly_k(log_p, log_1mp, k=K):
    """Algorithm 1: log Pr(sum of z = k) for independent z_i, by the O(nk) recurrence over prefixes."""
    p, q = log_p.exp(), log_1mp.exp()
    a = [torch.ones((), dtype=log_p.dtype)] + [torch.zeros((), dtype=log_p.dtype)] * k
    for i in range(log_p.shape[-1]):
        a = [a[0] * q[i]] + [a[j] * q[i] + a[j - 1] * p[i] for j in range(1, k + 1)]
    return torch.log(a[k])


def marginals(theta, k=K):
    """Theorem 1: d log Pr(sum = k) / d log p_i, holding log(1 - p_i) fixed, is p(z_i = 1 | sum = k)."""
    return torch.func.grad(log_prob_exactly_k, argnums=0)(F.logsigmoid(theta), F.logsigmoid(-theta), k)


def marginals_jacobian(theta, k=K):
    return torch.func.jacfwd(lambda th: marginals(th, k))(theta)


def marginals_by_enumeration(thetas, states):
    return torch.softmax(thetas @ states.T, dim=-1) @ states


def exact_samples(theta, states, count, gen):
    idx = torch.multinomial(pmf(theta, states), count, replacement=True, generator=gen)
    return states[idx]


def exact_samples_rows(thetas, states, gen):
    probs = torch.softmax(thetas @ states.T, dim=-1)
    idx = torch.multinomial(probs, 1, generator=gen).squeeze(-1)
    return states[idx]


def sum_of_gamma_noise(count, n, rng):
    """Perturb-and-MAP noise of I-MLE: (tau / kappa) * (sum_j Gamma(1 / kappa, kappa / j) - log s), j = 1..s."""
    scales = GAMMA_KAPPA / np.arange(1, GAMMA_TERMS + 1)
    draws = rng.gamma(1.0 / GAMMA_KAPPA, scales, size=(count, n, GAMMA_TERMS)).sum(-1)
    return torch.tensor((GAMMA_TAU / GAMMA_KAPPA) * (draws - math.log(GAMMA_TERMS)), dtype=DTYPE)


def top_k(scores, k=K):
    out = torch.zeros_like(scores)
    return out.scatter(-1, scores.topk(k, dim=-1).indices, 1.0)


def est_sfe(theta, b, states, count, gen, rng):
    z = exact_samples(theta, states, count, gen)
    mu = pmf(theta, states) @ states
    return loss(z, b)[:, None] * (z - mu)


def est_simple(theta, b, states, count, gen, rng):
    z = exact_samples(theta, states, count, gen)
    jac = marginals_jacobian(theta)
    return loss_grad_z(z, b) @ jac.T


def est_simple_f(theta, b, states, count, gen, rng):
    z = exact_samples(theta, states, count, gen)
    z_q = exact_samples_rows(theta - LAMBDA * loss_grad_z(z, b), states, gen)
    return z - z_q


def est_simple_b(theta, b, states, count, gen, rng):
    eps = sum_of_gamma_noise(count, theta.shape[-1], rng)
    z = top_k(theta + eps)
    theta_q = theta - LAMBDA * loss_grad_z(z, b)
    return marginals(theta)[None, :] - marginals_by_enumeration(theta_q, states)


def est_imle(theta, b, states, count, gen, rng):
    eps = sum_of_gamma_noise(count, theta.shape[-1], rng)
    z = top_k(theta + eps)
    z_q = top_k(theta - LAMBDA * loss_grad_z(z, b) + eps)
    return z - z_q


def est_softsub(theta, b, states, count, gen, rng, k=K, temperature=SOFTSUB_TEMPERATURE):
    """Relaxed Gumbel top-k of Xie and Ermon (2019) on log sigmoid(theta), differentiated with autograd."""
    th = theta.expand(count, -1).clone().requires_grad_(True)
    u = torch.rand(th.shape, dtype=DTYPE, generator=gen)
    w = F.logsigmoid(th) - torch.log(-torch.log(u))
    onehot = torch.zeros_like(w)
    khot = torch.zeros_like(w)
    for _ in range(k):
        w = w + torch.log(torch.clamp(1.0 - onehot, min=1e-7))
        onehot = torch.softmax(w / temperature, dim=-1)
        khot = khot + onehot
    loss(khot, b).sum().backward()
    return th.grad.detach()


ESTIMATOR_FUNCS = {"SoftSub": est_softsub, "IMLE": est_imle, "SFE": est_sfe,
                   "SIMPLE-F": est_simple_f, "SIMPLE-B": est_simple_b, "SIMPLE": est_simple}


def gradients(theta, b, count, seed):
    states = all_states(theta.shape[-1])
    exact = exact_gradient(theta, b, states)
    out = {"Exact": exact.expand(count, -1)}
    for offset, name in enumerate(ESTIMATOR_FUNCS):
        gen = torch.Generator().manual_seed(seed * 100 + offset)
        rng = np.random.RandomState(seed * 100 + offset)
        out[name] = ESTIMATOR_FUNCS[name](theta, b, states, count, gen, rng)
    return exact, out


def metrics(grads, exact):
    """Figure 1 metrics on cosine distance: bias, variance, and mean and sd of the per-sample distance."""
    mean = grads.mean(0)
    dist = 1.0 - F.cosine_similarity(exact[None, :], grads, dim=1)
    return {
        "bias": float(1.0 - F.cosine_similarity(exact, mean, dim=0)),
        "variance": float(F.cosine_similarity(grads, mean[None, :], dim=1).var()),
        "distance_mean": float(dist.mean()),
        "distance_sd": float(dist.std()),
    }


def simple_closed_form(theta, b):
    """On the support z_i^2 = z_i and sum z = k, so f(z) = k + ||b||^2 - 2 b . z is linear in z.

    Then the exact gradient is -2 J b with J = Cov(z), and the SIMPLE mean is 2 J (mu - b), so the
    infinite-sample bias of SIMPLE is 1 - cos(-J b, J (mu - b)).
    """
    jac = marginals_jacobian(theta)
    mu = marginals(theta)
    return float(1.0 - F.cosine_similarity(-(jac @ b), jac @ (mu - b), dim=0))
