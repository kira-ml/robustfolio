"""Render an audit as a Markdown memo.

The memo is deliberately plain. It must carry the parameters that decide the
verdict — the annualization basis, the null under each gate, and the hash of the
input — so a reader can tell a real pass from a default.

The red team's point is the design rule here: a memo that cannot reveal which
basis produced its conclusion is a screenshot, not an audit.
"""

from __future__ import annotations

from .audit import AuditResult


def render_markdown(
    result: AuditResult,
    *,
    title: str = "Backtest audit",
    notes: str | None = None,
    source_hash: str | None = None,
    generated_at: str | None = None,
) -> str:
    lines = [
        f"# {title}",
        "",
        "## Measurements",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Observations | {result.n} |",
        f"| Periods per year | {result.periods_per_year} |",
        f"| Annualized Sharpe | {result.annualized_sharpe:.3f} |",
        f"| Max drawdown ({result.tail_basis}) | {result.max_drawdown:.1%} |",
        f"| CVaR 5% ({result.tail_basis}) | {result.cvar_95:.2%} |",
        f"| PSR vs benchmark SR {result.benchmark_annualized:.2f} | {result.psr_vs_benchmark:.3f} |",
        f"| DSR p-value (family size {result.family_size}) | {result.dsr_pvalue:.3f} |",
        "",
        "## Reading",
        "",
    ]

    if not result.evaluable:
        lines.append(f"- **Cannot evaluate:** {result.reason}. No gate is interpreted.")
    else:
        psr_pass = result.psr_vs_benchmark > 0.95
        dsr_pass = result.dsr_pvalue < 0.05
        lines += [
            f"- PSR gate (> 0.95): **{'pass' if psr_pass else 'fail'}**. "
            f"Null: Sharpe equals the benchmark, {result.benchmark_annualized:.2f} annualized.",
            f"- DSR gate (< 0.05): **{'pass' if dsr_pass else 'fail'}**. "
            f"Null: Sharpe equals zero after {result.family_size} declared trials"
            + (" (family size one: no deflation is applied)." if result.family_size == 1 else "."),
        ]

    lines += [
        f"- Tail metrics are computed on the **{result.tail_basis}**; do not compare "
        "them with a figure computed on the other basis.",
        "- This is an audit of the supplied series, not a forecast and not a "
        "validation of the strategy's economic rationale.",
    ]

    if notes:
        lines += ["", "## Notes", "", notes.strip()]

    if source_hash or generated_at:
        lines += ["", "## Provenance", ""]
        if source_hash:
            lines.append(f"- Input SHA-256: `{source_hash}`")
        if generated_at:
            lines.append(f"- Generated: {generated_at}")

    return "\n".join(lines) + "\n"
