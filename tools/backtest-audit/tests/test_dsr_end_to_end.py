"""End-to-end calibration of the deflated Sharpe ratio at family_size > 1.

The deflation has two properties that a unit test of the formula cannot show:

1. **Size.** When the best of N null strategies is selected and then deflated,
   the false-positive rate must not exceed the nominal 5%. In small samples the
   procedure is conservative, which is acceptable.
2. **Power.** It must still detect a strong strategy. If both size and power
   were zero, the test would be decoration.

These are the checks that decide whether `family_size > 1` is usable at all.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from backtest_audit import dsr, dsr_pvalue


def _select_best(trials: np.ndarray) -> tuple[pd.Series, np.ndarray]:
    sharpes = trials.mean(axis=1) / trials.std(axis=1, ddof=1)
    best = int(np.argmax(sharpes))
    return pd.Series(trials[best]), sharpes


def test_dsr_does_not_exceed_nominal_size_under_selection() -> None:
    rng = np.random.default_rng(2026)
    replications = 300
    trials_count = 5
    months = 120
    hits = 0
    for _ in range(replications):
        trials = rng.normal(0.0, 0.04, size=(trials_count, months))
        series, sharpes = _select_best(trials)
        p_value = dsr_pvalue(
            dsr(series, family_size=trials_count, trial_sharpes_per_period=sharpes)
        )
        hits += p_value < 0.05
    rate = hits / replications
    assert rate <= 0.05, f"deflated false-positive rate {rate:.3f} exceeds the nominal 5%"


def test_dsr_retains_power_for_a_strong_strategy() -> None:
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
    assert rate >= 0.50, f"deflated power {rate:.3f} is too low to be useful at this sample size"
