"""Comparator sensitivity of the registered gates (exploratory, post-hoc).

Protocol §6.1-§6.2 compare a candidate against the **best baseline**, where
"best" is the highest net Sharpe among the five baselines. That definition is
fixed in advance, but the identity of the winner is an output of the run, and
the published run's winner leads the second baseline by a margin whose paired
interval includes zero. This script makes the consequence visible: every gate,
for every candidate, against every baseline.

It reports two verdict readings, because the frozen protocol's §6.4 is
internally ambiguous:

* ``verdict_protocol`` reads the explicit failure sentence: failing statistical
  significance or economic materiality is FAILURE. PARTIAL is reserved for a
  significant, material candidate that fails robustness.
* ``verdict_legacy`` is the reading implemented in ``report.py`` before the
  2026-11-29 review: ``(statistical and material) or robust``. It awards
  PARTIAL to a candidate that fails both significance and materiality, as long
  as the robustness gates pass.

The registered verdicts against the selected comparator are unchanged under
both readings. The table is a sensitivity analysis, not a new registered test:
it uses the same months and the same rule, and it is labelled exploratory.

    python scripts/comparator_sensitivity.py --run docs/published-run-lagged
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robustfolio import stats  # noqa: E402
from robustfolio.config import (  # noqa: E402
    BOOTSTRAP_BLOCK_MEAN,
    COST_LEVELS_BPS,
    MATERIALITY_DRAWDOWN_SLACK,
    MATERIALITY_SHARPE_GAP,
    MATERIALITY_TURNOVER_MULTIPLE,
    PSR_MIN,
    ROBUSTNESS_COST_LEVELS,
    ROBUSTNESS_FOLD_FRACTION,
    ROBUSTNESS_FOLD_SHARE_MAX,
    SEED,
)

PERIODS_PER_YEAR = 12
FOLD_MONTHS = 12


def annualized_sharpe(values: np.ndarray) -> float:
    values = np.asarray(values, dtype=float)
    if values.size < 2:
        return float("nan")
    sd = float(values.std(ddof=1))
    if sd == 0.0 or not np.isfinite(sd):
        return float("nan")
    return float(values.mean() / sd * math.sqrt(PERIODS_PER_YEAR))


def _fold_stats(
    candidate: np.ndarray,
    baseline: np.ndarray,
    *,
    fold_months: int = FOLD_MONTHS,
) -> tuple[int, int, float]:
    n = len(candidate)
    fold_index = np.arange(n) // fold_months
    wins = 0
    advantages: list[float] = []
    for fold in range(int(fold_index.max()) + 1):
        mask = fold_index == fold
        wins += int(
            annualized_sharpe(candidate[mask]) > annualized_sharpe(baseline[mask])
        )
        advantages.append(float(candidate[mask].mean() - baseline[mask].mean()))
    total = float(sum(advantages))
    share = float(max(advantages) / total) if total > 0.0 else float("nan")
    return wins, len(advantages), share


def _verdict(statistical: bool, material: bool, robust: bool) -> str:
    if statistical and material and robust:
        return "SUCCESS"
    if statistical and material:
        return "PARTIAL"
    return "FAILURE"


def _legacy_verdict(statistical: bool, material: bool, robust: bool) -> str:
    if statistical and material and robust:
        return "SUCCESS"
    if (statistical and material) or robust:
        return "PARTIAL"
    return "FAILURE"


@dataclass(frozen=True)
class ComparatorRow:
    candidate: str
    baseline: str
    baseline_net_sharpe: float
    net_sharpe: float
    psr: float
    dsr_pvalue: float
    sharpe_gap: float
    turnover_ratio: float
    drawdown_slack: float
    cost_levels_won: int
    folds_won: int
    folds_total: int
    max_fold_share: float
    pass_psr: bool
    pass_dsr: bool
    pass_gap: bool
    pass_turnover: bool
    pass_drawdown: bool
    pass_cost: bool
    pass_folds: bool
    pass_share: bool
    statistical: bool
    material: bool
    robust: bool
    verdict_protocol: str
    verdict_legacy: str
    binding_gates: tuple[str, ...]

    def as_dict(self) -> dict:
        return {
            "candidate": self.candidate,
            "baseline": self.baseline,
            "baseline_net_sharpe": self.baseline_net_sharpe,
            "net_sharpe": self.net_sharpe,
            "psr": self.psr,
            "dsr_pvalue": self.dsr_pvalue,
            "sharpe_gap": self.sharpe_gap,
            "turnover_ratio": self.turnover_ratio,
            "drawdown_slack": self.drawdown_slack,
            "cost_levels_won": self.cost_levels_won,
            "folds_won": self.folds_won,
            "folds_total": self.folds_total,
            "max_fold_share": self.max_fold_share,
            "pass_psr": self.pass_psr,
            "pass_dsr": self.pass_dsr,
            "pass_gap": self.pass_gap,
            "pass_turnover": self.pass_turnover,
            "pass_drawdown": self.pass_drawdown,
            "pass_cost": self.pass_cost,
            "pass_folds": self.pass_folds,
            "pass_share": self.pass_share,
            "statistical": self.statistical,
            "material": self.material,
            "robust": self.robust,
            "verdict_protocol": self.verdict_protocol,
            "verdict_legacy": self.verdict_legacy,
            "binding_gates": list(self.binding_gates),
        }


def _row(
    returns: pd.DataFrame,
    outcomes: pd.DataFrame,
    decisions: pd.DataFrame,
    *,
    candidate: str,
    baseline: str,
    fold_months: int = FOLD_MONTHS,
) -> ComparatorRow:
    cand = returns[candidate].to_numpy(dtype=float)
    base = returns[baseline].to_numpy(dtype=float)
    baseline_sr = float(outcomes.loc[baseline, "net_sharpe"])
    candidate_sr = float(outcomes.loc[candidate, "net_sharpe"])

    psr = stats.psr(pd.Series(cand), stats.annualized_to_per_period(baseline_sr))
    dsr_p = float(decisions.loc[candidate, "dsr_pvalue"])
    gap = candidate_sr - baseline_sr
    turnover = float(
        outcomes.loc[candidate, "turnover_annualized"]
        / outcomes.loc[baseline, "turnover_annualized"]
    )
    drawdown = float(
        outcomes.loc[candidate, "max_drawdown"] - outcomes.loc[baseline, "max_drawdown"]
    )
    cost_wins = int(
        sum(
            float(outcomes.loc[candidate, f"net_sharpe_{cost}bps"])
            > float(outcomes.loc[baseline, f"net_sharpe_{cost}bps"])
            for cost in COST_LEVELS_BPS
        )
    )
    fold_wins, folds_total, share = _fold_stats(cand, base, fold_months=fold_months)
    fold_target = int(math.ceil(ROBUSTNESS_FOLD_FRACTION * folds_total))

    pass_psr = bool(np.isfinite(psr) and psr > PSR_MIN)
    pass_dsr = bool(dsr_p < 0.05)
    pass_gap = bool(gap >= MATERIALITY_SHARPE_GAP)
    pass_turnover = bool(turnover <= MATERIALITY_TURNOVER_MULTIPLE)
    pass_drawdown = bool(drawdown >= -MATERIALITY_DRAWDOWN_SLACK)
    pass_cost = bool(cost_wins >= ROBUSTNESS_COST_LEVELS)
    pass_folds = bool(fold_wins >= fold_target)
    pass_share = bool(np.isfinite(share) and share <= ROBUSTNESS_FOLD_SHARE_MAX)

    statistical = pass_psr and pass_dsr
    material = pass_gap and pass_turnover and pass_drawdown
    robust = pass_cost and pass_folds and pass_share

    gates = {
        "psr": pass_psr,
        "dsr": pass_dsr,
        "gap": pass_gap,
        "turnover": pass_turnover,
        "drawdown": pass_drawdown,
        "cost": pass_cost,
        "folds": pass_folds,
        "share": pass_share,
    }
    return ComparatorRow(
        candidate=candidate,
        baseline=baseline,
        baseline_net_sharpe=baseline_sr,
        net_sharpe=candidate_sr,
        psr=float(psr),
        dsr_pvalue=dsr_p,
        sharpe_gap=gap,
        turnover_ratio=turnover,
        drawdown_slack=drawdown,
        cost_levels_won=cost_wins,
        folds_won=fold_wins,
        folds_total=folds_total,
        max_fold_share=share,
        pass_psr=pass_psr,
        pass_dsr=pass_dsr,
        pass_gap=pass_gap,
        pass_turnover=pass_turnover,
        pass_drawdown=pass_drawdown,
        pass_cost=pass_cost,
        pass_folds=pass_folds,
        pass_share=pass_share,
        statistical=statistical,
        material=material,
        robust=robust,
        verdict_protocol=_verdict(statistical, material, robust),
        verdict_legacy=_legacy_verdict(statistical, material, robust),
        binding_gates=tuple(name for name, passed in gates.items() if not passed),
    )


def comparator_margin(
    returns: pd.DataFrame,
    outcomes: pd.DataFrame,
    *,
    baseline_ids: tuple[str, ...] = ("B1", "B2", "B3", "B4", "B5"),
    reps: int = 2000,
    seed: int = SEED,
    mean_block: float = BOOTSTRAP_BLOCK_MEAN,
) -> dict:
    """The selected comparator and the paired interval on its lead.

    The rule selects the maximum *observed* Sharpe. If the top two are
    statistically tied, the identity of the comparator is a coin flip, and the
    gate results are conditional on that flip. This is the number that makes the
    fragility legible rather than rhetorical.
    """
    ranking = outcomes.loc[list(baseline_ids), "net_sharpe"].astype(float)
    ranking = ranking.sort_values(ascending=False)
    best, second = str(ranking.index[0]), str(ranking.index[1])
    best_values = returns[best].to_numpy(dtype=float)
    second_values = returns[second].to_numpy(dtype=float)
    n = len(best_values)
    indices = stats.stationary_bootstrap_indices(
        n, mean_block=mean_block, reps=reps, seed=seed
    )
    a = best_values[indices]
    b = second_values[indices]
    with np.errstate(invalid="ignore", divide="ignore"):
        draws = (
            a.mean(axis=1) / a.std(axis=1, ddof=1)
            - b.mean(axis=1) / b.std(axis=1, ddof=1)
        ) * math.sqrt(PERIODS_PER_YEAR)
    finite = draws[np.isfinite(draws)]
    return {
        "best": best,
        "second": second,
        "best_net_sharpe": float(outcomes.loc[best, "net_sharpe"]),
        "second_net_sharpe": float(outcomes.loc[second, "net_sharpe"]),
        "margin": float(
            outcomes.loc[best, "net_sharpe"] - outcomes.loc[second, "net_sharpe"]
        ),
        "ci90_low": float(np.percentile(finite, 5.0)),
        "ci90_high": float(np.percentile(finite, 95.0)),
        "p_positive": float((finite > 0.0).mean()),
        "reps": int(reps),
        "seed": int(seed),
        "mean_block": float(mean_block),
    }


def analyse(
    returns: pd.DataFrame,
    outcomes: pd.DataFrame,
    decisions: pd.DataFrame,
    *,
    candidates: tuple[str, ...] = ("M1", "M2"),
    baselines: tuple[str, ...] = ("B1", "B2", "B3", "B4", "B5"),
    fold_months: int = FOLD_MONTHS,
) -> dict:
    rows = [
        _row(
            returns,
            outcomes,
            decisions,
            candidate=candidate,
            baseline=baseline,
            fold_months=fold_months,
        )
        for candidate in candidates
        for baseline in baselines
    ]
    selected = str(decisions["baseline"].iloc[0])
    return {
        "status": "EXPLORATORY - post-hoc comparator sensitivity; not a confirmatory test",
        "selected_comparator": selected,
        "margin": comparator_margin(returns, outcomes, baseline_ids=baselines),
        "rows": [row.as_dict() for row in rows],
    }


def render_markdown(payload: dict) -> str:
    margin = payload["margin"]
    lines = [
        "# Comparator sensitivity - exploratory",
        "",
        f"**Status:** {payload['status']}  ",
        f"**Selected comparator:** `{payload['selected_comparator']}`, by the "
        "registered rule (highest observed net Sharpe among the baselines).  ",
        f"**Lead over the second baseline:** {margin['margin']:+.4f} "
        f"[{margin['ci90_low']:+.4f}, {margin['ci90_high']:+.4f}] "
        f"(paired stationary bootstrap, {margin['reps']:,} reps, "
        f"P(lead > 0) = {margin['p_positive']:.3f}).  ",
        "",
        "| Candidate | Baseline | PSR | Gap | Turnover | Fold wins | Share | Binding gates | §6.4 verdict | Legacy verdict |",
        "|---|---|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for row in payload["rows"]:
        lines.append(
            f"| `{row['candidate']}` | `{row['baseline']}` | "
            f"{row['psr']:.3f} | {row['sharpe_gap']:+.3f} | "
            f"{row['turnover_ratio']:.2f} | {row['folds_won']}/{row['folds_total']} | "
            f"{row['max_fold_share']:.3f} | "
            f"{', '.join(row['binding_gates']) or '-'} | "
            f"**{row['verdict_protocol']}** | {row['verdict_legacy']} |"
        )
    lines += [
        "",
        "`§6.4 verdict` follows the explicit failure sentence: failing statistical "
        "significance or economic materiality is FAILURE. `Legacy verdict` is the "
        "`report.py` reading before 2026-11-29, which awards PARTIAL whenever the "
        "robustness gates pass, even if significance and materiality both fail. "
        "The registered verdicts against the selected comparator are the same "
        "under both readings. The table shows that the *label* is comparator- and "
        "reading-dependent while the substantive failure of the significance gate "
        "is not.",
    ]
    return "\n".join(lines) + "\n"


def load_run(run_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    returns = pd.read_csv(
        run_dir / "net_excess_returns.csv", index_col=0, parse_dates=True
    )
    outcomes = pd.read_csv(run_dir / "outcomes.csv", index_col=0)
    decisions = pd.read_csv(run_dir / "decisions.csv", index_col=0)
    return returns, outcomes, decisions


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", type=Path, required=True, help="run directory")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--fold-months", type=int, default=FOLD_MONTHS)
    parser.add_argument(
        "--margin-only",
        action="store_true",
        help="write only the selected-comparator margin (for a sample whose "
        "significance gate is not the level PSR)",
    )
    args = parser.parse_args(argv)

    returns, outcomes, decisions = load_run(args.run)
    out_dir = args.out or args.run
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.margin_only:
        payload = {
            "status": "EXPLORATORY - post-hoc comparator margin; not a confirmatory test",
            "margin": comparator_margin(returns, outcomes),
        }
        json_path = out_dir / "comparator_margin.json"
        json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {json_path}")
        print(json.dumps(payload["margin"], indent=2))
        return 0

    payload = analyse(returns, outcomes, decisions, fold_months=args.fold_months)
    json_path = out_dir / "comparator_sensitivity.json"
    md_path = out_dir / "comparator_sensitivity.md"
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(payload), encoding="utf-8")

    print(f"wrote {json_path}")
    print(f"wrote {md_path}")
    print()
    print(
        f"comparator {payload['selected_comparator']} leads "
        f"{payload['margin']['second']} by {payload['margin']['margin']:+.4f} "
        f"[{payload['margin']['ci90_low']:+.4f}, "
        f"{payload['margin']['ci90_high']:+.4f}]"
    )
    for row in payload["rows"]:
        print(
            f"  {row['candidate']} vs {row['baseline']}: "
            f"{row['verdict_protocol']:>7} (legacy {row['verdict_legacy']:>7}); "
            f"binding: {', '.join(row['binding_gates']) or '-'}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
