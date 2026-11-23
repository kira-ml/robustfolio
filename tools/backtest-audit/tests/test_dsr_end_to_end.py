"""End-to-end calibration of the deflated Sharpe ratio at family_size > 1.

The deflation has two properties that a unit test of the formula cannot show:

1. **Size.** When the best of N null strategies is selected and then deflated,
   the false-positive rate must stay well below nominal. The bound is 2.5%: a 2x
   under-deflation produces about 3.5% in this configuration, so the margin is
   deliberate rather than a boundary coincidence.
2. **Power.** It must still detect a strong strategy, but not with suspiciously
   perfect power: if deflation is disabled entirely, power approaches 1.0.

Together the two bounds catch both over- and under-deflation.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from backtest_audit import dsr, dsr_pvalue

SIZE_BOUND = 0.025
POWER_BOUND_LOW = 0.50
POWER_BOUND_HIGH = 0.95


def _select_best(trials: np.ndarray) -> tuple[pd.Series, np.ndarray]:
    sharpes = trials.mean(axis=1) / trials.std(axis=1, ddof=1)
    best = int(np.argmax(sharpes))
    return pd.Series(trials[best]), sharpes


def _false_positive_rate(seed: int, replications: int, trials_count: int, months: int) -> int:
    rng = np.random.default_rng(seed)
    hits = 0
    for _ in range(replications):
        trials = rng.normal(0.0, 0.04, size=(trials_count, months))
        series, sharpes = _select_best(trials)
        p_value = dsr_pvalue(
            dsr(series, family_size=trials_count, trial_sharpes_per_period=sharpes)
        )
        hits += p_value < 0.05
    return hits


def test_dsr_stays_below_a_tight_size_bound_across_seeds() -> None:
    """A 2x under-deflation yields 5%; the bound must reject that, not sit on it."""
    replications = 200
    total = 0
    hits = 0
    for seed in range(5):
        hits += _false_positive_rate(2026 + seed, replications, 5, 120)
        total += replications
    rate = hits / total
    assert rate < SIZE_BOUND, (
        f"deflated false-positive rate {rate:.4f} over {total} replications is not "
        f"below {SIZE_BOUND}; a 2x under-deflation produces about 3.5% here, so the "
        "bound must reject it with margin"
    )


def test_dsr_retains_power_without_becoming_suspiciously_perfect() -> None:
    rng = np.random.default_rng(99)
    replications = 200
    trials_count = 5
    months = 240
    monthly_mean = 0.012  # roughly 1.0 annualized Sharpe at 4% monthly volatility
    hits = 0
    for _ in range(replications):
        trials = rng.normal(0.0, 0.04, size=(trials_count, months))
        trials[0] = rng.normal(monthly_mean, 0.04, size=months)
        series, sharpes = _select_best(trials)
        p_value = dsr_pvalue(
            dsr(series, family_size=trials_count, trial_sharpes_per_period=sharpes)
        )
        hits += p_value < 0.05
    rate = hits / replications
    assert POWER_BOUND_LOW <= rate <= POWER_BOUND_HIGH, (
        f"deflated power {rate:.3f} is outside [{POWER_BOUND_LOW}, {POWER_BOUND_HIGH}]; "
        "below means no power, above means deflation is not being applied"
    )
