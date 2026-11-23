"""Audit-grade statistics for return series.

Convention: Sharpe values are **per period** unless the name says
``annualized``. PSR and DSR are defined in per-period units; converting at the
wrong boundary is the most common way to produce a confident wrong answer.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats as sps

PERIODS_PER_YEAR = 12
EULER_MASCHERONI = 0.5772156649015329


def _clean(values) -> pd.Series:
    return pd.Series(values).dropna().astype(float)


def _require_simple_returns(r: pd.Series) -> None:
    """Refuse values at or below -100%: they are log returns or bad data.

    Compounding a return of -1.5 produces a negative wealth index; the
    peak-to-trough ratio then reports *less* risk for a larger loss, which is
    the worst possible failure mode for a risk metric.
    """
    if (r <= -1.0).any():
        raise ValueError(
            "returns at or below -1.0 are not simple returns; refusing to compute "
            "compounded risk metrics"
        )


def per_period_sharpe(excess) -> float:
    """Mean over standard deviation of a per-period excess-return series."""
    r = _clean(excess)
    if len(r) < 2 or r.max() == r.min():
        return float("nan")
    sd = float(r.std(ddof=1))
    if sd == 0.0 or not np.isfinite(sd):
        return float("nan")
    return float(r.mean() / sd)


def annualized_sharpe(excess, periods_per_year: int = PERIODS_PER_YEAR) -> float:
    """Per-period Sharpe scaled by ``sqrt(periods_per_year)``.

    ``periods_per_year`` is explicit because assuming 12 silently understates a
    daily series by a factor of 4.58.
    """
    if periods_per_year <= 0:
        raise ValueError(f"periods_per_year must be positive, got {periods_per_year!r}")
    sr = per_period_sharpe(excess)
    return float(sr * math.sqrt(periods_per_year)) if np.isfinite(sr) else float("nan")


def skew_kurt(returns) -> tuple[float, float]:
    """Bias-corrected skewness and **non-excess** kurtosis."""
    r = _clean(returns)
    if len(r) < 4:
        return float("nan"), float("nan")
    return float(sps.skew(r, bias=False)), float(sps.kurtosis(r, fisher=False, bias=False))


def max_drawdown(returns) -> float:
    """Worst peak-to-trough loss of the compounded series (negative or zero).

    Raises if any return is at or below -100%, because the compounded wealth
    index would be non-positive and the drawdown would be meaningless.
    """
    r = _clean(returns)
    if r.empty:
        return float("nan")
    _require_simple_returns(r)
    wealth = (1.0 + r).cumprod()
    peak = wealth.cummax()
    return float((wealth / peak - 1.0).min())


def cvar(returns, level: float = 0.05) -> float:
    """Mean of the worst ``level`` fraction of returns (a negative number)."""
    r = _clean(returns)
    if r.empty:
        return float("nan")
    _require_simple_returns(r)
    if not 0.0 < level < 1.0:
        raise ValueError(f"level must be in (0, 1), got {level!r}")
    threshold = float(r.quantile(level))
    tail = r[r <= threshold]
    return float(tail.mean()) if len(tail) else threshold


def psr(excess, benchmark_sr_per_period: float = 0.0) -> float:
    """Probabilistic Sharpe ratio, ``Phi((SR - SR*) sqrt(T-1) / sqrt(1 - g3 SR + ((g4-1)/4) SR^2))``.

    Raises when the denominator's argument is non-positive: that means the
    moments are inconsistent with the reported Sharpe, and a silent ``nan``
    would be a fabricated p-value.
    """
    r = _clean(excess)
    n = len(r)
    if n < 2:
        return float("nan")
    sr = per_period_sharpe(r)
    g3, g4 = skew_kurt(r)
    if not (np.isfinite(sr) and np.isfinite(g3) and np.isfinite(g4)):
        return float("nan")
    argument = 1.0 - g3 * sr + (g4 - 1.0) / 4.0 * sr * sr
    if argument <= 0.0:
        raise ValueError(
            f"PSR denominator is non-positive ({argument:.6g}) for SR={sr:.6g}, "
            f"skew={g3:.6g}, kurtosis={g4:.6g}, T={n}"
        )
    z = (sr - float(benchmark_sr_per_period)) * math.sqrt(n - 1) / math.sqrt(argument)
    return float(sps.norm.cdf(z))


def expected_max_sharpe(variance: float, family_size: int) -> float:
    """Expected maximum per-period Sharpe under ``family_size`` independent trials."""
    if family_size < 1:
        raise ValueError(f"family_size must be >= 1, got {family_size!r}")
    if family_size == 1:
        return 0.0
    if not np.isfinite(variance) or variance < 0.0:
        raise ValueError(f"variance must be finite and non-negative, got {variance!r}")
    gamma = EULER_MASCHERONI
    first = sps.norm.ppf(1.0 - 1.0 / family_size)
    second = sps.norm.ppf(1.0 - 1.0 / (family_size * math.e))
    return float(math.sqrt(variance) * ((1.0 - gamma) * first + gamma * second))


def dsr(
    excess,
    *,
    family_size: int = 1,
    trial_sharpes_per_period=None,
) -> float:
    """Deflated Sharpe ratio: PSR evaluated at the expected maximum Sharpe.

    With ``family_size=1`` the deflation term is zero by convention, so the DSR
    reduces to a PSR against zero. With ``family_size >= 2`` the trial Sharpes
    are required, because the variance of the family is the quantity being
    deflated against.
    """
    r = _clean(excess)
    n = len(r)
    if n < 2:
        return float("nan")
    sr = per_period_sharpe(r)

    if family_size == 1:
        variance = (1.0 + 0.5 * sr * sr) / n
    else:
        if trial_sharpes_per_period is None:
            raise ValueError(f"family_size={family_size} requires trial_sharpes_per_period")
        trials = _clean(trial_sharpes_per_period)
        if len(trials) != family_size:
            raise ValueError(f"family_size={family_size} but {len(trials)} trial Sharpes supplied")
        variance = float(trials.var(ddof=1))

    return psr(r, expected_max_sharpe(variance, family_size))


def dsr_pvalue(deflated: float) -> float:
    """``1 - DSR``, the quantity a 0.05 threshold is applied to."""
    return float(1.0 - deflated)
