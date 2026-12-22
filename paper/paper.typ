#import "generated/numbers.typ": *
#import "generated/paired.typ": paired
#import "generated/country.typ": country
#import "generated/reliability.typ": oc, comparator-sensitivity
#import "generated/cap_sweep.typ": cap-sweep

// ---------------------------------------------------------------------------
// Formatting helpers. Every number below comes from generated/numbers.typ;
// this file contains the argument and no measurement.
// ---------------------------------------------------------------------------

#let fmt(x, digits) = {
  let s = str(calc.round(x, digits: digits))
  // `calc.round(40.0, digits: 0)` stringifies as "40." in this Typst version.
  if s.len() > 0 and s.at(s.len() - 1) == "." { s = s.slice(0, s.len() - 1) }
  let parts = s.split(".")
  let out = if parts.len() == 1 {
    if digits == 0 { s } else { s + "." + "000000".slice(0, digits) }
  } else {
    let have = parts.at(1).len()
    if have < digits { s + "000000".slice(0, digits - have) } else { s }
  }
  out.replace("-", "−")
}

#let ci(low, high) = "[" + fmt(low, 3) + ", " + fmt(high, 3) + "]"
#let pct(x, digits) = fmt(x * 100, digits) + "%"

#let id-cell(r) = if r.candidate or r.id == best { strong(r.id) } else { r.id }
#let pass-cell(ok) = if ok {
  text(fill: rgb("#1c6b3c"), weight: "bold")[pass]
} else {
  text(fill: rgb("#9c3527"), weight: "bold")[fail]
}

#let max-gap = calc.max(..verdicts.map(v => v.gap))
#let min-dsr = calc.min(..verdicts.map(v => v.dsr))
#let max-dsr = calc.max(..verdicts.map(v => v.dsr))

// Named records rather than positions: the tables' row order is a property of
// the run, and prose that indexes it would break silently if it changed.
#let v1 = verdicts.filter(v => v.id == "M1").first()
#let v2 = verdicts.filter(v => v.id == "M2").first()
#let b3 = rows.filter(r => r.id == best).first()
#let b5 = rows.filter(r => r.id == "B5").first()
#let top = rows.first()
#let m2-loose = cap-sweep.m2.last()
#let m1-40 = cap-sweep.m1.filter(r => r.cap == 0.4).first()

#let c-b1 = country.rows.filter(r => r.id == "B1").first()
#let c-b3 = country.rows.filter(r => r.id == "B3").first()
#let c-m1 = country.rows.filter(r => r.id == "M1").first()
#let c-m2 = country.rows.filter(r => r.id == "M2").first()
#let c-d1 = country.decisions.filter(d => d.id == "M1").first()
#let c-d2 = country.decisions.filter(d => d.id == "M2").first()

// ---------------------------------------------------------------------------
// Page and type
// ---------------------------------------------------------------------------

#set document(
  title: "The decision behind the ranking: comparator choice, test power, and the reproduction of a portfolio verdict",
  author: "Ken Ira Lacson Talingting",
  keywords: ("model risk", "model validation", "decision reliability", "financial machine learning", "pre-registration", "operating characteristics", "portfolio construction", "reproducibility", "null result"),
)

#set page(
  paper: "a4",
  margin: (top: 25mm, bottom: 25mm, x: 25mm),
  footer: context [
    #set text(size: 7.5pt, fill: luma(115))
    #grid(
      columns: (1fr, auto),
      [github.com/kira-ml/robustfolio],
      align(right)[#counter(page).display("1")],
    )
  ],
)

// Libertinus Serif is a contemporary academic serif with a calm, compact
// texture and a companion math font. It reads more like a modern ML / quant
// working paper than Times New Roman and does not look like a Word document.
#set text(font: "Libertinus Serif", size: 10.5pt, lang: "en", hyphenate: true)
#show math.equation: set text(font: "New Computer Modern Math")
#set par(justify: true, leading: 0.66em, spacing: 1.00em)

#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.35em, below: 0.55em)[
  #set text(size: 12.5pt, weight: "bold")
  #it
]
#show heading.where(level: 2): it => block(above: 1.15em, below: 0.35em)[
  #set text(size: 10.8pt, weight: "bold")
  #it
]

#set figure(numbering: "1")
#set table(stroke: none, inset: (x: 4.5pt, y: 3.4pt))
#set list(spacing: 0.50em)
#set enum(spacing: 0.50em)

#show figure: set block(spacing: 1.35em)
#show figure.caption: it => block(width: 100%, above: 0.30em, below: 0.35em)[
  #set text(size: 8.8pt)
  #set par(justify: false, leading: 0.55em)
  // Left, not centred: a centred caption indents its first line to wherever the
  // longest line happens to start, so two tables side by side begin differently.
  #align(left, it)
]
#show table: set text(size: 9pt, hyphenate: false)

// ---------------------------------------------------------------------------
// Front matter
// ---------------------------------------------------------------------------

#align(center)[
  #text(size: 18.5pt, weight: "bold")[The decision behind the ranking]
  #v(0.15em)
  #text(size: 13pt, weight: "bold")[Comparator choice, test power, and the reproduction of a portfolio verdict]
  #v(0.30em)
  #text(size: 10.3pt)[
    A model-risk validation of seven portfolio constructions, an
    operating-characteristic audit of the decision rule that ranks them, and a
    reproduction claim that was wrong twice
  ]
  #v(0.85em)
  #text(size: 10pt)[Ken Ira Lacson Talingting]
  #v(0.10em)
  #text(size: 8.5pt, fill: luma(100))[Working paper - October 2026; revised December 2026]
]

#v(0.9em)

#block(
  width: 100%,
  fill: luma(246),
  stroke: 0.5pt + luma(200),
  inset: 9pt,
)[
  #set text(size: 9pt)
  #set par(leading: 0.62em)
  *Status: EXPLORATORY AND NON-CONFIRMATORY.* The registered test was executed without the
  blindness its registration required, so this run is not a confirmatory test of either
  hypothesis: the hypotheses are *untested, not falsified*. The descriptive results below
  are exploratory evidence, not a test; the verdict the frozen rule returns is quoted for
  completeness. The description
  this work asks to be held to is _pre-registered, mechanically evaluated,
  non-confirmatory_. Net *excess* Sharpe only, at stated costs, with intervals; no absolute
  return claim; nothing here is an investable return. *Review status:* not peer-reviewed;
  one external reviewer with an applied-mathematics / machine-learning background provided
  comments. No finance or portfolio-risk referee has reviewed the paper. No independent
  model-validation sign-off is recorded.
]

#v(0.9em)

#block(inset: (left: 8pt, right: 8pt))[
  #set text(size: 9.8pt)
  #set par(leading: 0.60em)
  *Abstract.* This paper is a **model-risk validation** of a decision procedure in
  financial machine learning, not only an evaluation of a portfolio. The model under
  validation is a family of #n-methods portfolio constructions and the eight-gate rule
  that compares them: #n-assets US equity, bond, commodity and real-estate ETFs over
  #n-months out-of-sample months. Two constructions are treatments, and each differs
  from a sample-covariance, sample-mean mean--variance baseline (`B3`) in exactly one
  component: `M1` replaces the sample covariance with a Ledoit--Wolf shrinkage estimate;
  `M2` replaces the sample mean with a Black--Litterman posterior. The validation asks
  whether the procedure produces a **reliable decision** — whether its error rates are
  known under the null and at the materiality bar, whether the verdict is stable under
  defensible analyst choices, and whether a third party can reproduce it. The rule was
  fixed before the run and is a conjunction — a net excess Sharpe advantage of at least
  #fmt(gap-bar, 2) over the best baseline, a probabilistic Sharpe ratio above
  #fmt(psr-bar, 2) against that same baseline, and six further gates — not a ranking.
  Both treatments fail the registered rule.

  The paper's second subject is the rule itself. Its significance gate is a level
  test against the observed baseline Sharpe, fixed at #fmt(oc.psr-benchmark, 4); it
  required an observed gap of about #fmt(paired.methods.M2.psr-required, 2). The
  original note reported an analytic independence approximation of
  #pct(paired.methods.M2.psr-power-analytic, 0) and a separate simulated
  registered-gate power of #pct(paired.methods.M2.psr-power, 0). A paired simulation
  of the design actually run, with the benchmark held at its observed value, puts the
  full rule's success rate at #oc.bar-success of #oc.reps draws at that bar, and its
  80%-power target gap at #fmt(oc.mde80, 2). The earlier 0/4,000 result was produced
  by a PSR evaluated against a resampled baseline, not the registered fixed benchmark;
  it is withdrawn. The qualitative conclusion — the gate cannot certify its own bar —
  survives, but the effect is less extreme than reported. That is a
  **decision-reliability finding**, not a performance finding. A post-hoc paired reading is better powered and
  puts the leading treatment's 90% upper bound at #fmt(paired.methods.M2.ci-high, 3),
  below the bar, while remaining exploratory. A comparator-sensitivity table shows that
  against three of the five baselines the point estimates clear #fmt(gap-bar, 2), but
  the turnover gate fails (and against `B4` the drawdown gate too); against the selected
  comparator the probabilistic-Sharpe and gap gates fail. The verdict *label* is
  comparator- and reading-dependent; the *failure* is not. Against four of the five
  baselines the significance gate fails; against `B4` it passes, and the turnover and
  drawdown gates fail. A second country-ETF sample, with a protocol dated 2026-11-05 but
  no independently verified freeze, does not rescue the treatments: equal weight is the
  best baseline, both treatments' point estimates are below it, and the second sample is
  also below the bar — consistent with no established advantage, not evidence that the
  first sample's estimate was zero. The benchmark lesson does, in the weaker sense that
  the identity of the best baseline changes.

  Under the registered family size of one, both strategies clear a deflated-Sharpe test
  against zero (M1 p = #fmt(v1.dsr, 4), M2 p = #fmt(v2.dsr, 4)); at the family size of
  seven that the comparison actually spans, the values are M1
  #fmt(paired.methods.M1.dsr.n7, 4) and M2 #fmt(paired.methods.M2.dsr.n7, 4). The
  registered rule therefore places the *comparison* constraint in the declared benchmark
  rather than in the deflation it registered — a choice of family size, not a property
  of the data. Because validating the reporting layer required running the frozen
  configuration first, no blind test exists: the run is exploratory and the hypotheses
  are untested, not falsified. The paper's third subject is the validation evidence a
  third party can check: a reproduction protocol that separates decisions from
  measurements, and the two times that protocol falsified its own claim.

  The model is **conditionally validated for research use; not approved for
  production**. The numerical implementation passes its certificate and its leakage
  tests; the decision rule is far below 80% power at its own materiality bar, the
  comparator is selected on the same data, the confirmatory slot is empty, and
  independent validation is not recorded. The contribution is the validation apparatus
  and the negative result it supports, not a strategy recommendation.
]

