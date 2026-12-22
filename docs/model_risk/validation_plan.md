# Validation Plan — MR-001

**Version:** 1.0
**Status:** Active
**Model:** `MR-001` — robustfolio portfolio-construction model family
**Model version:** 1.3.0
**Validation date:** 2026-12-08
**Validator:** Ken Ira Lacson Talingting (self-validation; independent reviewer not recorded)
**Related:** [`README.md`](README.md), [`model_inventory.md`](model_inventory.md), [`validation_report.md`](validation_report.md), [`model_risk_register.json`](model_risk_register.json)

---

## 1. Purpose

This plan defines the questions, evidence standard, and acceptance criteria for
the validation of `MR-001`. It is written for a reader who wants to know what
the validation did and what it did not do.

**This plan is retrospective.** It documents the questions and criteria used to
interpret evidence that already existed when the validation began. It is not a
pre-registration of a new experiment. A pre-registration would have to be
written before the model is run; that did not happen for this validation, and
the dossier does not pretend otherwise.

## 2. Scope

### 2.1 In scope

- the conceptual design of the seven-method comparison;
- the data pipeline and point-in-time discipline;
- the optimizer, walk-forward harness, and numerical certificate;
- the inference layer (PSR, DSR, stationary block bootstrap);
- the eight-gate decision rule and its comparator;
- the outcomes reported in the published run and the country replication;
- the reproduction and claims discipline;
- the governance record, findings, and monitoring specification.

### 2.2 Out of scope

- a legal or regulatory compliance opinion;
- an audit of the vendor's data quality or licensing beyond the repository's
  own record;
- an independent validation (the validator is the model owner);
- a live-trading or capital-allocation approval;
- a general claim that the model works outside the documented universe,
  period, frequency, and cost regime;
- a new empirical test. The dossier interprets existing evidence.

## 3. Independence and roles

A model validation is a **second-line** activity. It should be performed by
someone who did not build the model, has no financial stake in the result, and
can report dissent without approval from the model owner.

That separation does not exist in this project:

| Role | Person | Independence |
|---|---|---|
| Model owner and developer | Ken Ira Lacson Talingting | First line |
| Validator | Ken Ira Lacson Talingting | **Not independent** |
| Governance reviewer | Ken Ira Lacson Talingting | **Not independent** |
| External reviewer | Sought; no signed record in the repository | Intended second line |

The validation therefore produces a **self-validation opinion**, not an
independent validation. The opinion is still useful: it makes the evidence and
the judgement checkable, and it records the independence gap as a finding
(`VR-21`). It cannot be used to satisfy a second-line requirement.

**External review.** The request at
[`../../notes/external_review_request_2026-11-29.md`](../../notes/external_review_request_2026-11-29.md)
asks a reviewer to return *holds / does not hold / cannot determine* for the
verdict reading, the comparator table, and the country label. No signed record
was present when this dossier was built. If a review is completed, it must be
recorded in the decision log and the dossier re-run.

## 4. Evidence standard

The validation uses the project's own evidence tiers:

| Tier | Meaning | Use in this dossier |
|---|---|---|
| **Observed** | A command was run or a file was read; the result is in the repository | Test results, published tables, certificate output, hashes |
| **Derived** | Follows from stated assumptions or mathematics | Rating rule, tier score, manifest construction |
| **Inferred** | Best explanation, not identified | Why a gate failed; why the comparator is unstable |
| **Assumed** | Convention or unverified input | Monitoring thresholds; future-use boundary |

A claim is only as strong as its tier. The validation report labels material
claims where the distinction matters: a measured false-positive rate is
observed; a statement that the model is "not approved for production" is a
governance decision derived from the findings, not a measurement.

## 5. Test matrix

The matrix is the audit trail. Each row states the question, the evidence, the
acceptance criterion, and the result. "Result" is the validation conclusion,
not a restatement of the model's performance.

