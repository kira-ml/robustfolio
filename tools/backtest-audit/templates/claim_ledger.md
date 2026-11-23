# Claim ledger template

Every public number gets a row. The purpose is to make overclaiming visible
*before* a reviewer finds it.

## Status vocabulary

| Status | Meaning |
|---|---|
| **Measured** | Computed on this sample and verified against a committed artifact |
| **Pre-specified** | The rule was fixed before the result was seen |
| **Decision** | A choice or a stop, not a measurement |
| **Post-hoc** | Computed after the result was seen |
| **Not claimed** | Outside the scope of this work |

## Ledger

| # | Claim | Status | Evidence (artifact, figure, table) | What would change it |
|---|---|---|---|---|
| 1 |  |  |  |  |
| 2 |  |  |  |  |
| 3 |  |  |  |  |

## Rules

1. A claim with no committed artifact is **Not claimed**, not "measured".
2. A rule chosen after seeing the result is **Post-hoc**, whatever it is called
   in the prose.
3. A negative result is a claim like any other: state what was ruled out, at
   what power, under what assumptions.
4. If two rows disagree, the ledger wins over the prose until one is corrected.
