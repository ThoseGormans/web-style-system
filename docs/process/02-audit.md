[Previous: define](01-define.md) / **02 Audit** / [Next: implement](03-implement.md)

# 02 - Audit every in-scope page

**The owner should know exactly which pages need adjustment, which objects differ, and which areas could not be verified.**

![Preview of the human page audit](../assets/sample02-preview.png)

Freeze Stage 1's selected version and per-rule approval state before starting. Discover routes and templates through the repository, navigation and available sitemap evidence. Reconcile that list with rendered inspection; finding a route in source is not proof that the page was reviewed.

## Build the coverage ledger first

Record the page/template, navigation entry, role, viewport, state and scroll coverage. Include shared-component consumers and dynamic-record limits. Templates can consolidate repeated explanations, but must not erase their pages or uninspected instances.

For each context use a factual disposition: **reviewed**, **needs adjustment**, **blocked**, **source-only** or **uninspected**, with a reason and evidence. A page count alone cannot establish complete coverage. Forms, menus and portals mounted outside a page container still belong to the audit.

| Check | What to compare against the selected standard |
| --- | --- |
| Type | Exact assigned role, text-leaf values, heading meaning, body/button parity and named exceptions |
| Components | Button/link recognition, state styling, table variants, form labels/help/errors and chart text |
| Table and paginator | Compare the full component on pages sharing its variant. Inspect borders, header and row formatting, sort, range, page sizes and boundary controls. |
| Displayed values | Compare the same known text, date, time or monetary value across views under the same locale, zone and currency. Record display evidence independently from evidence of storage. |
| Symmetry | Named repeated groups, page edges, gutters, control baselines, shared header/footer and responsive transitions |
| Readable fit | Wrapping, clipping, overflow, fixed-footer clearance and long/empty content |
| Preservation | Copy, data values, icons/images, meaningful colors, order and behavior |
| Safe states | Populated, loading, empty, unavailable/error, selected, disabled, focus and safe dialogs where reachable |

An object can match its font token and still fail readable fit. Keep both results. Do not shrink a table label to conceal clipping, or treat a mathematically equal card height as a success when text is cut off.

## Make findings actionable

Each finding needs a stable ID, page/context, object/component binding, observed value, expected rule, evidence, recommended correction, approval status and verification condition. Separate a confirmed mismatch from a context decision or unverified observation. Shared fixes retain the affected consumers.

For example, a financial table may correctly use a different header treatment from a project data table. The question is whether it matches its **named approved variant**, not whether every table has the same background.

For controls that write immediately, such as an autosaving switch, use observations and current local test evidence in the read-only audit. Record an untested save, error or retry as a coverage gap and carry the necessary fixture into the build handoff.

The human PDF groups findings by page and importance, shows the object on the page, explains the inconsistency in plain language and lists pending decisions. The machine-readable ledger carries the exact bindings and evidence needed for implementation.

| Deliverable | Purpose |
| --- | --- |
| `PAGE-AUDIT.pdf` | Human findings, page images, priorities and coverage |
| `AFFECTED-PAGES.md` / HTML | Page-by-page adjustment inventory |
| `page-audit.json` | Finding IDs, expected rules, evidence and coverage dispositions |
| `AI-HANDOFF.md` | Scoped implementation prompt and acceptance conditions; the helper also writes the identical `CODEX-HANDOFF.md` compatibility alias |

## Cedar Studio sample

- [Open the sample page-audit PDF](../examples/cedar-studio/02-PAGE-AUDIT.pdf).
- [Read the sample implementation prompt](../examples/cedar-studio/02-CODEX-IMPLEMENTATION-PROMPT.md).
- [Inspect the intentionally inconsistent pages](../../examples/cedar-studio/before/overview.html).

The fictional sample defines five templates: Overview, Projects, Project detail, Invoices and Settings. Its stated browser coverage must be read with the generated validation record; screenshots of default states do not certify keyboard behavior, native Safari, all records or every dialog outcome. No private application is included.

**Ready for Stage 3:** the frozen style version, complete finite coverage ledger, vetted findings, unresolved decisions, human PDF and filled implementation handoff are available. The audit itself remains read-only and does not authorize source edits.