#v(0.6em)

// ---------------------------------------------------------------------------
// 1
// ---------------------------------------------------------------------------

= The question

A model is a simplification used to support a decision. **Model risk** is the risk that the
model's output, or the decision it supports, is wrong or misused. In financial machine
learning, that risk is not exhausted by a poor forecast: a decision rule can look rigorous
and still be unable to detect the effect it was built for; a comparator can be chosen on
the same data it is used to beat; a reproduction claim can exceed the mechanism that
supports it. Validation asks whether the evidence supports the use, not whether the code
runs.

Robust portfolio construction is usually sold as a cure for estimation error. The argument is
old and sound [1]: a mean--variance optimiser treats estimated means and covariances as if
they were known, so it loads on the assets whose estimates are most optimistic, and the
portfolio it produces is often worse out of sample than equal weight [2]. The proposed cures
— shrink the covariance [3], put a prior on the mean [4] — are well motivated. The evidence
offered for them is usually a backtest in which the cured portfolio has a higher Sharpe ratio.

This paper takes that last step seriously. A higher number is not evidence unless four things
hold: the comparison changes one thing; the rule that would reject the improvement was fixed
before the result was seen; the improvement is large enough to matter; and the numbers can be
checked by someone who does not trust the author. The first three are design choices. The
fourth is an engineering one, and it is the one this project spent most of its effort on.

The object of study is therefore not only the portfolio but the **decision procedure**. Three
questions follow, and none of them is answered by a Sharpe ratio: what would the rule do if the
treatment had no edge; what would it do if the treatment had exactly the edge the design calls
material; and how much does the verdict move when the comparator, the denominator or the
family size is changed within the range the protocol leaves open? The portfolio comparison is
the instrument that makes those questions concrete.

A decision is **reliable** when the procedure that produced it has known error rates under the
data-generating process, is stable under defensible analyst choices, and can be reproduced by
someone who does not trust the analyst. That definition is operational: it does not ask whether
a method is elegant or whether its Sharpe ratio is high. It asks what the rule would do if the
truth were known, and what it does when the same question is asked with a different but equally
defensible comparator, threshold, or denominator.

The setting is financial machine learning in the broad sense: a statistical model produces
portfolio weights, and a decision procedure turns its output into a claim. The constructions
here are portfolio rules rather than learned predictors, but the evaluation questions -
calibration under the null, power at the materiality bar, comparator selection, reproduction —
are the same ones a predictive pipeline faces. The domain is the instrument; the decision is
the subject.

The result here is a null. Two treatments that differ from a mean--variance baseline in
exactly one component each — a shrinkage covariance and a Black--Litterman mean — produce no
net excess Sharpe advantage large enough to clear a bar fixed in advance. The paired test is
powered to detect an effect at that bar; the registered level gate is not (@sec-power). Both fail the
registered rule. Neither is rescued by a cost sweep or by the fold structure, and the
intervals do not separate them from the
baseline.

Eight things are contributed: a model-risk validation opinion, an empirical null, three
properties of the decision rule, one replication, and two design or reproduction
contributions:

+ a **model-risk validation** of the decision procedure: a Tier 2 inventory and use statement,
  a six-dimension evidence audit, and a rating that conditionally validates the research
  apparatus while withholding production approval because the rule is far below 80% power at
  its bar, the comparator is unstable, and independent validation is absent;
+ a single-factor registered comparison, in which each treatment differs from the baseline in
  one component, so a difference is attributable to that component rather than to a bundle;
+ an operating-characteristic audit of the **return-dependent gates of the eight-gate rule**
  (turnover and drawdown held at their observed pass state): for the leading treatment at
  the #fmt(gap-bar, 2) bar it returns SUCCESS in #oc.bar-success of #oc.reps paired draws,
  and its 80%-power target gap is #fmt(oc.mde80, 2). The original note's analytic
  independence approximation was #pct(paired.methods.M2.psr-power-analytic, 0); its separate
  simulated gate power was #pct(paired.methods.M2.psr-power, 0). The earlier 0/4,000 result
  came from a resampled benchmark and is withdrawn;
+ a comparator-sensitivity table: against three of the five baselines the point estimate
  clears #fmt(gap-bar, 2), but the turnover gate fails; against the selected comparator the
  probabilistic-Sharpe and gap gates fail. The verdict label is comparator- and
  reading-dependent; the failure is not: the binding gate changes, but no comparator
  yields a success;
+ a second sample on country ETFs, with a protocol dated 2026-11-05 but no independently
  verified freeze, where both treatments are below the selected baseline and the second
  sample is also below the bar; the selected baseline changes from sample MVO to 1/N;
+ evidence that under a single registered comparison the deflation machinery is inert, and
  the *declared benchmark* is what decides the test — which makes fixing the comparator a
  statistical requirement rather than bookkeeping;
+ a reproduction protocol that splits the claim in two: decisions compared exactly,
  measurements compared within a bound, with the observed difference printed on every run;
+ a reported null, with the rule that produced it, the clause that was ambiguous, and the
  circumstances under which it would have said otherwise.

What this is not: a claim of tradable alpha, a confirmatory test, a production-approved model,
an independent validation, or a survey. The sample is one universe, one period, one cost model,
and the hypotheses remain untested. The decision-rule results are conditional on this sample's
joint distribution, not general laws of portfolio statistics.

// ---------------------------------------------------------------------------
// 2
// ---------------------------------------------------------------------------

= Model-risk validation framework

The model under validation is `MR-001`: the seven constructions and the eight-gate rule that
turns their comparison into a verdict. It is a **Tier 2** model in the repository's inventory:
moderate materiality, research decision-support, human oversight, no capital allocation. The
validation is a **self-validation**: the validator is the model owner, and no independent
sign-off is recorded. That is a limitation of the evidence, not a detail of presentation.

The frame covers six areas: model and use, conceptual soundness, data, implementation,
outcomes and decision reliability, and governance and rating. It follows the structure of
SR 11-7 [12] and PRA SS1/23 [13], and the Govern--Map--Measure--Manage functions of the
NIST AI Risk Management Framework [14].
The mapping is an alignment, not a compliance claim: a research artifact is not a regulated
bank model, and no regulator has reviewed it.

#figure(
  block[
    #set text(size: 8.6pt)
    #table(
      columns: (1.0fr, 2.7fr),
      align: (left, left),
      inset: (x: 5pt, y: 3.2pt),
      table.hline(stroke: 0.8pt),
      table.header([Dimension], [Question and evidence]),
      table.hline(stroke: 0.4pt),
      [*Model and use*], [`MR-001`: seven constructions and the eight-gate rule; Tier 2; research decision-support; no capital allocation],
      [*Conceptual soundness*], [Single-factor comparison; rule fixed before the run; explicit assumptions. Residual: comparator selection and gate power],
      [*Data*], [Hash-pinned snapshot; point-in-time eligibility, not point-in-time data; survivorship; vendor data not redistributed],
      [*Implementation*], [Primal KKT certificate; no fallback; leakage suite. #n-rebalances method-rebalances, zero rejections; worst residual #sourced.kkt-worst against #sourced.kkt-bar],
      [*Outcomes and decision reliability*], [Net excess Sharpe with intervals; return-half calibration; null calibration; power at the #fmt(gap-bar, 2) bar; comparator sensitivity; exact/bounded reproduction; the country replication does not replicate the treatment edge],
      [*Governance and rating*], [Findings register; self-validation with no independent sign-off; monitoring specified but not exercised; *conditionally validated for research use; not approved for production*],
      table.hline(stroke: 0.8pt),
    ),
  ],
  caption: [The validation frame. The rating is a use restriction, not a grade: the implementation passes its certificate, while the decision procedure fails its power, comparator-stability, and independence tests.],
) <tab-validation>

The distinction between the implementation and the decision procedure is the paper's
model-risk contribution. A certificate can show that a solver did what it was asked; it
cannot show that the rule which consumes the solver's output produces a reliable decision.
The validation opinion is therefore conditional even though the engineering evidence is
strong. The full dossier, with the findings register, monitoring plan, and SHA-256 evidence
manifest, is in `docs/model_risk/`; this paper reports the validation argument rather than
the dossier's administrative detail.

// ---------------------------------------------------------------------------
// 3
// ---------------------------------------------------------------------------

= Design

== Universe and sample

The universe is #n-assets US-listed ETFs spanning equity, fixed income, commodities and real
estate. Membership is reconstructed from a date-stamped candidate list in which each fund
carries the date from which it is eligible, so no instrument enters before it existed. This
is point-in-time *eligibility*, not point-in-time *data*: the prices are what a 2026 vendor
holds for 2012 today, and price history is revised. The distinction is not repaired here and
it is not small.

Rebalancing is monthly, on the last trading day. The estimation window is 60 months, rolling
and re-estimated every month; test windows are twelve months and do not overlap. Portfolios
are fully invested and long only, with a uniform 30% cap on any position, and the
mean--variance constructions share a risk aversion of 10. Costs are charged one way at a
headline #headline-bps basis points, and the run reports every metric at
#cost-levels.map(c => str(c)).join(", ") basis points so that the headline is a choice among
reported levels rather than a number selected after the fact. Returns and Sharpe ratios are
excess over the one-month T-bill; net returns subtract the one-way cost. Turnover is the
annualised sum of absolute weight changes, one way.

