"""Centered block-bootstrap null for the fold-concentration share.

The concentration gate is `max(fold advantage) / sum(fold advantage)`.  Its
denominator is small when the edge is small, so the share is noisy.  This script
computes the null distribution used in the paper's limitation:

1. take the monthly M2-B3 net excess difference;
2. center it (subtract its mean);
3. resample it with a stationary block bootstrap (mean block 6 months);
4. split each draw into 14 consecutive 12-month folds and take fold means;
5. keep draws with a positive total (the share is undefined or sign-flipped
   otherwise) and compute `max(fold mean) / sum(fold mean)`;
6. report the null median, 5th percentile, P(null >= observed), P(share > 0.40),
   and the observed share's percentile.

This reproduces the 2026-11-22 red-team figures on `docs/published-run/` and
updates them on the corrected eligibility run.

    python scripts/fold_null_calibration.py --run docs/published-run-lagged
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from robustfolio.stats import stationary_bootstrap_indices

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RUN = ROOT / "docs" / "published-run-lagged"
DEFAULT_OUT = ROOT / "notes" / "fold_null_calibration_2026-11-28.json"
N_FOLDS = 14
BLOCK = 6.0
REPS = 4000
SEED = 20261017


def analyse(
    run: Path, *, reps: int = REPS, block: float = BLOCK, seed: int = SEED
) -> dict:
    run = run.resolve()
    returns = pd.read_csv(run / "net_excess_returns.csv", index_col=0, parse_dates=True)
    diff = (returns["M2"] - returns["B3"]).dropna().to_numpy(dtype=float)
    if len(diff) % N_FOLDS:
        raise SystemExit(f"{len(diff)} months are not divisible by {N_FOLDS}")
    per_fold = len(diff) // N_FOLDS

    folds = pd.read_csv(run / "folds_M2.csv")
    advantage = folds["advantage_return"].astype(float).to_numpy()
    if len(advantage) != N_FOLDS:
        raise SystemExit(f"{run} has {len(advantage)} folds, expected {N_FOLDS}")
    observed = float(advantage.max() / advantage.sum())

    centered = diff - diff.mean()
    indices = stationary_bootstrap_indices(
        len(centered), mean_block=block, reps=reps, seed=seed
    )
    draws = centered[indices].reshape(reps, N_FOLDS, per_fold).mean(axis=2)
    positive = draws[draws.sum(axis=1) > 0.0]
    shares = positive.max(axis=1) / positive.sum(axis=1)
    shares = shares[np.isfinite(shares)]
    if shares.size == 0:
        raise SystemExit("no positive-total bootstrap draws")

    return {
        "run": str(run.relative_to(ROOT)),
        "months": len(diff),
        "folds": N_FOLDS,
        "reps": int(reps),
        "block_mean_months": float(block),
        "seed": int(seed),
        "positive_total_draws": int(shares.size),
        "observed_share": observed,
        "null_median": float(np.median(shares)),
        "null_p05": float(np.percentile(shares, 5)),
        "p_null_ge_observed": float((shares >= observed).mean()),
        "p_fail_under_null": float((shares > 0.40).mean()),
        "observed_percentile": float((shares < observed).mean() * 100.0),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=DEFAULT_RUN)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--reps", type=int, default=REPS)
    parser.add_argument("--block", type=float, default=BLOCK)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    payload = analyse(args.run, reps=args.reps, block=args.block, seed=args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
