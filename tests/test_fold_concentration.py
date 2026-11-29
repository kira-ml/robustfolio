"""Regression tests for the concentration-share definition (D-7).

The protocol says "no single fold accounts for more than 40% of the total
advantage" but does not define the denominator. The registered definition is
the net total over all folds, including negative folds; the positive-only share
is a diagnostic. These tests pin both, and pin the paper against the false
"every fold positive" sentence.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PUBLISHED = ROOT / "docs" / "published-run-lagged"
if not (PUBLISHED / "paired_inference.json").exists():
    PUBLISHED = ROOT / "docs" / "published-run"


def _stats(method: str) -> dict:
    frame = pd.read_csv(PUBLISHED / f"folds_{method}.csv")
    values = frame["advantage_return"].astype(float)
    total = float(values.sum())
    positives = values[values > 0.0]
    return {
        "positive": int((values > 0.0).sum()),
        "negative": int((values < 0.0).sum()),
        "net_share": float(values.max() / total),
        "positive_share": float(positives.max() / positives.sum()),
    }


def test_m2_fold_signs_and_both_shares() -> None:
    stats = _stats("M2")
    assert stats["positive"] == 10
    assert stats["negative"] == 4
    assert stats["net_share"] == pytest.approx(0.5109927353, rel=1e-9)
    assert stats["positive_share"] == pytest.approx(0.2764529602, rel=1e-9)


def test_m1_share_is_vacuous_on_the_primary_metric() -> None:
    stats = _stats("M1")
    assert stats["positive"] == 11
    assert stats["negative"] == 3
    decisions = pd.read_csv(PUBLISHED / "decisions.csv", index_col=0)
    assert float(decisions.loc["M1", "sharpe_gap"]) < 0.0
    # The 49.9% is a per-fold return diagnostic, not a Sharpe-based gate.
    assert stats["net_share"] == pytest.approx(0.4991445219, rel=1e-9)


def test_paper_does_not_claim_every_fold_positive() -> None:
    source = (ROOT / "paper" / "paper.typ").read_text(encoding="utf-8")
    assert "every one of" not in source.lower()
    assert "every fold" not in source.lower()


def test_paper_states_the_net_total_denominator() -> None:
    source = (ROOT / "paper" / "paper.typ").read_text(encoding="utf-8")
    assert "net total over all folds" in source
    assert "positive-only share" in source.lower()
