import sys
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import matplotlib.pyplot as plt
import numpy as np
from clopperPearson import clopperPearson
from interval import (
    DISTRIBUTIONS,
    asymptoticInterval,
    horaInterval,
    medianInterval,
    studentInterval,
)

from pager import show

N = 10**3
Q = 0.95
sampleSizes = [10, 20, 30, 50, 60]

for title, draw, support, trueMean, trueMedian in DISTRIBUTIONS:
    # (name, interval(samples, Q), exact value the interval should contain)
    methods = [
        ("Asymptotic", asymptoticInterval, trueMean),
        ("Student", studentInterval, trueMean),
        ("Hora-Hora", partial(horaInterval, support=support), trueMean),
        ("Median", medianInterval, trueMedian),
    ]

    # coverage[i, j]: sample size i, method j; bounds of the interval for Q*
    coverage = np.empty((len(sampleSizes), len(methods)))
    bounds = np.empty((len(sampleSizes), len(methods), 2))
    for i, n in enumerate(sampleSizes):
        samples = draw((N, n))  # the same N samples for every method
        for j, (_, interval, exact) in enumerate(methods):
            lower, upper = interval(samples, Q)
            covered = ((lower <= exact) & (exact <= upper)).sum()
            coverage[i, j] = covered / N
            bounds[i, j] = clopperPearson(covered, N, Q)

    fig, axes = plt.subplots(2, 2, sharey=True, figsize=(12, 9))
    for j, ((name, _, _), ax) in enumerate(zip(methods, axes.flat)):
        ax.errorbar(
            sampleSizes,
            coverage[:, j],
            yerr=[coverage[:, j] - bounds[:, j, 0], bounds[:, j, 1] - coverage[:, j]],
            marker=".",
            capsize=4,
            label=f"Q*, N = {N}",
        )
        ax.axhline(y=Q, color="red", linestyle="--", label=f"Q = {Q}")
        ax.set_xticks(sampleSizes)
        ax.set_xlabel("n")
        ax.set_ylabel("Q*")
        ax.set_title(name)
        ax.legend()

    fig.suptitle(title)
    fig.tight_layout()
    show()