The sample begins with the first eligible month, in mid-2012, and the out-of-sample record ends
in May 2026: #n-months monthly rebalances in #n-folds non-overlapping twelve-month folds.
Across the #n-methods constructions that is #n-rebalances method-rebalances, of which
#n-constructions are optimizer constructions (#n-solves convex quadratic-program solves and
#(n-constructions - n-solves) risk-parity constructions); `B1` is arithmetic.

Universe membership is tested at month _t_, but the history, liquidity and price filters that
decide eligibility are read at _t_ − 1. The earlier convention read month-_t_ liquidity while
forming weights from data through _t_ − 1; the corrected run is the one reported here. The
pre-correction run is retained in `docs/published-run/` as the audit record. The correction moves
the `M2` gap by roughly 0.0003 and leaves every verdict unchanged.

== Seven constructions

Five are baselines and two are treatments. The treatments are single-factor by construction:
`M1` is `B3` with the sample covariance replaced by a Ledoit--Wolf shrinkage estimate; `M2`
is `B3` with the sample mean replaced by a Black--Litterman posterior. The posterior is the
no-views case: the sample mean is the only view, view uncertainty equals the prior, and the
posterior is the average of the equilibrium prior and the sample mean. No subjective views are
used. Universe, window,
optimiser, constraints, costs and rebalancing are shared. A difference between a treatment and
`B3` is therefore attributable to the one component that changed — and that minimal-difference
design is also what buys the statistical power, because the paired comparison of two
almost-identical return series is far more sensitive than the comparison of either to zero.

One qualification belongs at the estimator level. `sklearn`'s Ledoit--Wolf base covariance uses
`ddof=0`, while `B3` uses `ddof=1`, so `M1`'s covariance is also `60/59`, about 1.7%, larger.
That is a uniform scale change in the risk-aversion term, not a second economic component, but
"exactly one component" is exact at the estimator level and approximate at the scale (finding
F16). `M1`'s gap is a near-zero either way; the qualification is stated rather than buried.

#figure(
  table(
    columns: (auto, 1.25fr, 1.05fr, 1fr),
    align: (left, left, left, left),
    inset: (x: 5pt, y: 4pt),
    table.hline(stroke: 0.8pt),
    table.header([ID], [Construction], [Differs from `B3` in], [Role]),
    table.hline(stroke: 0.4pt),
    [*B1*], [Equal weight], [no optimiser], [Primary benchmark],
    [*B2*], [Risk parity], [equal risk contribution], [Practitioner default],
    [*B3*], [Sample MVO], [—], [Critique target],
    [*B4*], [Minimum variance], [no mean], [Robust alternative],
    [*B5*], [Turnover-penalised MVO], [an L1 penalty], [Robust baseline],
    [*M1*], [Shrinkage-covariance MVO], [the covariance], [Treatment, H2.1],
    [*M2*], [Black--Litterman MVO], [the mean], [Treatment, H2.2],
    table.hline(stroke: 0.8pt),
  ),
  caption: [The seven constructions. `M1` and `M2` each change one component of `B3`, so a
    difference between a treatment and the baseline is attributable to that component; nothing
    else differs, including the constraints and the cost model. `B3` was the best baseline in
    this run.],
) <tab-methods>

== The decision rule

The registered rule is a conjunction of eight gates, applied to the best baseline rather than
to zero:

+ a probabilistic Sharpe ratio [5] against the best baseline above #fmt(psr-bar, 2) —
  the probability that the candidate's Sharpe exceeds the baseline's;
+ a deflated-Sharpe p-value [6] below #fmt(dsr-bar, 2)\;
+ a net excess Sharpe advantage over the best baseline of at least #fmt(gap-bar, 2)\;
+ a turnover ratio against the baseline of at most #fmt(turnover-limit, 2)\;
+ a drawdown slack of at least #fmt(drawdown-min, 3)\;
+ a win at #cost-required of the #n-cost-levels cost levels;
+ a win in at least #folds-required of the #n-folds folds;
+ no single fold contributing more than #pct(fold-limit, 0) of the advantage.

Every threshold is read from the published verdict table rather than restated by hand, and
@tab-gates prints the rule gate by gate for both candidates. The rule is a representation of
the decision, not the decision itself: it compresses a return path, a drawdown path and a
set of folds into eight gates. Whether that representation answers the question the design
was built for is a separate question, and it is the one the correction turns on.

Significance alone admits improvements too small to act on; materiality alone admits noise.
Requiring both, plus robustness across cost levels and folds, is what makes a null
informative: a candidate that fails has failed at the bar the design was built to detect, not
at an arbitrary one. Two caveats belong with the rule rather than in a footnote. The fold gate
is weak: if folds were coin flips, #pct(sourced.fold-null-rate, 1) of null experiments would pass it
on their own, and the folds share overlapping training windows, so the true rate is higher.
And the materiality gate is a decision about the world, not a statement about noise: it says
an improvement is too small to act on, which is why the bar is stated in the units the
decision is made in.

== What was fixed before the run

The registration fixed the hypotheses — H2.1, that a shrinkage covariance beats the sample
covariance on net Sharpe, and H2.2, that a Black--Litterman posterior beats the historical
mean — together with the metric, the thresholds, the headline cost level, the fold structure
and the conjunction above. It also fixed the comparator *mechanically*: the rule names the
best baseline, where "best" is defined as the highest net Sharpe among the five baselines.
The identity of that baseline is an output of the run, but the definition that selects it is
not, so the comparator cannot be chosen by hand after the answer is known. @sec-benchmark
argues that this distinction carries most of the weight; @sec-limits records what it does not
settle.

What the registration did not fix, because it could not, is the order in which the reporting
layer and the test would run. @sec-failed is about that.

// ---------------------------------------------------------------------------
// 4
// ---------------------------------------------------------------------------

= Results

== The null

