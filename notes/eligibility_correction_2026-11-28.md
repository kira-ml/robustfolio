# Eligibility Correction — 2026-11-28

> **Correction 2026-12-08.** `run_method`, `run_experiment`, and `verify_release`
> now default to `eligibility_lag_months=1` (the corrected published run). Pass
> `0` explicitly to reproduce the historical pre-correction record. The
> `run_country_sample.py` default remains `0` because the committed 2026-11-05
> tables use that convention; pass `1` for the corrected diagnostic. See
> [`../docs/REDTEAM_2026-12-08.md`](../docs/REDTEAM_2026-12-08.md).

> **Update 2026-11-29.** The paper now builds from `docs/published-run-lagged/`, the
> corrected run. The statements below about "the paper still cites the uncorrected
> run" describe the state on 2026-11-28; they are superseded. The pre-correction
> run remains in `docs/published-run/` as the audit record. `verify_release.py` now
> accepts `--eligibility-lag 1` so the corrected tables can be checked from an
> archive.

**Status:** corrected run complete; paper still cites the uncorrected run  
**Finding:** R-03 in `REDTEAM_REVIEW_2026-11-27.md` / `CREDIBILITY_RISK_REGISTER_2026-11-28.md`  
**Snapshot:** `yahoo-usetf-2007-01-01_2026-09-30-2026-10-17-2ad06139`  
**New run:** `results/eligibility-lagged-2026-11-28/`  
**Convention:** `eligibility_lag_months = 1`; membership windows stay at `t`, while history/ADV/price are read at `t−1`.

---

## What changed

`Snapshot.eligible` now accepts `lag_months`; `backtest.run_method` accepts
`eligibility_lag_months`; `scripts/run_experiment.py` accepts
`--eligibility-lag`. The default is 0, so the frozen run still reproduces. The
corrected run uses 1 and records it in `manifest.json`.

A regression test (`tests/test_leakage_suite.py::test_eligibility_lag_ignores_a_month_t_price_shock`)
asserts that a month-`t` price shock does not enter the lagged eligibility set.

## Corrected results

| Method | Net Sharpe (uncorrected) | Net Sharpe (lagged) | Change |
|---|---:|---:|---:|
| `B1` | 0.548153 | 0.547167 | −0.000986 |
| `B2` | 0.451940 | 0.451872 | −0.000068 |
| `B3` | 0.789583 | 0.789583 | 0.000000 |
| `B4` | 0.182007 | 0.182063 | +0.000056 |
| `B5` | 0.784318 | 0.784259 | −0.000059 |
| `M1` | 0.785962 | 0.786561 | +0.000599 |
| `M2` | 0.853812 | 0.853469 | −0.000343 |

Decision table:

| Candidate | Gap vs `B3` | PSR | DSR p | Turnover ratio | Folds | Max fold share | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| `M1` | −0.00302 | 0.4958 | 0.00317 | 0.9043 | 6/14 | 0.4991 | FAILURE |
| `M2` | +0.06389 | 0.5869 | 0.00168 | 1.0057 | 10/14 | 0.5110 | FAILURE |

The `M2−B3` gap changes by **−0.00034**, consistent with the paper’s “roughly
0.0005.” The verdict is unchanged. The corrected run passes the certificate for
all 1,176 solves and has the expected 168 rebalances / 14 folds.

## What this does not fix

- The paper and README still quote the uncorrected run. They must either cite
  `results/eligibility-lagged-2026-11-28/` or add a correction section that says
  the original run violates protocol §6.4.
- The `eligibility_lag_months = 1` convention is one defensible lag. The paper
  must state it exactly (membership at `t`, filters at `t−1`).
- The universe is still a current-listed survivor list. The lag fix does not
  address R-02.

## Reproduction

```powershell
cd D:\quant-finance-ml\robustfolio
D:\quant-finance-ml\epistemic-dro\.venv\Scripts\python.exe scripts\run_experiment.py `
  --snapshot yahoo-usetf-2007-01-01_2026-09-30-2026-10-17-2ad06139 `
  --out results\eligibility-lagged-2026-11-28 `
  --eligibility-lag 1
```

Do not overwrite `docs/published-run/`; the new run is a separate artefact.
