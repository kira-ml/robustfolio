# Model Validation Report — MR-001

**Version:** 1.0
**Status:** Active
**Model:** `MR-001` — robustfolio portfolio-construction model family
**Model version:** 1.3.0
**Validation date:** 2026-12-08
**Validator:** Ken Ira Lacson Talingting (self-validation; no independent sign-off recorded)
**Rating:** **Conditionally validated for research use; not approved for production.**

---

## 1. Executive summary

### 1.1 What was validated

`MR-001` is a seven-method portfolio-construction model family and the decision
procedure that compares it: five baselines, two treatments, a 60-month rolling
walk-forward harness, a cost model, PSR/DSR inference, a block bootstrap, and an
eight-gate rule that returns `SUCCESS`, `PARTIAL`, or `FAILURE`. The validation
covers the whole procedure, not only the optimizer.

### 1.2 Opinion

The **numerical implementation is strong**. Every optimizer construction is
certified against a primal KKT residual; the full run contains 1,176
method-rebalances, 1,008 optimizer constructions, and 840 convex QP solves, with
zero rejections and a worst residual of 1.49e-11 against a 1e-7 acceptance
tolerance. The leakage suite is executable, and the reproduction check compares
every decision-bearing field exactly while bounding measurements at 1e-9.

The **decision procedure is not reliable enough for production**. At its own
0.20 materiality bar, the full rule returns `SUCCESS` in **332 of 4,000** paired
draws (**8.3%**); the PSR gate passes **17.7%** of the time, and 80% power needs a
gap of about **0.75**. An earlier **0/4,000** / **0.57** result used a resampled
benchmark and is withdrawn (F40). The comparator is selected on the same data it
is used to beat, and the top two baselines are separated by **0.0053** with a 90%
interval that includes zero.
The confirmatory slot is empty because the registered test was executed without
blindness (F26). The validation itself is a self-validation; no independent
sign-off is recorded.

The model is therefore **fit for research and for the study of validation
methodology**, and **not fit for capital allocation, client advice, or a
production decision**. The rating is a use restriction, not a grade.

### 1.3 Why the opinion is not "the null result means the methods fail"

A null from an underpowered rule is weak evidence of absence. The correct
sentence is narrower: *on this sample, under this rule, neither candidate is
shown to be materially better than the selected baseline, and the rule could
not have certified a 0.20 effect if it existed.* The model's decision procedure
is the object that failed validation, not the economic hypothesis alone.

## 2. Model and use

| Field | Value |
|---|---|
| Model ID | `MR-001` |
| Model version | 1.3.0 |
| Protocol | v2.4, Frozen |
| Method spec | v1.1, Frozen |
| Owner | Ken Ira Lacson Talingting |
| Validator | Ken Ira Lacson Talingting (self-validation) |
| Tier | Tier 2 — Moderate (17/30) |
| Intended use | Research and decision-support: compare portfolio-construction methods under a frozen rule |
| Prohibited use | Capital allocation, client advice, order generation, live trading, or a confirmatory claim |
| Boundary | 18 US ETFs; 2012-06 to 2026-05; monthly; long-only; 30% cap; flat 10 bps headline cost; no market impact, taxes, or capacity |

The full inventory is in [`model_inventory.md`](model_inventory.md). The model
is a **family**, not a single estimator: `B1`–`B5` are baselines, `M1` and `M2`
are single-factor treatments, and the eight-gate rule is part of the model
because the rule turns the comparison into a decision.

## 3. Scope and independence

### 3.1 Scope

**In scope:** conceptual soundness, data integrity, implementation and numerics,
outcomes, decision reliability, reproduction, governance, and monitoring.

**Out of scope:** legal or regulatory compliance; an audit of the vendor's data;
an independent validation; a live-trading approval; a general claim outside the
documented universe and period; a new empirical test.

### 3.2 Independence

The validator is the model owner. This is a **self-validation**, not an
independent validation. The separation that a second line of defence requires
does not exist in a solo project, and the dossier does not manufacture it.

The external review request
([`../../notes/external_review_request_2026-11-29.md`](../../notes/external_review_request_2026-11-29.md))
asks a reviewer to return *holds / does not hold / cannot determine* for the
verdict reading, the comparator table, and the country label. No signed record
was present when this dossier was built. If a review is completed, it must be
recorded in the decision log and the dossier re-run.

