[Process home](../README.md) / **01 Define** / [Next: audit](02-audit.md)

# 01 - Define the visual standard

**The owner should be able to point at an object on a page and understand its intended style, purpose and CSS binding.**

![Preview of the human style standard](../assets/sample01-preview.png)

Stage 1 answers “What should this site look like, and where does that rule apply?” Start with the project's instructions and approved branding. When reviewing an entire application with source access, map its routes, nested views, shared components, local overrides and responsive styles to the actual interface. Track public pages, sign-in, email, print and generated PDFs as distinct presentation systems. If the owner names a smaller scope, record its boundaries. With a URL alone, document observed behavior and mark source coverage unavailable. [Full Phase 1 procedure](../../skills/web-style-system/references/phase-one-source-and-visual.md)

Use the source inventory to visit every in-scope page, open nested views, and exercise relevant states on iPhone-sized, narrow-mobile and desktop layouts. Include long content and scrolling. Keep a coverage matrix with the page, component, state, source location, rendered evidence and disposition. Give a reason for each blocked, deferred or excluded case. Identify gaps that prevent site-wide approval. Use isolated local fixtures for actions that change data.

## Turn observations into named rules

| Area | Define and demonstrate |
| --- | --- |
| Brand and theme | Named colors, exact values, semantic usage, surfaces, contrast findings and accepted light/dark variants |
| Typography | H1/H2/H3 and body roles, exact family/size/weight, line-height policy, use cases and named exceptions |
| Actions and links | Primary, secondary, destructive, selected, disabled and focus states; visible button and link affordances |
| Tables and pagination | Each named variant from outer border and header through rows, totals and paginator. Show dividers, fills, row spacing, page-size choices, counts, navigation and first/last states. |
| Values across views | Text roles, numeric alignment, source currency, locale and rounding. Show a UTC instant in two display zones and a calendar-only value that keeps its date. |
| Shared chrome | Global header, navigation, breadcrumbs, selected states, footer and any distinct report header/footer |
| Repeated layout | Named card/control groups, alignment edges, gutters, spacing scale, permitted equal sizing and responsive stacking |
| Other objects | Forms, field/help/error text, badges, charts, images/icons, dialogs and feedback states |

One ordinary body size also applies to ordinary table/chart/form/help/navigation and worded button text unless the owner approves a named exception. A `<small>` tag, narrow column or long label is not permission to shrink it. Heading roles follow meaning; an H2 does not become correct merely because its measured size happens to be a token in the system.

## Keep scope visible

Choose one explicit property allowlist for the run. A **format-only** review changes only its selected typography/text/control-color properties. A **component-alignment** proposal can additionally specify approved spacing, dimensions, borders, table layout and responsive composition. Identify the affected components and consumers before expanding that scope.

Preserve workflows, routes, action order, field requirements, validation, permissions, copy, data, icons and meaningful status fills. Changing a button color does not authorize changing a category icon or warning surface. Flag any layout proposal that would change behavior for a separate decision.

## What the owner receives

The PDF should contain a visual brand sheet, actual component specimens, representative page examples, object callouts and a short decision list. A callout connects the page object to its semantic role, measured current value, expected value, CSS selector/component and approval state. Include the CSS as readable source or a linked appendix; a stylesheet alone does not explain the design to a person.

Show the current page and proposed standard under the same fixture, viewport, state and scroll conditions. Use the real renderer for a preservation claim. Crop actual buttons for button catalog sheets; do not surround every specimen with an application header, footer or reconstructed form.

| Deliverable | Purpose |
| --- | --- |
| `STYLE-STANDARD.pdf` | Dated, versioned visual guide with exact proposed values, named exceptions, comparisons, coverage, open decisions and approval status |
| `STYLE-STANDARD.md` / HTML | Searchable, reviewable specification |
| `proposed.css` and versioned style record | The same values, exceptions, rules and component bindings as the PDF, with sources for each decision |
| `AI-AUDIT-PROMPT.md` | The project-filled handoff for Stage 2; existing `CODEX-AUDIT-PROMPT.md` remains an accepted alias |

Preserve prior runs and keep each PDF and stylesheet together in a fresh versioned folder. Have designated project specialists review the source, rendered evidence and coverage one at a time. Record any unavailable review, disagreement or unresolved gap and its impact. Check the PDF against the CSS, then render and inspect every PDF page for legibility, clipping and missing evidence.

Give the owner direct clickable links to both files and ask which rules to approve or revise. Until that decision, mark the pair “Proposed — awaiting [owner]’s approval,” substituting the owner's name. Record explicit approval against the exact version, PDF, stylesheet and rule scope. If a table-fit decision stays open, record it alongside the approved typography rules. A revision gets its own version for review.

Ask the owner to compare two tables holding different records, then point to the same borders, header, row and page controls on each. Beside those samples, show an input and its expected display, such as an invoice amount in two locales. Record approved choices, field meanings, fixture examples, component/formatter bindings and exceptions alongside the versioned stylesheet in the application's repository. A later page can reuse that record without repeating the review. [Owner guide](../../skills/web-style-system/references/component-standard.md) · [Cedar Studio decisions PDF](../examples/cedar-studio/COMPONENT-DECISIONS.pdf)

## Cedar Studio sample

- [Open the sample style PDF](../examples/cedar-studio/01-STYLE-STANDARD.pdf).
- [Read the sample Codex audit prompt](../examples/cedar-studio/01-CODEX-AUDIT-PROMPT.md).
- [See the fictional example and disclosure](../examples/cedar-studio/README.md).

The example uses pine, warm neutral surfaces and a clay accent, with a 28/22/18/16px hierarchy. Those are Cedar Studio's example choices, not universal Web Style System defaults. Its owner approval is an illustrative scenario and never authorizes changes to another application.

A Stage 1-only request ends with the standard presented for owner review. In [guided review](../../skills/web-style-system/references/guided.md), the owner considers one choice at a time, receives the complete revised package, then can approve both its exact scope and immediate continuation to Stage 2.