@tab-results and @fig-intervals report the same estimates. `B3`, the plain
sample-covariance, sample-mean optimiser that the project set out to critique, is the best
baseline at #fmt(b3.point, 4). `M2` has the highest point
estimate of any construction, #fmt(top.point, 4),
an advantage of #fmt(max-gap, 3). That is below the #fmt(gap-bar, 2) bar. `M1` lands on `B3`:
its advantage is #fmt(v1.gap, 3), with a 90% interval
[#fmt(paired.methods.M1.ci-low, 3), #fmt(paired.methods.M1.ci-high, 3)]. The point estimate is
essentially zero; the interval is not precise enough to rule out a small effect. The point estimate
is a summary of
one historical path, not a forecast; the interval is the uncertainty around that summary,
not a range of possible futures.

#figure(
  table(
    columns: (1.0fr, 1.35fr, 1.55fr, 1.0fr, 1.15fr),
    align: (left, right, right, right, right),
    table.hline(stroke: 0.8pt),
    table.header(
      [Method], [Net excess Sharpe], [#(ci-level)% interval], [Turnover], [Max drawdown],
    ),
    table.hline(stroke: 0.4pt),
    ..rows.map(r => (
      id-cell(r),
      [#fmt(r.point, 4)],
      [#ci(r.low, r.high)],
      [#fmt(r.turnover, 2)],
      [#pct(r.drawdown, 1)],
    )).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Net excess Sharpe at the #headline-bps bps one-way headline cost, with a
    #(ci-level)% stationary-bootstrap [7] interval (#ci-reps replications, mean block
    #fmt(ci-block, 0) months), annualised turnover, and maximum drawdown of the net return
    series (not the net excess series; the drawdown is a wealth-path property, and the wealth
    path compounds net total returns). Candidates and the selected baseline are bold. Exploratory and non-confirmatory: no
    confirmatory test exists, and these numbers may not be cited for or against either
    hypothesis.],
) <tab-results>

#figure(
  image("generated/intervals.svg", width: 100%),
  caption: [The same seven estimates as intervals. The shaded band is the distance the
    materiality gate requires — #fmt(gap-bar, 2) of net excess Sharpe to the right of
    #(best) — so a candidate clears it only if its dot sits to the right of the band.
    Intervals overlap for every pair of constructions. Exploratory and non-confirmatory.],
) <fig-intervals>

The intervals are the result, and the ordering is not. Every construction's #(ci-level)%
interval overlaps the interval for `B3`, most of them by a wide margin, so the table's ordering by point
estimate is a ranking of estimates rather than a separation of strategies. `M2` carries slightly more turnover than
the baseline; `M1` carries about 9% less.

Both treatments fail the rule. @tab-gates shows why. `M2` passes five of the eight gates
and fails three, `M1` passes three and fails five. Both fail the probabilistic Sharpe gate,
where they score #fmt(v1.psr, 3) and #fmt(v2.psr, 3) against a bar of #fmt(psr-bar, 2);
both also fail the materiality gap. The concentration gate fails mechanically as well, but
the null calibration below shows that its failure is not evidence of concentration; the
substantive failures are the PSR and the gap. The registered reading uses the net total
over all folds, including negative
folds (F25). `M2`'s largest positive fold is #pct(fold-m2.net-share, 1) of that net
total, against a #pct(fold-limit, 0) limit. The per-fold advantage is not unanimous:
#(fold-m2.positive) folds are positive and #(fold-m2.negative) are negative; over the
positive folds only, the share is #pct(fold-m2.positive-share, 1), a diagnostic that
would pass the limit. The negative folds are what make the net-total share exceed 40%:
the positive folds carry the net total, and the losing folds shrink the denominator.
`M1`'s
#pct(v1.fold-share, 1) is computed on the per-fold mean return; its registered net-Sharpe
gap is negative, so the concentration clause is vacuous on the primary metric and its
failure is the PSR/gap, not concentration. The 40% threshold is not a calibrated null:
a centered block-bootstrap of `M2`'s own difference series, conditioned on a positive net
total, has a median share of #(sourced.fold-share-null-median) and exceeds 40% in
#(sourced.fold-share-null-exceed) of draws; the observed share is at the
#(sourced.fold-share-null-percentile) of that null. The unconditional failure rate is higher,
because a draw with a negative net total fails the gate automatically. The gate is therefore
not evidence of concentration; it fails because the edge is small, which is what the gap gate
already says.

`M2` is worth a second look, because it is the case where a careless report would have found
a win. It leads the ranking, wins #v2.cost-won of the #n-cost-levels cost levels
and #v2.folds-won of the #n-folds folds, and clears the deflated-Sharpe gate. It still fails
the materiality gap and the probabilistic Sharpe gate. The concentration gate also fails
mechanically, but the null calibration above says that is the default under no edge, not
evidence of concentration. The cost, fold, turnover, drawdown and deflated-Sharpe gates are
satisfied; the gap and PSR gates are not. The conjunction applies its registered thresholds;
whether the concentration threshold is informative is a separate question, and the null
calibration says it is not.

Two readings are disclosed rather than buried. The protocol requires the advantage to hold
across folds but pins neither the metric nor the denominator. The registered reading uses net
Sharpe for fold wins, per-fold mean net excess return for the concentration clause, and the
net total over all folds for the denominator. The alternative denominator — the sum of the
positive folds only — gives #pct(fold-m2.positive-share, 1) for `M2`, below the
#pct(fold-limit, 0) limit; the concentration gate would then pass. Under the protocol's
explicit failure sentence the verdict is still FAILURE, because the PSR and gap gates fail
independently; only the pre-review PARTIAL rule would turn that into PARTIAL. The choice of
denominator therefore changes the concentration gate, not the verdict. The net-total reading
is used because the protocol says "total advantage" and a total includes negative folds.

#figure(
  table(
    columns: (1fr, auto, auto),
    align: (left, center, center),
    table.hline(stroke: 0.8pt),
    table.header([Gate], [#v1.id], [#v2.id]),
    table.hline(stroke: 0.4pt),
    ..(
      (
        (key: "psr", label: [PSR against the best baseline, above #fmt(psr-bar, 2)]),
        (key: "dsr", label: [Deflated-Sharpe p-value, below #fmt(dsr-bar, 2)]),
        (key: "gap", label: [Net Sharpe gap over the best baseline, at least #fmt(gap-bar, 2)]),
        (key: "turnover", label: [Turnover ratio, at most #fmt(turnover-limit, 2)]),
        (key: "drawdown", label: [Drawdown slack, at least #fmt(drawdown-min, 3)]),
        (key: "cost", label: [Cost levels won, at least #cost-required of #n-cost-levels]),
        (key: "folds", label: [Folds won, at least #folds-required of #n-folds]),
        (key: "share", label: [Largest fold share, at most #pct(fold-limit, 0)]),
      ).map(spec => (
        [#spec.label],
        pass-cell(v1.gates.at(spec.key)),
        pass-cell(v2.gates.at(spec.key)),
      )).flatten()
    ),
    table.hline(stroke: 0.4pt),
    [Passed], [#v1.passed of 8], [#v2.passed of 8],
    [Verdict], strong(v1.verdict), strong(v2.verdict),
    table.hline(stroke: 0.8pt),
  ),
  caption: [The registered conjunction. A candidate passes only if all eight gates pass.
    `M2` clears the deflated-Sharpe, turnover, drawdown, cost and fold gates; it fails the
    probabilistic Sharpe and materiality gates. The concentration gate fails mechanically,
    but the text shows that failure is the null's default, not evidence of concentration.],
) <tab-gates>

== The power of the registered gate
<sec-power>

The gate that decides significance is a *level* test: the candidate's probabilistic Sharpe
ratio against the baseline's *observed* Sharpe, above #fmt(psr-bar, 2). It does not use the
pairing. With #n-months months, crossing #fmt(psr-bar, 2) required an observed gap of
#fmt(paired.methods.M1.psr-required, 3) for `M1` and
#fmt(paired.methods.M2.psr-required, 3) for `M2`. Under an independence approximation its
80%-power minimum detectable effect was #fmt(paired.methods.M1.psr-mde, 2) and
#fmt(paired.methods.M2.psr-mde, 2), and at a true advantage of #fmt(gap-bar, 2) its simulated
power was #pct(paired.methods.M1.psr-power, 0) and #pct(paired.methods.M2.psr-power, 0).

That approximation is not the design's operating characteristic. The pair actually run is
almost the same portfolio, so the difference is much less noisy than either level; the same
observed gap is *less* likely to cross #fmt(psr-bar, 2). @sec-oc simulates the paired design
and puts the rule's success rate at the #fmt(gap-bar, 2) bar at #oc.bar-success of #oc.reps
draws, with an 80%-power target gap of #fmt(oc.mde80, 2). The qualitative conclusion — the
gate could not certify the bar the design was built around — survives; the 24% figure does
not. The correction makes the gate look worse, not better, which is the direction an
evaluation audit should be willing to go. In model-risk terms, this is a validation finding
about the rule's operating characteristics, not a performance finding about the strategy. It
is why the validation opinion withholds production approval even though the implementation is
certified.

The paired comparison is a different test. Because each treatment is almost identical to
the baseline, the difference is measured much more precisely: with
_rho_ = #fmt(paired.methods.M1.rho, 3) and #fmt(paired.methods.M2.rho, 3), the paired
80%-power MDE at the bar is #fmt(sourced.paired-mde-980, 2) at _rho_ = 0.98 and
#fmt(sourced.paired-mde-950, 2) at _rho_ = 0.95. On that test `M2` is
#fmt(paired.methods.M2.delta, 3) with a 90% interval
[#fmt(paired.methods.M2.ci-low, 3), #fmt(paired.methods.M2.ci-high, 3)] and `M1` is
#fmt(paired.methods.M1.delta, 3) [#fmt(paired.methods.M1.ci-low, 3),
#fmt(paired.methods.M1.ci-high, 3)]. These are post-hoc readings of the same exploratory
run, not a confirmatory test. They are reported because they answer the question the
registered gate could not.

Both statements belong to the verdict. The rule failed both treatments; the level gate
could not have detected the effect it was meant to detect; and the paired reading puts
`M2`'s 90% upper bound below the #fmt(gap-bar, 2) bar while the interval remains consistent
with a small positive effect or with zero. A reader who takes only the first sentence would
overstate the evidence; a reader who takes only the third would understate the gate's
failure.

== The benchmark, not the deflation, is the comparison constraint
<sec-benchmark>

Both treatments clear the deflated-Sharpe test against zero: p = #fmt(v1.dsr, 4)
and #fmt(v2.dsr, 4). Both fail the probabilistic Sharpe test against `B3`:
#fmt(v1.psr, 3) and #fmt(v2.psr, 3). Same return series, opposite
conclusions, and the only difference is what each statistic is measured against.

That is not a paradox. With exactly one registered comparison the family size is one, so the
selection-deflation term is inert; apart from the higher-moment adjustment, the deflated Sharpe
ratio and the probabilistic Sharpe ratio differ mainly in their reference point, zero in one
case and `B3` in the other. The machinery
the project specified to correct for multiple testing never fires, because with one test there
is nothing to correct. At a family size of seven — the number of constructions compared — the
values are #fmt(paired.methods.M1.dsr.n7, 4) and #fmt(paired.methods.M2.dsr.n7, 4); the
registered family size is one, and that difference is disclosed rather than resolved. What
remains binding is the benchmark — the one input to the test that
the analyst chooses, and the input for which, after the fact, there is always a flattering
value.

The deflated-Sharpe p-values answer "is this strategy's Sharpe greater than zero"; the
probabilistic Sharpe ratios answer "what is the probability that it exceeds the baseline".
The two questions have different answers. A reader who takes p = #fmt(min-dsr, 4) as evidence
of improvement has answered a question nobody asked. This is the sentence the project exists
to make difficult to skip. It is also the comparator-risk finding: the benchmark is the input
the analyst chooses, and a selected maximum is not a calibrated benchmark. The validation
treats that as a material residual risk, not a robustness footnote.

== The comparator is a sample property, not a stable object

The rule selects the best baseline mechanically, but the selection is an estimate. In this
sample `B3` leads `B5` by #fmt(comparator-sensitivity.margin, 4), with a 90% paired interval
[#fmt(comparator-sensitivity.low, 3), #fmt(comparator-sensitivity.high, 3)] and
P(lead > 0) = #fmt(comparator-sensitivity.p-positive, 3). The lead is a coin flip. The
comparator is therefore not a stable object that the run discovered; it is one draw from a
ranking whose top two are statistically tied.

@tab-comparator makes the consequence concrete. Against `B1`, `B2` and `B4` the point
estimates clear the #fmt(gap-bar, 2) bar, but the turnover gate fails (and, against `B4`,
the drawdown gate too): the treatments trade 4.5 to 6.3 times the baseline's turnover. Against `B3` and `B5` the probabilistic-Sharpe and
gap gates fail. The registered rule is evaluated against `B3`, so the published verdict is
`FAILURE`; but the *label* a reader would attach to a different comparator is not stable. The
PSR gate reaches #fmt(psr-bar, 2) only against `B4`, the weakest baseline
(#fmt(comparator-sensitivity.rows.filter(r => r.candidate == "M1" and r.baseline == "B4").first().psr, 3)
and #fmt(comparator-sensitivity.rows.filter(r => r.candidate == "M2" and r.baseline == "B4").first().psr, 3));
there the turnover and drawdown gates fail. Against the other four baselines the PSR gate does
not reach the bar. The failure is robust across comparators, but not because the same gate
always binds: the comparator decides which gate does. That is the part of the result that does
not depend on the comparator.

The table also exposes a reading of protocol §6.4. Its partial-success clause says "satisfying
1 and 2 but failing 3, or vice versa", while its failure sentence says failing 1 or 2 is
failure. The two overlap. The implementation used before this review resolved the overlap in
the candidate's favour: a candidate that failed significance and materiality but passed the
robustness gates was called PARTIAL. Under the explicit failure sentence it is FAILURE. Both
readings are shown, because the ambiguity is part of the evidence; the registered verdicts are
unchanged. The label is not a measurement, and this is what that sentence means in practice. In
validation terms, the comparator is a model input selected on the same data, and the table is
the evidence that the verdict label is not stable. The failure is robust; the binding gate is
not. That distinction belongs in the validation report, not in a footnote.

#figure(
  block[
    #set text(size: 8.6pt)
    #table(
      columns: (auto, auto, auto, auto, auto, 1.15fr, auto, auto),
      align: (left, left, right, right, right, left, center, center),
      inset: (x: 3.5pt, y: 2.6pt),
      table.hline(stroke: 0.8pt),
      table.header(
        [Cand.], [Base.], [PSR], [Gap], [Turn.], [Binding gates], [§6.4], [Legacy],
      ),
      table.hline(stroke: 0.4pt),
      ..comparator-sensitivity.rows.map(r => (
        [#r.candidate],
        [#r.baseline],
        [#fmt(r.psr, 3)],
        [#fmt(r.gap, 3)],
        [#fmt(r.turnover, 2)],
        [#if r.binding == "" { "—" } else { r.binding }],
        strong(r.protocol),
        [#r.legacy],
      )).flatten(),
      table.hline(stroke: 0.8pt),
    ),
  ],
  caption: [Every gate, for both candidates, against each of the five baselines, on the same
    months. `§6.4` follows the protocol's explicit failure sentence; `Legacy` is the
    implementation's pre-review reading, which awards PARTIAL whenever the robustness gates
    pass. `Turn.` is the turnover ratio against that baseline. The point estimates clear the
    bar against `B1`, `B2` and `B4`, but the turnover gate fails (and drawdown against `B4`);
    the PSR gate reaches #fmt(psr-bar, 2) only against `B4`. Exploratory and post-hoc.],
) <tab-comparator>

== What the rule does, not only what it concluded
<sec-oc>

A verdict is a number without an error rate unless the rule's operating characteristics are
measured. The rule here is a conjunction of eight gates, so its behaviour cannot be read off
one gate's power. I simulated the design actually run: the baseline is resampled by the
stationary block bootstrap; the candidate is the same baseline draw plus a resampled, centred
`M2 - B3` difference, shifted so that the population gap equals a target; the return-dependent
gates are recomputed on every draw. Turnover and drawdown are held at their observed pass
state, because they are properties of the weight path and both pass with a wide margin. The
simulation is conditional on this sample's joint distribution, and it is exploratory. The
curve is for `M2` against `B3`; `M1`'s required gap is
#fmt(paired.methods.M1.psr-required, 3), so its curve is not identical, though the same
level-gate mechanism applies.

@tab-oc reports the result. At a true gap of zero the rule returns SUCCESS in
#oc.null-success of #oc.reps draws and PARTIAL in #oc.null-partial of #oc.reps. At the
#fmt(gap-bar, 2) bar it returns SUCCESS in #oc.bar-success of #oc.reps draws. The
probabilistic-Sharpe gate passes in #oc.bar-psr-count of #oc.reps; the gap gate passes
#pct(oc.bar-gap, 1) of the time, the fold gate #pct(oc.bar-folds, 1), and the concentration
gate #pct(oc.bar-share, 1). The rule is not too permissive: its null size is zero in
#oc.reps draws. It is too demanding at the bar, and the gate that makes it so is the level
PSR. The rule's 80%-power target gap is #fmt(oc.mde80, 2), not #fmt(gap-bar, 2).

The registered PSR is a level test against the observed baseline Sharpe, fixed at
#fmt(oc.psr-benchmark, 4); it required an observed gap of about
#fmt(paired.methods.M2.psr-required, 3). The original note's analytic independence
approximation gave #pct(paired.methods.M2.psr-power-analytic, 0) power at
#fmt(gap-bar, 2); its separate simulation gave #pct(paired.methods.M2.psr-power, 0).
The paired simulation here gives #pct(oc.bar-psr, 1) for the PSR gate and
#oc.bar-success of #oc.reps for the full rule. All are far below 80%. An earlier version
of this audit resampled the baseline Sharpe as the benchmark; that simulated a
paired-benchmark PSR, not the registered level test, and its 0/4,000 result is withdrawn.
The low-power conclusion survives; its magnitude does not. The low power at
#fmt(gap-bar, 2) is stable across block lengths 3, 6 and 12 and three bootstrap seeds (500
draws each); the grid is in the companion sensitivity JSON. The correction does not rescue
the treatments; it strengthens the claim that the rule could not certify its own bar.

#figure(
  table(
    columns: (auto, auto, auto, auto, auto, auto, auto),
    align: (center,) * 7,
    inset: (x: 4pt, y: 2.8pt),
    table.hline(stroke: 0.8pt),
    table.header(
      [True gap], [PSR pass], [Gap pass], [Fold pass], [Share pass], [SUCCESS], [PARTIAL],
    ),
    table.hline(stroke: 0.4pt),
    ..oc.points.map(p => (
      [#fmt(p.target, 2)],
      [#pct(p.psr, 1)],
      [#pct(p.gap, 1)],
      [#pct(p.folds, 1)],
      [#pct(p.share, 1)],
      [#pct(p.success, 1)],
      [#pct(p.partial, 1)],
    )).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Operating characteristics of the registered rule for `M2` against `B3` under the paired design.
    #oc.reps paired stationary-bootstrap draws per target; the PSR benchmark is the observed
    `B3` Sharpe, fixed at #fmt(oc.psr-benchmark, 4); the DSR column is against zero and is not a
    comparison test; turnover and drawdown are held at their observed pass state; protocol §6.4
    is read against its explicit failure sentence. The rule's 80%-power target gap is
    #fmt(oc.mde80, 2). Exploratory and conditional on this sample's joint distribution.],
) <tab-oc>

== The new sample: country ETFs, 2005--2026

The first sample is one universe and one period. To examine whether the reading survives a
different cross-section, I specified a second sample in a protocol dated 2026-11-05:
#country.n-assets current-listed iShares MSCI country ETFs, 2005-07 to 2026-06,
#country.n-months months in #country.n-folds folds, the same seven methods, the same
#fmt(gap-bar, 2) bar, and the corrected paired significance gate. The cross-section is not a
random sample of countries: it is fourteen developed markets, including Hong Kong and
Singapore, plus Mexico, Malaysia, Korea and Taiwan — 18 in total — with no Brazil, China,
India, South Africa or Turkey.
It is a developed-market, single-issuer, coverage-selected list. The protocol file was
created before the snapshot, but its final content was written after the results and both
were committed together. The repository therefore cannot establish that the protocol was
frozen before execution, so the sample is reported as an external replication, not a
confirmatory test. The country run also predates the eligibility correction and uses the
original convention; a lag-1 diagnostic keeps `B1` as the best baseline and both treatments
below it, but the published tables are the original run. The result is reported regardless
of its direction. See `notes/audit_2026-11-08.md`. The methods, thresholds and bar were fixed on the first sample;
the country sample replicates the *result*, not an independent design search. A treatment
selected because it looked good in the first sample would not be validated by a second sample
that reuses the same selection.

@tab-country reports the net Sharpe. The best baseline is #country.best at
#fmt(c-b1.net, 4); `B3` is #fmt(c-b3.net, 4). `M2` is #fmt(c-m2.net, 4), below the best
baseline, and `M1` is #fmt(c-m1.net, 4).

#figure(
  table(
    columns: (auto, 1.0fr, 0.9fr, 0.9fr),
    align: (left, right, right, right),
    table.hline(stroke: 0.8pt),
    table.header([Method], [Net excess Sharpe], [Turnover], [Max drawdown]),
    table.hline(stroke: 0.4pt),
    ..country.rows.map(r => (
      id-cell(r),
      [#fmt(r.net, 4)],
      [#fmt(r.turnover, 2)],
      [#pct(r.drawdown, 1)],
    )).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [The country-ETF sample: #country.n-months months, #country.n-folds folds,
    #country.n-assets current-listed country ETFs. Net excess Sharpe at the #headline-bps bps
    headline cost. Protocol dated 2026-11-05; freeze not independently verified. The same
    methods, costs and constraints as the first sample.],
) <tab-country>

The paired comparison is negative for both treatments. `M1` is #fmt(c-d1.delta, 3)
[#fmt(c-d1.low, 3), #fmt(c-d1.high, 3)]; `M2` is #fmt(c-d2.delta, 3)
[#fmt(c-d2.low, 3), #fmt(c-d2.high, 3)]. Both 90% upper bounds are below
#fmt(gap-bar, 2). Because the sample is an external replication, not confirmatory, this is a
descriptive bound on the estimate, not a confirmatory exclusion of a material advantage. Both
won none of the #n-cost-levels cost levels; they won
#c-d1.folds-won and #c-d2.folds-won of #country.n-folds folds, below the
#c-d1.folds-required target; and both traded at about #fmt(c-d2.turnover-ratio, 1) times the
baseline's turnover. Both fail. @tab-country-gates reports the two candidates.

#figure(
  table(
    columns: (auto, 0.9fr, 1.5fr, 0.8fr, 0.8fr, 0.8fr, auto),
    align: (left, right, right, right, right, right, center),
    table.hline(stroke: 0.8pt),
    table.header([Candidate], [Paired delta], [90% interval], [Gap], [Turnover], [Cost levels], [Verdict]),
    table.hline(stroke: 0.4pt),
    ..country.decisions.map(d => (
      [#d.id],
      [#fmt(d.delta, 3)],
      [#ci(d.low, d.high)],
      [#fmt(d.gap, 3)],
      [#fmt(d.turnover-ratio, 2)],
      [#d.cost-won / #n-cost-levels],
      strong(d.verdict),
    )).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [The new sample's two candidate comparisons against the best baseline. The
    significance gate is the paired 5th percentile above zero, not the level PSR. Both
    candidates fail.],
) <tab-country-gates>

Both treatments are again below the selected baseline; this is consistent with no
established advantage, not evidence that the first sample's estimate was zero. The identity
of the best baseline changed, but not to a stable ranking: `B1` leads `B2` by
#fmt(country.comparator.margin, 4), with a 90% paired interval
[#fmt(country.comparator.low, 3), #fmt(country.comparator.high, 3)] and
P(lead > 0) = #fmt(country.comparator.p-positive, 3). The sample does not establish that equal
weight is reliably the best baseline. It establishes that the *selected* comparator moved, and
that a treatment can beat sample MVO and still lose to equal weight. What replicated is
comparator instability, not a stable ordering. The result is conditional on a current-listed,
developed-market country-ETF list, one period, one asset class, one cost model and a 30% cap;
it is an external replication, not a universal test.

Power is the other evaluation constraint. The comparator decides which baseline must be
beaten; the gate decides whether beating it could be certified. This run had a fragile
comparator margin, and its point estimates are negative; the paired gate is better powered
than the level PSR, so the failure here is not a power artefact. The verdict is still a
statement about the rule, not a measurement of either treatment (@sec-power). The title names
the comparator and the gate because those are the two margins the verdict turns on; it is not a
claim that the method is irrelevant.

== The cost sweep, and the turnover inversion

@tab-sweep reports the same metric at each of the #n-cost-levels cost levels. Across them the
advantage of `M2` over `B3` moves between #fmt(v2.sweep-low, 3) and
#fmt(v2.sweep-high, 3)\; the advantage of `M1` between
#fmt(v1.sweep-low, 3) and #fmt(v1.sweep-high, 3). The bar is
#fmt(gap-bar, 2) at every level. Sweeping costs does not make a null true, but a conclusion
that reversed between two adjacent cost levels would not be worth an interval, and this one
does not reverse.

The comparator is cost-dependent, however. At 20 and 50 bps the best baseline is not `B3` but
`B5`, because `B5` trades less. The rule holds the comparator fixed at the headline selection;
that is a reading of §6.3, not a theorem. Against the cost-specific best, `M1`'s gap is
#fmt(cost-specific.at(3).m1-gap, 3) at 20 bps and #fmt(cost-specific.at(4).m1-gap, 3) at
50 bps, so its cost-level wins fall from 2 of 5 to 0 of 5 (it fails the gate under either
reading); `M2` remains positive at #fmt(cost-specific.at(3).m2-gap, 3) and
#fmt(cost-specific.at(4).m2-gap, 3). Neither verdict changes, but the "cost levels won" column
is a statement about `B3`, not about the best baseline at every cost. The reader should not
mistake a fixed comparator for a cost-invariant one.

#figure(
  table(
    columns: (auto,) * (n-cost-levels + 1),
    align: (left,) + (center,) * n-cost-levels,
    table.hline(stroke: 0.8pt),
    table.header(table.cell(colspan: 1)[Method], ..cost-levels.map(c => [#c bps])),
    table.hline(stroke: 0.4pt),
    ..rows.map(r => (
      id-cell(r),
      ..r.sweep.map(v => [#fmt(v, 4)]),
    )).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Net excess Sharpe at each reported one-way cost level. The headline level is
    #headline-bps bps. Exploratory and non-confirmatory.],
) <tab-sweep>

The usual story for robust construction is that it wins by trading less. Here it inverts.
`B3` carries #fmt(b3.turnover, 2) annualised turnover and
still leads on net excess Sharpe at the headline cost, while `B5`, the turnover-penalised
baseline, cuts turnover to #fmt(b5.turnover, 2) and lands
below `B3`. `M2` carries slightly more turnover than the baseline; `M1` carries less. In this sample,
turnover penalisation bought a real reduction in trading and did not buy an improvement in net
Sharpe, while the highest-turnover construction was the best performer. That is a legitimate
outcome, and it is the kind of thing a single headline number would have hidden.

== A diagnostic hypothesis, labelled as one

Eighteen assets are not eighteen bets. On the frozen window the effective number of
independent directions is #fmt(sourced.n-part, 2) by participation ratio and
#fmt(sourced.n-ent, 2) by entropy — far below #n-assets. The near-singularity is structural
rather than a short-sample artefact: for an independent panel of this shape the
Marchenko--Pastur band would be [#fmt(sourced.mp-low, 3), #fmt(sourced.mp-high, 3)], and
#fmt(sourced.mp-below, 0) of the #n-assets eigenvalues fall below the lower edge, the smallest at
#fmt(sourced.smallest-eig, 4), about #fmt(sourced.edge-ratio, 0) times below it [8].

If that is the right reading, shrinkage has little independent noise to bite on, and the
uniform 30% cap is doing more regularisation than the estimator is. That would explain why
`M1` lands on `B3`, and why `M2` — the only treatment that changes the mean rather than the
covariance — is the only one that moves the point estimate at all.

It is a hypothesis, and it is labelled as one. The cap sweep that tests it, across four
values of the cap, was registered and has since been run (2026-11-04): it does not support
the shrinkage version. `M1`'s difference from `B3` remains small and statistically
indistinguishable from zero as the cap loosens; the point estimate at the 40% cap is
#fmt(m1-40.delta, 3) but its interval includes zero and it is far below the
#fmt(gap-bar, 2) bar. The cap does bind the
Black--Litterman treatment, whose advantage grows with the cap. At the loosest cap, no cap at
all, its advantage is #fmt(m2-loose.delta, 3) with a 90% interval
[#fmt(m2-loose.low, 3), #fmt(m2-loose.high, 3)]. That interval excludes zero and straddles the
#fmt(gap-bar, 2) bar: the sub-bar effect is distinguishable from zero and not distinguishable
from the bar. "Does not rescue" means *not material*, not "no effect". One arm - the
turnover-penalised method at the two looser caps - could not be certified at the frozen
tolerance and is reported as incomplete rather than tolerated. The test is reported in the
repository note, not as a result of this paper.

// ---------------------------------------------------------------------------
// 5
// ---------------------------------------------------------------------------

= The defences that did not do their job
<sec-failed>

Four defences were built before the result was read, following the backtesting protocol of
Arnott, Harvey and Markowitz [9]. Freeze the metric, thresholds and decision
rule before looking, so the comparator cannot be chosen after the answer is known. Prove the
absence of leakage mechanically, with a test suite rather than a code review — including one
test recorded as vacuous rather than passed. Certify the numerics: every optimizer rebalance
is accepted by its own certificate — a primal KKT residual for the #n-solves convex QP solves,
an ERC residual for the #n-months risk-parity constructions, and arithmetic for equal weight.
Across the #n-rebalances method-rebalances: zero rejections, and a worst KKT residual of
#sourced.kkt-worst against a #sourced.kkt-bar bar. And require significance,
materiality and robustness together rather than any one of them.

These four are **validation controls**, not performance commentary. The first controls
blindness, the second controls leakage, the third controls numerical correctness, and the
fourth controls the decision rule itself. A failure in any one is a model-risk event, and the
validation report records it as a finding rather than a lesson.

Two of the four held as designed: the numerics, and the conjunction as a rule — though the
rule's power at the bar is the separate failure in @sec-oc. The first
failed, and it failed for the most ordinary of reasons: the reporting layer had to be
validated before any result could be read, and the only configuration that could validate it
was the frozen one — which was the registered one.

State that precisely, because the difference between an accident and a design failure matters.
The registration required that the confirmatory test be executed blind: the analyst must not
know the answer when the test runs. Validating the generator required re-running the harness on
the frozen configuration and reading its table. The frozen configuration is the confirmatory
configuration. So the answer was on screen, in a file being diffed, before the test ran.
Nothing was edited; no threshold moved; the rules that ran were the ones written down. The
blindness was gone.

The consequence is not cosmetic. A test that was not blind is not a confirmatory test, and
blindness cannot be restored to a sample whose answer has been seen. The run is therefore
exploratory and non-confirmatory, and the hypotheses are *untested, not falsified* — a
distinction the project's claims policy fixes in advance, precisely so that a result like this
one cannot later be relabelled into support. The registered rule's verdict stands as an output
of the rule, and is not evidence about H2.1 or H2.2 in either direction.

What survives is the design, the numbers and the disclosure. What does not survive is any
claim that either hypothesis has been tested. A confirmatory statement would need a sample that
does not yet exist, registered before it does.

== The second defence missed a live look-ahead

The leakage defence is the second failure, and it is the more instructive one because the suite
passed. It tested the data layer's truncation — that a price after the cutoff cannot enter an
estimator — and it included a survivorship test recorded as vacuous rather than passed. It did
not test the harness's *eligibility timestamp*. The harness formed month-_t_ weights from data
through _t_ − 1 but called `eligible(t)`, and eligibility used month-_t_ price and trailing
three-month volume. The look-ahead was live, not hypothetical: `RWX` crossed the liquidity
floor seven times, and the harness traded it in and out using the crossing month's volume
rather than the prior month's. An independent review found it. The corrected run reads the
filters at _t_ − 1, moves the `M2` gap by less than 0.001, and leaves every verdict unchanged;
it is the run reported here.

The lesson is not that the suite was useless. It caught the data-layer defects it was built to
catch. The lesson is that a mechanical defence is only as good as the question it asks: the
suite proved the estimator could not see the future, while the harness chose the universe with
it. Coverage is not the same as validity, and an independent review is not a substitute for a
test only when the test already exists. The eligibility regression that would have caught this
now exists (`tests/test_leakage_suite.py`); it was written after the hole, which is the honest
sequence and the one the paper records.

// ---------------------------------------------------------------------------
// 6
// ---------------------------------------------------------------------------

= Reproduction: what a check can prove

The numbers in this paper are checkable in two senses, and the difference matters. The repository
ships the code, the frozen configuration, and both published tables, so every quantity can be
inspected and re-derived from the tables. The input panel itself -- a Yahoo/FRED snapshot -- is
*not* redistributed: the upstream terms prohibit it. A reader who independently has that data can
run the verifier, which recomputes both tables and compares them. That instrument makes a stronger
claim than "the code runs": it compares. The claim it made first was too strong, and the check
itself falsified it twice.

== Two failures

The original claim was exact equality — the same bytes and the same code produce the same
table, on any machine. The first run of the comparison found one column, an autocorrelation,
differing by #sourced.blas-diff: three units in the last place. The cause was not the
arithmetic but the kernel. The correlation went through a BLAS routine whose implementation is
selected at run time from the CPU's feature set, so the same expression rounded differently on
a different CPU. The fix was to compute that column with exactly-rounded summation, so that
every rounding step is defined by IEEE-754 rather than chosen by a kernel.

The second run failed harder: thirteen of the eighteen columns moved, the worst by
#sourced.worst-diff. That one is not a defect and cannot be fixed the same way. The covariance
is a matrix product evaluated by a runtime-chosen kernel, and a quadratic program is solved
only to its tolerance — a perturbation of one part in 1e-16 in the input reappears in the
weights at about 1e-12. Asking a solver's output to be bit-for-bit equal across machines
asks for a property the artefact never had.

== The split

The response was not to widen the tolerance until the check passed. It was to notice that the
claim had been about two different kinds of object. Decisions are discrete: which methods ran,
how many rebalances and folds, the headline cost level, the ranking, the selected baseline, the
eight gates and the verdict. Measurements are continuous: the metrics and the statistics the
verdict was computed from. The first set is compared exactly, and any difference fails the
build. The second is compared within #sourced.tolerance, and the difference actually observed
is printed on every run rather than the bound being quoted. The bound is roughly two hundred
times the worst cross-machine difference measured, and five orders of magnitude below the
precision at which these numbers are reported.

That split is this section's methodological claim, and it generalises beyond this project: a
reproduction claim should be stated separately for the objects that cannot wobble and the
objects that can. "It reproduces" is not one claim. It is also an operational-risk control: a
claim that cannot be checked is a model-risk exposure, and a claim that is stronger than its
check is a validation defect.

== A check that can be seen refusing

A check that has never failed is untested. This one has failed twice on real data, and the
repository also ships a demonstration that tampers with in-memory copies of the published
tables to show the refusal working: a measurement moved by 0.01 is refused and the column
named; a verdict flipped from `FAILURE` to `SUCCESS`, with every statistic untouched, is
refused with `VERDICT differs`; and a difference of 1e-12, the scale a different machine
produces, is absorbed, because a check that fails on platform noise is useless. The first two
are the behaviour that matters and the third is what makes the check usable.

One limit remains, and it is worth stating rather than leaving to be found. No real run has
ever disagreed with the published verdict, so the verdict-refusal path is demonstrated
synthetically and not on a genuine disagreement.

// ---------------------------------------------------------------------------
// 7
// ---------------------------------------------------------------------------

= Limitations and what would change the verdict
<sec-limits>

*The sample.* One universe of #n-assets funds, one period of #n-months out-of-sample months in
#n-folds folds, one asset-class family. The design can separate a net excess Sharpe difference
of roughly #fmt(sourced.paired-mde-980, 2) to #fmt(sourced.paired-mde-950, 2) between these
highly correlated strategies, and it is silent about smaller effects. The null is therefore
"no effect at or above the bar", not "no effect". A true improvement of half the bar would not
have been detected here and must not be reported as though it had been. The backtest is one
path through one period, not a forecast of the next one.

*The second sample.* The country-ETF sample is current-listed, one asset class and one period;
the same survivorship limitation applies, and the data are still Yahoo's revised history. It is
an external replication, not a universal test; the repository does not
independently establish that its protocol was frozen before execution. It is reported because
it failed as well as because it ran.

*The comparator.* The rule compares against the best baseline, identified mechanically after
the run. The definition is fixed and the identity is not, which is weaker than naming the
comparator in the registration. In this sample `B3` leads `B5` by
#fmt(comparator-sensitivity.margin, 4), with a 90% paired interval
[#fmt(comparator-sensitivity.low, 3), #fmt(comparator-sensitivity.high, 3)]. The lead is a
coin flip; the comparator is not a stable object. @tab-comparator reports every gate against
all five baselines. The protocol also names equal weight as the primary benchmark for
practical value. Against equal weight the point estimates are larger — `M2` +0.306 and `M1`
+0.238 — and exceed the 0.20 bar, but the pairs trade 5.5 and 4.9 times `B1`'s turnover, so
the 2x turnover gate fails. The comparator changes which gate binds; it does not produce a
success under the registered conjunction. Against four of the five baselines the
significance gate fails; against `B4` it passes and the turnover and drawdown gates fail.
The label is comparator-dependent; the failure is not.

A natural alternative is a max-test over the five baselines — White's Reality Check or
Hansen's superior-predictive-ability test — which would account for the selection directly
[10, 11]. The registered rule does not use one: it compares against the selected maximum and
reports the selection margin. That is a design limitation, not a correction, and a future
registration that allows the comparator to be chosen from a set should pre-specify the
max-test rather than the selected maximum.

*Eligibility.* Universe membership is tested at month _t_, but the history, liquidity and
price filters are read at _t_ − 1. The corrected run is the one reported here; the
pre-correction run is retained in `docs/published-run/` as the audit record. The correction
moves the `M2` gap by roughly 0.0003 and leaves every verdict unchanged.

*The concentration gate.* The 40% share threshold is a convention, not a calibrated null.
Under a centered block-bootstrap of `M2`'s own difference series, conditioned on a positive
net total, the share has median #(sourced.fold-share-null-median) and exceeds 40% in
#(sourced.fold-share-null-exceed) of draws; the observed share is at the
#(sourced.fold-share-null-percentile). The unconditional failure rate is higher because a
negative total fails automatically. The registered denominator is the net total over all
folds, including negative folds (F25); the positive-only share is reported as a diagnostic.
The fold table shows #(fold-m2.positive) positive and #(fold-m2.negative) negative folds, so
the result is not unanimous, and the gate is sensitive to the denominator. Its failure is not
evidence of concentration, and it does not decide the verdict: the PSR and gap gates fail
independently.

*The cost model.* A flat one-way cost with no market impact, capacity, taxes or regime
dependence. Costs cannot reach the optimiser: each rebalance is solved once and every cost
level is derived from that single turnover series, so a cost level cannot influence the weights
it prices. A capacity-constrained version would likely penalise the two high-turnover
treatments, which would make the null stronger rather than weaker — but that is an argument,
not a measurement.

*The verdict taxonomy.* Protocol §6.4's partial-success clause ("satisfying 1 and 2 but
failing 3, or vice versa") overlaps its failure sentence ("failing 1 or 2"). The
implementation used before this review resolved the overlap in the candidate's favour, so a
candidate that failed significance and materiality but passed the robustness gates was called
PARTIAL. The explicit failure sentence makes it FAILURE. The registered verdict is unchanged;
the label is not reliable without the reading. @tab-comparator reports both readings.

*The reading.* One clause of the rule is not pinned to a metric: fold wins use net Sharpe,
the concentration clause uses per-fold mean net return, and the denominator is the net total.
The positive-only denominator would pass the concentration gate, but it would not change the
protocol verdict, because the PSR and gap gates fail independently. The alternative is
reported rather than buried; it changes a gate, not the conclusion.

*The status.* No confirmatory test exists, so nothing here is evidence for or against H2.1 or
H2.2. This is the binding limitation: the other limitations qualify a null, and this one says
the null is not a test.

*The validation.* The validation is a self-validation: the validator is the model owner, and
no independent sign-off is recorded. The model is Tier 2 and conditionally validated for
research use; production approval is withheld. The monitoring plan is specified but not
exercised. These are model-risk limitations, not performance limitations: a better backtest
cannot repair them.

What would change the verdict: a confirmatory replication on a sample that was not used to
derive the correction, registered before the data exist, with the same rule and the same bar;
a wider universe; a cost model with impact; a completed independent validation; and a decision
rule with demonstrated power at its materiality bar. The country-ETF sample is an external
replication; it did not change the treatment conclusion. The cap sweep has been run and is reported above: it does not rescue
shrinkage, and the mean treatment's cap-conditional gain remains below the bar. An effect at or above the
bar, with an interval that excludes the baseline, would also do it — and would be the outcome
the design was built to detect.

// ---------------------------------------------------------------------------
// 8
// ---------------------------------------------------------------------------

= Conclusion: a validation opinion, not a strategy verdict

The object of this paper is the decision procedure, not the portfolio. The portfolio
comparison is the instrument that makes the procedure concrete; the result is a validation
opinion. The implementation passes its certificate, the leakage tests, and the reproduction
split. The decision rule does not: it is far below 80% power at its own materiality bar, its
comparator is selected on the same data and is unstable, and the confirmatory slot is empty.
The model is therefore conditionally validated for research use and not approved for production.

That opinion is the contribution to model-risk practice. It shows a validation that separates
engineering correctness from decision reliability, measures a rule's operating characteristics
instead of assuming them, reports a comparator's instability instead of choosing a benchmark by
hand, and states a reproduction claim at the strength its check actually has. It also shows the
limit of a self-validation: independence is a missing control, not a rhetorical hedge.

The empirical result is a null, but the validation result is not "nothing happened." The gate
could not see the effect it was built for; the comparator was a sample property; the
reproduction claim was wrong twice. Those are model-risk findings, and they are why the paper
is about the decision behind the ranking.

// ---------------------------------------------------------------------------
// 9
// ---------------------------------------------------------------------------

= Reproducing this paper

Every number in @tab-results, @tab-sweep, @tab-gates, @tab-comparator and @tab-oc, and in
@fig-intervals, is read from `docs/published-run-lagged/` (the tables and the two audit
JSONs) by `scripts/build_paper.py`. The
paper's source contains no typed table measurement, and a test checks that by searching it for
the values in the tables. The pre-correction run is retained in `docs/published-run/` as the
audit record. A reader who independently holds the snapshot archive can check the tables end
to end:

```bash
python scripts/verify_release.py \
    --archive <path to your snapshot archive> \
    --run docs/published-run-lagged \
    --eligibility-lag 1
```

The archive is not distributed: the Yahoo and FRED terms do not permit redistribution, so the
comparison cannot be run from this repository alone. The snapshot's identity and the reason are
recorded in `docs/data_licenses.md`. The verifier exits zero on `EXACT` or `WITHIN`
#sourced.tolerance, and non-zero on any difference in a decision, including the verdict. To
regenerate this document:

```bash
python scripts/build_paper.py
```

If the verifier reports anything other than those two outcomes, that is the interesting result.

#heading(numbering: none)[References]

#set text(size: 9pt)
#set enum(numbering: n => "[" + str(n) + "]")
#set par(hanging-indent: 1.4em)

+ Michaud, R. O. (1989). The Markowitz optimization enigma: is "optimized" optimal?
  _Financial Analysts Journal_, 45(1), 31--42.

+ DeMiguel, V., Garlappi, L., and Uppal, R. (2009). Optimal versus naive diversification: how
  inefficient is the 1/N portfolio strategy? _Review of Financial Studies_, 22(5),
  1915--1953.

+ Ledoit, O., and Wolf, M. (2004). Honey, I shrunk the sample covariance matrix.
  _Journal of Portfolio Management_, 30(4), 110--119.

+ Black, F., and Litterman, R. (1992). Global portfolio optimization. _Financial Analysts
  Journal_, 48(5), 28--43.

+ Bailey, D. H., and López de Prado, M. (2012). The Sharpe ratio efficient frontier.
  _Journal of Risk_, 15(2), 3--44.

+ Bailey, D. H., and López de Prado, M. (2014). The deflated Sharpe ratio: correcting for
  selection bias, backtest overfitting, and non-normality. _Journal of Portfolio Management_,
  40(5), 94--107.

+ Politis, D. N., and Romano, J. P. (1994). The stationary bootstrap. _Journal of the American
  Statistical Association_, 89(428), 1303--1313.

+ Marchenko, V. A., and Pastur, L. A. (1967). Distribution of eigenvalues for some sets of
  random matrices. _Mathematics of the USSR-Sbornik_, 1(4), 457--483.

+ Arnott, R., Harvey, C. R., and Markowitz, H. (2019). A backtesting protocol in the era of
  machine learning. _Journal of Financial Data Science_, 1(1), 64--74.

+ White, H. (2000). A reality check for data snooping. _Econometrica_, 68(5), 1097--1126.

+ Hansen, P. R. (2005). A test for superior predictive ability. _Journal of Business and
  Economic Statistics_, 23(4), 365--380.

+ Board of Governors of the Federal Reserve System and Office of the Comptroller of the
  Currency (2011). _Supervisory Guidance on Model Risk Management_. SR Letter 11-7 / OCC
  Bulletin 2011-12.

+ Prudential Regulation Authority (2023). _Model Risk Management Principles for Banks_.
  Supervisory Statement SS1/23. Effective 2024.

+ National Institute of Standards and Technology (2023). _Artificial Intelligence Risk
  Management Framework (AI RMF 1.0)_. NIST AI 100-1.

#pagebreak()
#heading(numbering: none)[Appendix A. Claim ledger]
<app-claims>

#set par(justify: false, leading: 0.55em)
#set text(size: 9pt)

The table states the strongest reading the evidence supports, not the most favourable one.
It is meant to be read before the abstract. `Measured` means computed on this sample and
internally verified; `Decision` means the output of a frozen rule, not a hypothesis test;
`Post-hoc` means computed after the result was seen; `Not claimed` means outside the
paper's scope. `Validation opinion` means the output of the model-risk rating rule, not a
hypothesis test; `self-validation` means the validator is the model owner.

#figure(
  block[
    #set text(size: 8.4pt)
    #table(
      columns: (1.25fr, 0.8fr, 2.6fr),
      align: (left, left, left),
      inset: (x: 4pt, y: 4pt),
      stroke: none,
      table.hline(stroke: 0.8pt),
      table.header([*Claim*], [*Status*], [*Evidence; what would change it*]),
      table.hline(stroke: 0.4pt),
      [Both treatments fail the eight-gate rule in this sample.],
        [Decision, not measurement],
        [`M1` #v1.passed of 8, `M2` #v2.passed of 8; PSR #fmt(v1.psr, 3) and
         #fmt(v2.psr, 3) against #fmt(psr-bar, 2); gaps #fmt(v1.gap, 3) and
         #fmt(v2.gap, 3) against #fmt(gap-bar, 2). The concentration gate uses the net
         total over all folds; the positive-only share is
         #pct(fold-m2.positive-share, 1), which passes that gate but does not change the
         verdict, because the PSR and gap gates fail independently. The run reported here
         reads eligibility filters at _t_ − 1; the pre-correction run is retained as the audit
         record.
         #linebreak()
         *Changes if:* a different registered rule, denominator, or sample. The verdict is
         the rule's output, not a test of H2.1/H2.2.],
      [The registered level gate is far below 80% power at the #fmt(gap-bar, 2) bar it
       was built around.],
        [Post-hoc, conditional on this sample],
        [Required observed gap #fmt(paired.methods.M1.psr-required, 3) and
         #fmt(paired.methods.M2.psr-required, 3). The original note's analytic
         independence approximation gave 80% MDE #fmt(paired.methods.M1.psr-mde, 2) and
         #fmt(paired.methods.M2.psr-mde, 2), and power #pct(paired.methods.M1.psr-power-analytic, 0)
         and #pct(paired.methods.M2.psr-power-analytic, 0); its separate simulated gate
         power was #pct(paired.methods.M1.psr-power, 0) and
         #pct(paired.methods.M2.psr-power, 0). Under the paired design with the benchmark
         fixed at the observed `B3` Sharpe, the full rule returns SUCCESS in
         #oc.bar-success of #oc.reps draws at the bar for `M2`, the PSR gate passes
         #pct(oc.bar-psr, 1), and 80% power needs #fmt(oc.mde80, 2). An earlier
         0/4,000 result used a resampled benchmark and is withdrawn. #linebreak()
         *Changes if:* a different test, a longer sample, or a lower bar.],
      [A post-hoc paired reading puts the leading treatment near, but below, the bar.],
        [Post-hoc, exploratory],
        [`M2` #fmt(paired.methods.M2.delta, 3)
         [#fmt(paired.methods.M2.ci-low, 3), #fmt(paired.methods.M2.ci-high, 3)];
         `M1` #fmt(paired.methods.M1.delta, 3)
         [#fmt(paired.methods.M1.ci-low, 3), #fmt(paired.methods.M1.ci-high, 3)];
         _rho_ = #fmt(paired.methods.M2.rho, 3). #linebreak()
         *Changes if:* a confirmatory sample. The run is not blind, so this reading cannot
         become one.],
      [The comparator determines which gate binds, not whether the rule succeeds.],
        [Supported here, not general],
        [DSR #fmt(v1.dsr, 4) and #fmt(v2.dsr, 4) against zero; PSR #fmt(v1.psr, 3) and
         #fmt(v2.psr, 3) against `B3`; the `B3`--`B5` margin is
         #fmt(comparator-sensitivity.margin, 4)
         [#fmt(comparator-sensitivity.low, 3), #fmt(comparator-sensitivity.high, 3)].
         Against `B1`, `B2` and `B4` the point estimates clear the bar, but the pairs trade
         4.5x to 6.3x the baseline's turnover and the 2x gate fails; the PSR gate reaches
         #fmt(psr-bar, 2) only against the weakest baseline, `B4`, where turnover and
         drawdown fail. #linebreak()
         *Changes if:* a different comparator or turnover model. This is not a
         decomposition or a universal law.],
      [The verdict *label* depends on a §6.4 ambiguity and on the comparator; the *failure*
       does not.],
        [Decision, post-hoc],
        [Protocol §6.4 says partial success is 1 and 2 but not 3, and separately says
         failing 1 or 2 is failure. The pre-review implementation called a robust but
         insignificant, immaterial candidate PARTIAL; the explicit failure sentence calls it
         FAILURE. Against four baselines significance fails; against `B4` it passes and
         materiality fails. Both readings are in @tab-comparator; the registered verdict is
         unchanged.
         #linebreak()
         *Changes if:* the protocol is amended. That is a governance act, not a reading.],
      [The country sample does not replicate the treatment advantage.],
        [External sample, not confirmatory],
        [`B1` is the selected baseline; the lead over `B2` is
         #fmt(country.comparator.margin, 4)
         [#fmt(country.comparator.low, 3), #fmt(country.comparator.high, 3)], so the ranking
         is not stable. Both treatments have negative paired deltas and fail the paired gate.
         #linebreak()
         *Changes if:* a different country set, period or cost model. The protocol freeze
         is not independently established.],
      [The reproduction protocol separates decisions from measurements and has refused
       real differences.],
        [Measured],
        [Verifier `EXACT`; #n-methods methods and #n-assets columns; two real failures
         (BLAS and solver); a synthetic refusal demonstration. #linebreak()
         *Changes if:* a genuine verdict disagreement appears. That path is demonstrated,
         not encountered.],
      [The model is conditionally validated for research use; not approved for production.],
        [Validation opinion, self-validation],
        [The implementation is certified (zero rejections; worst KKT residual
         #sourced.kkt-worst against #sourced.kkt-bar), but the rule returns SUCCESS in
         #oc.bar-success of #oc.reps paired draws at the #fmt(gap-bar, 2) bar; the comparator
         margin is #fmt(comparator-sensitivity.margin, 4)
         [#fmt(comparator-sensitivity.low, 3), #fmt(comparator-sensitivity.high, 3)]; no
         confirmatory test exists; no independent sign-off is recorded. #linebreak()
         *Changes if:* an independent validation, a powered gate at the bar, and a new blind
         sample.],
      [A tradable alpha, or a general claim that robust methods do not work.],
        [Not claimed],
        [One universe, one period, flat costs, no live system, no capacity model.
         #linebreak()
         *Changes if:* a deployment study and a confirmatory out-of-sample test.],
      table.hline(stroke: 0.8pt),
    ),
  ],
  caption: [Claim ledger. The status vocabulary is defined above.],
) <tab-claims>
