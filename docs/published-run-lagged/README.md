# Published run — `outcomes.csv`, `decisions.csv`, and the exploratory corrections

> **Correction 2026-12-08 (F40).** The operating-characteristic audit was
> regenerated with the PSR benchmark fixed at the observed baseline Sharpe, as
> the protocol registers. The earlier **0/4,000** / **0.57** result used a
> resampled benchmark and is withdrawn. The corrected paired simulation gives
> **332/4,000** full-rule successes (**8.3%**) at 0.20, a PSR pass rate of
> **17.7%**, and an 80%-power target gap of **0.75**. The cap sweep was
> regenerated on the corrected eligibility convention; the verifier now compares
> all **46** published columns, including the bootstrap intervals. The
> `calibration.csv` and `design.csv` tables are now committed beside the other
> published tables.

> **Primary corrected run (2026-11-29).** These tables are the corrected
> eligibility run `results/eligibility-lagged-2026-11-28/` (membership at `t`,
> filters at `t−1`), copied here so the paper builds from the corrected run. The
> frozen pre-correction record is `docs/published-run/`; it is retained unchanged
> as the audit record. The verdicts are unchanged; the `M2−B3` gap moves from
> +0.0642 to +0.0639 and `M1`'s from −0.0036 to −0.0030. The paper's numbers,
> the comparator-sensitivity table, and the operating-characteristic simulation
> all read this directory.

**Version:** 1.8
**Status:** Frozen
**Created:** 2026-10-18
**Last Updated:** 2026-12-08

These are the **published tables** from the first end-to-end run of the reporting layer,
`EXP-X-20261017-003`, computed from the frozen snapshot
`yahoo-usetf-2007-01-01_2026-09-30-2026-10-17-2ad06139`: the seven methods' `outcomes.csv`, the
`decisions.csv` table that states what the §6.1–§6.4 rules *concluded* from it, and the
`calibration.csv` / `design.csv` diagnostics that make the calibration and detectability claims
inspectable.

They are committed, in full, so that the verifier can be a *comparison* rather than a one-off.
`scripts/verify_release.py` compares freshly computed tables against these reference tables. Without
a committed reference, that check can only ever be run by a person who already has a run directory —
it could regenerate the numbers but never say whether they were *the same* numbers.

**The snapshot itself is not redistributed.** The upstream Yahoo and FRED terms do not permit it;
the archives were removed from the `v1.0.0` and `v1.1` releases on 2026-11-06. A reader who
independently has a snapshot archive can run the comparison:

```bash
python scripts/verify_release.py \
    --archive <path to your snapshot archive> \
    --run docs/published-run-lagged \
    --eligibility-lag 1
```

Without an archive, the comparison cannot be run end to end from this repository alone. The
committed tables and the comparison logic remain inspectable, and that limitation is recorded in
[`../data_licenses.md`](../data_licenses.md).

Expect either **`EXACT`, max abs diff `0.000e+00`** (the machine agreed to the last bit) or
**`WITHIN 1e-09`** with the observed difference printed (it did not, and the difference is smaller
than the arithmetic can be pinned down to). Both exit zero. A difference of half a rebalance, a
different cost level, a reordered ranking, a different benchmark baseline or **a different verdict**
exits non-zero in either case, because no tolerance applies to a decision.

## Why the verdict table is committed as well

`decisions.csv` is the second half of the published set (DEC-20261018-041), and it is worth stating
why it is pinned here rather than regenerated like the other companion files.

The verifier's first version compared the metrics and the *ranking*. The ranking was standing in for
the verdict, and those are not the same object. §6.1–§6.4 do not decide on a ranking; they decide on a
**conjunction of gates** — `pass_psr`, `pass_dsr`, `pass_sharpe_gap`, `pass_turnover`,
`pass_drawdown`, `pass_cost_levels`, `pass_folds`, `pass_fold_share`, then the `statistical`,
`material` and `robust` summary flags — and a candidate can lead the ranking and still fail the
conjunction. In this run the two happen to agree. There is no reason they must.

So the table that carries the verdict is now published, and every field of it that *is* a decision is
compared exactly, `verdict` included. That closes the strongest form of the claim this repository
makes. Not "the metrics are stable", but **the answer is the same**.

## What reproduces exactly, and what reproduces to a bound

This section used to be called "the equality is a property of the arithmetic, not of the machine",
and it used to claim tolerance exactly zero against a pinned digest on two platforms. **Both of those
claims were falsified by the check itself**, which is the single most useful thing that has happened
to this repository's claims so far.

