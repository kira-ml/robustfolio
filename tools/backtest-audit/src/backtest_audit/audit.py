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

    def report(self) -> str:
        return "\n".join(
            [
                f"observations       {self.n}",
                f"annualized Sharpe  {self.annualized_sharpe:.3f}",
                f"max drawdown       {self.max_drawdown:.1%}",
                f"CVaR (5%)          {self.cvar_95:.2%}",
                f"PSR vs benchmark   {self.psr_vs_benchmark:.3f}"
                f"   (benchmark SR {self.benchmark_annualized:.2f})",
                f"DSR p-value        {self.dsr_pvalue:.3f}   (family size {self.family_size})",
            ]
        )


def audit_returns(
    excess_returns,
    *,
    benchmark_sr: float = 0.0,
    family_size: int = 1,
    trial_sharpes_per_period=None,
) -> AuditResult:
    """Summarise a per-period excess-return series for audit.

    ``benchmark_sr`` is **annualized** for convenience; it is converted to
    per-period internally. ``trial_sharpes_per_period`` is required when
    ``family_size >= 2`` and must contain exactly that many per-period Sharpes.
    """
    series = pd.Series(excess_returns).dropna().astype(float)
    if series.empty:
        raise ValueError("excess_returns is empty after dropping missing values")

    benchmark_pp = float(benchmark_sr) / math.sqrt(PERIODS_PER_YEAR)
    deflated = dsr(
        series,
        family_size=family_size,
        trial_sharpes_per_period=trial_sharpes_per_period,
    )

    return AuditResult(
        n=int(len(series)),
        annualized_sharpe=annualized_sharpe(series),
        max_drawdown=max_drawdown(series),
        cvar_95=cvar(series, 0.05),
        psr_vs_benchmark=psr(series, benchmark_pp),
        dsr_pvalue=dsr_pvalue(deflated),
        benchmark_annualized=float(benchmark_sr),
        family_size=int(family_size),
    )
