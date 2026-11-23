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
built to adjudicate.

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

The package ships the discipline, not only the statistics:

- `templates/preregistration.md` — claim, universe, metric, gate, falsifier,
  scoring date. Fill it before the run.
- `templates/claim_ledger.md` — every public number with a status: measured,
  pre-specified, decision, post-hoc, or not claimed.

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
- **Deflation is conservative.** At `family_size > 1` the test is hard to pass
  in small samples: in simulation it produced no false positives in 300 null
  replications, and reached 75% power only for a strategy near 1.0 annualized
  Sharpe with 240 monthly observations. That is a property of the procedure,
  disclosed here so nobody mistakes a failure to reject for evidence of absence.
