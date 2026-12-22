"""Model-risk validation primitives for financial ML.

This module is the executable part of the validation dossier in
``docs/model_risk/``. It does not estimate a portfolio or a return model. It
makes the *validation judgement* explicit and reproducible:

* how material the model is (tiering);
* which findings remain open, accepted, or closed;
* what rating follows from those findings by a stated rule;
* which evidence files were examined, by SHA-256.

The design follows the project's own failure mode: a validator can disagree
with a finding, but cannot silently change the rating without changing the
register that the dossier builder checks. The builder refuses to write a
dossier whose declared rating disagrees with the rule, whose finding IDs are
duplicated, or whose evidence paths are missing.

This is a validation *tool*, not a regulatory compliance attestation. The
mapping in ``docs/model_risk/regulatory_mapping.md`` is an alignment map.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

__all__ = [
    "Finding",
    "FindingStatus",
    "ModelTier",
    "Severity",
    "TieringInputs",
    "ValidationDecision",
    "ValidationRating",
    "build_evidence_manifest",
    "collect_evidence_paths",
    "evidence_file_digest",
    "decide_validation",
    "findings_from_register",
    "load_register",
    "render_findings_register",
    "render_summary",
    "sha256_file",
    "validate_register",
]


# --------------------------------------------------------------------------- #
# Vocabulary
# --------------------------------------------------------------------------- #


class ModelTier(Enum):
    """Materiality tier for a model, from high (1) to low (3)."""

    TIER_1 = "tier_1"
    TIER_2 = "tier_2"
    TIER_3 = "tier_3"

    @property
    def label(self) -> str:
        return {
            "tier_1": "Tier 1 - High",
            "tier_2": "Tier 2 - Moderate",
            "tier_3": "Tier 3 - Low",
        }[self.value]


class Severity(Enum):
    """Validation severity, not the severity of the underlying code defect."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    @property
    def rank(self) -> int:
        return {
            "critical": 4,
            "high": 3,
            "medium": 2,
            "low": 1,
        }[self.value]


class FindingStatus(Enum):
    """Lifecycle of a validation finding."""

    OPEN = "open"
    CLOSED = "closed"
    ACCEPTED = "accepted"
    DEFERRED = "deferred"

    @property
    def label(self) -> str:
        return self.value.capitalize()


class ValidationRating(Enum):
    """The validation opinion, from strongest to weakest."""

    APPROVED = "approved"
    APPROVED_WITH_CONDITIONS = "approved_with_conditions"
    NOT_APPROVED = "not_approved"
    INCONCLUSIVE = "inconclusive"

    @property
    def label(self) -> str:
        return {
            "approved": "Approved",
            "approved_with_conditions": "Approved with conditions",
            "not_approved": "Not approved",
            "inconclusive": "Inconclusive",
        }[self.value]


# --------------------------------------------------------------------------- #
# Tiering
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class TieringInputs:
    """Six materiality dimensions, each scored 1 (low) to 5 (high).

    The score is intentionally additive and transparent. It is a triage aid,
    not a substitute for judgement: the inventory records the rationale for
    each score, and a tier change requires a new dossier build.
    """

    decision_materiality: int
    autonomy: int
    complexity: int
    data_dependence: int
    uncertainty: int
    regulatory_exposure: int

    DIMENSIONS = (
        "decision_materiality",
        "autonomy",
        "complexity",
        "data_dependence",
        "uncertainty",
        "regulatory_exposure",
    )

    def __post_init__(self) -> None:
        for name in self.DIMENSIONS:
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer in [1, 5], got {value!r}")
            if not 1 <= value <= 5:
                raise ValueError(f"{name} must be in [1, 5], got {value!r}")

    @property
    def score(self) -> int:
        return sum(getattr(self, name) for name in self.DIMENSIONS)

    @property
    def tier(self) -> ModelTier:
        if self.score >= 24:
            return ModelTier.TIER_1
        if self.score >= 15:
            return ModelTier.TIER_2
        return ModelTier.TIER_3

    def as_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            name: getattr(self, name) for name in self.DIMENSIONS
        }
        payload["score"] = self.score
        payload["tier"] = self.tier.value
        return payload


