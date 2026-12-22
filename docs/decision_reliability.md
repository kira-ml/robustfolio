# Decision Reliability for Financial ML

**Version:** 1.1
**Status:** Active
**Last Updated:** 2026-12-08
**Role:** The project's framing document. It defines the object of study and the
questions an evaluation must answer. It does not change a frozen threshold; the
protocol remains the authority on the rule.

---

## 1. The object is the decision, not the portfolio

A portfolio backtest produces two different objects:

1. a **portfolio path** — weights, returns, drawdowns, turnover; and
2. a **decision** — the claim that one construction is better than another, or
   that the evidence does not support that claim.

Most portfolio research optimises the first object and reports the second as a
summary. This project studies the second object directly. A decision is
**reliable** when the procedure that produced it has known error rates under the
data-generating process, is stable under defensible analyst choices, and can be
reproduced by someone who does not trust the analyst.

That definition is deliberately operational. It does not ask whether a method is
elegant, whether its Sharpe ratio is high, or whether the author is credible. It
asks what the rule would do if the truth were known, and what it does when the
same question is asked with a different but equally defensible comparator,
threshold, or denominator.

The portfolio comparison in this repository is the **instrument**, not the
result. Seven constructions, one universe, one period: that is a case study
large enough to expose the failure modes of the decision procedure and small
enough to check end to end.

## 2. Five questions

Every study that claims to be about decision reliability should answer these.
The right-hand column is where this repository answers them.

| # | Question | What counts as an answer | Where |
|---|---|---|---|
| 1 | **What is the decision, and what would change it?** | A pre-specified rule, a materiality bar, and the direction of evidence that would support or reject the claim. | `evaluation_protocol.md` §6; `problem_framing.md` |
| 2 | **Is the rule calibrated under the null?** | The probability of a false success when the treatment has no edge, measured rather than assumed. | `fold_null_calibration.py`; `gate_operating_characteristics.py` |
| 3 | **Does the rule have power at its own materiality bar?** | The probability of a success when the true effect equals the bar, under the design actually run — not under an independence approximation. | `gate_operating_characteristics.py`; `notes/paired_inference_2026-11-04.md` |
| 4 | **Is the verdict stable under defensible analyst choices?** | A table, not an assertion: comparator, cost level, cap, denominator, family size. | `comparator_sensitivity.py`; `cap_sweep.py`; `fold_concentration.py` |
| 5 | **Can a third party reproduce the decision?** | A check that separates discrete decisions (exact) from continuous measurements (bounded), and prints the difference it observed. | `verify_release.py`; `docs/published-run/README.md` |

A study that answers 1 and 5 but not 2–4 has built a reproducible experiment, not
a reliable decision procedure. A study that answers 2–4 on a sample it has
already seen has measured the reliability of *that* procedure on *that* sample,
not established a general law. Both distinctions are stated wherever the numbers
are quoted.

## 3. Evidence tiers

The project uses three tiers, and they are not interchangeable.

| Tier | What it means | What it supports |
|---|---|---|
| **Exploratory** | The data have been seen, or the rule was written after the result. | Descriptive statements, hypothesis generation, and the *mechanical output* of the rule. Not a test of a hypothesis. |
| **Pre-specified** | The rule and the sample were written down before execution, but the freeze is not independently established. | A replication attempt with a disclosed governance gap. Directional language is still qualified. |
| **Confirmatory** | The rule was registered blind, against a sample that did not exist when the registration was written. | A test of the hypothesis, with the error rates the rule implies. |

The first sample in this repository is **exploratory**: the report generator was
validated by running the frozen configuration, so the answer was observed before
the registered test ran (finding F26). The country sample is an **external replication
with a dated protocol, not a verified pre-specification**: the protocol file was last written
after the results (finding
R-03 / DEC-20261108-044). No confirmatory test exists. That is the binding
limitation, and it is why the paper says *untested, not falsified*.

## 4. The failure modes this framework is built to catch

These are not generic warnings. Each one has a concrete instance in this
repository, and the instance is recorded rather than smoothed over.

