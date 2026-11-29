# Fold-concentration null calibration — 2026-11-28

**Method.** Centered stationary block bootstrap (mean block 6 months, 4,000
replications, seed `20261017`) of the monthly `M2 − B3` net excess difference.
Each draw is split into 14 consecutive 12-month folds; the statistic is
`max(fold mean) / sum(fold mean)`, conditioned on a positive total. This
reproduces the 2026-11-22 red-team method.

**Frozen run (`docs/published-run/`).** Observed share 0.5135; null median 0.727;
40% exceeded in 80.5% of draws; observed at the 31.1st percentile.

**Lagged run (`docs/published-run-lagged/`).** Observed share 0.5110; null median
**0.72**; 40% exceeded in **80.6%** of draws; observed at the **31st percentile**.

The gate fails because the edge is small. The observed share is below the null
median, so the failure is not evidence of concentration. The paper uses the
lagged values.

**Reproduce:**

```bash
python scripts/fold_null_calibration.py --run docs/published-run-lagged
```

The JSON payload is `notes/fold_null_calibration_2026-11-28.json`.
