[Previous: define](01-define.md) / **02 Audit** / [Next: implement](03-implement.md)

# 02 - Audit every in-scope page

**Phase 2 is read-only.** Your assistant finishes every accessible check, then gives you one summary of what differs from your approved guide, why it matters and what it couldn't verify. It keeps your earlier decisions and exceptions.

The assistant checks the [original worksheet](../OBJECT-WORKSHEET.md) for missed objects, even when the first pass finds no issues. For example, a page can load the right shared style and still shrink **Save copy** to 14 px. The same size on **Cancel** may be an approved exception.

**[Review F-06 in Cedar Studio](../examples/cedar-studio/owner-review/README.md)**

Compare “Botanical identity” with the reference at the same scale. An underline helps readers see which name opens the project.

**LINK-01 · Projects / first project link / default view**

Underline the link and use the existing green. Keep the 16 px label and its project.html destination.

This example covers one of six links. The full audit groups related fixes in the summary. You won't have to answer a question for each link.

The assistant checks the Phase 1 version, approved rules and scope. The stylesheet's SHA-256 hash must match the approval and build records before the audit proceeds. In a partial approval, only the rules and pages you approved can be judged against that standard.

## Build the coverage ledger first

The assistant compares the routes and templates in the repository with the site's navigation and any available sitemap. Seeing a component in Phase 1 doesn't establish an audit result. On resume, the assistant reuses valid audit checks for unchanged conditions.

For each page, the ledger records how to reach it, the template, user role, screen size, state and how far the assistant scrolled. It lists each page that uses a shared component and any limits on records inspected. It includes forms, menus and dialogs even when the application renders them outside the main page container.

Count each page, role, state and screen size combination once. A repeated size adds no coverage, but a new role or state needs its own check. Every finding links to each check it affects, and each of those checks links back.

Each check is **reviewed**, **blocked**, **uninspected** or **excluded**. A source file or loading screen cannot confirm a populated page. Keep partial coverage and missing evidence visible, with reasons for each gap.

List approved exclusions separately. A reviewed page can still have findings that need a correction.

| Check | What the assistant compares with the approved design |
| --- | --- |
| Type | Does the text serve as a heading, label or body copy? Check the actual font values of the visible text, the size of button labels relative to body text and any approved exceptions. |
| Components | Can people recognize buttons, links and their states? Check table variants, form labels, help and error messages, and chart text. |
| Table and paginator | Compare the whole table across pages that use the same design. Check borders, headers, rows, sorting, record ranges, page sizes and controls at the first and last pages. |
| Displayed values | Compare known text, dates, times and amounts across views with the same locale, time zone and currency. Check how the application stores a value separately from how it displays it. |
| Alignment | Check page edges, gutters, control baselines and shared headers and footers at different screen sizes. Compare groups of elements that should line up. |
| Fit | Check long and empty content for wrapping, clipping or overflow. Can people reach the content above a fixed footer? |
| Preservation | Check wording, values, images, icons, meaningful colors, order and behavior. |
| States | Inspect populated, loading, empty, unavailable, error, selected, disabled and focus states. Open dialogs when safe. |

A table label can be the right size and still get cut off. Record both observations. Shrinking the label would hide the layout problem. The same applies to matching card heights when longer text no longer fits.

## Make findings actionable

Each finding has an ID you can follow through the repair. It names the page, state and component, shows the measured value beside the approved rule and links to the evidence. It also gives a recommended fix, your decision and a way to verify the result. If the component is shared, the finding lists the affected pages.

A confirmed mismatch needs a correction. Other observations may need a design decision or more evidence. A financial table, for instance, can have a different header from a project table if both follow their approved designs.

The assistant uses existing access. It leaves forms unsubmitted, settings untouched and business actions alone. If it can't verify a save, error or retry from existing evidence, it records the gap and the disposable test data needed in Phase 3.

## Decide whether to fix anything

The assistant groups any remaining factual questions together. Answering them leaves the app unchanged. The [single summary](../../skills/web-style-system/references/phase2-summary.md) lists the proposed local fixes, the shared styles involved, how many objects they affect and how the assistant would test them.

For eligible fixes, the assistant asks once whether you authorize Phase 3 for the listed work. You can narrow the plan before approving it. An audit-only request ends with the summary, as does an audit with no eligible fixes.

The detailed reports stay private and are available on request.

| Deliverable | Purpose |
| --- | --- |
| `PAGE-AUDIT.pdf` | Illustrated findings grouped by page and priority, with plain-language explanations, coverage and decisions for you |
| `AFFECTED-PAGES.md` / HTML | A page-by-page list of proposed adjustments |
| `page-audit.json` | Finding IDs, component and source references, expected rules, evidence and the status of each check |
| `AI-HANDOFF.md` | Proposed implementation scope and the checks each fix must pass. The helper also writes an identical copy named `CODEX-HANDOFF.md` for compatibility. |

## Cedar Studio sample

![Preview of the historical audit](../assets/sample02-preview.png)

- [Compare the current F-06 example](../examples/cedar-studio/owner-review/README.md).
- [Open the historical sample page-audit PDF](../examples/cedar-studio/02-PAGE-AUDIT.pdf).
- [Read the historical implementation prompt](../examples/cedar-studio/02-CODEX-IMPLEMENTATION-PROMPT.md).
- [Inspect the intentionally inconsistent pages](../../examples/cedar-studio/before/overview.html).

Cedar Studio has five fictional page templates. They cover Overview, Projects, Project detail, Invoices and Settings. Use the validation record to see which browser checks ran. A screenshot of a page in its default state can't establish how the keyboard works, how native Safari renders the page or what happens with every record and dialog. The example contains no private application data.
