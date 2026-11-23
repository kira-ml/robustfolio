"""Sanity tests for the audit primitives.

These are property tests, not golden-number tests: the point is that the
definitions hold, not that a particular seed produced a particular third
decimal.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from backtest_audit import (
    annualized_sharpe,
    audit_returns,
    bootstrap_ci,
    cvar,
    dsr,
    expected_max_sharpe,
    max_drawdown,
    per_period_sharpe,
    psr,
    stationary_bootstrap_indices,
)


def series(seed: int = 0, n: int = 120, mu: float = 0.008, sigma: float = 0.04) -> pd.Series:
    return pd.Series(np.random.default_rng(seed).normal(mu, sigma, n))


def test_sharpe_matches_manual_definition() -> None:
    r = series()
    assert per_period_sharpe(r) == pytest.approx(r.mean() / r.std(ddof=1))


def test_constant_series_has_no_sharpe() -> None:
    assert math.isnan(per_period_sharpe(pd.Series([0.01] * 24)))


def test_annualized_scaling() -> None:
    r = series()
    assert annualized_sharpe(r) == pytest.approx(per_period_sharpe(r) * math.sqrt(12))


def test_max_drawdown_known_path() -> None:
    # wealth: 1.10, then 0.55 -> a 50% drawdown
    assert max_drawdown(pd.Series([0.10, -0.50])) == pytest.approx(-0.50)


def test_cvar_is_mean_of_worst_tail() -> None:
    r = pd.Series([-0.10, -0.05, 0.00, 0.05, 0.10])
    assert cvar(r, 0.20) == pytest.approx(-0.10)


def test_psr_falls_as_the_benchmark_rises() -> None:
    r = series(mu=0.01)
    assert psr(r, 0.0) > psr(r, 0.2)


def test_dsr_with_one_trial_equals_psr_against_zero() -> None:
    r = series()
    assert dsr(r, family_size=1) == pytest.approx(psr(r, 0.0))


def test_expected_max_sharpe_is_zero_for_one_trial() -> None:
    assert expected_max_sharpe(0.01, 1) == 0.0


def test_dsr_requires_trial_sharpes_when_deflating() -> None:
    with pytest.raises(ValueError):
        dsr(series(), family_size=3)


def test_bootstrap_indices_shape_and_range() -> None:
    idx = stationary_bootstrap_indices(50, reps=10, mean_block=4, seed=1)
    assert idx.shape == (10, 50)
    assert idx.min() >= 0 and idx.max() < 50


def test_bootstrap_ci_contains_sample_mean() -> None:
    r = series(n=240)
    low, high = bootstrap_ci(r, np.mean, level=0.90, mean_block=6, reps=400, seed=2)
    assert low <= float(r.mean()) <= high


def test_audit_report_renders() -> None:
    result = audit_returns(series(), benchmark_sr=0.5, family_size=1)
    text = result.report()
    assert "annualized Sharpe" in text
    assert "DSR p-value" in text
    assert result.n == 120
