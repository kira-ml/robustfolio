"""Regression test for the fold-concentration null calibration.

The paper's limitation says the 40% concentration gate is not evidence of
concentration: under a centered block-bootstrap null, the share has a median
near 0.72 and fails the 40% threshold in about 80% of draws, while the observed
share sits around the 31st percentile. This pins that claim on both the frozen
and the corrected eligibility run.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from fold_null_calibration import analyse


@pytest.mark.parametrize("run_name", ["published-run", "published-run-lagged"])
def test_null_calibration_reproduces_the_paper_claim(run_name: str) -> None:
    out = analyse(ROOT / "docs" / run_name, reps=1000)

    assert 0.68 <= out["null_median"] <= 0.76
    assert 0.74 <= out["p_fail_under_null"] <= 0.86
    assert 24.0 <= out["observed_percentile"] <= 38.0
    assert out["positive_total_draws"] > 0
    assert 0.0 < out["observed_share"] < 1.0
