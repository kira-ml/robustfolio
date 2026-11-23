"""Render an audit as a Markdown memo.

The memo is deliberately plain: a model-risk reader should be able to paste it
into a document and see every number that drove the conclusion, including the
ones that argue against the result.
"""

from __future__ import annotations

from .audit import AuditResult


def render_markdown(
    result: AuditResult,
    *,
    title: str = "Backtest audit",
    notes: str | None = None,
) -> str:
    survives_psr = result.psr_vs_benchmark > 0.95
    survives_dsr = result.dsr_pvalue < 0.05

    lines = [
        f"# {title}",
        "",
        "## Measurements",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Observations | {result.n} |",
        f"| Annualized Sharpe | {result.annualized_sharpe:.3f} |",
        f"| Max drawdown ({result.tail_basis}) | {result.max_drawdown:.1%} |",
        f"| CVaR 5% ({result.tail_basis}) | {result.cvar_95:.2%} |",
        f"| PSR vs benchmark SR {result.benchmark_annualized:.2f} | {result.psr_vs_benchmark:.3f} |",
        f"| DSR p-value (family size {result.family_size}) | {result.dsr_pvalue:.3f} |",
        "",
        "## Reading",
        "",
        f"- PSR gate (> 0.95): **{'pass' if survives_psr else 'fail'}**.",
        f"- DSR gate (< 0.05): **{'pass' if survives_dsr else 'fail'}**.",
        f"- Tail metrics are computed on the **{result.tail_basis}**; do not compare "
        "them with a figure computed on the other basis.",
        "- This is an audit of the supplied series, not a forecast and not a "
        "validation of the strategy's economic rationale.",
    ]

    if notes:
        lines += ["", "## Notes", "", notes.strip()]

    return "\n".join(lines) + "\n"