**First failure (finding F33, DEC-20261018-037).** One column, `autocorr1`, was `4.163e-17` away —
about three units in the last place — while the other seventeen columns matched bit-for-bit.
`autocorr1` went through `np.corrcoef`, which reaches a BLAS `ddot`/`dgemm` kernel, and OpenBLAS
selects its kernel at *runtime* from the CPU's feature set, so the same bytes and the same Python
produced different last bits on a different CPU. It is now computed with an exactly-rounded summation
(`math.fsum` over the departures, plus the primitives IEEE-754 requires to be correctly rounded), so
every rounding step is defined by the standard rather than chosen by a kernel — and it is slightly
*more* accurate for it. Regenerating the table after that fix moved exactly one column, in its last
three bits, and no headline number; the diff is recorded in that decision. That fix is still correct
and still wanted.

**Second failure (finding F34, DEC-20261018-038).** On the next runner, **thirteen** of the eighteen
columns moved, the worst by `4.698e-12`. This one is not a defect and cannot be fixed the same way:

1. The estimator's covariance is a matrix product evaluated by a runtime-chosen BLAS kernel, so two
   machines can disagree in the last bits of `Sigma-hat`. Thread count is ruled out by experiment:
   the whole pipeline run with one BLAS thread and with four produces byte-identical tables here.
2. A quadratic program is solved **only to its solver's tolerance**. The frozen `SOLVER_TOL` is
   `1e-14`, so the optimal portfolio is defined to about that much, and a `1e-16` difference in the
   input reappears in the weights at `~1e-12`. Asking for a solver's output to be bit-for-bit equal
   across CPUs asks for a property the artefact never had.

The honest conclusion is not "the numbers are approximate, so widen the tolerance". It is that
**exactness was never the right claim for the measurements, and always the right claim for the
decisions.** So the verifier splits them:

- **Compared exactly.** The method set and its order, `rebalances`, `folds`, the headline cost level,
  the ranking of methods by net Sharpe, and which baseline the §6.1/§6.2 rules select — and every
  decision-bearing field of `decisions.csv`: the candidate set and its order, the selected baseline,
  the eight `pass_*` gates, the three summary flags, and the `verdict` itself. Any difference fails
  the build. These are discrete, they are what the experiment is *for*, and a `1e-12` wobble cannot
  move them.
- **Compared within `1e-9`.** The continuous quantities in both tables — the metrics, and the
  statistics the verdict was computed from (`psr`, `dsr_pvalue`, `sharpe_gap`, `max_fold_share`, the
  turnover ratio and the drawdown slack). That constant is 200× the worst cross-platform difference
  measured and five orders of magnitude below the four decimals at which any of these numbers is
  quoted or compared — loose enough to survive a runtime-chosen kernel, and far too tight to survive
  a changed estimator, cost model, threshold or window, which is what a verifier is for. The observed
  worst difference is printed on every run, so a reader sees the bound being spent rather than being
  told it exists.

The margin in the paragraph above is the only place it is stated in prose on purpose. It is derived
from two constants (`verify_release.TOLERANCE` and `report.PRINTED_DECIMALS`) and asserted by
`tests/test_release_verification.py`, because it had previously been written into six artefacts and
three of them had drifted to the wrong order of magnitude.

## Why this is not circular

The tables are a *record of an output*, not an input. Nothing in the pipeline reads them; the code
re-derives every number from the price panel in the snapshot. A mismatch is therefore information
about the code or the snapshot, never about these files — which is what makes them usable as a check.

## The paired correction (2026-11-04)

`paired_inference.json` and `paired_inference.md` are the **exploratory paired reading** of the same
run, produced by `scripts/paired_inference.py --run <run>` and copied here so the note and the carousel
are reproducible without a local run directory. They are not a frozen table and they do not change
`decisions.csv` or the `verdict`:

- the registered §6.1 PSR gate is a **level** test against the observed baseline Sharpe, fixed at
  0.7896; it needs about 0.48 observed. Its analytic independence approximation has an 80%-power MDE
  of about 0.72 and 15% power at 0.20; a separate simulation gave 24%. The fixed-benchmark paired
  simulation gives 332/4,000 full-rule successes (8.3%), a PSR pass rate of 17.7%, and an 80%-power
  target gap of 0.75; see `gate_operating_characteristics.md`. The earlier 0/4,000 and 0.57 figures
  used a resampled benchmark and are withdrawn (F40);
