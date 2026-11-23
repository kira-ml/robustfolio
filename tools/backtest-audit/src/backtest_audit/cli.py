"""Command-line entry point: audit a return column in a CSV."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from .audit import audit_returns
from .report import render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="backtest-audit",
        description="Audit a per-period excess-return series before believing it.",
    )
    parser.add_argument("--csv", type=Path, required=True, help="CSV file with returns")
    parser.add_argument("--column", required=True, help="column holding per-period excess returns")
    parser.add_argument(
        "--benchmark",
        type=float,
        default=0.0,
        help="annualized benchmark Sharpe for the PSR (default 0)",
    )
    parser.add_argument(
        "--family-size",
        type=int,
        default=1,
        help="number of strategies tried; 1 means no deflation (default 1)",
    )
    parser.add_argument(
        "--trial-sharpes",
        default=None,
        help="comma-separated per-period Sharpes of the family, required when family-size > 1",
    )
    parser.add_argument(
        "--periods-per-year",
        type=int,
        default=12,
        help="12 for monthly data, 252 for daily (default 12)",
    )
    parser.add_argument(
        "--markdown",
        type=Path,
        default=None,
        help="also write the audit as a Markdown memo at this path",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    frame = pd.read_csv(args.csv)
    if args.column not in frame.columns:
        print(f"column {args.column!r} not in {list(frame.columns)}", file=sys.stderr)
        return 2

    trials = None
    if args.trial_sharpes:
        trials = [float(x) for x in args.trial_sharpes.split(",") if x.strip()]
        if args.family_size == 1:
            print(
                "warning: --trial-sharpes is ignored when --family-size is 1",
                file=sys.stderr,
            )

    try:
        result = audit_returns(
            frame[args.column],
            benchmark_sr=args.benchmark,
            family_size=args.family_size,
            trial_sharpes_per_period=trials,
            periods_per_year=args.periods_per_year,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(result.report())
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(
            render_markdown(
                result,
                title=f"Backtest audit: {args.csv.name}",
                notes=f"Source: `{args.csv}`, column `{args.column}`.",
            ),
            encoding="utf-8",
        )
        print(f"wrote {args.markdown}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
