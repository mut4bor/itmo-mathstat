import numpy as np
from scipy.stats import binom, kstwo, norm
from scipy.stats import t as student

mathExpect = 0
dispersion = 1

rng = np.random.default_rng(2026)

# (title, draw(size), support [a, b] or None if unbounded,
#  true mathematical expectation, true median)
DISTRIBUTIONS = [
    (
        "Normal",
        lambda size: rng.normal(mathExpect, np.sqrt(dispersion), size),
        None,
        mathExpect,
        mathExpect,
    ),
    ("Uniform", lambda size: rng.uniform(-1, 1, size), (-1, 1), 0, 0),
    (
        "Exponential(1) - 1",
        lambda size: rng.exponential(1, size) - 1,
        None,
        0,
        np.log(2) - 1,
    ),
]


# x̄ ∓ u((1 + Q) / 2) * s / sqrt(n), over the last axis of samples
def asymptoticInterval(samples, Q):
    samples = np.asarray(samples)
    n = samples.shape[-1]
    mean = samples.mean(axis=-1)
    halfWidth = norm.ppf((1 + Q) / 2) * samples.std(axis=-1, ddof=1) / np.sqrt(n)
    return mean - halfWidth, mean + halfWidth


# x̄ ∓ t((1 + Q) / 2, n - 1) * s / sqrt(n), over the last axis of samples
def studentInterval(samples, Q):
    samples = np.asarray(samples)
    n = samples.shape[-1]
    mean = samples.mean(axis=-1)
    halfWidth = (
        student.ppf((1 + np.asarray(Q)) / 2, n - 1)
        * samples.std(axis=-1, ddof=1)
        / np.sqrt(n)
    )
    return mean - halfWidth, mean + halfWidth


# Hora & Hora: x̄ ∓ (b - a) * d(n, Q), d = Q-quantile of the Kolmogorov
# statistic sup|Fn - F|. [a, b] is the support; if it is unbounded (None),
# the range max - min of every sample stands in for b - a.
def horaInterval(samples, Q, support=None):
    samples = np.asarray(samples)
    n = samples.shape[-1]
    if support is None:
        span = np.ptp(samples, axis=-1)
    else:
        a, b = support
        span = b - a
    mean = samples.mean(axis=-1)
    halfWidth = span * kstwo.ppf(Q, n)
    return mean - halfWidth, mean + halfWidth


# [X_(k), X_(n - k + 1)] with the largest k such that
# P(k <= Bin(n, 1/2) <= n - k) >= Q, over the last axis of samples
def medianInterval(samples, Q):
    samples = np.asarray(samples)
    n = samples.shape[-1]
    ranks = np.arange(1, n // 2 + 1)
    k = ranks[2 * binom.cdf(ranks - 1, n, 0.5) <= 1 - Q][-1]
    ordered = np.sort(samples, axis=-1)
    return ordered[..., k - 1], ordered[..., n - k]