**Consequence for the rating:** the strongest rating this validation can support
is **approved with conditions for research use**. A production approval would
require an independent validator, and that is recorded as `VR-21`.

## 4. Conceptual soundness

### 4.1 Design

The comparison is deliberately single-factor: `M1` differs from `B3` only in the
covariance estimator; `M2` differs from `B3` only in the expected-return
estimator. The constraints are uniform across methods, including `B1` and `B2`.
The cost model is fixed at 10 bps one-way at the headline and swept at five
levels. The decision rule is a conjunction of eight gates, not a ranking.

These choices are sound for the narrow question: *does replacing one component
of a plain MVO baseline improve net risk-adjusted performance by enough to
matter, after costs and after accounting for the search?* The design avoids the
most common form of self-deception in portfolio research, a comparison that
changes several components at once.

### 4.2 Assumptions and where they fail

| Assumption | Status | Consequence if false |
|---|---|---|
| Historical sample moments are usable estimates of future moments | Explicit, weak | Estimation error dominates; shrinkage and Bayesian treatments may not help |
| The 60-month window is a defensible estimation horizon | Frozen, not tested in the published run | A different window could change the ranking; Test C is registered but not executed |
| Flat 10 bps captures the relevant friction | Simplified | Capacity, impact, taxes, and borrow can erase a small edge |
| The selected baseline is a stable comparator | **False in this sample** | The verdict label is comparator-dependent; the identity of the best baseline is a coin flip |
| The eight-gate rule can detect a 0.20 effect | **False at the bar** | A null is weak evidence of absence; the rule's power is the binding limitation |
| The sample supports a confirmatory claim | **False** | No confirmatory test exists; the hypotheses are untested, not falsified |

The last three are not implementation defects. They are design and evidence
limitations, and they are the reason the rating is conditional.

### 4.3 Verdict

**Satisfactory with limitations for the stated research question.** The design
is coherent and the assumptions are explicit. It is not a general model of
markets, and it does not support a production decision.

## 5. Data and data risk

### 5.1 What is in place

- An immutable, hash-pinned snapshot with raw prices, corporate actions, a
  risk-free series, a point-in-time eligibility list, and a manifest.
- Point-in-time **eligibility**: a ticker outside its eligibility window is
  absent, not forward-filled.
- A leakage suite that tests estimator truncation, harness timestamps, cost
  application, and determinism. The suite has 14 passing tests and one recorded
  skip: the survivorship test is vacuous because no confirmed candidate
  delisted in-sample.
- A documented data-licensing record: the vendor snapshot is not redistributed.

### 5.2 What is not in place

- **Point-in-time data.** The prices are what a 2026 source holds for 2012
  today; history is revised. A perfect reconstruction of the vendor's current
  history is not the history a trader saw.
- **Survivorship-free universe.** The candidate list is current-listed. The
  in-sample survivorship test has no power because no candidate delisted.
- **A redistributable snapshot.** A third party cannot run the exact end-to-end
  comparison from this repository alone. The committed tables and the verifier
  remain inspectable, but the data are not.
- **Production-grade data quality.** There is no vendor comparison, no
  independent price validation, and no corporate-action reconciliation against
  a second source.

### 5.3 Leakage correction

The first leakage suite tested the estimator's truncation but not the harness's
eligibility timestamp. The harness formed month-*t* weights from data through
*t−1* but called `eligible(t)`, and eligibility used month-*t* price and
trailing volume. The corrected run reads the filters at *t−1*. The correction
moves the `M2` gap by less than 0.001 and changes no verdict; the important
point is that the original suite did not prove the absence of leakage. The
lesson is recorded as `VR-12`.

### 5.4 Verdict

**Partially satisfactory.** Adequate for a research case study with disclosed
limitations; not adequate for a production model that allocates capital.

## 6. Implementation and numerical verification

### 6.1 Certificate

The engine is certified by a primal KKT residual, not by the solver's status
alone. The full frozen run contains:

- 1,176 method-rebalances;
- 1,008 optimizer constructions;
- 840 convex QP solves with KKT certificates;
- 168 risk-parity constructions with an ERC certificate;
- 168 arithmetic equal-weight constructions with a zero residual.

There are zero certificate rejections; the worst KKT residual is **1.49e-11**
against a **1e-7** acceptance tolerance. There is no fallback path: a rejected
solve aborts the run.