| # | Validation question | Evidence | Acceptance criterion | Result |
|---|---|---|---|---|
| 1 | Is the model identified, bounded, and tiered? | [`model_inventory.md`](model_inventory.md); protocol; README | Identity, use, boundary, owner, tier, and review date are explicit | **Pass** — Tier 2, research use, boundary stated |
| 2 | Is the conceptual design sound for the stated use? | Protocol §§2–7; method spec §§1–7; paper | A single-factor comparison with explicit assumptions; the decision rule is fixed before the run | **Pass with limitations** — sound for the narrow research question; comparator selection and gate power remain problematic |
| 3 | Are the data fit for purpose? | Snapshot manifest; leakage suite; data-licenses record | No look-ahead; point-in-time eligibility; missing data and corporate actions handled; limitations disclosed | **Pass with limitations** — PIT eligibility, not PIT data; survivorship; vendor data not redistributable |
| 4 | Is the implementation correct and numerically certified? | `scripts/certify_engine.py`; KKT residual; tests | Every optimizer construction has an accepted certificate; no silent fallback; deterministic where required | **Pass** — 1,176 method-rebalances, 1,008 constructions, 840 QP solves, zero rejections, worst residual 1.49e-11 vs 1e-7 |
| 5 | Do the outcomes support the claimed use? | `outcomes.csv`; `decisions.csv`; calibration table; country sample | The claimed effect clears the pre-specified materiality and significance gates, with intervals and calibration | **Inconclusive for a positive claim** — no material edge; `M2` +0.064 vs 0.20, PSR 0.587 vs 0.95; country edge did not replicate |
| 6 | Is the decision rule calibrated and powered at its own bar? | `gate_operating_characteristics.md`; `fold_null_calibration.py` | Known false-success rate under the null; at least 80% power at the materiality bar | **Fail for production** — 332/4,000 full-rule successes (8.3%) at 0.20; PSR pass 17.7%; 80% power needs about 0.75 |
| 7 | Is the verdict stable under defensible analyst choices? | `comparator_sensitivity.md`; cap sweep; fold concentration | The verdict does not depend on a coin-flip comparator, denominator, or cost level | **Fail for production** — comparator selected on the same data; top two separated by 0.0053 with an interval including zero; the label changes with the comparator |
| 8 | Can a third party reproduce the decision? | `verify_release.py`; `demo_the_check.py`; published tables | Decisions compare exactly; measurements within a documented bound; the observed difference is printed | **Pass with a data caveat** — exact decisions and bounded measurements when an archive is supplied; the archive is not distributed |
| 9 | Is the governance record complete? | Decision log; claims policy; findings register; this dossier | Every material finding has an owner, status, residual risk, and remediation; claims are tied to evidence | **Partial** — findings are recorded and test-pinned; independence and a model-risk committee are absent |
| 10 | Is monitoring specified and exercised? | [`monitoring_plan.md`](monitoring_plan.md) | Metrics, thresholds, cadence, escalation, and ownership are defined; the plan has been run | **Partial** — specified, not exercised; the model is not deployed |

## 6. Sampling and coverage

This validation does not draw a new sample. It examines:

- the full published US run (`docs/published-run-lagged/`);
- the pre-correction run (`docs/published-run/`) as the audit record;
- the country replication (`docs/published-run-lagged/country-sample/`);
- the frozen protocol and method spec;
- the code paths that produce the tables;
- the tests that pin the claims;
- the decision log and claims policy.

Coverage is therefore **documentary and computational**, not a fresh
out-of-sample test. That is appropriate for a validation of an existing model,
and it is why the dossier cannot upgrade the evidence tier.

## 7. Acceptance criteria for the overall rating

The overall rating is not an average of the ten rows. It follows the rule in
`src/robustfolio/model_risk.py`:

1. An open critical finding blocks approval.
2. Production use requires independent validation.
3. An accepted critical finding, or an open/accepted high finding, blocks
   production approval.
4. For research use, a remaining critical/high finding yields **approved with
   conditions**, not **approved**.
5. Medium findings alone yield conditions; low findings do not block.

The rule is deliberately conservative. A validator can disagree with a
finding, but cannot quietly change the rating without changing the register.

## 8. Limitations of this plan

- It is retrospective, so it cannot claim the protection of a pre-registered
  validation design.
- It is a self-validation, so it cannot satisfy the independence requirement.
- It interprets existing evidence; it does not add a new sample or a new
  experiment.
- The monitoring thresholds in [`monitoring_plan.md`](monitoring_plan.md) are
  proposals, not calibrated limits. They must be calibrated before use.
- The rating is an opinion about **use**, not a guarantee about future
  performance.

## 9. Sign-off

| Field | Value |
|---|---|
| Validator | Ken Ira Lacson Talingting |
| Role | Model owner (self-validation) |
| Date | 2026-12-08 |
| Rating | Conditionally validated for research use; not approved for production |
| Independent sign-off | **None recorded** |
| Next review | 2027-06-30, or earlier on a trigger in [`validation_report.md`](validation_report.md) §11 |
