"""Apply the audit to the two papers' own return series.

This is the cross-check neither paper had: the toolkit consumes the committed
return series and must reproduce the published annualized Sharpe ratios. If it
does not, the disagreement is a finding about the paper, not about the tool.

The comparison calls :func:`backtest_audit.annualized_sharpe`, not a local
formula. An earlier version recomputed Sharpe in pandas, which meant the
example could pass while the library was broken; the red team caught it.

Run from the robustfolio checkout:

    PYTHONPATH=tools/backtest-audit/src python tools/backtest-audit/examples/audit_papers.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from backtest_audit import annualized_sharpe, audit_returns

# Published annualized net excess Sharpe, from each paper's results table.
ROBUSTFOLIO_PUBLISHED = {
    "B1": 0.5482,
    "B2": 0.4519,
    "B3": 0.7896,
    "B4": 0.1820,
    "B5": 0.7843,
    "M1": 0.7860,
    "M2": 0.8538,
}

EPISTEMIC_PUBLISHED = {
    "B1_equal_weight": 0.6732,
    "B3_CVaR": 0.7978,
    "B5_DRO_point": 0.7978,
    "M1_reduced": 0.8160,
}

TOLERANCE = 1e-3
PERIODS_PER_YEAR = 12


def sharpe_table(frame: pd.DataFrame) -> pd.Series:
    """Annualized Sharpe per column, computed by the library under test."""
    return pd.Series(
        {column: annualized_sharpe(frame[column], PERIODS_PER_YEAR) for column in frame.columns}
    )


def compare(name: str, computed: pd.Series, published: dict[str, float]) -> list[float]:
    print(f"\n{name}: computed vs published")
    print(f"{'series':<18}{'computed':>10}{'published':>11}{'delta':>10}")
    deltas = []
    for key, expected in published.items():
        actual = float(computed[key])
        delta = actual - expected
        deltas.append(delta)
        print(f"{key:<18}{actual:>10.4f}{expected:>11.4f}{delta:>10.5f}")
    if not all(np.isfinite(deltas)):
        print(f"non-finite delta in {name}: a series is missing or degenerate", file=sys.stderr)
    else:
        print(f"max |delta| = {max(abs(d) for d in deltas):.6f}  (tolerance {TOLERANCE})")
    return deltas


def main(argv: list[str] | None = None) -> int:
    here = Path(__file__).resolve()
    robustfolio_default = here.parents[3]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--robustfolio", type=Path, default=robustfolio_default)
    parser.add_argument(
        "--epistemic",
        type=Path,
        default=robustfolio_default.parent / "epistemic-dro",
    )
    args = parser.parse_args(argv)

    rf_path = args.robustfolio / "docs" / "published-run" / "net_excess_returns.csv"
    ed_returns_path = args.epistemic / "paper" / "published-results" / "dro_experiment_returns.csv"
    ed_rf_path = args.epistemic / "data" / "raw" / "risk_free.parquet"

    for path in (rf_path, ed_returns_path, ed_rf_path):
        if not path.exists():
            print(f"missing input: {path}", file=sys.stderr)
            return 2

    # --- Robustfolio: the series is already net excess ---------------------- #
    rf = pd.read_csv(rf_path, index_col=0, parse_dates=True)
    rf_table = sharpe_table(rf)
    deltas = compare("Robustfolio", rf_table, ROBUSTFOLIO_PUBLISHED)

    # --- Epistemic DRO: net return minus the risk-free rate ----------------- #
    ed = pd.read_csv(ed_returns_path, parse_dates=["date"])
    rates = pd.read_parquet(ed_rf_path, columns=["date", "rf"])
    rates["date"] = pd.to_datetime(rates["date"])
    merged = ed.merge(rates, on="date", how="left")
    if merged["rf"].isna().any():
        print("risk-free series does not cover every return date", file=sys.stderr)
        return 2
    merged["excess"] = merged["net_return"] - merged["rf"]
    wide = merged.pivot(index="date", columns="strategy", values="excess")
    wide_total = merged.pivot(index="date", columns="strategy", values="net_return")
    ed_table = sharpe_table(wide)
    deltas += compare("Epistemic DRO", ed_table, EPISTEMIC_PUBLISHED)

    # --- Full audit reports for the two leading treatments ------------------ #
    print("\nAudit: Robustfolio M2 vs B3 (benchmark SR 0.7896)")
    print(audit_returns(rf["M2"], benchmark_sr=0.7896, family_size=1).report())
    print(
        "note: the committed Robustfolio series is excess, so the drawdown above\n"
        "      is not the paper's -17.6%, which uses total returns."
    )
    print("\nAudit: Epistemic DRO M1_reduced vs B5_DRO_point (benchmark SR 0.7978)")
    print(
        audit_returns(
            wide["M1_reduced"],
            total_returns=wide_total["M1_reduced"],
            benchmark_sr=0.7978,
            family_size=1,
        ).report()
    )

    if not all(np.isfinite(deltas)):
        return 1
    return 0 if max(abs(d) for d in deltas) <= TOLERANCE else 1


if __name__ == "__main__":
    raise SystemExit(main())
