# External review request — 2026-11-29

**Purpose:** an independent check of three claims that decide how the project should be
read. This is not a request to endorse the result. It is a request to try to falsify the
three claims, and to record what survived.

**Reviewer profile sought:** one person with applied statistics, econometrics, or
quantitative-finance evaluation experience; no prior involvement in the project. A second
reviewer with portfolio-construction experience is useful but not required for the first pass.

**Time:** about 60–90 minutes. The repository is hermetic; no vendor data and no snapshot
archive are needed for the checks below.

**Conflict statement:** the reviewer should have no financial or authorship stake in the
result. Comments are recorded with the reviewer's name only if the reviewer agrees.

## Suggested cover message

> Subject: Independent check of three claims in a portfolio-evaluation paper
>
> I am asking for a 60–90 minute adversarial review of three claims in an open-source
> portfolio-evaluation project. This is not a request to endorse the result; I want the
> claims tested and the dissent recorded.
>
> The three questions are: (1) is the §6.4 verdict reading correct; (2) is the
> comparator table complete and correctly interpreted; (3) is the country sample labeled
> at the correct strength. The repository is hermetic; no vendor data or snapshot archive
> is needed for the checks. The packet is `notes/external_review_request_2026-11-29.md`
> at the current `feat/backtest-audit` HEAD.
>
> Please return **holds / does not hold / cannot determine** for each question, with the
> command or file that supports the answer. I will record the result in the decision log,
> including any dissent.

---

## What the reviewer is asked to decide

For each question, the reviewer should return one of: **holds**, **does not hold**, or
**cannot determine from the repository**, with the command or file that supports the
answer. "Holds" means the claim is correctly stated at the strength the repository can
support, not that the underlying strategy is good.

### Q1. Is the §6.4 verdict reading correct?

The protocol says:

> "Partial success is defined as satisfying 1 and 2 but failing 3, or vice versa."
> "Failure is defined as failing 1 or 2."

The implementation now reads the explicit failure sentence: failing statistical
significance or economic materiality is `FAILURE`; `PARTIAL` is only for a significant,
material candidate that fails robustness. The pre-review implementation used
`(statistical and material) or robust`, which awarded `PARTIAL` to a candidate that failed
both significance and materiality.

**Question:** Is the new reading the better reading of the frozen text? If not, what is the
correct reading, and does it change the registered `M1`/`M2` verdicts against `B3`?

**Evidence:**
- `docs/evaluation_protocol.md` §6.4
- `src/robustfolio/report.py::classify_verdict`
- `docs/published-run-lagged/comparator_sensitivity.md`
- `tests/test_report.py::test_the_verdict_taxonomy_follows_the_failure_sentence`

**What would falsify the new reading:** a protocol reading in which "or vice versa" is
intended to override the failure sentence, together with a reason that is not
result-dependent.

### Q2. Is the comparator table complete and correctly interpreted?

The rule selects the best baseline by observed net Sharpe on the same 168 months. `B3`
leads `B5` by 0.0053, 90% paired interval [−0.058, +0.058], P(lead > 0) = 0.526. Against
`B1`, `B2` and `B4` the treatment point estimates clear 0.20, but turnover fails; against
`B4` drawdown also fails. The PSR gate reaches 0.95 only against `B4`. Under the protocol
reading every comparator yields `FAILURE`; under the pre-review reading `M2` would be
`PARTIAL` against `B1`, `B2` and `B4`.

**Question:** Does the table support the sentence "the verdict label is comparator- and
reading-dependent; the failure is not"? Is anything material omitted — in particular, is
the selected-maximum comparison a multiple-testing problem that the table should correct
rather than disclose?

**Evidence:**
- `docs/published-run-lagged/comparator_sensitivity.md`
- `docs/published-run-lagged/comparator_sensitivity.json`
- `paper/paper.typ` §3.4 and §6
- `scripts/comparator_sensitivity.py`

**What would falsify the claim:** a baseline against which both candidates pass the full
conjunction, or a gate table that is arithmetically wrong. A demand for a max-test is a
strengthening, not a falsification; the paper already names White/Hansen and says the
registered rule does not use one.

### Q3. Is the country sample labeled at the correct strength?

The country sample is called an **external replication with a dated protocol**, not
"pre-specified" and not confirmatory, because the protocol's final content was written after
the results. The selected baseline is `B1`, but `B1` leads `B2` by 0.0104 with a 90% paired
interval [−0.009, +0.029] and P(lead > 0) = 0.788; the paper says the ranking is not stable.

**Question:** Is "external replication" the strongest label the repository can support? Is
the margin correctly described as unstable? Is the cross-section description (14 developed
markets plus Hong Kong, Singapore, Mexico, Malaysia, Korea and Taiwan; single issuer;
coverage-selected) accurate and sufficient?

**Evidence:**
- `notes/audit_2026-11-08.md`
- `notes/confirmatory_country_etfs_2026-11-05.md`
- `docs/published-run-lagged/country-sample/`
- `docs/published-run-lagged/country-sample/comparator_margin.json`
- `paper/paper.typ` §3.6

**What would falsify the label:** a commit, archived copy, or independent timestamp showing
the final protocol content was frozen before execution. Absent that, "confirmatory" or
"pre-specified" is not supported.

---

## Checks the reviewer can run without data

```bash
python -m pytest -q
python scripts/gate_operating_characteristics.py \
    --run docs/published-run-lagged --reps 500 --out /tmp/review-oc
python scripts/comparator_sensitivity.py \
    --run docs/published-run-lagged --out /tmp/review-comparator
python scripts/build_paper.py
```

Expected: the suite passes (the only skip is the vacuous survivorship test); the OC run
reproduces 0 SUCCESS at 0.20; the comparator table reproduces the published rows; the paper
rebuilds at 16 pages. The exact full-suite count depends on whether data-dependent tests
skip on the reviewer's machine.

## What is not being asked

- No endorsement of the strategy, no claim of alpha, no investment view.
- No review of the vendor data, which is not redistributed.
- No requirement to accept the §6.4 reading. A dissenting reading with a reason is a
  useful result and will be recorded.

## Record

| Field | Value |
|---|---|
| Reviewer | |
| Date | |
| Q1 | |
| Q2 | |
| Q3 | |
| Commands run | |
| Objections | |
| Follow-up required | |

The record is appended to `docs/decision_log.md`; a claim that fails review is corrected
or withdrawn, not defended.
