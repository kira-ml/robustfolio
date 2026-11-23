"""Calibration tests: the statistics must be right, not merely self-consistent.

The property tests in ``test_metrics.py`` check definitions. These check the
thing a reviewer actually cares about: under a known data-generating process,
does the reported probability mean what it says?
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from backtest_audit import bootstrap_ci, dsr, dsr_pvalue, psr


def _null_series(rng: np.random.Generator, n: int = 120) -> pd.Series:
    return pd.Series(rng.normal(0.0, 0.04, n))


def test_psr_is_calibrated_under_the_null() -> None:
    """With no edge, PSR should exceed 0.95 about 5% of the time."""
    rng = np.random.default_rng(12345)
    simulations = 800
    exceed = sum(psr(_null_series(rng), 0.0) > 0.95 for _ in range(simulations))
    rate = exceed / simulations
    assert 0.02 <= rate <= 0.09, f"PSR false-positive rate {rate:.3f} is not near 0.05"


def test_dsr_pvalue_is_calibrated_under_the_null() -> None:
    """At family size one, the DSR p-value inherits the PSR's calibration."""
    rng = np.random.default_rng(54321)
    simulations = 800
    exceed = sum(
        dsr_pvalue(dsr(_null_series(rng), family_size=1)) < 0.05 for _ in range(simulations)
    )
    rate = exceed / simulations
    assert 0.02 <= rate <= 0.09, f"DSR false-positive rate {rate:.3f} is not near 0.05"


def test_block_bootstrap_coverage_under_iid() -> None:
    """A 90% interval should contain the sample mean about 90% of the time."""
    rng = np.random.default_rng(7)
    replications = 200
    covered = 0
    for _ in range(replications):
        sample = rng.normal(0.0, 0.04, 120)
        low, high = bootstrap_ci(
            sample, np.mean, level=0.90, mean_block=6, reps=200, seed=int(rng.integers(1e9))
        )
        covered += low <= 0.0 <= high
    rate = covered / replications
    assert 0.83 <= rate <= 0.97, f"iid coverage {rate:.3f} is not near 0.90"


def test_block_bootstrap_respects_serial_dependence() -> None:
    """Under AR(1) with rho=0.5, the interval must widen enough to keep coverage.

    This is the test an iid bootstrap would fail: it treats dependent months as
    independent evidence and undercovers. The tolerance is wide because the check
    is about whether the block structure works at all, not about a third decimal.
    """
    rng = np.random.default_rng(11)
    replications = 200
    covered = 0
    for _ in range(replications):
        shocks = rng.normal(0.0, 0.04, 240)
        sample = np.empty_like(shocks)
        sample[0] = shocks[0]
        for t in range(1, len(shocks)):
            sample[t] = 0.5 * sample[t - 1] + shocks[t]
        low, high = bootstrap_ci(
            sample, np.mean, level=0.90, mean_block=6, reps=200, seed=int(rng.integers(1e9))
        )
        covered += low <= 0.0 <= high
    rate = covered / replications
    assert 0.80 <= rate <= 0.97, f"AR(1) coverage {rate:.3f} is not near 0.90"
