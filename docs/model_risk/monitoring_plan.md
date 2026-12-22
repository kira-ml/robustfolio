# Monitoring Plan — MR-001

**Version:** 1.0
**Status:** Active — **specification only; not exercised**
**Model:** `MR-001` — robustfolio portfolio-construction model family
**Model version:** 1.3.0
**As of:** 2026-12-08
**Owner:** Ken Ira Lacson Talingting
**Related:** [`validation_report.md`](validation_report.md), [`model_risk_register.json`](model_risk_register.json), [`../risk_register_and_premortem.md`](../risk_register_and_premortem.md)

---

## 1. Status and purpose

`MR-001` is **not deployed**. This document specifies the monitoring that would
be required before, during, and after a production or shadow deployment. It is
a pre-deployment control design, not a record of live monitoring.

**The thresholds below are proposals, not calibrated limits.** They are stated
so that a future deployment has an explicit starting point. Before use, each
threshold must be calibrated on out-of-sample data and approved by the model
risk owner. A threshold that has not been calibrated is a prompt for review, not
an automatic stop.

## 2. Monitoring principles

1. **Monitor the decision, not only the model.** A stable Sharpe with an
   unstable comparator or a failing gate is a decision-risk event.
2. **Every alert has an owner and an action.** An alert without an action is a
   dashboard.
3. **Separate data integrity from model performance.** A data failure can look
   like a model failure, and a model failure can look like alpha.
4. **Prefer leading indicators.** Turnover, concentration, condition number,
   calibration coverage, and comparator margin move before net Sharpe does.
5. **Do not tune on the monitoring signal.** A threshold change is a model-risk
   decision, recorded in the decision log, not a quiet adjustment.

## 3. Monitoring domains and metrics

### 3.1 Data integrity

| Metric | Proposed trigger | Frequency | Action |
|---|---|---|---|
| Snapshot hash mismatch | Any mismatch | Every load | **Red:** stop; do not use the data; rebuild from a verified snapshot |
| Missing price or corporate-action record | Any unexplained gap | Daily | **Amber:** inspect; if confirmed, exclude the asset for the gap window and record it |
| Eligibility change | A ticker enters or exits outside the frozen rule | Monthly | **Amber:** reconcile against `universe_pit.csv`; a rule change is a model change |
| Risk-free series gap | More than one month forward-filled | Monthly | **Amber:** replace from the documented source; never substitute zero |
| Vendor revision | Any restatement of a historical price or action | Quarterly | **Amber:** re-run the affected window; compare decisions, not only metrics |
| Third-party licence change | Any change in redistribution rights | Quarterly | **Red for distribution:** stop redistributing; re-review the data policy |

### 3.2 Implementation and numerics

| Metric | Proposed trigger | Frequency | Action |
|---|---|---|---|
| KKT residual | > 1e-7 on any rebalance | Every run | **Red:** reject the run; do not publish the result |
| Solver status | Anything other than `optimal` or accepted `optimal_inaccurate` | Every run | **Red:** stop; diagnose; no fallback |
| Certificate coverage | Any method-rebalance without a certificate | Every run | **Red:** the run is incomplete; do not report it |
| Determinism check | A logically identical input produces a different weight vector beyond the documented bound | Every release | **Amber:** re-run; if persistent, investigate layout, BLAS, or solver |
| Reproduction comparison | Any decision-bearing difference | Every release | **Red:** the published decision does not reproduce; withdraw the claim |
| Measurement difference | > 1e-9 | Every release | **Red:** investigate before publishing; the bound is documented, not discretionary |

### 3.3 Model performance and stability

| Metric | Proposed trigger | Frequency | Action |
|---|---|---|---|
| Rolling 36-month net excess Sharpe | Below the selected baseline by more than 0.20 | Monthly | **Amber:** review comparator, costs, and regime; do not retune silently |
| Rolling 36-month drawdown | Worse than the baseline by more than 5 percentage points | Monthly | **Amber:** review tail exposure and concentration |
| Turnover | More than 2× the baseline for two consecutive quarters | Quarterly | **Amber:** review cost model and capacity |
| Cost drag | Gross-to-net Sharpe gap more than 0.30 | Quarterly | **Amber:** review cost assumptions and execution |
| Effective number of bets | Below 3 or a 50% decline from the validation sample | Quarterly | **Amber:** review concentration and covariance stability |
| Covariance condition number | Above 1e4, or a 10× increase | Monthly | **Amber:** review shrinkage and numerical stability |
| Calibration coverage | Outside 80–100% for two consecutive quarters | Quarterly | **Amber:** review the calibration reading; volatility half is not implemented |

### 3.4 Decision reliability

This is the domain that distinguishes this plan from a performance dashboard.

| Metric | Proposed trigger | Frequency | Action |
|---|---|---|---|
| Gate power at the materiality bar | < 80% | Annual, or on any rule change | **Red for production:** the rule cannot certify its own bar; re-design before use |
| Null false-success rate | > 10% | Annual, or on any rule change | **Red:** recalibrate the rule; do not use it for a decision |
| Comparator margin | The top two baselines' paired interval includes zero | Quarterly | **Amber:** report comparator instability with the verdict; consider a max-test |
| Verdict stability | The verdict changes under a defensible alternative comparator or denominator | Quarterly | **Amber:** report both; do not present a single label as stable |
| Reproduction status | Any decision-bearing mismatch | Every release | **Red:** withdraw the decision claim until resolved |
| Findings aging | A high finding open for more than 90 days | Monthly | **Amber:** escalate to the model risk owner |
| Independent validation | Not recorded for a production use | Before production | **Red:** production approval is blocked |

### 3.5 Governance

| Metric | Proposed trigger | Frequency | Action |
|---|---|---|---|
| Evidence manifest mismatch | Any changed hash without a new dossier build | Every release | **Red:** the evidence pack is stale; rebuild and re-rate |
| Dossier rating drift | Declared rating differs from the rule-based rating | Every build | **Red:** the builder refuses; fix the register or the findings |
| Decision-log completeness | A material change without an entry | Every change | **Amber:** block the release until recorded |
| Public claim audit | A claim without its status, interval, cost level, or comparator | Every public artefact | **Red:** withdraw or correct the claim |
| Review overdue | Past 2027-06-30 or a trigger date | Annual | **Amber:** schedule the review; a production model goes to **Red** |

## 4. Escalation

| Level | Meaning | Who acts | Time |
|---|---|---|---|
| **Green** | Within the validated boundary; no action | Model owner | Routine |
| **Amber** | A leading indicator or a finding needs review | Model owner; record in the decision log | 5 business days |
| **Red** | A decision, data, or implementation failure | Model owner; stop the affected use | Immediately |
| **Critical** | A public claim or a production decision is affected | Owner and, if available, independent reviewer; withdraw the claim | Same day |

A red alert does not automatically change the model. It suspends the **use**
until the cause is understood. Resuming requires a recorded decision, a re-run
of the affected evidence, and a re-rating if the model or its boundary changed.

## 5. Review cadence

| Review | Frequency | Output |
|---|---|---|
| Operational monitoring | Monthly | Dashboard and alert log |
| Model risk review | Quarterly | Findings status, comparator margin, calibration, drift |
| Full validation | Annual, or on a trigger | Updated [`validation_report.md`](validation_report.md), re-rating, refreshed evidence manifest |
| Independent validation | Before production, and at least every three years | Signed opinion; recorded in the decision log |

## 6. What this plan does not do

- It does not calibrate its own thresholds. A proposed threshold is not a
  validated control.
- It does not replace a live pilot or a shadow run. A plan that has never been
  exercised is a hypothesis about monitoring.
- It does not detect a model that is wrong for a reason outside the monitored
  metrics. Monitoring is a net, not a proof.
- It does not authorise production use. The rating in
  [`validation_report.md`](validation_report.md) does that, and it currently
  withholds production approval.

## 7. Activation checklist

Before any production or client-facing use:

- [ ] Re-tier the model to Tier 1 if it informs a capital or client decision.
- [ ] Complete an independent validation and record the reviewer, scope,
  commands, result, and objections.
- [ ] Calibrate every threshold in this plan on out-of-sample data.
- [ ] Run the plan in a shadow period and record at least one full review cycle.
- [ ] Confirm the data licence permits the intended use and distribution.
- [ ] Confirm the evidence manifest is current and the dossier rating is
  consistent with the findings.
- [ ] Record the approval decision, conditions, owner, and next review date in
  `docs/decision_log.md`.

Until every box is checked, the model remains **research use only**.
