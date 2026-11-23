"""Command-line entry point: audit a return column in a CSV."""

from __future__ import annotations

import argparse
import hashlib
import sys
from datetime import datetime, timezone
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
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite an existing memo instead of refusing",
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
        target = args.markdown
        if target.exists() and target.is_dir():
            print(f"error: {target} is a directory", file=sys.stderr)
            return 2
        if target.exists() and not args.force:
            print(
                f"error: {target} already exists; pass --force to overwrite",
                file=sys.stderr,
            )
            return 2
        target.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256(args.csv.read_bytes()).hexdigest()
        target.write_text(
            render_markdown(
                result,
                title=f"Backtest audit: {args.csv.name}",
                notes=f"Source: `{args.csv}`, column `{args.column}`.",
                source_hash=digest,
                generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            ),
            encoding="utf-8",
        )
        print(f"wrote {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
