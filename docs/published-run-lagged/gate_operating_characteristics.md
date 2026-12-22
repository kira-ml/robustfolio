# Operating characteristics of the registered decision rule

**Status:** EXPLORATORY - post-hoc operating-characteristic simulation; not a confirmatory test  
**Run:** `published-run-lagged`  
**Pair:** `M2` against `B3`; 168 months, 14 folds  
**Simulation:** 4,000 paired stationary-bootstrap draws per target, mean block 6, seed 20261017  

The candidate is the baseline draw plus a resampled, centred difference shifted to the target gap. The gates that depend on the return distribution are recomputed; turnover and drawdown are held at their observed pass state because they are properties of the weight path, and both pass with a wide margin in the published run.

| Target gap | PSR pass | DSR pass | Gap pass | Cost pass | Fold pass | Share pass | SUCCESS | PARTIAL |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 0.052 | 0.894 | 0.000 | 0.500 | 0.223 | 0.110 | 0.000 | 0.000 |
| 0.10 | 0.101 | 0.943 | 0.024 | 0.981 | 0.879 | 0.705 | 0.002 | 0.000 |
| 0.20 | 0.177 | 0.972 | 0.513 | 1.000 | 1.000 | 0.987 | 0.083 | 0.000 |
| 0.30 | 0.270 | 0.987 | 0.974 | 1.000 | 1.000 | 1.000 | 0.259 | 0.000 |
| 0.40 | 0.387 | 0.995 | 1.000 | 1.000 | 1.000 | 1.000 | 0.387 | 0.000 |
| 0.50 | 0.520 | 0.998 | 1.000 | 1.000 | 1.000 | 1.000 | 0.520 | 0.000 |
| 0.60 | 0.642 | 0.999 | 1.000 | 1.000 | 1.000 | 1.000 | 0.642 | 0.000 |
| 0.70 | 0.753 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.753 | 0.000 |
| 0.80 | 0.841 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.841 | 0.000 |

At a true gap of zero the rule returns SUCCESS in **0 of 4,000** draws and PARTIAL in **0 of 4,000**.
At the materiality bar of 0.20 it returns SUCCESS in **332 of 4,000** draws; the PSR gate passes in **708 of 4,000**.
The rule's 80%-power target gap is **0.754**.

The registered PSR gate is a **level** test against the observed baseline Sharpe, fixed at 0.7896 in every draw. The simulation preserves the paired return structure, but the benchmark is not resampled. The original note reported an analytic independence approximation of 0.152 and a separate simulated registered-gate power of 0.241 at 0.20; this paired simulation gives 0.177. All three are far below 80%. An earlier version of this artefact used the resampled baseline Sharpe as the benchmark; that simulated a paired-benchmark PSR, not the registered level test, and its 0/4,000 result is withdrawn.

This is an operating-characteristic curve conditional on this sample's joint distribution, not a general power guarantee. It is exploratory and post-hoc; it does not change the registered verdict.

The 0.20 result is also stable across block lengths and seeds; the companion `gate_operating_characteristics_sensitivity.json` records the grid when `--sensitivity` is used.
