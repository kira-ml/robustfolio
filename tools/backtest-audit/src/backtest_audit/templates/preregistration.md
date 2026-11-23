# Pre-registration template

Copy this file, fill every field **before** running the analysis, and commit it. A
registration written after the result is a description, not a registration.

---

## 1. Claim

One sentence, falsifiable, with a direction.

> Example: "Over 2027, on the stated universe, the shrinkage-covariance portfolio
> will not beat the best baseline by 0.20 net Sharpe."

## 2. Universe and period

- Universe:
- Eligibility rules (as-of dates):
- Evaluation window:
- Holdout (untouched until scoring):

## 3. Metric and estimator

- Primary metric:
- Estimator and cost assumption:
- Frequency and annualization (`periods_per_year`):
- Standard error method (block bootstrap, block length):

## 4. Decision rule

State the gate as a conjunction. A single number is not a decision.

- Gate 1:
- Gate 2:
- Gate 3:

## 5. What would falsify the claim

Pre-commit to the observation that would make you abandon it.

>

## 6. Scoring

- Scoring date:
- Where the result will be published, win or lose:
- What will be reported if the data are insufficient:

## 7. Registration record

Complete this section **before** running anything, then commit the file. Do not
edit sections 1–7 afterwards.

- Author:
- Date:
- Commit or DOI of this file before the run:

## 8. Run log (complete after the run)

Record the run facts here, in a separate commit, so the registration above keeps
its original hash.

- Code commit hash used:
- Run date:
- Output path and SHA-256:
- Deviations from the plan, if any:
