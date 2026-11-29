"""Report both concentration-share definitions for a robustfolio run.

Protocol §6.3 says "no single fold accounts for more than 40% of the total
advantage" but does not define the denominator. The registered definition is the
net total over all folds (including negative folds); the positive-only share is
a diagnostic. This script makes both visible and reproducible.

    python scripts/fold_concentration.py --run results/EXP-X-20261017-003
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def _shares(frame: pd.DataFrame) -> dict:
    if "advantage_return" not in frame.columns:
        raise ValueError("fold table has no advantage_return column")
    values = pd.to_numeric(frame["advantage_return"], errors="coerce").dropna()
    if values.empty:
        raise ValueError("fold table has no finite advantage_return values")

    total = float(values.sum())
    positives = values[values > 0.0]
    positive_total = float(positives.sum())

    net_share = float(values.max() / total) if total > 0.0 else float("nan")
    positive_share = (
        float(positives.max() / positive_total)
        if positive_total > 0.0
        else float("nan")
    )
    return {
        "folds": int(len(values)),
        "positive_folds": int((values > 0.0).sum()),
        "negative_folds": int((values < 0.0).sum()),
        "zero_folds": int((values == 0.0).sum()),
        "total_advantage": total,
        "positive_total": positive_total,
        "max_fold": float(values.max()),
        "net_total_share": net_share,
        "positive_only_share": positive_share,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", type=Path, required=True, help="run directory")
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="JSON output path; defaults to <run>/fold_concentration.json",
    )
    args = parser.parse_args(argv)

    run = args.run
    decisions_path = run / "decisions.csv"
    decisions = (
        pd.read_csv(decisions_path, index_col=0) if decisions_path.exists() else None
    )

    payload: dict[str, dict] = {}
    for method in ("M1", "M2"):
        path = run / f"folds_{method}.csv"
        if not path.exists():
            raise SystemExit(f"missing {path}")
        frame = pd.read_csv(path)
        row = _shares(frame)
        if decisions is not None and method in decisions.index:
            row["registered_sharpe_gap"] = float(decisions.loc[method, "sharpe_gap"])
            row["verdict"] = str(decisions.loc[method, "verdict"])
            row["registered_max_fold_share"] = float(
                decisions.loc[method, "max_fold_share"]
            )
        payload[method] = row

    out = args.out or (run / "fold_concentration.json")
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(
        f"{'method':<6}{'folds':>7}{'pos':>5}{'neg':>5}"
        f"{'net share':>11}{'pos-only':>10}{'gap':>9}  verdict"
    )
    for method, row in payload.items():
        gap = row.get("registered_sharpe_gap", float("nan"))
        print(
            f"{method:<6}{row['folds']:>7}{row['positive_folds']:>5}"
            f"{row['negative_folds']:>5}{row['net_total_share']:>10.4f}"
            f"{row['positive_only_share']:>10.4f}{gap:>9.4f}  {row.get('verdict', '')}"
        )
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
