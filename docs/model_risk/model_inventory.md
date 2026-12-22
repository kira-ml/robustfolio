# Model Inventory and Tiering — MR-001

**Version:** 1.0
**Status:** Active
**As of:** 2026-12-08
**Owner:** Ken Ira Lacson Talingting
**Related:** [`README.md`](README.md), [`validation_plan.md`](validation_plan.md), [`validation_report.md`](validation_report.md), [`model_risk_register.json`](model_risk_register.json)

---

## 1. Inventory card

| Field | Value |
|---|---|
| **Model ID** | `MR-001` |
| **Model name** | robustfolio portfolio-construction model family |
| **Model version** | 1.3.0 |
| **Protocol version** | 2.4 (Frozen) |
| **Method-spec version** | 1.1 (Frozen) |
| **Model class** | Statistical portfolio-construction and evaluation model; not a learned predictor and not a live trading system |
| **Owner** | Ken Ira Lacson Talingting |
| **Validator** | Ken Ira Lacson Talingting (self-validation; no independent sign-off recorded) |
| **Materiality tier** | **Tier 2 — Moderate** (score 17/30) |
| **Lifecycle status** | Research apparatus; **not approved for production** |
| **Primary users** | Researchers, data scientists, and allocators reading the evaluation evidence |
| **Decision supported** | Whether a portfolio-construction method is materially better than the selected baseline under a frozen rule |
| **Decision *not* supported** | Capital allocation, client advice, order generation, or a live trading decision |
| **Dependencies** | Hash-pinned vendor snapshot; FRED `DGS1MO`; Python 3.10; numpy, pandas, scipy, scikit-learn, cvxpy/CLARABEL; Typst for the paper |
| **Data boundary** | 18 US-listed ETFs; 2012-06 to 2026-05 out-of-sample; monthly; long-only; fully invested; 30% cap; flat 10 bps headline cost |
| **Known limitations** | Point-in-time *eligibility*, not point-in-time *data*; survivorship; no market impact, taxes, or capacity; vendor data not redistributable; no confirmatory test |
| **Review cadence** | Annual, or on any trigger in [`validation_report.md`](validation_report.md) §11 |

## 2. What the model does

`MR-001` is a **model family**, not a single estimator. It contains:

- five baselines (`B1`–`B5`): equal weight, risk parity, sample MVO, minimum
  variance, and turnover-penalised MVO;
- two treatments (`M1`, `M2`): shrinkage-covariance MVO and
  Black–Litterman-posterior MVO;
- a 60-month rolling estimation window;
- 12-month non-overlapping test blocks;
- a mechanical eight-gate decision rule that returns `SUCCESS`, `PARTIAL`, or
  `FAILURE` against the selected baseline.

The object of validation is the **whole procedure** that maps data to a
verdict: estimators, optimizer, walk-forward harness, cost model, inference,
decision rule, and reporting. A correct optimizer with an unreliable verdict is
not a validated model.

## 3. Tiering rubric

Each dimension is scored 1 (low) to 5 (high). The score is additive and
transparent; it is a triage aid, not a substitute for judgement.

| Dimension | Score | Rationale |
|---|---:|---|
| **Decision materiality** | 3 | The output informs a research comparison and public claims about method quality. It does not directly move client capital. A wrong verdict can mislead research and investment thinking, which is material but not immediate. |
| **Autonomy** | 2 | A human owns the protocol, approves releases, and interprets the result. There is no automated execution and no order path. |
| **Complexity** | 3 | Seven methods, a convex QP, a coordinate-descent risk parity, a stationary block bootstrap, PSR/DSR, and an eight-gate rule. The components are individually standard; their interaction is where the failures live. |
| **Data dependence** | 3 | Vendor prices, corporate actions, a risk-free series, and a point-in-time eligibility list. The snapshot is hash-pinned, but it is a revised 2026 history and cannot be redistributed. |
| **Uncertainty** | 4 | Returns are noisy, the sample is 168 months, the effective number of independent bets is only about 3–5, and the decision rule is sensitive to comparator and power choices. |
| **Regulatory exposure** | 2 | Research publication, not a regulated model use. If promoted to a capital-allocation or client-facing decision, the exposure would rise to Tier 1. |
| **Total** | **17/30** | **Tier 2 — Moderate** |

### Tier definitions

| Tier | Definition | Minimum validation |
|---|---|---|
| **Tier 1 — High** | Direct material financial or client impact; high autonomy; complex or opaque; limited human override | Independent validation before use; annual revalidation; model risk committee or equivalent approval; live monitoring with escalation |
| **Tier 2 — Moderate** | Decision-support with human oversight; moderate complexity and materiality; research or internal use | Independent validation before production; annual review; documented findings and monitoring |
| **Tier 3 — Low** | Research, diagnostic, or educational use with no direct decision | Peer review; periodic review; no production approval |

## 4. Why Tier 2, not Tier 1 or Tier 3

**Not Tier 1.** The model does not allocate capital, generate orders, or make a
client-facing decision. A human reads the verdict and decides what to do with
it. The model is not embedded in an automated process. If that changes — for
example, if the verdict gates a live allocation — the model must be re-tiered
to Tier 1 and re-validated under the Tier 1 standard.

**Not Tier 3.** The model informs public claims about method quality and can
shape research and investment decisions. Its failure modes are not cosmetic:
a false `SUCCESS` could promote a method that does not generalize; a false
`FAILURE` could discard a useful method. The data and implementation are
complex enough that a casual review is not sufficient.

## 5. Model boundary

The validation opinion is bounded by the following:

- **Universe:** 18 current-listed US ETFs, point-in-time eligibility. The
  universe is not survivorship-free. The country sample is a separate external
  replication on 18 current-listed country ETFs and carries the same
  survivorship limitation.
- **Period:** 2012-06 to 2026-05 (168 out-of-sample months, 14 folds). The
  country sample is 2005-07 to 2026-06 (252 months, 21 folds).
- **Frequency:** monthly decisions, daily prices.
- **Constraints:** long-only, fully invested, 30% cap, no leverage.
- **Costs:** flat 10 bps one-way at the headline, swept at 0/5/10/20/50 bps;
  no market impact, taxes, borrow, or capacity model.
- **Data:** a 2026 vendor snapshot of revised history; point-in-time
  *eligibility*, not point-in-time *data*.
- **Use:** research and decision-support only.

A result outside this boundary is not covered by the validation. Extrapolation
to other asset classes, frequencies, cost regimes, or capital sizes is a new
model-risk question.

## 6. Change control

A change to any of the following requires a new model version, a decision-log
entry, a re-run of the dossier builder, and a re-rating:

- the method set, estimators, optimizer, constraints, or cost model;
- the universe, eligibility rule, sample period, or data source;
- the decision rule, thresholds, comparator selection, or inference method;
- the intended use, users, autonomy, or materiality tier;
- a new deployment, integration, or automated action.

The dossier builder enforces the rating rule but cannot detect a silent change
to the model. That is the owner's control, and it is recorded in the decision
log.

## 7. Review

**Next scheduled review:** 2027-06-30.

**Earlier review triggers:** a new sample; an independent validation; a
production proposal; a regulatory or licensing change; a material data revision;
a model change; a finding that becomes critical; a public claim dispute.

The review is not a re-run of the same numbers. It asks whether the evidence
still supports the same **use restriction**.