# --------------------------------------------------------------------------- #
# Findings and rating
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Finding:
    """One validation finding.

    ``severity`` is the validation consequence, not the size of the code
    change: a one-line parser bug that invalidates a reproduction claim can be
    high severity, while a cosmetic documentation bug is low.
    """

    id: str
    title: str
    category: str
    severity: Severity
    status: FindingStatus
    finding_ref: str = ""
    evidence: tuple[str, ...] = ()
    residual_risk: str = ""
    remediation: str = ""

    def __post_init__(self) -> None:
        for field_name in ("id", "title", "category"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} must be a non-empty string")
        if not isinstance(self.severity, Severity):
            raise TypeError("severity must be a Severity")
        if not isinstance(self.status, FindingStatus):
            raise TypeError("status must be a FindingStatus")
        if not isinstance(self.evidence, tuple):
            raise TypeError("evidence must be a tuple of repository-relative paths")


@dataclass(frozen=True)
class ValidationDecision:
    """The rule-based rating and the reasons for it."""

    rating: ValidationRating
    rationale: tuple[str, ...]
    conditions: tuple[str, ...]


def _finding_ids(findings: Sequence[Finding]) -> str:
    return ", ".join(f.id for f in findings) if findings else "none"


def decide_validation(
    findings: Sequence[Finding],
    *,
    independent_validation: bool,
    production_use: bool,
    evidence_complete: bool = True,
) -> ValidationDecision:
    """Apply the validation rating rule.

    The rule is deliberately conservative and simple:

    1. Incomplete evidence -> ``INCONCLUSIVE``.
    2. Any open critical finding -> ``NOT_APPROVED``.
    3. Production use requires independent validation. Without it, the rating
       cannot be stronger than ``NOT_APPROVED``.
    4. For production, an accepted critical finding, or any open/accepted
       high finding, blocks approval.
    5. For research use, a remaining critical/high finding yields
       ``APPROVED_WITH_CONDITIONS``, not ``APPROVED``.
    6. Medium findings alone yield ``APPROVED_WITH_CONDITIONS``; low findings
       do not block.
    """

    findings = tuple(findings)
    if not evidence_complete:
        return ValidationDecision(
            ValidationRating.INCONCLUSIVE,
            (
                "The evidence pack is incomplete, so the validation opinion cannot be relied on.",
                "A rating is only issued after every referenced evidence file is present and hashed.",
            ),
            ("Complete the evidence pack and re-run the dossier builder.",),
        )

    open_findings = [f for f in findings if f.status is FindingStatus.OPEN]
    accepted = [f for f in findings if f.status is FindingStatus.ACCEPTED]

    critical_open = [f for f in open_findings if f.severity is Severity.CRITICAL]
    high_open = [f for f in open_findings if f.severity is Severity.HIGH]
    critical_accepted = [f for f in accepted if f.severity is Severity.CRITICAL]
    high_accepted = [f for f in accepted if f.severity is Severity.HIGH]
    material = sorted(
        critical_open + high_open + critical_accepted + high_accepted,
        key=lambda f: (-f.severity.rank, f.id),
    )
    medium_open = [f for f in open_findings if f.severity is Severity.MEDIUM]

    if production_use:
        if critical_open:
            return ValidationDecision(
                ValidationRating.NOT_APPROVED,
                (
                    f"Open critical findings block production use: {_finding_ids(critical_open)}.",
                ),
                tuple(
                    f"Close or formally accept {f.id}: {f.title}" for f in critical_open
                ),
            )
        if not independent_validation:
            return ValidationDecision(
                ValidationRating.NOT_APPROVED,
                (
                    (
                        "Production use requires independent validation; the recorded validation "
                        "is a self-validation."
                    ),
                ),
                (
                    "Commission an independent validator with no authorship or financial stake.",
                    "Record the reviewer, scope, commands run, result, and objections.",
                ),
            )
        if critical_accepted or high_open or high_accepted:
            blocking = critical_accepted + high_open + high_accepted
            return ValidationDecision(
                ValidationRating.NOT_APPROVED,
                (
                    (
                        "A critical finding is accepted, or a high finding remains open or "
                        f"accepted; production approval is withheld: {_finding_ids(blocking)}."
                    ),
                ),
                tuple(
                    f"Resolve or re-rate {f.id} before production use: {f.title}"
                    for f in blocking
                ),
            )
        if medium_open:
            return ValidationDecision(
                ValidationRating.APPROVED_WITH_CONDITIONS,
                (
                    (
                        "No critical or high finding remains, but medium findings require "
                        f"conditions: {_finding_ids(medium_open)}."
                    ),
                ),
                tuple(f"Track {f.id} to closure: {f.title}" for f in medium_open),
            )
        return ValidationDecision(
            ValidationRating.APPROVED,
            (
                "No open material finding remains and independent validation is recorded.",
            ),
            ("Re-validate on any change of model, data, use, or materiality tier.",),
        )

    # Research use. Independence is still a condition, but it does not block a
    # research-only rating; it blocks the stronger use.
    if critical_open:
        return ValidationDecision(
            ValidationRating.NOT_APPROVED,
            (
                f"Open critical findings block even research use: {_finding_ids(critical_open)}.",
            ),
            tuple(f"Close or formally accept {f.id}: {f.title}" for f in critical_open),
        )

    if material:
        conditions = []
        for finding in material:
            if finding.status is FindingStatus.ACCEPTED:
                conditions.append(
                    f"Maintain the formal acceptance of {finding.id} "
                    f"({finding.severity.value}): {finding.title}; disclose the residual risk."
                )
            else:
                conditions.append(
                    f"Resolve {finding.id} ({finding.severity.value}): {finding.title}."
                )
        conditions.append(
            "Use the model only for the documented research question; do not use it for capital "
            "allocation, client advice, or a production decision."
        )
        if not independent_validation:
            conditions.append(
                "Commission an independent validation before any production use; this rating is a "
                "self-validation."
            )
        return ValidationDecision(
            ValidationRating.APPROVED_WITH_CONDITIONS,
            (
                "The model is conditionally validated for research use only.",
                f"Critical or high findings remain: {_finding_ids(material)}.",
            ),
            tuple(conditions),
        )

    if medium_open:
        return ValidationDecision(
            ValidationRating.APPROVED_WITH_CONDITIONS,
            (
                (
                    "No critical or high finding remains, but medium findings require "
                    f"conditions: {_finding_ids(medium_open)}."
                ),
            ),
            tuple(f"Track {f.id} to closure: {f.title}" for f in medium_open),
        )

    return ValidationDecision(
        ValidationRating.APPROVED,
        ("No open material finding remains.",),
        (
            "Re-validate on any change of model, data, use, or materiality tier.",
            "Commission independent validation before production use.",
        ),
    )


