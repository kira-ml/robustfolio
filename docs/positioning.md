# Positioning

**Version:** 1.2
**Status:** Active
**Last Updated:** 2026-11-29

This file is the one-page answer to "what is this project, and why should anyone care?"
It is a communication artifact, not a contract: it binds nothing and changes no protocol.

## One sentence

A decision-reliability audit of a registered portfolio comparison: seven constructions,
one pre-registered rule, the rule's measured operating characteristics, a comparator-sensitivity
table, and an external replication.

## Thesis

In portfolio research, the binding constraint is usually the **evaluation**, not the method.
The comparator, the test's power, and the sample decide the verdict more than the strategy
does. A verdict is a number without an error rate unless the rule's operating characteristics
are measured.

The project is the evidence for that thesis, not a search for a better portfolio.

## Audience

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
| 2 | An **operating-characteristic audit of the full eight-gate rule**: for `M2` against `B3`, at the 0.20 bar it returns SUCCESS in 0 of 4,000 paired draws; its 80%-power target gap is 0.57. The earlier 24% figure was an independence approximation. | Post-hoc, conditional on this sample |
| 3 | A **comparator-sensitivity table** for both candidates against all five baselines. Against three, the point estimate clears 0.20 but the turnover gate fails; against the selected comparator the PSR and gap gates fail. The label is comparator-dependent; the failure is not: the binding gate changes, but no comparator yields a success. | Post-hoc, exploratory |
| 4 | A **second sample** on 18 developed-market country ETFs: the selected baseline changed from sample MVO to equal weight, but by a margin whose interval includes zero; the treatment edge did not replicate. | External replication; protocol freeze not independently verified |
| 5 | A **reproduction protocol** that compares decisions exactly and measurements within a documented bound, printing the observed difference on every run. | Verified locally; archive not distributed |

Supporting apparatus: a leakage suite, a method-specific numerical certificate on every
optimizer rebalance, and a verifier that compares a fresh run against the published tables.
The snapshot itself is not distributed.

## What it does not claim

- Not a live trading system, not a forecast, not a claim of alpha.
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

- `M2` 0.8535 vs `B3` 0.7896: a gap of +0.064 against a 0.20 bar.
- PSR against `B3`: 0.587 against 0.95. DSR against zero at N=1: p = 0.0017. Same series,
  different reference point.
- Paired: +0.064, 90% interval [−0.012, +0.147].
- Rule operating characteristics: SUCCESS 0/4,000 at 0.20; 80%-power target gap 0.57.
- Comparator: `B3` leads `B5` by 0.0053 [−0.058, +0.058].
- Country sample: `B1` 0.3527, `M2` 0.3193, `M1` 0.2710; `B1` leads `B2` by 0.0104
  [−0.009, +0.029].
- Reproduction: 1,176 method-rebalances, 1,008 optimizer constructions, 840 convex QP
  solves, zero numerical rejections; decisions exact, measurements within 1e-9.

## How to verify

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
