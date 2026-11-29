# Decision — Concentration-Share Definition

> **Correction 2026-11-29.** This note's statement that the positive-only
> denominator "yields PARTIAL" assumes the pre-review `PARTIAL` logic, which
> awarded PARTIAL whenever the robustness gates passed. Under protocol §6.4's
> explicit failure sentence — failing statistical significance or economic
> materiality is FAILURE — `M2` is FAILURE on the PSR and the gap independently
> of the concentration denominator. The positive-only share (27.6%) passes the
> concentration gate but does not change the verdict. The net-total definition
> remains the registered reading; it is no longer verdict-deciding. Finding
> **F35**, DEC-20261129-045.

> **Update 2026-11-28 (corrected eligibility run).** The paper now uses
> `docs/published-run-lagged/`. The corrected run gives `M2` a net-total share of
> **51.1%** (10 positive / 4 negative) and a positive-only share of **27.6%**;
> `M1` is **49.9%** (11 positive / 3 negative). The definition and the `FAILURE`
> verdict are unchanged. The null calibration on the lagged series is median
> **0.72**, 40% exceeded in **80.6%** of draws, observed at the **31st percentile**
> (pre-lagged: 0.73 / 80.5% / 31st). The 51.3% / 50.5% values below are the pre-lagged
> run and are retained as the audit record.

**Date:** 2026-11-28  
**Decision ID:** D-7  
**Status:** accepted for implementation (owner agreed to resolve)  
**Finding:** independent red team, 2026-11-28; prior review C-01  
**Protocol:** `docs/evaluation_protocol.md` §6.3; finding F25 in `docs/decision_log.md`

---

## The ambiguity

The protocol says:

> “No single fold accounts for more than 40% of the total advantage.”

It does not define:

1. **the metric** — net Sharpe or mean net excess return;
2. **the denominator** — the net sum over all folds, including negative folds, or the sum over positive folds only.

F25 already resolved (1): fold wins use net Sharpe, the concentration clause uses per-fold mean monthly net excess return, because a Sharpe is not additive. F25 did **not** resolve (2). The code uses the net sum over all folds. The independent red team showed that the positive-only denominator gives a different answer.

## Prior internal finding

This is not a new discovery. `docs/REDTEAM_2026-11-22.md` (F1) already found that the
concentration gate is the only gate turning `M2` from PARTIAL into FAILURE, that under a
centered block-bootstrap null the share has median **0.73** and exceeds 40% in **80.5%**
of draws, and that the observed 51.3% is at the **31st percentile** of that null. The
report also flagged the false “14 of 14 folds positive” reading. The paper did not
incorporate the finding; this decision does. The fact that the repository already
contained the critique is itself a credibility issue: a reader who opens
`docs/REDTEAM_2026-11-22.md` will see that the author had the analysis and published the
FAILURE framing anyway.

## What the null calibration means

The 40% threshold is not a calibrated null. Under the null, the concentration statistic
exceeds 40% **80.5%** of the time, so a failure is the default, not evidence of
concentration. The observed 51.3% is *less* concentrated than 69% of null draws. The
gate is therefore not evidence that `M2`'s advantage is concentrated; it is a statement
that the edge is small, which the gap gate already says. The paper must report this, not
just the 51.3% against 40%.

## The decision

**The registered definition is the net total over all folds, including negative folds.**

The positive-only share is reported as a **diagnostic**, not as the gate.

### Why net total

- The protocol’s words are “total advantage.” The total of a set of fold advantages includes the negative ones. A positive-only denominator is not the total; it is the total *conditional on winning*.
- The clause exists to catch a strategy whose overall advantage is carried by one period. Negative folds are part of that story: they shrink the net total and make a single positive fold more dominant. Excluding them would make the gate less conservative and would ignore the periods in which the strategy lost.
- The choice is made from the protocol’s wording and the clause’s purpose, **not** from which definition changes the verdict. The net-total definition yields FAILURE; the positive-only definition yields PARTIAL. Both are reported.

### What this does and does not change

- `M2` remains **FAILURE** under the registered net-total definition: 51.3% > 40%.
- The paper’s statement “every one of the 14 folds is individually positive” is **false** and must be removed. The table shows 10 positive, 4 negative.
- The paper’s “concentration in magnitude, not sign” is **reversed**. The negative folds are what shrink the denominator and create the 51.3% share. The correct description is: “the advantage is not unanimous; the positive folds carry the net total, and the negative folds make the largest positive fold account for 51.3% of that net total.”
- The positive-only share is **27.7%**, below 40%. It is reported as a diagnostic; it answers “among the winning folds, is one dominant?” not “is the total advantage concentrated?”
- The gate is **not evidence of concentration**. Under the centered block-bootstrap null the share has median **0.73** and exceeds 40% in **80.5%** of draws; the observed 51.3% is at the **31st percentile**. The paper must say the gate fails because the edge is small, not because the advantage is concentrated.
- `M1`’s 50.5% is computed on `advantage_return` (+0.00434), while M1’s registered net-Sharpe advantage is **−0.0036**. The concentration clause is **vacuous** for M1 on the primary metric; the 50.5% is a return-metric diagnostic, not a separate gate failure. M1 already fails the PSR and gap gates.

## Implementation

1. Add `scripts/fold_concentration.py`:
   - reads a run directory’s `folds_<M>.csv`;
   - reports the net-total share, the positive-only share, the positive/negative fold counts, and the primary-metric gap;
   - exits non-zero if the two shares are inconsistent with the fold table.
2. Update `paper/paper.typ` §3.3:
   - state the net-total definition;
   - report 10 positive / 4 negative;
   - report the positive-only 27.7% as a diagnostic;
   - remove “magnitude, not sign”;
   - mark M1’s share vacuous on the primary metric.
3. Update the claim ledger and `docs/decision_log.md` with a **clarification entry** (the protocol is frozen; do not edit §6.3). The entry records that “total advantage” means the net sum over all folds and that the positive-only share is a diagnostic.
4. Add a test that reads `folds_M2.csv` and asserts both shares (51.3% and 27.7%) and the counts (10/4). A prose test should assert that the paper does not say “every fold positive.”
5. Rename the `paired_inference.py` field `folds_positive` to `leave_one_out_positive` and update the generated Typst/JSON consumers. The current field is a leave-one-out count, not a per-fold sign count.

## Verification

- `fold_concentration.py` on `results/EXP-X-20261017-003/` prints:
  - `M2`: net-total 51.3%, positive-only 27.7%, 10 positive, 4 negative.
  - `M1`: net-total 50.5%, positive-only ?; primary net-Sharpe gap −0.0036, so the clause is vacuous.
- The paper’s prose matches the script output; no typed measurement is introduced.
- `pytest` passes the new fold-concentration test and the paper tests.
- The decision-log clarification is committed before the next public release.

## Review date and kill criterion

**Review date:** before the next robustfolio release.  
**Kill criterion:** if the paper reports FAILURE without stating the net-total denominator and the 27.7% diagnostic, the decision-rule claim is not reproducible; do not publish.

## Strongest counter-case

The strongest argument for the positive-only definition is: “total advantage” could mean the sum of the advantages that exist, and a negative fold is not an advantage. That reading is linguistically possible, but it makes the gate less conservative and ignores losing periods. If the owner prefers it, the honest label is **PARTIAL**, and the protocol must be clarified before the result is reported. The one unacceptable option is to leave the denominator unstated and report FAILURE as if it were the only reading.