1. **Gate theatre.** A conjunction of eight gates looks rigorous, but if one gate
   fails 80% of the time under the null, its failure is not evidence of anything.
   The concentration gate is the live example: null median 0.72, observed 0.51
   at the 31st percentile. The gate fails because the edge is small, not because
   the edge is concentrated.
2. **Power laundering.** An analytic power calculation can flatter a test by
   assuming independence the design does not have. The registered PSR gate's
   analytic independence approximation is about 15% power at 0.20; a separate
   simulation gave 24%. The fixed-benchmark paired simulation gives 8.3% full-rule
   success at the bar and needs about 0.75 for 80% power. An earlier paired
   simulation used a resampled benchmark, not the registered fixed benchmark, and
   its 0/4,000 result was withdrawn (F40). The qualitative conclusion survives;
   the exact figures do not.
3. **Comparator shopping.** "Best baseline" is a mechanical rule, but the
   identity of the winner is an output. If the top two baselines are separated by
   0.005 with an interval that includes zero, the verdict is conditional on a
   coin flip. The fix is to show the table, not to choose the comparator by hand;
   a future registration should pre-specify a max-test (Reality Check or SPA) if
   the comparator is to be selected from a set.
4. **Taxonomy drift.** A verdict label can acquire meaning its rule never
   granted. Protocol §6.4 says partial success is 1 and 2 but not 3; its failure
   sentence says failing 1 or 2 is failure. The code resolved the overlap in the
   candidate's favour, turning failures into partial successes whenever the
   robustness gates passed. The label changed; the evidence did not.
5. **Exploratory inference.** An interval from a non-confirmatory run can be
   described; it cannot be used as a confirmatory test. "The upper bound is below
   the bar" is a description of an estimate. "The data exclude a material effect"
   is a test claim, and it requires a test that was actually run blind.
6. **Verification overclaim.** "Reproduces bit-for-bit" was false twice. The
   response was not a wider tolerance but a split claim: decisions exact,
   measurements bounded, observed difference printed.

## 5. What this project does not do

- It does not claim a tradable strategy, an alpha, or a forecast.
- It does not claim that either robust construction is generally inferior. The
  supported sentence is "not materially better than the best baseline on this
  sample, under this rule".
- It does not claim that the rule is universally well or badly calibrated. The
  operating-characteristic curve is conditional on this sample's joint
  distribution, the 30% cap, the flat cost model, and the 168-month window.
- It does not treat a failed gate as proof of absence. A rule that cannot
  certify its own bar produces a null that is weak evidence of no effect.

## 6. How to use this document

- **Before adding a method or an experiment:** answer question 1, and state
  which tier the result will occupy.
- **Before reporting a verdict:** run questions 2–4 on the rule, not only on the
  data. If the rule's operating characteristics are unknown, the verdict is a
  number without an error rate.
- **Before publishing a claim:** answer question 5 for the *decision*, not for
  the code. A run that finishes is not a reproduction.
- **When a result is surprising:** check the comparator, the family size, the
  denominator, and the definition before checking the method. The repository's
  own history says the first four are more likely to be wrong.

The one-page operational checklist is [`evaluation-checklist.md`](evaluation-checklist.md).
The protocol is [`evaluation_protocol.md`](evaluation_protocol.md). The claims
policy is [`results_reporting_and_claims_policy.md`](results_reporting_and_claims_policy.md).
Where this document and a frozen contract disagree, the contract wins.

## 7. From decision reliability to model-risk validation

The five questions in §2 are the core of a model validation, but a validation
also has to answer the governance questions: what is the model, how material is
it, is the evidence independent, what findings remain, what is the rating, and
what monitoring is required.

Those questions are answered in the model-risk validation dossier for `MR-001`:
[`model_risk/README.md`](model_risk/README.md). The dossier records the model at
Tier 2, rates it **conditionally validated for research use; not approved for
production**, and links each finding to the evidence. It does not change a
frozen threshold or upgrade an exploratory result.

The relationship is deliberate. Decision reliability is the **methodological
standard**; model-risk validation is the **governance container**. A model can
be reproducible and still not decision-reliable; a validation can be complete
and still withhold production approval. Both distinctions are load-bearing.
