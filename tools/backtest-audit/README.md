# backtest-audit

**Your backtest passed. Here is what it would take to believe it.**

A small, dependency-light library for the questions that decide whether a
backtest is evidence or decoration:

- **Probabilistic Sharpe ratio (PSR):** is the Sharpe above a benchmark, given
  the sample, skew, and kurtosis?
- **Deflated Sharpe ratio (DSR):** the same test after adjusting for how many
  strategies were tried.
- **Stationary block bootstrap:** intervals that respect serial dependence,
  including for path-dependent statistics such as drawdown.
- **Drawdown and CVaR:** the tail, reported honestly.

## Why this exists

Most backtest failures are not modelling failures. They are inference failures:
the benchmark was chosen after the result, the significance test was underpowered,
the intervals ignored dependence, or twenty strategies were tried and one was
reported. This package makes those failure modes explicit and cheap to check.

It is extracted from two research projects where the discipline caught real
problems, including a significance gate that could not detect the effect it was
built to adjudicate. The parent project's [model-risk validation dossier](../../docs/model_risk/README.md)
shows the same questions applied as a formal validation: inventory, tiering,
findings, rating, and monitoring.

## Install

```bash
pip install -e ".[dev]"
```

## Use

```python
import pandas as pd
from backtest_audit import audit_returns

returns = pd.read_csv("monthly_excess_returns.csv")["excess"]
result = audit_returns(returns, benchmark_sr=0.0, family_size=1)
print(result.report())
```

Or from the command line:

```bash
backtest-audit --csv monthly_excess_returns.csv --column excess \
  --benchmark 0.79 --family-size 7 \
  --trial-sharpes 0.08,0.05,0.03,0.11,0.02,0.06,0.04
```

`--periods-per-year` defaults to 12 (monthly); pass 252 for daily data.

To write a Markdown memo instead of just printing:

```bash
backtest-audit --csv monthly_excess_returns.csv --column excess \
  --benchmark 0.79 --markdown memo.md
```

## Templates

The package ships the discipline, not only the statistics. Both live inside the
package at `backtest_audit/templates/` and are included in the distribution:

- `preregistration.md` — claim, universe, metric, gate, falsifier, scoring date.
  Fill it before the run; record the code hash afterwards in a separate run log.
- `claim_ledger.md` — every public number with a status: measured, pre-specified,
  decision, post-hoc, inconclusive, unverifiable, or not claimed.

## What it does not do

- It does not tell you whether a strategy will work.
- It does not replace a holdout, a pre-registration, or a cost model.
- It does not adjust for data snooping you have not declared. `family_size` is
  only as honest as the number you pass.

## Conventions that matter

- Sharpe inputs and outputs are **per period** unless the name says
  `annualized`. A `sqrt(12)` inside a normal CDF turns a p-value of 0.03 into
  0.49.
- `family_size=1` returns the PSR against zero, by convention: the expected
  maximum of one draw from a mean-zero distribution is zero.
- The bootstrap is seeded. Two calls with the same length share their block
  structure, which is deliberate: common random numbers across comparisons.
- **Deflation is conservative, and correlation shrinks the margin.** At
  `family_size > 1` the test is hard to pass in small samples: 300 independent
  null replications produced no false positives, and power for a strategy near
  1.0 annualized Sharpe over 240 months was roughly 65–75% across seeds. With a
  common factor across the trials, the false-positive rate rose to about 2–5%
  at ρ = 0.9 — statistically indistinguishable from the 5% nominal rate at this
  sample size. Correlation does not make the test anti-conservative in these
  simulations, but it removes the safety margin. These are illustrative
  simulations, not a calibration of the method under every factor structure;
  the committed test pins the independent-trial bound, not the numbers above.
