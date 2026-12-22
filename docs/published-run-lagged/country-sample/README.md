# Country-ETF sample — 2005–2026

**Status:** External replication, executed 2026-11-05, with a protocol dated 2026-11-05. The repository does not independently establish that the protocol's final content was frozen before execution. The sample is **not labeled confirmatory**; the broader project remains exploratory because the corrected test was derived from the first sample.

**Claim-status note (2026-11-08).** The country results were written at 19:51:35 on 2026-11-05. The protocol file was last written at 20:08:45, and both were committed together at 20:09:27. See [`notes/audit_2026-11-08.md`](../../../notes/audit_2026-11-08.md).

**Eligibility note (2026-12-08).** The country sample predates the 2026-11-28 eligibility correction and uses the original convention (filters read at `t`, not `t−1`). A lag-1 diagnostic keeps `B1` as the best baseline and both treatments below it, so the negative replication is unchanged; the committed tables are the original run. This is a disclosed limitation, not a confirmatory result.

This folder holds the published tables for the second sample:

- `outcomes.csv` — seven methods, 252 months, 21 folds, net excess Sharpe at the five reported cost levels with bootstrap intervals.
- `decisions.csv` — the two candidates against the best baseline, with the paired significance gate, materiality, turnover, drawdown, cost-level and fold checks.
- `folds_M1.csv`, `folds_M2.csv` — per-fold comparisons.
- `comparator_margin.json` — the selected-comparator lead and its paired interval.
- `manifest.json` — snapshot id, window, counts, best baseline.

**Snapshot:** `yahoo-countryetf-1998-01-01_2026-09-30-2026-11-05-269a4565`

**Snapshot status:** built locally from Yahoo/FRED and **not distributed**. Exact reproduction of these tables requires an independently obtained archive. The committed CSVs are the record; the universe list and builder are in `notes/` and `scripts/`.

**Protocol record:** [`notes/confirmatory_country_etfs_2026-11-05.md`](../../../notes/confirmatory_country_etfs_2026-11-05.md)
**Result note:** [`notes/country_sample_result_2026-11-05.md`](../../../notes/country_sample_result_2026-11-05.md)

**Result in one line:** the selected baseline was 1/N, both treatments underperformed it, and
the second sample is also below the bar — consistent with no established advantage, not evidence
that the first sample's estimate was zero. The *identity* of the best baseline changed, but
`B1`'s lead over `B2` is 0.0104 with a 90% paired interval [-0.009, +0.029], so the ranking is
not stable. What replicated is comparator instability, not a stable ordering.
