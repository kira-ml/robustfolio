# Positioning

**Version:** 1.3
**Status:** Active
**Last Updated:** 2026-12-08

This file is the one-page answer to "what is this project, and why should anyone care?"
It is a communication artifact, not a contract: it binds nothing and changes no protocol.

## One sentence

A model-risk validation and decision-reliability audit of a registered portfolio comparison:
seven constructions, one pre-registered rule, the rule's measured operating characteristics, a
comparator-sensitivity table, an external replication, and a use-restricted validation opinion.

## Thesis

In portfolio research, the binding constraint is usually the **evaluation**, not the method.
The comparator, the test's power, and the sample decide the verdict more than the strategy
does. A verdict is a number without an error rate unless the rule's operating characteristics
are measured.

A model is not validated because it is accurate or reproducible. It is validated when its
**decision procedure** has known error rates, its verdict is stable under defensible analyst
choices, and a third party can reproduce the decision. The project is the evidence for that
thesis, not a search for a better portfolio.

## Audience

- **Model risk and validation professionals** who want a worked case study of validation
  evidence, findings, rating, and monitoring.
- **Researchers** who evaluate portfolio methods and need a design that can fail.
- **Data scientists** who build evaluation harnesses and want the statistical failure modes
  made explicit.
- **Allocators and practitioners** who read backtests and want to know what a number can
  and cannot support.

Not written for retail investors, and not investment advice.

## What is contributed

| # | Contribution | Evidence status |
|---|---|---|
| 1 | A **single-factor registered comparison**: seven constructions on 18 US ETFs over 168 months, where each treatment differs from the baseline in exactly one component. | Exploratory |
| 2 | An **operating-characteristic audit of the eight-gate rule** with turnover and drawdown held at observed pass: for `M2` against `B3`, at the 0.20 bar it returns SUCCESS in 332 of 4,000 paired draws (8.3%); its 80%-power target gap is 0.75. The original note's analytic independence approximation was about 15%; its separate simulation was 24%. The earlier 0/4,000 result used a resampled benchmark and is withdrawn (F40). | Post-hoc, conditional on this sample |
| 3 | A **comparator-sensitivity table** for both candidates against all five baselines. Against three, the point estimate clears 0.20 but the turnover gate fails; against the selected comparator the PSR and gap gates fail. The label is comparator-dependent; the failure is not: the binding gate changes, but no comparator yields a success. | Post-hoc, exploratory |
| 4 | A **second sample** on 18 developed-market country ETFs: the selected baseline changed from sample MVO to equal weight, but by a margin whose interval includes zero; both treatments are again below the selected baseline, consistent with no established advantage. | External replication; protocol freeze not independently verified |
| 5 | A **reproduction protocol** that compares decisions exactly and measurements within a documented bound, printing the observed difference on every run. | Verified locally; archive not distributed |
| 6 | A **model-risk validation dossier** for `MR-001`: Tier 2 inventory and tiering, retrospective validation plan, validation report, generated findings register, pre-deployment monitoring plan, regulatory alignment map, and a SHA-256 evidence manifest. | Self-validation; independent sign-off not recorded; not approved for production |

Supporting apparatus: a leakage suite, a method-specific numerical certificate on every
optimizer rebalance, and a verifier that compares a fresh run against the published tables.
The snapshot itself is not distributed.

## What it does not claim

- Not a live trading system, not a forecast, not a claim of alpha.
- **Not approved for production.** The validation opinion is conditional on research use; the
  decision rule has no power at its own materiality bar, the comparator is selected on the same
  data, and no independent validation is recorded.
- Not an independent validation: the validator is the model owner. Independence is recorded as
  an open high finding, not claimed.
- Not a confirmatory test of the first sample: the registered test was executed without
  blindness (finding F26), so the hypotheses are untested, not falsified.
- Not a confirmatory country test: the protocol is dated 2026-11-05, but the repository does
  not independently establish that it was frozen before execution.
- Not universal: one asset family, one period, flat costs, no market impact. The
  operating-characteristic curve is conditional on this sample's joint distribution.
- Not "no effect": the supported sentence is "not materially better than the selected baseline
  on this sample, under this rule". The rule's power at its own bar is the reason the null is
  weak evidence of absence.

## Proof points

- **Validation rating:** conditionally validated for research use; not approved for production.
  The decision rule returns 332/4,000 full-rule successes (8.3%) at the 0.20 bar; 80% power needs about 0.75.
- **Model tier:** `MR-001`, Tier 2 (17/30), research decision-support; no capital allocation.
- `M2` 0.8535 vs `B3` 0.7896: a gap of +0.064 against a 0.20 bar.
- PSR against `B3`: 0.587 against 0.95. DSR against zero at N=1: p = 0.0017. Same series,
  different reference point.
- Paired: +0.064, 90% interval [−0.012, +0.147].
- Rule operating characteristics: SUCCESS 332/4,000 (8.3%) at 0.20; 80%-power target gap 0.75; PSR pass 17.7%.
- Comparator: `B3` leads `B5` by 0.0053 [−0.058, +0.058].
- Country sample: `B1` 0.3527, `M2` 0.3193, `M1` 0.2710; `B1` leads `B2` by 0.0104
  [−0.009, +0.029].
- Reproduction: 1,176 method-rebalances, 1,008 optimizer constructions, 840 convex QP
  solves, zero numerical rejections; decisions exact, measurements within 1e-9.

## How to verify

- Validation dossier: `docs/model_risk/README.md`
- Validation report and rating: `docs/model_risk/validation_report.md`
- Findings register: `docs/model_risk/findings_register.md`
- Framing: `docs/decision_reliability.md`
- Paper: `essays/robustfolio-working-paper.pdf`
- Brief: `essays/robustfolio-research-brief.pdf`
- Protocol: `docs/evaluation_protocol.md`
- Test correction: `notes/paired_inference_2026-11-04.md`
- Operating characteristics: `docs/published-run-lagged/gate_operating_characteristics.md`
- Comparator sensitivity: `docs/published-run-lagged/comparator_sensitivity.md`
- Replication protocol: `notes/confirmatory_country_etfs_2026-11-05.md`
- Claim-status audit: `notes/audit_2026-11-08.md`
- Reproduction, with a locally supplied snapshot: `scripts/verify_release.py` and
  `docs/published-run-lagged/README.md`. The snapshot is not distributed.
