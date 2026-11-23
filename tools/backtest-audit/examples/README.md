# Worked example: the two papers, audited by their own tool

`audit_papers.py` loads the committed return series from Robustfolio and
Epistemic DRO, recomputes the annualized net excess Sharpe with this package,
and compares the result with the numbers published in the papers.

The point is not the demonstration. The point is the **cross-check**: the
toolkit and the papers share no code path for this calculation. If they
disagree, one of them is wrong, and the script exits non-zero.

## Run

From the `robustfolio` checkout:

```bash
PYTHONPATH=tools/backtest-audit/src \
  python tools/backtest-audit/examples/audit_papers.py
```

Defaults assume the sibling layout:

```
quant-finance-ml/
├── robustfolio/
└── epistemic-dro/
```

Override with `--robustfolio PATH` and `--epistemic PATH`.

## Inputs

| Paper | File | Notes |
|---|---|---|
| Robustfolio | `results/eval-run/net_excess_returns.csv` | 168 monthly net excess returns, 7 methods |
| Epistemic DRO | `paper/published-results/dro_experiment_returns.csv` | 179 monthly **total** returns, 4 strategies |
| Epistemic DRO | `data/raw/risk_free.parquet` | FRED TB3MS, monthly; subtracted before the Sharpe |

The Epistemic file stores total returns, so the risk-free rate must be removed
before the Sharpe is comparable to the published figure. That subtraction is
the difference between 0.903 and the published 0.816 — a useful reminder that
"excess" is a claim about a series, not a column name.

## What it prints

1. A table of computed vs published annualized Sharpe for every series.
2. The maximum absolute deviation against a 1e-3 tolerance.
3. Full audit reports for the two leading treatments: annualized Sharpe, max
   drawdown, CVaR, PSR against the relevant comparator, and the DSR p-value.

## A finding worth keeping

Sharpe reproduces to four decimals for both papers. **Drawdown does not**, and
the reason is a definitional trap rather than a bug:

- Epistemic DRO commits **total** net returns, so its report reproduces the
  paper's −24.2% once the risk-free rate is removed for the Sharpe.
- Robustfolio commits **excess** returns. Auditing that series gives a
  drawdown of −18.1%, while the paper reports −17.6%, because the paper's
  drawdown is computed on the total-return equity curve.

Drawdown and CVaR are not invariant to subtracting the risk-free rate. The API
therefore takes an optional `total_returns=` and labels which basis it used. A
tool that silently mixed the two would report a plausible, wrong number.

## Verified output

```
Robustfolio: max |delta| = 0.000000
Epistemic DRO: max |delta| = 0.000000
```

Both papers reproduce to four decimals.

## Why this is committed

A worked example that can fail is evidence. A notebook that only ever shows a
clean result is a screenshot.
