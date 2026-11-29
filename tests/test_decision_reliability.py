"""Decision-reliability checks: the comparator table and the rule's operating curve.

These are the two checks that turn "the rule failed" into a statement about the
rule. They are tested on the committed run, not on a fresh backtest, because the
question is whether the published decision is being described consistently.

The operating-characteristic simulation is deliberately run at a small
replication count here. The committed 4,000-draw artefact is the publication; the
test only pins its structure and the qualitative result that matters: at the
materiality bar, the level PSR gate does not fire on this pair.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import comparator_sensitivity  # noqa: E402
import gate_operating_characteristics as gate_oc  # noqa: E402

RUN = ROOT / "docs" / "published-run-lagged"
if not (RUN / "net_excess_returns.csv").exists():
    RUN = ROOT / "docs" / "published-run"


@pytest.fixture(scope="module")
def run_tables():
    return comparator_sensitivity.load_run(RUN)


def test_the_published_verdict_is_reproduced(run_tables):
    returns, outcomes, decisions = run_tables
    payload = comparator_sensitivity.analyse(returns, outcomes, decisions)
    rows = {(row["candidate"], row["baseline"]): row for row in payload["rows"]}

    # The registered comparator. Both candidates fail, and the binding gates are
    # the ones the paper names.
    for method in ("M1", "M2"):
        row = rows[(method, "B3")]
        assert row["verdict_protocol"] == "FAILURE"
        assert row["verdict_legacy"] == "FAILURE"
        assert "psr" in row["binding_gates"]
        assert "gap" in row["binding_gates"]

    # Against 1/N the point estimate clears the bar but turnover binds; the
    # pre-review reading would have called it PARTIAL, the protocol reading does
    # not. This is the §6.4 ambiguity made visible.
    row = rows[("M2", "B1")]
    assert row["sharpe_gap"] > 0.20
    assert row["turnover_ratio"] > 2.0
    assert row["verdict_protocol"] == "FAILURE"
    assert row["verdict_legacy"] == "PARTIAL"


def test_the_comparator_margin_is_not_stable(run_tables):
    returns, outcomes, _ = run_tables
    margin = comparator_sensitivity.comparator_margin(returns, outcomes)
    assert margin["best"] == "B3"
    assert margin["second"] == "B5"
    assert margin["margin"] == pytest.approx(0.0053, abs=5e-4)
    assert margin["ci90_low"] < 0.0 < margin["ci90_high"]
    assert 0.0 < margin["p_positive"] < 1.0


def test_the_rule_has_no_null_successes(run_tables):
    returns, outcomes, _ = run_tables
    results = gate_oc.simulate(
        returns,
        outcomes,
        targets=(0.0,),
        reps=100,
        seed=20261017,
    )
    row = results[0]
    assert row.target_gap == 0.0
    assert row.n_success == 0
    assert row.n_partial == 0
    assert row.success == 0.0
    assert row.partial == 0.0


def test_the_psr_gate_does_not_fire_at_the_materiality_bar(run_tables):
    returns, outcomes, _ = run_tables
    results = gate_oc.simulate(
        returns,
        outcomes,
        targets=(0.20,),
        reps=200,
        seed=20261017,
    )
    row = results[0]
    # On this pair the level PSR is conservative, not anti-conservative: the
    # paired difference is much less noisy than either level. The committed
    # 4,000-draw run has 0/4,000; 200 draws is enough to reject "it usually fires".
    assert row.psr_pass == 0.0
    assert row.n_success == 0
    assert row.gap_pass > 0.3
    assert row.folds_pass > 0.9


def test_the_operating_curve_is_deterministic(run_tables):
    returns, outcomes, _ = run_tables
    kwargs = dict(targets=(0.0, 0.2), reps=50, seed=20261017)
    first = gate_oc.simulate(returns, outcomes, **kwargs)
    second = gate_oc.simulate(returns, outcomes, **kwargs)
    assert [row.as_dict() for row in first] == [row.as_dict() for row in second]


def test_the_committed_operating_curve_is_the_published_one():
    """The paper must not quote a curve the repository cannot regenerate."""
    import json

    path = RUN / "gate_operating_characteristics.json"
    if not path.exists():
        pytest.skip("no committed operating-characteristic payload")
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["reps"] >= 1000
    rows = {round(row["target_gap"], 10): row for row in payload["targets"]}
    assert rows[0.0]["n_success"] == 0
    assert rows[0.2]["n_success"] == 0
    assert rows[0.2]["psr_pass"] == 0.0
    assert 0.5 < payload["mde80"] < 0.7
