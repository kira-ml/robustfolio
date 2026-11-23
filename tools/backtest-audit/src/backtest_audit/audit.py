"""One-call audit of a return series."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .metrics import (
    PERIODS_PER_YEAR,
    annualized_sharpe,
    cvar,
    dsr,
    dsr_pvalue,
    max_drawdown,
    psr,
)


@dataclass(frozen=True)
class AuditResult:
    n: int
    annualized_sharpe: float
    max_drawdown: float
    cvar_95: float
    psr_vs_benchmark: float
    dsr_pvalue: float
    benchmark_annualized: float
    family_size: int
    tail_basis: str
    periods_per_year: int
    evaluable: bool
    reason: str | None

    def report(self) -> str:
        lines = [
            f"observations       {self.n}",
            f"periods per year   {self.periods_per_year}",
            f"annualized Sharpe  {self.annualized_sharpe:.3f}",
            f"max drawdown       {self.max_drawdown:.1%}   ({self.tail_basis})",
            f"CVaR (5%)          {self.cvar_95:.2%}   ({self.tail_basis})",
            f"PSR vs benchmark   {self.psr_vs_benchmark:.3f}"
            f"   (benchmark SR {self.benchmark_annualized:.2f})",
            f"DSR p-value        {self.dsr_pvalue:.3f}   (family size {self.family_size})",
        ]
        if not self.evaluable:
            lines.append(f"CANNOT EVALUATE    {self.reason}")
        return "\n".join(lines)


def audit_returns(
    excess_returns,
    *,
    total_returns=None,
    benchmark_sr: float = 0.0,
    family_size: int = 1,
    trial_sharpes_per_period=None,
    periods_per_year: int = PERIODS_PER_YEAR,
) -> AuditResult:
    """Summarise a per-period excess-return series for audit.

    ``benchmark_sr`` is **annualized** for convenience; it is converted to
    per-period internally. ``trial_sharpes_per_period`` is required when
    ``family_size >= 2`` and must contain exactly that many per-period Sharpes.

    ``total_returns`` exists because drawdown and CVaR are **not** invariant to
    subtracting the risk-free rate. Pass the total-return series for portfolio
    tail metrics; leave it ``None`` and the report labels the tail metrics as
    computed on the excess series, which is a different object.

    ``periods_per_year`` must match the data (12 monthly, 252 daily). It is
    explicit rather than inferred, and it is never silently assumed.
    """
    if periods_per_year <= 0:
        raise ValueError(f"periods_per_year must be positive, got {periods_per_year!r}")

    excess = pd.Series(excess_returns).astype(float)
    if total_returns is None:
        series = excess.dropna()
        tail = series
        tail_basis = "excess series"
    else:
        total = pd.Series(total_returns).astype(float)
        if not excess.index.equals(total.index):
            raise ValueError(
                "excess_returns and total_returns must share the same index; "
                "length equality is not alignment"
            )
        mask = excess.notna() & total.notna()
        series = excess[mask]
        tail = total[mask]
        tail_basis = "total series"

    if series.empty:
        raise ValueError("excess_returns is empty after dropping missing values")

    benchmark_pp = float(benchmark_sr) / math.sqrt(periods_per_year)
    deflated = dsr(
        series,
        family_size=family_size,
        trial_sharpes_per_period=trial_sharpes_per_period,
    )

    sharpe = annualized_sharpe(series, periods_per_year=periods_per_year)
    evaluable = len(series) >= 12 and bool(np.isfinite(sharpe))
    reason = None
    if len(series) < 12:
        reason = f"only {len(series)} observations; at least 12 are required for inference"
    elif not np.isfinite(sharpe):
        reason = "Sharpe is undefined: the series is constant or degenerate"

    return AuditResult(
        n=int(len(series)),
        annualized_sharpe=sharpe,
        max_drawdown=max_drawdown(tail),
        cvar_95=cvar(tail, 0.05),
        psr_vs_benchmark=psr(series, benchmark_pp),
        dsr_pvalue=dsr_pvalue(deflated),
        benchmark_annualized=float(benchmark_sr),
        family_size=int(family_size),
        tail_basis=tail_basis,
        periods_per_year=int(periods_per_year),
        evaluable=evaluable,
        reason=reason,
    )