# --------------------------------------------------------------------------- #
# Register loading and validation
# --------------------------------------------------------------------------- #


def load_register(path: str | Path) -> dict[str, Any]:
    """Read the model-risk register from JSON."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def findings_from_register(register: Mapping[str, Any]) -> tuple[Finding, ...]:
    """Parse and validate every finding in a register."""
    raw_findings = register.get("findings")
    if not isinstance(raw_findings, list) or not raw_findings:
        raise ValueError("register must contain a non-empty 'findings' list")

    findings: list[Finding] = []
    for item in raw_findings:
        if not isinstance(item, Mapping):
            raise TypeError("each finding must be a JSON object")
        finding_id = item.get("id", "<missing>")
        try:
            severity = Severity(item["severity"])
            status = FindingStatus(item["status"])
        except KeyError as exc:
            raise ValueError(
                f"finding {finding_id!r} is missing {exc.args[0]!r}"
            ) from exc
        except ValueError as exc:
            raise ValueError(
                f"finding {finding_id!r} has an invalid severity or status: {exc}"
            ) from exc

        evidence = item.get("evidence", [])
        if not isinstance(evidence, list) or not all(
            isinstance(p, str) for p in evidence
        ):
            raise ValueError(
                f"finding {finding_id!r} evidence must be a list of strings"
            )

        findings.append(
            Finding(
                id=str(item["id"]),
                title=str(item["title"]),
                category=str(item["category"]),
                severity=severity,
                status=status,
                finding_ref=str(item.get("finding_ref", "")),
                evidence=tuple(evidence),
                residual_risk=str(item.get("residual_risk", "")),
                remediation=str(item.get("remediation", "")),
            )
        )

    ids = [f.id for f in findings]
    if len(ids) != len(set(ids)):
        duplicates = sorted(
            {finding_id for finding_id in ids if ids.count(finding_id) > 1}
        )
        raise ValueError(f"duplicate finding ids: {duplicates}")
    return tuple(findings)


def _check_repo_path(root: Path, relative: str) -> Path:
    """Resolve a repository-relative path and refuse escapes."""
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"evidence path escapes the repository: {relative!r}") from exc
    return candidate


def collect_evidence_paths(register: Mapping[str, Any]) -> tuple[str, ...]:
    """The union of top-level evidence and every finding's evidence."""
    paths: set[str] = set()
    top_level = register.get("evidence", [])
    if not isinstance(top_level, list) or not all(
        isinstance(p, str) for p in top_level
    ):
        raise ValueError("'evidence' must be a list of repository-relative strings")
    paths.update(top_level)

    for finding in register.get("findings", []):
        for path in finding.get("evidence", []):
            if not isinstance(path, str):
                raise TypeError("finding evidence must contain only strings")
            paths.add(path)
    return tuple(sorted(paths))


