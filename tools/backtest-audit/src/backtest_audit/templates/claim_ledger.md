# Claim ledger template

Every public number gets a row. The purpose is to make overclaiming visible
*before* a reviewer finds it.

## Status vocabulary

| Status | Meaning |
|---|---|
| **Measured** | Computed on this sample and verified against a committed artifact |
| **Pre-specified** | The rule was fixed before the result was seen, and a timestamped artifact proves it |
| **Decision** | A choice or a stop, not a measurement |
| **Post-hoc** | Computed after the result was seen |
| **Inconclusive** | The test ran but could not separate the claim from the null: underpowered, or the interval spans the bar |
| **Unverifiable** | No committed artifact supports the number |
| **Not claimed** | Outside the scope of this work |

## Ledger

| # | Claim | Status | Evidence (artifact, figure, table) | What would change it |
|---|---|---|---|---|
| 1 |  |  |  |  |
| 2 |  |  |  |  |
| 3 |  |  |  |  |

## Rules

1. A claim with no committed artifact is **Unverifiable**, not "measured" and
   not "not claimed".
2. **Pre-specified** requires a timestamped artifact — a commit, DOI, or
   registration — dated before the result. Without one, the status is
   **Post-hoc**.
3. A rule chosen after seeing the result is **Post-hoc**, whatever the prose
   calls it.
4. A test that ran but could not separate the claim from the null is
   **Inconclusive**, not a negative result.
5. A negative result is a claim like any other: state what was ruled out, at
   what power, under what assumptions.
6. If two rows disagree, the ledger wins over the prose until one is corrected.