### 6.2 What the certificate history shows

The certificate itself was wrong three times before it was trustworthy:

- `VR-06` / F23: the certification script rebuilt the rebalance loop and
  certified a different B5 problem from the one production ran. Evidence the
  artifact under test did not produce is not evidence.
- `VR-07` / F20–F21: the certificate rejected seven provably optimal B5
  rebalances because it recovered the sum multiplier from the smooth interior
  and fell back to zero when the interior was empty. A redundant non-negativity
  bound also changed the solver's path and produced a point 2.8e-11 below the
  optimum.
- `VR-08` / F22: the risk-parity uncapped branch never ran the acceptance check,
  leaving 14 of 168 B2 rebalances uncertified.

These findings are closed, and the certificate now drives the production
harness. The history is part of the validation evidence: a certificate that has
never been wrong is a certificate nobody has tested.

### 6.3 Reproduction

`scripts/verify_release.py` re-runs the methods from a supplied archive and
compares:

- **exactly:** method set and order, rebalance count, fold count, headline cost
  level, ranking by net Sharpe, selected baseline, and every decision-bearing
  field of `decisions.csv` — the eight gates, the three summary flags, and the
  verdict itself;
- **within 1e-9:** the continuous metrics, with the observed worst difference
  printed on every run.

The claim was falsified twice before it was narrowed: once by a runtime-selected
BLAS kernel (`4.2e-17`) and once by a solver's tolerance (`4.698e-12`). The
response was not to widen the tolerance until the check passed. It was to split
the claim: decisions are exact, measurements are bounded, and the bound is spent
in public. `VR-05` records the correction.

### 6.4 Verdict

**Satisfactory for research.** The implementation is the strongest part of the
model. It is not a proof of correctness; it is a certificate and a test suite,
and it is only as good as the questions they ask.

## 7. Outcomes analysis

### 7.1 US sample

The published corrected run (`docs/published-run-lagged/`) reports net excess
Sharpe at 10 bps. `B3` is the best baseline at **0.7896**; `M2` is **0.8535**;
`M1` is **0.7866**. The `M2` gap is **+0.064** against a **0.20** materiality
bar, and its PSR against `B3` is **0.587** against a **0.95** bar. Both
candidates return `FAILURE` under the frozen rule.

The paired reading is `M2` **+0.064 [−0.012, +0.147]**, `P(Δ>0)=0.916`; `M1`
**−0.003 [−0.096, +0.081]**. The interval's upper bound is below 0.20, but the
run is exploratory, so that is a descriptive bound, not a confirmatory
exclusion.

The DSR p-values at the registered family size of one are 0.0032 (`M1`) and
0.0017 (`M2`). They pass because the DSR is measured against **zero**; the PSR
fails because it is measured against the **best baseline**. The contrast is the
finding: the benchmark, not the deflation, is the binding comparison.

### 7.2 Calibration

The return half of the calibration check covers the next month's net return
with a 90% stationary-bootstrap interval. Coverage is **81.5%–87.0%** across
methods, inside the 80–100% target. That band is **weak evidence**: for the
lowest coverage (88/108 = 81.5%), a 95% Wilson interval is about
**[73.1%, 87.7%]**, which excludes the nominal 90%; the band passes by
construction. The correct claim is "inside the registered band", not "well
calibrated." The volatility half is **not implemented**: at a one-month horizon
there is no realised monthly volatility, so any number would be a definition
rather than a measurement (`VR-13` / F24, `VR-27` / F14). The committed
`calibration.csv` makes the calculation inspectable.

### 7.3 Country sample

The country replication uses 18 current-listed iShares MSCI country ETFs,
2005-07 to 2026-06, 252 months, 21 folds. `B1` is the selected baseline at
**0.3527**; `M2` is **0.3193**; `M1` is **0.2710**. Both candidates are below
the baseline. The treatment edge did not replicate.

The identity of the best baseline changed from `B3` to `B1`, but `B1` leads `B2`
by **0.0104** with a 90% paired interval **[−0.009, +0.029]** and
`P(lead>0)=0.788`. The ranking is not stable. What replicated is comparator
instability, not a stable ordering (`VR-20` / F39). The country protocol is
dated 2026-11-05, but its final content was written after the results; the
repository does not establish a pre-execution freeze, so the sample is an
**external replication**, not a confirmatory test.

