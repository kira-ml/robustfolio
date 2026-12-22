# Validation summary - MR-001

> **Generated file.** Produced by `scripts/build_validation_dossier.py` from
> `model_risk_register.json`. Do not edit by hand; edit the register and re-run
> the builder.

**Model:** `MR-001` - robustfolio portfolio-construction model family  
**Model version:** `1.3.0`  
**As of:** 2026-12-08  
**Tier:** Tier 2 - Moderate (score 17/30)  
**Rating:** **Approved with conditions** - Conditionally validated for research use; not approved for production.  
**Independent validation:** No - self-validation; no independent sign-off is recorded.  
**Production use:** No.

## Findings

| ID | Severity | Status | Category | Finding | Reference |
|---|---|---|---|---|---|
| VR-01 | Critical | Accepted | evaluation | Confirmatory blindness was lost when the report generator was validated | F26 |
| VR-06 | Critical | Closed | implementation | The certification script certified a different optimisation problem | F23 |
| VR-11 | Critical | Closed | data | The data contract was initially unsatisfied | F8 |
| VR-02 | High | Open | evaluation | The registered significance gate is far below 80% power at its own materiality bar | F40 (correcting F37) |
| VR-03 | High | Open | evaluation | The comparator is selected on the same data it is used to beat | F38 |
| VR-04 | High | Closed | governance | The verdict taxonomy was implemented permissively before review | F35 |
| VR-05 | High | Closed | reproducibility | The reproduction claim was broader than the mechanism | F33/F34 |
| VR-07 | High | Closed | implementation | The KKT certificate rejected optimal solutions and missed a solver path | F20/F21 |
| VR-08 | High | Closed | implementation | Risk-parity rebalances bypassed the acceptance check | F22 |
| VR-10 | High | Closed | conceptual | The first comparison was not like-for-like | F1/F2/F3/F4 |
| VR-12 | High | Closed | data | The leakage suite tested estimator truncation but not the harness timestamp | DEC-20261129-045 eligibility correction |
| VR-15 | High | Closed | reproducibility | Verifier bugs rejected valid snapshots and misread exact tables | F27/F28 |
| VR-21 | High | Open | governance | Independent validation is not recorded | Independent review request, 2026-11-29 |
| VR-23 | High | Accepted | data | Third-party data cannot be redistributed, so exact reproduction is not offered | DEC-20261106-042 |
| VR-24 | High | Accepted | data | The first sample is not survivorship-free | README limitations |
| VR-32 | High | Closed | reproducibility | The verifier did not compare the published confidence intervals | F40 follow-up |
| VR-36 | High | Closed | data | The corrected eligibility convention was opt-in by default | F40 follow-up |
| VR-09 | Medium | Closed | implementation | Estimator results depended on the pandas frame memory layout | F19 |
| VR-13 | Medium | Accepted | model | Calibration is implemented for returns only | F24 |
| VR-14 | Medium | Closed | evaluation | The advantage metric is not pinned by the protocol | F25 |
| VR-16 | Medium | Accepted | data | The eligible universe changes over the sample | F12 |
| VR-18 | Medium | Closed | implementation | The solver tolerance and duality-gap clauses were mutually inconsistent | F17 |
| VR-20 | Medium | Accepted | evaluation | The country sample is an external replication, not confirmatory | F39 |
| VR-22 | Medium | Accepted | governance | No production monitoring has been exercised | Pre-deployment monitoring specification |
| VR-26 | Medium | Closed | evaluation | A historical decision-log sentence treats an exploratory verdict as evidence of absence | F6; DEC-20261017-031 erratum |
| VR-27 | Medium | Open | model | The calibration pass band is too wide to detect miscalibration | F14 |
| VR-28 | Medium | Accepted | data | The delisting terminal-return path is claimed but not implemented | F11 |
| VR-29 | Medium | Accepted | data | The country sample uses the pre-correction eligibility convention | F40 follow-up |
| VR-30 | Medium | Accepted | data | Monthly total returns approximate ex-date dividend reinvestment | Data-layer audit |
| VR-31 | Medium | Closed | reproducibility | The cap sweep was generated from the pre-correction run | F40 follow-up |
| VR-33 | Medium | Closed | implementation | The certificate defaulted to the pre-correction eligibility path | F40 follow-up |
| VR-35 | Medium | Closed | reproducibility | The runtime environment was not locked | Dependency audit |
| VR-17 | Low | Accepted | model | Ledoit-Wolf and sample covariance use different degrees of freedom | F16 |
| VR-19 | Low | Closed | implementation | The initial holding was unpinned | F18 |
| VR-25 | Low | Closed | reproducibility | The public solve count overstated the number of optimiser solves | F36 |
| VR-34 | Low | Closed | data | The country cross-section description double-counted two markets | F39; 2026-12-08 erratum |

## Rating rationale

- The model is conditionally validated for research use only.
- Critical or high findings remain: VR-01, VR-02, VR-03, VR-21, VR-23, VR-24.

## Conditions

1. Restrict use to the documented research question: compare portfolio-construction methods under the frozen protocol. Do not use the model for capital allocation, client advice, or a production decision.
2. Do not describe any result as confirmatory. The registered test was executed without blindness (F26); the hypotheses are untested, not falsified.
3. Quote the decision-rule power and comparator limitations with every verdict: 332/4,000 full-rule successes (8.3%) at the 0.20 bar, an 80%-power target gap of 0.75, a PSR pass rate of 17.7%, and a comparator selected on the same data.
4. Commission and record an independent validation before any production use. The current validation is a self-validation.
5. Before promotion, obtain a new blind sample, pre-register the comparator or use a max-test, and demonstrate power at the materiality bar.
6. Do not redistribute the vendor snapshot. A third party needs independently licensed data; decisions can be compared exactly only when an archive is supplied.
7. Re-run the dossier builder and re-rate the model on any change of model, data, use, or tier.

## Additional controls generated by the rating rule

- Maintain the formal acceptance of VR-01 (critical): Confirmatory blindness was lost when the report generator was validated; disclose the residual risk.
- Resolve VR-02 (high): The registered significance gate is far below 80% power at its own materiality bar.
- Resolve VR-03 (high): The comparator is selected on the same data it is used to beat.
- Resolve VR-21 (high): Independent validation is not recorded.
- Maintain the formal acceptance of VR-23 (high): Third-party data cannot be redistributed, so exact reproduction is not offered; disclose the residual risk.
- Maintain the formal acceptance of VR-24 (high): The first sample is not survivorship-free; disclose the residual risk.
- Use the model only for the documented research question; do not use it for capital allocation, client advice, or a production decision.
- Commission an independent validation before any production use; this rating is a self-validation.

## Evidence

`56` evidence files are hashed in `evidence_manifest.json`. The builder
refuses to write the dossier if any referenced path is missing or escapes the
repository.
