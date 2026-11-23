"""Stationary block bootstrap (Politis & Romano, 1994)."""

from __future__ import annotations

import numpy as np

SEED = 20261123
MEAN_BLOCK = 6.0
REPS = 2000


def stationary_bootstrap_indices(
    n: int,
    *,
    mean_block: float = MEAN_BLOCK,
    reps: int = REPS,
    seed: int = SEED,
) -> np.ndarray:
    """``(reps, n)`` index matrix; geometric blocks with the given mean length.

    Vectorised: restarts are drawn in bulk and the position of the last restart
    is a running maximum.
    """
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n!r}")
    if mean_block <= 0.0:
        raise ValueError(f"mean_block must be > 0, got {mean_block!r}")
    if reps < 1:
        raise ValueError(f"reps must be >= 1, got {reps!r}")

    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, size=(reps, n))
    restart = rng.random(size=(reps, n)) < (1.0 / float(mean_block))
    restart[:, 0] = True

    positions = np.arange(n)
    last_restart = np.maximum.accumulate(np.where(restart, positions, -1), axis=1)
    offset = positions - last_restart
    base = np.take_along_axis(starts, last_restart, axis=1)
    return (base + offset) % n


def bootstrap_ci(
    values,
    statistic,
    *,
    level: float = 0.90,
    mean_block: float = MEAN_BLOCK,
    reps: int = REPS,
    seed: int = SEED,
) -> tuple[float, float]:
    """Percentile interval for ``statistic`` under the stationary bootstrap."""
    array = np.asarray(values, dtype=float)
    if array.ndim != 1:
        raise ValueError("values must be one-dimensional")
    if not 0.0 < level < 1.0:
        raise ValueError(f"level must be in (0, 1), got {level!r}")

    indices = stationary_bootstrap_indices(len(array), mean_block=mean_block, reps=reps, seed=seed)
    draws = np.array([statistic(array[row]) for row in indices], dtype=float)
    draws = draws[np.isfinite(draws)]
    if draws.size == 0:
        return float("nan"), float("nan")
    alpha = (1.0 - level) / 2.0
    low, high = np.quantile(draws, [alpha, 1.0 - alpha])
    return float(low), float(high)