### 7.4 Verdict

**Inconclusive for a positive claim.** The evidence does not show a material
edge, and the rule's power at its own bar is too low to turn that into evidence
of absence. The correct reporting language is "not shown to be materially
better on this sample, under this rule," not "the method has no edge."

## 8. Decision reliability

This is the core of the validation. The question is not "did the model produce
a number?" It is "does the procedure that produced the verdict have known error
rates, is the verdict stable, and can a third party reproduce it?"

### 8.1 Null calibration

The return-dependent gates of the eight-gate rule are calibrated under the null
by resampling the paired design, with turnover and drawdown held at their observed
pass state. At a true zero effect, the full rule returns `SUCCESS` in **0 of
4,000** draws and `PARTIAL` in **0 of 4,000** draws. The PSR gate itself passes
**5.2%** of the time under this null; the full rule's zero is produced by the gap
gate, not by every gate failing. The DSR column is against zero and is not a
comparison test. The concentration gate is the exception: its null median share is
0.72 and its null failure rate is about 80%, so a failure of that gate is not
evidence of concentration when the edge is small.

### 8.2 Power at the materiality bar

At a true 0.20 gap, the full rule returns `SUCCESS` in **332 of 4,000** paired
draws (**8.3%**); the PSR gate passes **17.7%** of the time, and 80% power needs a
gap of about **0.75**. The original note's analytic independence approximation was
about **15%** power at 0.20; a separate simulation of the registered gate gave
**24%**. An earlier paired audit used the resampled baseline Sharpe as the
benchmark, not the observed benchmark the protocol registers, and its
**0/4,000** / **0.57** result is withdrawn (`VR-02` / F40, correcting F37).

This is not a p-value for the observed run. It is a statement about the test,
conditional on this sample's joint distribution, the 30% cap, the flat cost
model, and the 168-month window. It says the gate could not certify the bar it
was built to adjudicate.

### 8.3 Comparator stability

The rule selects the best baseline by observed net Sharpe on the same 168
months. `B3` wins, but it beats `B5` by **0.0053** with a 90% paired interval
**[−0.058, +0.058]**. The identity of the comparator is a coin flip.

The comparator-sensitivity table reports every gate for both candidates against
all five baselines. Against `B1`, `B2`, and `B4`, the point estimates clear
0.20 but the turnover gate fails; against `B4`, drawdown also fails. The PSR
reaches 0.95 only against `B4`, the weakest baseline. The verdict label is
comparator- and reading-dependent; the failure is not, but the binding gate
changes (`VR-03` / F38).

Selecting the maximum baseline on the same data is not a calibrated correction.
The direction of the selection bias is not signed, and the PSR null distribution
is not calibrated for a selected maximum. A pre-registered comparator or a
max-test (White's Reality Check, Hansen's SPA) would be required for that.

### 8.4 Reproduction

The reproduction claim is split and test-pinned: decisions exact, measurements
bounded, observed difference printed. The check has been falsified twice and
survived the third machine. It is a real check, not a sentence (`VR-05`,
`VR-15`).

### 8.5 Verdict

**Unsatisfactory for production.** The decision procedure does not have power at
its own materiality bar, its comparator is not stable, and no confirmatory test
exists. These are not cosmetic findings; they are the reason the rating is
conditional.

## 9. Findings and remediation

The full register is generated at [`findings_register.md`](findings_register.md)
from [`model_risk_register.json`](model_risk_register.json). The register is the
source of truth; the generated findings register carries the severity and status
counts, so the narrative does not repeat a number that would drift. The material
findings that drive the rating are:

| ID | Severity | Status | Finding | Why it matters |
|---|---|---|---|---|
| `VR-01` | Critical | Accepted | Confirmatory blindness was lost (F26) | No confirmatory test; all results are exploratory |
| `VR-02` | High | Open | The gate is far below 80% power at 0.20 (F40, correcting F37) | A null is weak evidence of absence; the rule cannot certify its own bar |
| `VR-03` | High | Open | The comparator is selected on the same data (F38) | The verdict label is comparator-dependent; the top two are a coin flip |
| `VR-21` | High | Open | Independent validation is not recorded | A self-validation cannot satisfy the second line of defence |
| `VR-23` | High | Accepted | Vendor data cannot be redistributed | Exact end-to-end reproduction requires independently licensed data |
| `VR-24` | High | Accepted | The first sample is not survivorship-free | The universe is current-listed; the survivorship test is vacuous |

