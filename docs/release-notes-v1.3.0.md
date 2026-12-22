# v1.3.0 — model-risk validation dossier

**Date:** 2026-12-08
**Tag:** `v1.3.0`
**Status:** documentation and validation-layer release. No measured number,
threshold, snapshot, or verdict changed.

## What changed

- Added `docs/model_risk/`, the model-risk validation dossier for `MR-001`:
  inventory and Tier 2 tiering, retrospective validation plan, validation
  report, generated findings register, pre-deployment monitoring plan,
  regulatory alignment map, generated summary, and a SHA-256 evidence manifest.
- Added `src/robustfolio/model_risk.py`: tiering, finding vocabulary, a
  conservative rating rule, evidence hashing, and deterministic renderers.
- Added `scripts/build_validation_dossier.py`: validates the register, applies
  the rule, writes the generated dossier, and supports `--check`.
- Added `tests/test_model_risk.py`: rating boundaries, register integrity,
  evidence hashes, generated-file freshness, and public-artefact checks.
- Re-fronted the README and positioning around model-risk validation and
  decision reliability.
- Re-fronted the working paper: new subtitle, abstract, model-risk validation
  framework section, conclusion, references, and a validation-opinion claim
  ledger row. The paper is now 18 pages; no measured number or verdict changed.
- Added `docs/model_risk/README.md` as row 11 of the documentation status board.
- Added `docs/REDTEAM_2026-12-08.md`, the adversarial review that found the
  fixed-benchmark power error and the verifier/cap-sweep/country-count issues.
- Added `requirements.lock`, recording the exact environment used for the
  published tables and the conditional basis of the `1e-9` measurement bound.
- Added DEC-20261208-046 (validation layer), DEC-20261208-047 (paper reframing),
  and DEC-20261208-048 (red-team corrections) to the decision log.

## Validation rating

**Conditionally validated for research use; not approved for production.**

The numerical implementation passes its certificate: 1,176 method-rebalances,
1,008 optimizer constructions, 840 convex QP solves, zero rejections, worst KKT
residual 1.49e-11 against a 1e-7 acceptance tolerance. The decision rule does
not pass: at its own 0.20 materiality bar the full rule returns SUCCESS in 332
of 4,000 paired draws (8.3%), the PSR gate passes 17.7% of the time, and 80%
power needs about 0.75; the comparator is selected on the same data; the
confirmatory slot is empty (F26); and independent validation is not recorded.
An earlier 0/4,000 / 0.57 result used a resampled benchmark and is withdrawn
(F40).

## What did not change

- Every measured number, gate threshold, and verdict.
- The frozen protocol and method spec.
- The published tables and the data-licensing disposition.
- The exploratory and non-confirmatory status of the first sample.

## Verify

```bash
python scripts/build_validation_dossier.py --check
python -m pytest -q tests/test_model_risk.py tests/test_paper.py
python scripts/build_paper.py
python -m pytest -q
```

The full suite is the release gate. The dossier check is the validation layer's
own gate: a stale generated file or a rating that disagrees with the findings
fails it.