def validate_register(
    register: Mapping[str, Any], root: str | Path
) -> ValidationDecision:
    """Validate the register and return its rule-based decision.

    The declared rating must equal the computed rating. That is the control
    that stops a validator from editing the public verdict without editing the
    findings that justify it.
    """
    root = Path(root).resolve()

    required = (
        "schema_version",
        "as_of",
        "model",
        "tiering",
        "declared_rating",
        "rating_statement",
        "findings",
        "evidence",
        "conditions",
    )
    missing = [key for key in required if key not in register]
    if missing:
        raise ValueError(f"register is missing required keys: {missing}")

    model = register["model"]
    if not isinstance(model, Mapping):
        raise TypeError("'model' must be an object")
    model_required = (
        "id",
        "name",
        "version",
        "owner",
        "validator",
        "use",
        "boundary",
        "independent_validation",
        "production_use",
    )
    missing_model = [key for key in model_required if key not in model]
    if missing_model:
        raise ValueError(f"model entry is missing required keys: {missing_model}")

    if not isinstance(register["conditions"], list) or not all(
        isinstance(condition, str) and condition.strip()
        for condition in register["conditions"]
    ):
        raise ValueError("'conditions' must be a list of non-empty strings")

    tiering = TieringInputs(**register["tiering"])
    findings = findings_from_register(register)

    try:
        declared = ValidationRating(register["declared_rating"])
    except ValueError as exc:
        raise ValueError(
            f"invalid declared_rating {register['declared_rating']!r}; "
            f"expected one of {[r.value for r in ValidationRating]}"
        ) from exc

    decision = decide_validation(
        findings,
        independent_validation=bool(model["independent_validation"]),
        production_use=bool(model["production_use"]),
        evidence_complete=bool(register.get("evidence_complete", True)),
    )
    if decision.rating is not declared:
        raise ValueError(
            "declared rating disagrees with the rating rule: "
            f"declared {declared.value!r}, computed {decision.rating.value!r}. "
            "Change the findings or the declared rating, not the rule."
        )

    statement = str(register["rating_statement"]).lower()
    if (
        not bool(model["production_use"])
        and declared is ValidationRating.APPROVED_WITH_CONDITIONS
        and "not approved for production" not in statement
    ):
        raise ValueError(
            "a research-only conditional rating must say 'not approved for production'"
        )
    if (
        bool(model["production_use"])
        and declared is ValidationRating.APPROVED
        and "approved for production" not in statement
    ):
        raise ValueError("a production approval must say 'approved for production'")

    for relative in collect_evidence_paths(register):
        path = _check_repo_path(root, relative)
        if not path.is_file():
            raise FileNotFoundError(f"evidence file not found: {relative}")

    # Touch the tiering so an invalid score fails here rather than in a renderer.
    _ = tiering.tier
    return decision


