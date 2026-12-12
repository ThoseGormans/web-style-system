# Web Style System development status

Base commit `d50705c` on `develop`. The owner requested this branch directly.
All examples use fictional data. Owner acceptance remains pending.

## 1. Audit coverage and finding links | Tested

- `skills/web-style-system/scripts/page-audit.mjs` rejects duplicate dimensions and missing links between findings and checks.
- The new `summary` command validates the input before reporting counts. Partial checks remain open. Exclusions appear separately.
- `tests/page_audit.test.mjs` covers duplicate dimensions, multiple roles, different states, missing links and scope totals.
- The 3 new tests failed before the fix. All 25 tests passed after the fix with Node 24.24.0.
- The original full test run passed 91 of 91 Node tests and 127 of 129 Python tests.
- PDF line wrapping split 2 warning phrases during text extraction. The PDF step tracks both failures.

## Rollback

Revert the relevant commit on an approved branch. Revert dependent changes in reverse order.
Keep previously approved style packs, saved decisions and inspection records intact.

## 2. Format-only CSS scope | Tested

- `skills/web-style-system/scripts/worksheet_rules.py` checks the control selector, state, interaction and allowed color properties.
- New stylesheets include only variables used by the selected CSS rules.
- `skills/web-style-system/scripts/stage1.py` uses version 3 build receipts. It checks historical hashes before verifying older CSS.
- `skills/web-style-system/references/phase-one-source-and-visual.md` describes the required color scope.
- `tests/worksheet_rules_test.py` and `tests/legacy_stylesheet_test.py` cover scope limits, extra variables and archived packages.
- The new cases exposed scope and variable errors before the fix. All 57 isolated tests passed after the fix.
- The run covered rule validation, archived stylesheets, Phase 1, evidence, guided review and package handoffs.

### 2a. Action states | Tested

- A second review found enabled actions could target disabled controls.
- `skills/web-style-system/scripts/worksheet_rules.py` rejects conflicting state selectors and ambiguous ARIA attributes.
- `skills/web-style-system/references/phase-one-source-and-visual.md` describes the supported selectors.
- `tests/worksheet_rules_test.py` exposed 31 failing cases across 3 tests before the fix.
- The isolated run passed 42 rule, worksheet evidence and historical stylesheet tests.
