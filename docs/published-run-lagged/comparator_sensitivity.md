# Comparator sensitivity - exploratory

**Status:** EXPLORATORY - post-hoc comparator sensitivity; not a confirmatory test  
**Selected comparator:** `B3`, by the registered rule (highest observed net Sharpe among the baselines).  
**Lead over the second baseline:** +0.0053 [-0.0579, +0.0584] (paired stationary bootstrap, 2,000 reps, P(lead > 0) = 0.525).  

| Candidate | Baseline | PSR | Gap | Turnover | Fold wins | Share | Binding gates | §6.4 verdict | Legacy verdict |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| `M1` | `B1` | 0.797 | +0.239 | 4.91 | 9/14 | 0.350 | psr, turnover | **FAILURE** | PARTIAL |
| `M1` | `B2` | 0.877 | +0.335 | 5.65 | 8/14 | 0.269 | psr, turnover, folds | **FAILURE** | FAILURE |
| `M1` | `B3` | 0.496 | -0.003 | 0.90 | 6/14 | 0.499 | psr, gap, cost, folds, share | **FAILURE** | FAILURE |
| `M1` | `B4` | 0.982 | +0.605 | 4.46 | 9/14 | 0.282 | turnover, drawdown | **FAILURE** | PARTIAL |
| `M1` | `B5` | 0.503 | +0.002 | 2.63 | 7/14 | 0.892 | psr, gap, turnover, folds, share | **FAILURE** | FAILURE |
| `M2` | `B1` | 0.854 | +0.306 | 5.46 | 11/14 | 0.244 | psr, turnover | **FAILURE** | PARTIAL |
| `M2` | `B2` | 0.916 | +0.401 | 6.29 | 9/14 | 0.199 | psr, turnover | **FAILURE** | PARTIAL |
| `M2` | `B3` | 0.587 | +0.064 | 1.01 | 10/14 | 0.511 | psr, gap, share | **FAILURE** | FAILURE |
| `M2` | `B4` | 0.989 | +0.671 | 4.96 | 11/14 | 0.228 | turnover, drawdown | **FAILURE** | PARTIAL |
| `M2` | `B5` | 0.594 | +0.069 | 2.93 | 8/14 | 0.747 | psr, gap, turnover, folds, share | **FAILURE** | FAILURE |

`§6.4 verdict` follows the explicit failure sentence: failing statistical significance or economic materiality is FAILURE. `Legacy verdict` is the `report.py` reading before 2026-11-29, which awards PARTIAL whenever the robustness gates pass, even if significance and materiality both fail. The registered verdicts against the selected comparator are the same under both readings. The table shows that the *label* is comparator- and reading-dependent while the substantive failure of the significance gate is not.