def sha256_file(path: str | Path, *, chunk_size: int = 1_048_576) -> str:
    """SHA-256 of a file, read in chunks so large evidence files stay cheap."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


_TEXT_EVIDENCE_SUFFIXES = frozenset(
    {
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
)


def evidence_file_digest(path: str | Path) -> tuple[str, int]:
    """Return ``(sha256, bytes)`` over canonical content for the evidence manifest.

    Text files are hashed with LF line endings, so the manifest is identical on
    a Windows checkout (CRLF) and a Linux or macOS checkout (LF). Binary files
    are hashed as stored.
    """
    p = Path(path)
    data = p.read_bytes()
    if p.suffix.lower() in _TEXT_EVIDENCE_SUFFIXES:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest(), len(data)


def build_evidence_manifest(
    register: Mapping[str, Any], root: str | Path
) -> dict[str, Any]:
    """Hash every evidence file and return a deterministic manifest."""
    root = Path(root).resolve()
    files: list[dict[str, Any]] = []
    for relative in collect_evidence_paths(register):
        path = _check_repo_path(root, relative)
        if not path.is_file():
            raise FileNotFoundError(f"evidence file not found: {relative}")
        digest, nbytes = evidence_file_digest(path)
        files.append(
            {
                "path": relative,
                "sha256": digest,
                "bytes": nbytes,
            }
        )

    return {
        "schema_version": register.get("schema_version", 1),
        "model_id": register["model"]["id"],
        "model_version": register["model"]["version"],
        "as_of": register["as_of"],
        "rating": register["declared_rating"],
        "file_count": len(files),
        "files": files,
    }


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #


def _md(text: str) -> str:
    """Make a string safe for a Markdown table cell."""
    return " ".join(str(text).split()).replace("|", "\\|")


def _condition_lists(
    register: Mapping[str, Any], decision: ValidationDecision
) -> tuple[list[str], list[str]]:
    """The curated conditions and the additional controls generated by the rule."""
    curated = [str(condition).strip() for condition in register["conditions"]]
    generated = [
        condition for condition in decision.conditions if condition not in curated
    ]
    return curated, generated


def render_summary(register: Mapping[str, Any]) -> str:
    """Render the generated validation summary."""
    model = register["model"]
    tiering = TieringInputs(**register["tiering"])
    findings = findings_from_register(register)
    decision = decide_validation(
        findings,
        independent_validation=bool(model["independent_validation"]),
        production_use=bool(model["production_use"]),
        evidence_complete=bool(register.get("evidence_complete", True)),
    )

    rows = []
    for finding in sorted(findings, key=lambda f: (-f.severity.rank, f.id)):
        rows.append(
            "| {id} | {severity} | {status} | {category} | {title} | {ref} |".format(
                id=_md(finding.id),
                severity=finding.severity.value.capitalize(),
                status=finding.status.label,
                category=_md(finding.category),
                title=_md(finding.title),
                ref=_md(finding.finding_ref or "-"),
            )
        )

    conditions, generated_conditions = _condition_lists(register, decision)
    evidence_count = len(collect_evidence_paths(register))

    lines = [
        f"# Validation summary - {model['id']}",
        "",
        "> **Generated file.** Produced by `scripts/build_validation_dossier.py` from",
        "> `model_risk_register.json`. Do not edit by hand; edit the register and re-run",
        "> the builder.",
        "",
        f"**Model:** `{model['id']}` - {model['name']}  ",
        f"**Model version:** `{model['version']}`  ",
        f"**As of:** {register['as_of']}  ",
        f"**Tier:** {tiering.tier.label} (score {tiering.score}/30)  ",
        f"**Rating:** **{decision.rating.label}** - {register['rating_statement']}  ",
        "**Independent validation:** "
        + (
            "Yes."
            if model["independent_validation"]
            else "No - self-validation; no independent sign-off is recorded."
        )
        + "  ",
        "**Production use:** " + ("Yes." if model["production_use"] else "No."),
        "",
        "## Findings",
        "",
        "| ID | Severity | Status | Category | Finding | Reference |",
        "|---|---|---|---|---|---|",
        *rows,
        "",
        "## Rating rationale",
        "",
        *[f"- {reason}" for reason in decision.rationale],
        "",
        "## Conditions",
        "",
        *[
            f"{index}. {condition}"
            for index, condition in enumerate(conditions, start=1)
        ],
        "",
        "## Additional controls generated by the rating rule",
        "",
        *[f"- {condition}" for condition in generated_conditions],
        "",
        "## Evidence",
        "",
        f"`{evidence_count}` evidence files are hashed in `evidence_manifest.json`. The builder",
        "refuses to write the dossier if any referenced path is missing or escapes the",
        "repository.",
        "",
    ]
    return "\n".join(lines)


def render_findings_register(register: Mapping[str, Any]) -> str:
    """Render the generated findings register, grouped by severity."""
    model = register["model"]
    findings = findings_from_register(register)
    counts: dict[Severity, int] = {severity: 0 for severity in Severity}
    for finding in findings:
        counts[finding.severity] += 1

    lines = [
        f"# Validation findings register - {model['id']}",
        "",
        "> **Generated file.** Produced by `scripts/build_validation_dossier.py` from",
        "> `model_risk_register.json`. Do not edit by hand.",
        "",
        f"**Model version:** `{model['version']}`  ",
        f"**As of:** {register['as_of']}  ",
        f"**Rating:** {register['declared_rating']}  ",
        (
            "**Counts:** "
            + ", ".join(
                f"{severity.value.capitalize()} {counts[severity]}"
                for severity in (
                    Severity.CRITICAL,
                    Severity.HIGH,
                    Severity.MEDIUM,
                    Severity.LOW,
                )
            )
            + "."
        ),
        "",
        "Severity is the validation consequence, not the size of the code change. `Accepted`",
        "means the residual risk is explicitly accepted for the documented research use; it is",
        "not a closure.",
        "",
        "| ID | Severity | Status | Category | Finding | Ref | Residual risk | Remediation |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for finding in sorted(findings, key=lambda f: (-f.severity.rank, f.id)):
        lines.append(
            "| {id} | {severity} | {status} | {category} | {title} | {ref} | {residual} | {remediation} |".format(
                id=_md(finding.id),
                severity=finding.severity.value.capitalize(),
                status=finding.status.label,
                category=_md(finding.category),
                title=_md(finding.title),
                ref=_md(finding.finding_ref or "-"),
                residual=_md(finding.residual_risk or "-"),
                remediation=_md(finding.remediation or "-"),
            )
        )

    lines.append("")
    return "\n".join(lines)
