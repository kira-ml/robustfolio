# Model-Risk Validation Dossier — MR-001

**Version:** 1.0
**Status:** Active
**Model:** `MR-001` — robustfolio portfolio-construction model family
**Model version:** 1.3.0
**Validation date:** 2026-12-08
**Validator:** Ken Ira Lacson Talingting (self-validation; no independent sign-off recorded)
**Rating:** **Conditionally validated for research use; not approved for production.**

---

## 1. What this dossier is

This is the model-risk validation layer for `robustfolio`. It does not
re-estimate the model, add an experiment, or change a frozen threshold. It
takes the evidence the project already produced — the frozen protocol, the
walk-forward harness, the numerical certificate, the leakage suite, the
operating-characteristic audit, the comparator table, the external replication,
and the reproduction check — and asks the questions a model validator is
required to ask:

1. What is the model, how material is it, and what is it allowed to decide?
2. Is the conceptual design sound for that use?
3. Are the data and implementation fit for purpose?
4. Do the outcomes support the claimed use?
5. Is the **decision procedure** reliable — does it have known error rates, is
   it stable under defensible analyst choices, and can a third party reproduce
   the decision?
6. What findings remain, what is the rating, and what monitoring is required?

The dossier is an **interpretation of existing evidence**, not a new empirical
claim. No measured number, frozen threshold, or published verdict is changed by
it.

## 2. The validation thesis

A model is not validated because it is accurate, reproducible, or well
documented. It is validated when its **decision procedure** has known error
rates, its verdict is stable under defensible analyst choices, and a third
party can reproduce the decision.

That standard is stricter than "the code runs" and stricter than "the backtest
is significant." It is the standard this dossier applies.

## 3. Rating

**Conditionally validated for research use; not approved for production.**

The numerical implementation is strong: 1,176 method-rebalances, 1,008
optimizer constructions, 840 convex QP solves, zero certificate rejections,
worst KKT residual 1.49e-11 against a 1e-7 acceptance tolerance; a leakage
suite; and a reproduction check that separates exact decisions from bounded
measurements.

The decision procedure is not strong enough for production:

- the registered significance gate returns full-rule SUCCESS in **332 of 4,000**
  paired draws (**8.3%**) at its own **0.20** materiality bar, and needs about
  **0.75** for 80% power; the PSR gate itself passes 17.7% of the time. The earlier
  **0/4,000** / **0.57** result used a resampled benchmark and is withdrawn (F40);
- the comparator is selected on the same data it is used to beat, and the top
  two baselines are separated by **0.0053** with an interval that includes zero;
- the confirmatory slot is empty because the registered test was executed
  without blindness (**F26**);
- the validation is a **self-validation**; no independent sign-off is recorded;
- the data are a 2026 vendor history with point-in-time **eligibility**, not
  point-in-time **data**, and the snapshot cannot be redistributed.

The model is therefore suitable as a **research apparatus and a worked
validation case study**, not as a production allocator or a source of
confirmatory claims.

## 4. What is inside

| File | What it answers |
|---|---|---|
| [`model_inventory.md`](model_inventory.md) | Model identity, use, boundary, dependencies, and the Tier 2 score |
| [`validation_plan.md`](validation_plan.md) | Scope, independence, evidence standard, and the retrospective test matrix |
| [`validation_report.md`](validation_report.md) | The full validation opinion: conceptual soundness, data, implementation, outcomes, decision reliability, rating, conditions |
| [`findings_register.md`](findings_register.md) | Generated register of findings with severity, status, residual risk, and remediation |
| [`monitoring_plan.md`](monitoring_plan.md) | Pre-deployment monitoring metrics, proposed thresholds, escalation, and review cadence |
| [`regulatory_mapping.md`](regulatory_mapping.md) | Alignment map to SR 11-7, PRA SS1/23, the EU AI Act, and NIST AI RMF; not a compliance claim |
| [`validation_summary.md`](validation_summary.md) | Generated one-page summary of the model, tier, rating, findings, and conditions |
| [`evidence_manifest.json`](evidence_manifest.json) | SHA-256 and size of every evidence file examined |
| [`model_risk_register.json`](model_risk_register.json) | The structured register that the builder validates and renders |

