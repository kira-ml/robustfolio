"""backtest_audit: audit a backtest before you believe it."""

from __future__ import annotations

__version__ = "0.1.0"

from .audit import AuditResult, audit_returns
from .bootstrap import bootstrap_ci, stationary_bootstrap_indices
from .metrics import (
    annualized_sharpe,
    cvar,
    dsr,
    dsr_pvalue,
    expected_max_sharpe,
    max_drawdown,
    per_period_sharpe,
    psr,
    skew_kurt,
)
from .report import render_markdown

__all__ = [
    "AuditResult",
    "annualized_sharpe",
    "audit_returns",
    "bootstrap_ci",
    "cvar",
    "dsr",
    "dsr_pvalue",
    "expected_max_sharpe",
    "max_drawdown",
    "per_period_sharpe",
    "psr",
    "render_markdown",
    "skew_kurt",
    "stationary_bootstrap_indices",
]
