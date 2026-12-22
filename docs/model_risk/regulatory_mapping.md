# Regulatory and Framework Alignment Map — MR-001

**Version:** 1.0
**Status:** Active
**Model:** `MR-001` — robustfolio portfolio-construction model family
**As of:** 2026-12-08
**Related:** [`README.md`](README.md), [`validation_report.md`](validation_report.md), [`model_inventory.md`](model_inventory.md)

---

## 1. Purpose and disclaimer

This document maps the validation dossier to the **structure** of established
model-risk and AI-risk frameworks. It is an alignment map for readers who work
in model risk management, not a legal compliance opinion and not a
certification.

`MR-001` is a research model, not a regulated banking model. The mapping shows
where the dossier would sit in a formal governance process, and which elements
are present, partial, or absent. It does not claim that the project satisfies
any regulation.

**Frameworks referenced:**

- **SR 11-7 / OCC 2011-12**, *Supervisory Guidance on Model Risk Management*
  (Federal Reserve and Office of the Comptroller of the Currency). The
  structural anchors are model inventory and risk assessment, conceptual
  soundness, ongoing monitoring, outcomes analysis, validation reporting, and
  governance.
- **PRA SS1/23**, *Model Risk Management Principles for Banks* (Prudential
  Regulation Authority, effective 2024). The five principles cover model
  identification and risk classification, governance, model development and
  implementation, independent validation, and model risk mitigants.
- **EU AI Act**, high-risk AI system requirements (risk management, data
  governance, technical documentation, record-keeping, transparency, human
  oversight, accuracy, robustness, and cybersecurity). The Act's scope and
  obligations depend on the system's role and jurisdiction; this project is not
  asserting that it is an in-scope AI system.
- **NIST AI Risk Management Framework 1.0**, functions *Govern, Map, Measure,
  Manage*.

## 2. Alignment map

| Framework element | What the framework expects | What this dossier provides | Status |
|---|---|---|---|
| **Model inventory** | A complete inventory of models, owners, uses, and dependencies | [`model_inventory.md`](model_inventory.md): `MR-001`, owner, version, use, boundary, dependencies | **Present** for one model |
| **Risk tiering / classification** | Materiality-based tiering with proportionate validation | Six-dimension score; Tier 2 (17/30); rationale and re-tiering trigger | **Present**; tier is self-assessed |
| **Governance and roles** | Clear ownership, challenge, and accountability | Owner, validator, decision log, claims policy; three-lines table | **Partial**; no independent second line, no committee |
| **Conceptual soundness** | The model's design is appropriate for its use; assumptions are documented and challenged | [`validation_report.md`](validation_report.md) §4; protocol; method spec; single-factor design | **Present with limitations**; comparator and power issues |
| **Data governance** | Data are fit for purpose, documented, and controlled | Snapshot manifest; point-in-time eligibility; leakage suite; data-licenses record | **Partial**; revised vendor history, survivorship, no redistribution |
| **Implementation and use** | The model is implemented correctly and used as intended | KKT certificate; no fallback; tests; reproduction split | **Present**; strong for research |
| **Independent validation** | Validation is performed independently of development | Self-validation; external review requested, no signed record | **Absent**; recorded as `VR-21` |
| **Outcomes analysis** | Ongoing comparison of model output with outcomes | Published outcomes, calibration, paired inference, country replication | **Present**; exploratory and non-confirmatory |
| **Ongoing monitoring** | A monitoring plan with metrics, thresholds, and escalation | [`monitoring_plan.md`](monitoring_plan.md) | **Specified, not exercised**; model not deployed |
| **Validation reporting** | A written opinion with findings, limitations, and conditions | This dossier; generated summary and findings register | **Present**; self-validation |
| **Model risk mitigants** | Limits, conditions, contingency plans, and use restrictions | Rating conditions; prohibited uses; monitoring triggers; re-validation triggers | **Present** for research use |
| **Documentation and record-keeping** | Versioned documentation, change control, audit trail | Decision log; claims policy; evidence manifest; versioned dossier | **Present**; no independent audit |
| **Human oversight** | A human can understand, override, and stop the model | Research-only use; human review; no automated execution | **Present by design**; not a deployed system |
| **Accuracy, robustness, cybersecurity** | The system performs reliably and resists failure | Numerical certificate; leakage suite; reproduction check; no security review | **Partial**; no security or adversarial review |

## 3. What is genuinely strong

The dossier is strongest where a generic model-risk template is usually
weakest:

1. **The decision procedure is the object of validation.** The operating
   characteristics of the return-dependent gates are measured, not asserted. The
   comparator table is published. The reproduction claim is split into decisions
   and measurements.
2. **The implementation evidence is adversarial.** The certificate was wrong
   three times; each failure is recorded, fixed, and pinned. A validation that
   only lists successes is not a validation.
3. **The rating is a use restriction.** The model is not approved for
   production, and the reason is stated in terms of power, comparator
   stability, independence, and data limitations.
4. **The evidence is reproducible.** The manifest hashes every file; the
   builder refuses a rating that disagrees with the findings.

## 4. What is missing or partial

| Gap | Consequence | Remediation |
|---|---|---|
| No independent validation | Cannot satisfy a second-line requirement | Commission an independent reviewer; record the result |
| No model risk committee or formal approval | No third-line accountability | A production use requires a governance body and a recorded approval |
| No production monitoring history | Thresholds are proposals, not calibrated controls | Shadow run; calibrate; record at least one review cycle |
| No point-in-time data or survivorship-free universe | Results are conditional on a revised current-listed sample | Acquire a point-in-time vendor feed with delisted instruments |
| No security or adversarial review | The model is not assessed for operational or cyber risk | Add a security review before any deployment |
| No legal/compliance review | The mapping is not a compliance opinion | Obtain legal and compliance review for the intended use |
| No independent data audit | Vendor data quality is not independently verified | Reconcile against a second source; document exceptions |

## 5. How to use this map

- **For a model risk reader:** start with the inventory and validation report;
  the map shows which SR 11-7 or SS1/23 elements are present.
- **For a hiring manager:** the map is evidence that the project speaks the
  language of model risk management, not only the language of backtesting.
- **For a production proposal:** the gaps table is the remediation list. Do not
  treat the alignment map as an approval.

## 6. Maintenance

This map is reviewed with the validation dossier. A change to the model's use,
tier, jurisdiction, or deployment status requires a new mapping. A regulatory
change that affects the model's use requires a new validation, not only a new
row in this table.