## 5. How to rebuild the dossier

```bash
python scripts/build_validation_dossier.py
python scripts/build_validation_dossier.py --check   # fail if the generated files are stale
python -m pytest -q tests/test_model_risk.py
```

The builder is a control, not a convenience. It refuses to write the dossier if:

- a finding ID is duplicated;
- a severity or status is invalid;
- a declared rating disagrees with the rating rule;
- a research-only conditional rating fails to say "not approved for production";
- an evidence path is missing or escapes the repository.

The generated files are `validation_summary.md`, `findings_register.md`, and
`evidence_manifest.json`. Edit `model_risk_register.json`, not the generated
output.

## 6. Validation lifecycle

| Stage | Question | Artifact |
|---|---|---|
| Inventory and tiering | What is the model, and how much does it matter? | `model_inventory.md` |
| Planning | What evidence would support or reject the use? | `validation_plan.md` |
| Evidence | What did the tests, outcomes, and review actually find? | `validation_report.md`; published tables |
| Findings | What remains, and who owns it? | `findings_register.md` |
| Rating | What may the model be used for now? | `validation_summary.md` |
| Monitoring | What would trigger a re-rating? | `monitoring_plan.md` |
| Review | When is the opinion re-opened? | `validation_report.md` §11 |

The plan is **retrospective**: it documents the questions and acceptance
criteria used to interpret evidence already produced. It is not a
pre-registration of a new experiment, and it does not convert an exploratory
result into a confirmatory one.

## 7. Three lines of defence, adapted

A bank separates model development, independent validation, and governance.
This project cannot manufacture that separation, and it does not pretend to:

| Line | Role here | Limitation |
|---|---|---|
| First | Model owner and developer: protocol, code, tests, published tables | Same person as the validator |
| Second | Validation judgement: inventory, plan, report, findings, rating, monitoring | **Self-validation**; independence is not established |
| Third | Governance: decision log, claims policy, release gates, external review request | No model risk committee; no independent sign-off |

The dossier's value is that it makes the second-line questions explicit and
checkable. It does **not** satisfy the second-line independence requirement.
That is recorded as a high finding (`VR-21`), not smoothed over.

## 8. Rating scale

| Rating | Meaning | Permitted use |
|---|---|---|
| **Approved** | Conceptual soundness, data, implementation, outcomes, and decision reliability are adequate; independent validation is recorded | Production, within the documented boundary |
| **Approved with conditions** | The model is fit for a narrower use, or material findings are accepted with explicit conditions | The documented use only; conditions are binding |
| **Not approved** | A critical finding is open, or production use lacks independent validation, or a material finding blocks the use | No use beyond containment and remediation |
| **Inconclusive** | The evidence pack is incomplete or the design cannot identify the claim | No reliance |

The rating is not a score. It is a **use restriction**.

## 9. Relationship to the decision-reliability framing

[`../decision_reliability.md`](../decision_reliability.md) defines the object
of study: the decision procedure. This dossier applies that framing to model
risk. The five reliability questions map directly to validation evidence:

| Decision-reliability question | Validation evidence |
|---|---|
| What is the decision, and what would change it? | Protocol §6; frozen rule; `validation_plan.md` |
| Is the rule calibrated under the null? | `fold_null_calibration.py`; `gate_operating_characteristics.py` |
| Does the rule have power at its own bar? | Operating-characteristic audit; `VR-02` |
| Is the verdict stable under defensible choices? | Comparator-sensitivity table; `VR-03` |
| Can a third party reproduce the decision? | `verify_release.py`; `VR-05`; `VR-15` |

## 10. Scope and non-goals

**In scope:** the model-risk validation opinion for `MR-001` at version 1.3.0,
using the evidence committed in this repository.

**Not in scope:** a legal compliance opinion; an audit of the vendor's data;
an independent validation; a live-trading approval; a claim that the model
will generalize beyond the sampled universe and period.

**Next review:** 2027-06-30, or earlier on any of the triggers in
[`validation_report.md`](validation_report.md) §11.