- the paired stationary bootstrap gives `M2` **+0.064 [−0.012, +0.147]**, `P(Δ>0) = 0.916`. The
  interval's upper bound is below 0.20; because the run is exploratory this is a descriptive bound,
  not a confirmatory exclusion of a material advantage;
- `M1` is −0.003 [−0.096, +0.081], consistent with zero and with effects up to about 0.08; it is not
  a precise zero;
- the DSR at `N = 7` is 0.039 for `M2` and 0.061 for `M1`, so the "both pass the DSR" sentence is
  robust for `M2` and fragile for `M1` once the method count is not collapsed to one.

The JSON is the input to `paper/generated/paired.typ` and therefore to
`essays/robustfolio-carousel.pdf`; `tests/test_carousel.py` checks that the rendered slides carry the
values. The full argument is in [`notes/paired_inference_2026-11-04.md`](../../notes/paired_inference_2026-11-04.md).

## The cap-sweep diagnostic (2026-11-04)

`cap_sweep.csv` and `cap_sweep.json` are the exploratory mechanism test from
`scripts/cap_sweep.py`, regenerated on the corrected eligibility convention: `B1`, `B2`,
`B3`, `B4`, `M1` and `M2` at `w_max` in {0.20, 0.30, 0.40, 1.00}, and `B5` only where its
turnover epigraph passes the frozen 1e-7 KKT certificate. The 0.30 arm reproduces the
published B3/M1/M2 net Sharpes exactly.

The result is deliberately not a rescue of the frozen verdict:

- **shrinkage is not rescued by the cap.** `M1 − B3` is −0.003 at 0.30, +0.011 at 0.40, and
  −0.003 at 1.00; every paired interval includes zero;
- **the cap did bind `M2`.** `M2 − B3` grows from +0.064 at 0.30 to +0.139 at 1.00, and the
  1.00 interval excludes zero, but 0.139 is still below the 0.20 materiality bar;
- `B5` at 0.40 and 1.00 fails the certificate (residuals 2.571e-7 and 1.226e-6) and is
  reported **incomplete**, not imputed or tolerated.

The JSON is the input to `paper/generated/cap_sweep.typ` and to the carousel's mechanism slide.
The full argument, including the pre-declared decision rule and the firewall, is in
[`notes/cap_sweep_shrinkage_2026-11-04.md`](../../notes/cap_sweep_shrinkage_2026-11-04.md).

## The country-ETF sample (2026-11-05)

`country-sample/` holds the published tables for the external sample: 18
current-listed country ETFs, 2005-07 to 2026-06, 252 months, 21 folds, the corrected paired
significance gate. The protocol is dated 2026-11-05, but its final content was written after
the results; the repository does not independently establish that it was frozen before
execution. The sample is **not labeled confirmatory**. The selected baseline is **1/N**, both
treatments underperform it, and the treatment advantage does not replicate. The identity of the
baseline changed, but `B1`'s lead over `B2` is 0.0104 [−0.009, +0.029], so the ranking is not
stable; what replicated is comparator instability. See [`country-sample/README.md`](country-sample/README.md),
[`notes/country_sample_result_2026-11-05.md`](../../notes/country_sample_result_2026-11-05.md),
and [`notes/audit_2026-11-08.md`](../../notes/audit_2026-11-08.md).

## What it is not

**Exploratory and non-confirmatory.** These are the corrected eligibility run of the configuration registered as `EXP-X-20261017-003`; the original execution is retained in `docs/published-run/`. The run was executed to validate the report generator. These numbers may not be cited for or against any hypothesis
(finding **F26**, `decision_log.md` DEC-20261017-034), and that includes the `verdict` column: it is
the output of the frozen decision rules applied to an exploratory run, not a confirmatory test of
`H2.1` or `H2.2`. The files are here to make a check runnable, not to be a result.

The concentration claim needs the fold tables, so `folds_M1.csv` and `folds_M2.csv` **are**
committed here; `scripts/fold_concentration.py` recomputes both the net-total and positive-only
shares from them. The primary metric's input (`net_excess_returns.csv`) is committed as well, because
the paired inference, the comparator-sensitivity table and the operating-characteristic simulation
are all defined on it; without it those checks would be one-off run-directory artefacts.
`manifest.json` records the corrected eligibility convention. `calibration.csv`, `design.csv` and
`report.md` are not committed: they are regenerated by one command, and `results/` ignores run
directories for that reason. The tables pinned here are the tables the verifier compares against.
