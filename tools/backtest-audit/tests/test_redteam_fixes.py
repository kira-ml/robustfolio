"""Regression tests for the findings raised by the independent red team.

Each test names the failure it prevents, so a future change that reintroduces
the bug fails with an explanation rather than a bare assertion.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats as sps

from backtest_audit import (
    annualized_sharpe,
    audit_returns,
    dsr,
    expected_max_sharpe,
    max_drawdown,
    per_period_sharpe,
    psr,
)
from backtest_audit.cli import main as cli_main


def independent_psr(returns: np.ndarray, benchmark: float) -> float:
    """PSR written from the formula, not imported, to catch convention errors."""
    n = len(returns)
    sr = returns.mean() / returns.std(ddof=1)
    g3 = sps.skew(returns, bias=False)
    g4 = sps.kurtosis(returns, fisher=False, bias=False)
    denominator = math.sqrt(1.0 - g3 * sr + (g4 - 1.0) / 4.0 * sr * sr)
    return float(sps.norm.cdf((sr - benchmark) * math.sqrt(n - 1) / denominator))


def test_psr_matches_an_independent_formula_on_skewed_data() -> None:
    """Gaussian data hides sign errors in the skew term; this data does not."""
    rng = np.random.default_rng(3)
    returns = 0.04 - rng.gamma(shape=2.0, scale=0.02, size=300)
    assert sps.skew(returns, bias=False) < -0.2
    assert psr(pd.Series(returns), 0.0) == pytest.approx(independent_psr(returns, 0.0), abs=1e-12)


def test_annualized_sharpe_honours_the_periods_argument() -> None:
    """A daily series must not be annualized with sqrt(12)."""
    r = pd.Series(np.random.default_rng(4).normal(0.0004, 0.01, 500))
    assert annualized_sharpe(r, 252) == pytest.approx(per_period_sharpe(r) * math.sqrt(252))


def test_annualization_rejects_a_non_positive_period_count() -> None:
    with pytest.raises(ValueError):
        annualized_sharpe(pd.Series([0.01, 0.02]), 0)


def test_max_drawdown_refuses_returns_below_minus_one() -> None:
    """A -150% month would otherwise report a *smaller* drawdown than a bad month."""
    with pytest.raises(ValueError):
        max_drawdown(pd.Series([-1.5, 0.10]))


def test_total_returns_must_share_the_excess_index() -> None:
    """Equal lengths are not alignment."""
    excess = pd.Series([0.01, 0.02, 0.03], index=[1, 2, 3])
    total = pd.Series([0.02, 0.03, 0.04], index=[2, 3, 4])
    with pytest.raises(ValueError):
        audit_returns(excess, total_returns=total)


def test_expected_max_sharpe_matches_monte_carlo() -> None:
    """The deflation term is checked numerically, not only at the N=1 convention."""
    rng = np.random.default_rng(5)
    family_size = 10
    variance = 0.01
    draws = rng.normal(size=(200_000, family_size)).max(axis=1)
    monte_carlo = float(draws.mean() * math.sqrt(variance))
    assert expected_max_sharpe(variance, family_size) == pytest.approx(monte_carlo, abs=0.01)


def test_deflation_lowers_the_ratio_when_more_trials_are_declared() -> None:
    rng = np.random.default_rng(6)
    returns = pd.Series(rng.normal(0.004, 0.04, 180))
    trials = rng.normal(0.0, 0.04, 10)
    assert (
        dsr(returns, family_size=10, trial_sharpes_per_period=trials)
        < dsr(returns, family_size=1) - 1e-9
    )


def test_cli_reports_a_clean_error_for_a_missing_trial_set(tmp_path) -> None:
    csv = tmp_path / "returns.csv"
    csv.write_text("excess\n0.01\n-0.02\n0.03\n", encoding="utf-8")
    code = cli_main(["--csv", str(csv), "--column", "excess", "--family-size", "3"])
    assert code == 2


def test_markdown_memo_states_both_gates() -> None:
    from backtest_audit import render_markdown

    returns = pd.Series(
        [0.01, -0.02, 0.03, 0.005, -0.01, 0.02, 0.015, -0.005, 0.01, 0.004, -0.008, 0.012]
    )
    text = render_markdown(audit_returns(returns, benchmark_sr=0.5), title="Test memo")
    assert text.startswith("# Test memo")
    assert "PSR gate" in text
    assert "DSR gate" in text
    assert "Annualized Sharpe" in text


def test_cli_writes_a_markdown_memo(tmp_path) -> None:
    csv = tmp_path / "returns.csv"
    csv.write_text(
        "excess\n0.01\n-0.02\n0.03\n0.005\n-0.01\n0.02\n0.015\n-0.005\n0.01\n0.004\n-0.008\n0.012\n",
        encoding="utf-8",
    )
    memo = tmp_path / "memo.md"
    code = cli_main(["--csv", str(csv), "--column", "excess", "--markdown", str(memo)])
    assert code == 0
    assert memo.exists()
    assert "Annualized Sharpe" in memo.read_text(encoding="utf-8")


def test_memo_records_the_basis_and_the_null() -> None:
    from backtest_audit import render_markdown

    returns = pd.Series(
        [0.01, -0.02, 0.03, 0.005, -0.01, 0.02, 0.015, -0.005, 0.01, 0.004, -0.008, 0.012]
    )
    text = render_markdown(audit_returns(returns, benchmark_sr=0.5), title="Basis")
    assert "Periods per year" in text
    assert "family size one" in text
    assert "Null:" in text


def test_short_series_is_not_evaluated() -> None:
    result = audit_returns(pd.Series([0.01, -0.02, 0.03]))
    assert result.evaluable is False
    assert "CANNOT EVALUATE" in result.report()


def test_cli_refuses_to_overwrite_a_memo_without_force(tmp_path) -> None:
    csv = tmp_path / "returns.csv"
    csv.write_text(
        "excess\n0.01\n-0.02\n0.03\n0.005\n-0.01\n0.02\n0.015\n-0.005\n0.01\n0.004\n-0.008\n0.012\n",
        encoding="utf-8",
    )
    memo = tmp_path / "memo.md"
    args = ["--csv", str(csv), "--column", "excess", "--markdown", str(memo)]
    assert cli_main(args) == 0
    assert cli_main(args) == 2
    assert cli_main(args + ["--force"]) == 0
