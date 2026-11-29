# Operating characteristics of the registered decision rule

**Status:** EXPLORATORY - post-hoc operating-characteristic simulation; not a confirmatory test  
**Run:** `published-run-lagged`  
**Pair:** `M2` against `B3`; 168 months, 14 folds  
**Simulation:** 4,000 paired stationary-bootstrap draws per target, mean block 6, seed 20261017  

The candidate is the baseline draw plus a resampled, centred difference shifted to the target gap. The gates that depend on the return distribution are recomputed; turnover and drawdown are held at their observed pass state because they are properties of the weight path, and both pass with a wide margin in the published run.

| Target gap | PSR pass | DSR pass | Gap pass | Cost pass | Fold pass | Share pass | SUCCESS | PARTIAL |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 0.000 | 0.894 | 0.000 | 0.500 | 0.223 | 0.110 | 0.000 | 0.000 |
| 0.10 | 0.000 | 0.943 | 0.024 | 0.981 | 0.879 | 0.705 | 0.000 | 0.000 |
| 0.20 | 0.000 | 0.972 | 0.513 | 1.000 | 1.000 | 0.987 | 0.000 | 0.000 |
| 0.30 | 0.002 | 0.987 | 0.974 | 1.000 | 1.000 | 1.000 | 0.002 | 0.000 |
| 0.40 | 0.061 | 0.995 | 1.000 | 1.000 | 1.000 | 1.000 | 0.060 | 0.000 |
| 0.50 | 0.505 | 0.998 | 1.000 | 1.000 | 1.000 | 1.000 | 0.503 | 0.000 |
| 0.60 | 0.932 | 0.999 | 1.000 | 1.000 | 1.000 | 1.000 | 0.932 | 0.000 |

At a true gap of zero the rule returns SUCCESS in **0 of 4,000** draws and PARTIAL in **0 of 4,000**.
At the materiality bar of 0.20 it returns SUCCESS in **0 of 4,000** draws; the PSR gate passes in **0 of 4,000**.
The rule's 80%-power target gap is **0.569**.

The original power audit used an independence approximation: it treated the candidate's Sharpe as if it varied independently around a fixed baseline. The pair actually run is almost the same portfolio, so the *difference* is much less noisy than either level. That makes the level PSR gate conservative under the pair: the same observed gap is far less likely to cross 0.95, and the gate's power at 0.20 is lower than the independence approximation suggested, not higher. The independence-case number is 0.241 at 0.20; the paired simulation is 0.000.

This is an operating-characteristic curve conditional on this sample's joint distribution, not a general power guarantee. It is exploratory and post-hoc; it does not change the registered verdict.

The 0.20 result is also stable across block lengths and seeds; the companion `gate_operating_characteristics_sensitivity.json` records the grid when `--sensitivity` is used.
