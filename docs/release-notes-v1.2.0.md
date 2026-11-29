# v1.2.0 — paper revision and red-team record

**Date:** 2026-11-22
**Tag:** `v1.2.0`
**Status:** documentation and figure release. No measured number changed.

> **2026-11-29 update.** The current label for the country sample is **external replication
> with a dated protocol**. "Pre-specified" is not established, because the protocol's final
> content was written after the results. The registered verdicts are unchanged. See
> DEC-20261129-045.

## Includes the untagged 1.1.1 patch

`v1.1.1` was prepared on 2026-11-08 but never tagged. Its claim correction — the country-ETF
sample is a pre-specified external replication, not a confirmatory test, because the protocol's
final content was written after the results — is included in this release.

## What changed

- **Figure 1 replaced.** Vector SVG, serif type, role-encoded colour: navy treatments, grey
  baselines, black comparator, open diamond. The previous red/green palette implied a quality
  judgement the data did not support.
- **Dual benchmark stated.** B1 is the protocol's practical benchmark; the gates use the best
  baseline, which is the harder comparison. Both are now named.
- **Concentration disclosed.** One fold carries more than half the edge, but all 14 folds are
  individually positive for M2; the 40% threshold is a convention, not a calibrated null.
- **DSR at N=7** added beside the registered N=1: M1 0.0613, M2 0.0389.
- **Eligibility look-ahead** disclosed: membership is tested at month *t*, weights use *t−1*;
  a lagged rerun changes the M2 gap by roughly 0.0005 and no verdict.
- **Cap sweep interval** disclosed: at the loosest cap the 90% interval includes values above
  the bar.
- **Red-team report** added at [`REDTEAM_2026-11-22.md`](REDTEAM_2026-11-22.md), carrying a
  correction banner that withdraws its comparator finding.

## What did not change

- Every measured number, gate threshold, and verdict.
- The run remains exploratory and non-confirmatory: no blind test exists.

## Verify

```bash
pytest -q                 # 297 passed, 1 skipped
python scripts/build_paper.py   # 12-page working paper
```
