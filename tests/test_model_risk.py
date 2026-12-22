"""The model-risk validation layer is executable, not a folder of prose.

Three things are tested here:

1. the rating rule behaves conservatively at its boundaries;
2. the register is internally consistent and every evidence file exists;
3. the generated dossier is current, so a changed finding cannot leave a stale
   public rating behind.

The validation dossier is an interpretation of existing evidence. These tests
do not add an experiment and do not change a measured number.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path

import pytest

import robustfolio
from robustfolio.model_risk import (
    Finding,
    FindingStatus,
    ModelTier,
    Severity,
    TieringInputs,
    ValidationRating,
    build_evidence_manifest,
    decide_validation,
    findings_from_register,
    load_register,
    render_findings_register,
    render_summary,
    validate_register,
)

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "docs" / "model_risk"
REGISTER_PATH = DOSSIER / "model_risk_register.json"


def _register() -> dict:
    return load_register(REGISTER_PATH)


def _finding(
    finding_id: str = "T-01",
    *,
    severity: Severity = Severity.LOW,
    status: FindingStatus = FindingStatus.CLOSED,
) -> Finding:
    return Finding(
        id=finding_id,
        title="test finding",
        category="test",
        severity=severity,
        status=status,
    )


# --------------------------------------------------------------------------- #
# Tiering
# --------------------------------------------------------------------------- #


def test_tiering_score_and_tier_are_deterministic() -> None:
    tiering = TieringInputs(
        decision_materiality=3,
        autonomy=2,
        complexity=3,
        data_dependence=3,
        uncertainty=4,
        regulatory_exposure=2,
    )
    assert tiering.score == 17
    assert tiering.tier is ModelTier.TIER_2
    assert tiering.as_dict()["tier"] == "tier_2"


def test_tiering_boundaries() -> None:
    assert TieringInputs(4, 4, 4, 4, 4, 4).tier is ModelTier.TIER_1  # 24
    assert TieringInputs(4, 4, 4, 4, 4, 3).tier is ModelTier.TIER_2  # 23
    assert TieringInputs(3, 2, 2, 2, 3, 3).tier is ModelTier.TIER_2  # 15
    assert TieringInputs(2, 2, 2, 2, 2, 3).tier is ModelTier.TIER_3  # 13


@pytest.mark.parametrize("bad", [0, 6, -1])
def test_tiering_rejects_out_of_range_scores(bad: int) -> None:
    with pytest.raises(ValueError):
        TieringInputs(bad, 3, 3, 3, 3, 3)


def test_tiering_rejects_non_integer_scores() -> None:
    with pytest.raises(TypeError):
        TieringInputs(3.5, 3, 3, 3, 3, 3)  # type: ignore[arg-type]


# --------------------------------------------------------------------------- #
# Rating rule
# --------------------------------------------------------------------------- #


def test_no_findings_is_approved_but_independence_is_still_a_condition() -> None:
    decision = decide_validation((), independent_validation=True, production_use=True)
    assert decision.rating is ValidationRating.APPROVED
    assert any("Re-validate" in condition for condition in decision.conditions)


def test_open_critical_blocks_even_research_use() -> None:
    decision = decide_validation(
        [_finding(severity=Severity.CRITICAL, status=FindingStatus.OPEN)],
        independent_validation=True,
        production_use=False,
    )
    assert decision.rating is ValidationRating.NOT_APPROVED


def test_high_open_is_conditional_for_research_but_blocked_for_production() -> None:
    findings = [_finding(severity=Severity.HIGH, status=FindingStatus.OPEN)]
    research = decide_validation(
        findings, independent_validation=True, production_use=False
    )
    production = decide_validation(
        findings, independent_validation=True, production_use=True
    )
    assert research.rating is ValidationRating.APPROVED_WITH_CONDITIONS
    assert production.rating is ValidationRating.NOT_APPROVED


def test_production_requires_independent_validation() -> None:
    decision = decide_validation([], independent_validation=False, production_use=True)
    assert decision.rating is ValidationRating.NOT_APPROVED
    assert any("independent" in condition.lower() for condition in decision.conditions)


def test_incomplete_evidence_is_inconclusive() -> None:
    decision = decide_validation(
        [], independent_validation=True, production_use=True, evidence_complete=False
    )
    assert decision.rating is ValidationRating.INCONCLUSIVE


def test_accepted_critical_is_conditional_for_research_but_not_production() -> None:
    findings = [_finding(severity=Severity.CRITICAL, status=FindingStatus.ACCEPTED)]
    research = decide_validation(
        findings, independent_validation=True, production_use=False
    )
    production = decide_validation(
        findings, independent_validation=True, production_use=True
    )
    assert research.rating is ValidationRating.APPROVED_WITH_CONDITIONS
    assert production.rating is ValidationRating.NOT_APPROVED


# --------------------------------------------------------------------------- #
# Register integrity
# --------------------------------------------------------------------------- #


def test_register_version_matches_the_package() -> None:
    assert _register()["model"]["version"] == robustfolio.__version__


def test_register_validates_and_rating_matches_the_rule() -> None:
    register = _register()
    decision = validate_register(register, ROOT)
    assert decision.rating.value == register["declared_rating"]


def test_register_has_the_material_findings() -> None:
    ids = {finding.id for finding in findings_from_register(_register())}
    for required in ("VR-01", "VR-02", "VR-03", "VR-21", "VR-23", "VR-24"):
        assert required in ids


def test_register_finding_ids_are_unique() -> None:
    findings = findings_from_register(_register())
    ids = [finding.id for finding in findings]
    assert len(ids) == len(set(ids))


def test_register_is_conservative_about_production() -> None:
    register = _register()
    statement = register["rating_statement"].lower()
    assert "not approved for production" in statement
    assert register["model"]["production_use"] is False


def test_register_rejects_a_missing_evidence_file() -> None:
    register = copy.deepcopy(_register())
    register["evidence"].append("docs/model_risk/does-not-exist.md")
    with pytest.raises(FileNotFoundError):
        validate_register(register, ROOT)


def test_register_rejects_a_rating_that_disagrees_with_the_rule() -> None:
    register = copy.deepcopy(_register())
    register["declared_rating"] = "approved"
    with pytest.raises(ValueError, match="declared rating disagrees"):
        validate_register(register, ROOT)


def test_register_rejects_a_duplicate_finding_id() -> None:
    register = copy.deepcopy(_register())
    register["findings"].append(copy.deepcopy(register["findings"][0]))
    with pytest.raises(ValueError, match="duplicate finding ids"):
        findings_from_register(register)


# --------------------------------------------------------------------------- #
# Evidence and generated files
# --------------------------------------------------------------------------- #


def test_evidence_manifest_is_deterministic() -> None:
    register = _register()
    first = build_evidence_manifest(register, ROOT)
    second = build_evidence_manifest(register, ROOT)
    assert first == second
    assert first["file_count"] == len(first["files"])
    assert first["files"] == sorted(first["files"], key=lambda item: item["path"])


TEXT_SUFFIXES = {
    ".bib",
    ".cff",
    ".cfg",
    ".css",
    ".csv",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".lock",
    ".md",
    ".ps1",
    ".py",
    ".sh",
    ".tex",
    ".toml",
    ".txt",
    ".typ",
    ".yaml",
    ".yml",
}


def test_every_manifest_hash_matches_the_file() -> None:
    # The manifest hashes canonical LF content for text files, so the same
    # manifest verifies on a Windows CRLF checkout and a Linux LF checkout.
    manifest = json.loads(
        (DOSSIER / "evidence_manifest.json").read_text(encoding="utf-8")
    )
    for item in manifest["files"]:
        path = ROOT / item["path"]
        assert path.is_file(), item["path"]
        data = path.read_bytes()
        if path.suffix.lower() in TEXT_SUFFIXES:
            data = data.replace(b"\r\n", b"\n")
        assert item["bytes"] == len(data), item["path"]
        assert item["sha256"] == hashlib.sha256(data).hexdigest(), item["path"]


def test_generated_dossier_is_current() -> None:
    register = _register()
    expected = {
        "validation_summary.md": render_summary(register),
        "findings_register.md": render_findings_register(register),
        "evidence_manifest.json": json.dumps(
            build_evidence_manifest(register, ROOT), indent=2, sort_keys=True
        )
        + "\n",
    }
    for name, text in expected.items():
        path = DOSSIER / name
        assert path.is_file(), f"missing generated file: {name}"
        assert path.read_text(encoding="utf-8") == text, (
            f"{name} is stale; run `python scripts/build_validation_dossier.py`"
        )


# --------------------------------------------------------------------------- #
# Public artefacts
# --------------------------------------------------------------------------- #


def test_validation_report_has_the_required_sections_and_rating() -> None:
    text = (DOSSIER / "validation_report.md").read_text(encoding="utf-8")
    for heading in (
        "## 1. Executive summary",
        "## 4. Conceptual soundness",
        "## 5. Data and data risk",
        "## 6. Implementation and numerical verification",
        "## 7. Outcomes analysis",
        "## 8. Decision reliability",
        "## 10. Rating and conditions",
        "## 12. Sign-off and limitations",
    ):
        assert heading in text
    assert "Conditionally validated for research use" in text
    assert "not approved for production" in text.lower()


def test_no_unqualified_production_approval_in_the_dossier() -> None:
    for path in DOSSIER.glob("*.md"):
        text = path.read_text(encoding="utf-8").lower()
        for match in re.finditer("approved for production", text):
            prefix = text[max(0, match.start() - 4) : match.start()]
            assert prefix == "not ", (
                f"{path.name} says 'approved for production' without the 'not'"
            )


def test_readme_signals_the_specialization_and_links_the_dossier() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    lowered = text.lower()
    assert "model-risk validation" in lowered or "model risk" in lowered
    assert "docs/model_risk/README.md" in text
    assert "not approved for production" in lowered


def test_docs_index_lists_the_model_risk_dossier() -> None:
    text = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
    assert "model_risk/README.md" in text


def test_builder_check_mode_passes() -> None:
    """The dossier's own gate is executable end to end, not only in-process."""
    import subprocess
    import sys

    result = subprocess.run(
        [sys.executable, "scripts/build_validation_dossier.py", "--check"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "RATING  approved_with_conditions" in result.stdout