The closed findings are not less important. The implementation findings
(`VR-06`, `VR-07`, `VR-08`, `VR-09`, `VR-18`) are the evidence that the
certificate is trustworthy: each was found, fixed, and pinned by a test. A
validation report that lists only open findings is a marketing document.

## 10. Rating and conditions

### 10.1 Dimension ratings

| Dimension | Rating | Basis |
|---|---|---|
| Conceptual soundness | **Satisfactory with limitations** | Single-factor design, explicit assumptions; comparator and power limitations remain |
| Data | **Partially satisfactory** | Point-in-time eligibility and hash-pinned snapshot; revised history, survivorship, no redistribution |
| Implementation | **Satisfactory** | KKT certificate, zero rejections, no fallback, leakage suite, reproduction split |
| Outcomes | **Inconclusive** | No material edge; calibration return-half in range; country edge did not replicate |
| Decision reliability | **Unsatisfactory for production** | 8.3% full-rule success at 0.20 (332/4,000), 80% power needs 0.75; comparator unstable; no confirmatory test |
| Governance | **Partially satisfactory** | Decision log, findings, claims policy; self-validation, no committee, no independent sign-off |
| **Overall** | **Conditionally validated for research use; not approved for production** | The use restriction follows from the material findings, not from a score |

### 10.2 Conditions

1. Restrict use to the documented research question: compare
   portfolio-construction methods under the frozen protocol. Do not use the model
   for capital allocation, client advice, or a production decision.
2. Do not describe any result as confirmatory. The registered test was executed
   without blindness (F26); the hypotheses are **untested, not falsified**.
3. Quote the decision-rule power and comparator limitations with every verdict:
   332/4,000 full-rule successes (8.3%) at the 0.20 bar, an 80%-power target gap of
   0.75, a PSR pass rate of 17.7%, and a comparator selected on the same data.
4. Commission and record an independent validation before any production use.
   The current validation is a self-validation.
5. Before promotion, obtain a new blind sample, pre-register the comparator or
   use a max-test, and demonstrate power at the materiality bar.
6. Do not redistribute the vendor snapshot. A third party needs independently
   licensed data; decisions can be compared exactly only when an archive is
   supplied.
7. Re-run the dossier builder and re-rate the model on any change of model,
   data, use, or tier.

### 10.3 What would change the rating

| Event | Effect on rating |
|---|---|
| A new blind sample with a pre-registered comparator and a powered gate | Could support a confirmatory claim and a stronger research rating |
| A completed independent validation with no material dissent | Could support production use, subject to monitoring |
| A production deployment proposal | Re-tier to Tier 1; full independent validation, monitoring, and governance approval required |
| A material data revision or licensing change | Re-open the data findings; re-run the evidence manifest |
| A model change that alters the decision rule or method set | Re-validate the decision procedure, not only the code |

## 11. Monitoring and review

The monitoring specification is in [`monitoring_plan.md`](monitoring_plan.md).
The model is not deployed, so the plan has not been exercised. Before any
production use, the plan must be run in a shadow period and its thresholds
calibrated on out-of-sample data.

**Review triggers:**

- a new sample, asset class, frequency, or cost regime;
- an independent validation or a material objection;
- a production or client-facing use proposal;
- a regulatory, licensing, or data-source change;
- a material data revision or a snapshot rebuild;
- a model change, including the decision rule, thresholds, comparator, or
  inference method;
- a public claim dispute or a finding that becomes critical;
- the scheduled review date, **2027-06-30**.

## 12. Sign-off and limitations

| Field | Value |
|---|---|
| Validator | Ken Ira Lacson Talingting |
| Role | Model owner (self-validation) |
| Date | 2026-12-08 |
| Rating | Conditionally validated for research use; not approved for production |
| Independent sign-off | **None recorded** |
| Evidence manifest | [`evidence_manifest.json`](evidence_manifest.json) |
| Next review | 2027-06-30 |

**Limitations of this report.** It is a self-validation, not an independent
opinion. It interprets existing evidence; it does not add a new sample. It is
conditional on the documented boundary and on the data-licensing constraints.
The rating is an opinion about **use**, not a guarantee about future
performance. If the model is promoted beyond research, the validation must be
repeated under the Tier 1 standard with an independent validator.
