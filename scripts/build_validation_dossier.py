"""Build and check the model-risk validation dossier.

    python scripts/build_validation_dossier.py
    python scripts/build_validation_dossier.py --check

The register is the source of truth:
``docs/model_risk/model_risk_register.json``. The builder validates the
register, applies the rating rule in ``robustfolio.model_risk``, renders the
summary and findings register, and hashes every evidence file.

``--check`` writes nothing and exits non-zero if the committed generated files
are stale. That is the control that stops a rating or a findings table from
drifting away from the register that justifies it.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from robustfolio.model_risk import (
    TieringInputs,
    build_evidence_manifest,
    load_register,
    render_findings_register,
    render_summary,
    validate_register,
)

DEFAULT_REGISTER = ROOT / "docs" / "model_risk" / "model_risk_register.json"
DEFAULT_OUT = ROOT / "docs" / "model_risk"

SUMMARY_NAME = "validation_summary.md"
FINDINGS_NAME = "findings_register.md"
MANIFEST_NAME = "evidence_manifest.json"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _manifest_text(manifest: dict) -> str:
    return json.dumps(manifest, indent=2, sort_keys=True) + "\n"


def _check_file(path: Path, expected: str) -> bool:
    if not path.exists():
        print(f"MISSING {path.relative_to(ROOT)}")
        return False
    actual = _read(path)
    if actual != expected:
        print(f"STALE   {path.relative_to(ROOT)}")
        return False
    print(f"OK      {path.relative_to(ROOT)}")
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--register",
        type=Path,
        default=DEFAULT_REGISTER,
        help="path to the model-risk register JSON",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help="directory for the generated dossier files",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate and compare without writing; exit non-zero if stale",
    )
    args = parser.parse_args(argv)

    register = load_register(args.register)
    decision = validate_register(register, ROOT)
    tiering = TieringInputs(**register["tiering"])

    summary = render_summary(register)
    findings = render_findings_register(register)
    manifest = build_evidence_manifest(register, ROOT)
    manifest_text = _manifest_text(manifest)

    out = args.out
    if args.check:
        ok = all(
            [
                _check_file(out / SUMMARY_NAME, summary),
                _check_file(out / FINDINGS_NAME, findings),
                _check_file(out / MANIFEST_NAME, manifest_text),
            ]
        )
        print()
        print(f"MODEL   {register['model']['id']} v{register['model']['version']}")
        print(f"TIER    {tiering.tier.label} ({tiering.score}/30)")
        print(f"RATING  {decision.rating.value}")
        print(f"EVIDENCE {manifest['file_count']} files hashed")
        return 0 if ok else 1

    out.mkdir(parents=True, exist_ok=True)
    (out / SUMMARY_NAME).write_text(summary, encoding="utf-8", newline="\n")
    (out / FINDINGS_NAME).write_text(findings, encoding="utf-8", newline="\n")
    (out / MANIFEST_NAME).write_text(manifest_text, encoding="utf-8", newline="\n")

    print(f"WROTE   {(out / SUMMARY_NAME).relative_to(ROOT)}")
    print(f"WROTE   {(out / FINDINGS_NAME).relative_to(ROOT)}")
    print(f"WROTE   {(out / MANIFEST_NAME).relative_to(ROOT)}")
    print()
    print(f"MODEL   {register['model']['id']} v{register['model']['version']}")
    print(f"TIER    {tiering.tier.label} ({tiering.score}/30)")
    print(f"RATING  {decision.rating.value}")
    print(f"EVIDENCE {manifest['file_count']} files hashed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
