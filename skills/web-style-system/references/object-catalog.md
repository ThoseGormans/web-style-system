# Object catalog and page consistency

Use the catalog to record each object's role, measured variants and uses. In the [owner workflow](workflow.md), Phase 1 presents the design guide and shared stylesheet. Phase 2 checks the application without changing it. Phase 3 implements and tests approved changes locally. V12 requires independent cross-validation before release. The release phase protects the design and [reports the outcome](final-results.md), including any separately authorized delivery. Use [consistency.md](consistency.md) for brand, table, header, footer and symmetry rules.

## Record every family, including unknowns

Use the inventory's `catalog` record. Check the coverage list against the inspected application and add discovered families. Include branding/logo variants; color roles; heading levels and semantic text roles; primary, secondary, destructive, tertiary and icon actions; navigation/selection controls; every form-control type; tables and their cells/headers/numbers; cards/lists/badges; graph types and their labels/legends; imagery; dialogs; feedback; responsive and interaction states. Record absent, not applicable and not inspected separately. Do not call an unvisited component absent or imply a whole-site audit from sampled routes.

Record each discovered object's purpose and location, role, real component or selector, state, foreground/occlusion limits, viewport, measured styles, evidence and meaningful variants. Measure font family stack, size, weight, leading, text/background colors, border width/color/style, radius, padding, gaps, dimensions, alignment, shadow, icon size and image fitting as relevant. A family stack is not proof of the actual font face. Screenshot pixels are not CSS measurements.

Keep variants that differ meaningfully; consolidate exact repeats and retain all page locations. Do not mix hidden modal backgrounds, row headings with column headings, navigation with Save actions, or different states under one alleged drift. Unknown values stay unknown; source-only values are declared styles, not verified computed output. A proposed example is never observed evidence.

## Compare equal roles

For every property with differing observed values, show the value, page/component, state and evidence. Classify it as an observed difference, suspected defect, intentional exception or unverified difference. A past approval explains an exception but does not prevent proposing a new consistent rule when the user requests it. List any approvals a new rule would supersede; do not silently change them.

Provide a consistency matrix: **object role → current variants and locations → proposed standard → usage → approval/exception**. For typography distinguish page title, section title, product/card identity, summary/body, label, helper/error, caption, navigation, table heading, row heading, data/numeric cell, chart label/value/legend. Normalization is by role, not making all text the same size.

## Action semantics and examples

- **Primary**: the main existing commit or progression action, such as Save, Submit or Continue. Its label and behavior remain the application's; styling does not rename or submit it.
- **Secondary**: Cancel, Back or another subordinate action. Cancel is still enabled and actionable; it does not commit the form. It is not a disabled button.
- **Destructive**: deletes or irreversibly removes something. Do not make Cancel destructive merely because both may use red.
- **Tertiary/icon/link**: lower-emphasis actions such as an existing Expand, help or overflow control; retain accessible naming and target size.
- **Selection**: List/Grid, tabs and filters reflect a selected state; they are not primary form actions.
- **Disabled/loading**: separate states with distinct appearance and preserved behavior. Never use a disabled state to represent secondary priority.

Site colors, fonts and numeric values belong in its pack, not this generic skill. Capture the user's specified primary/secondary treatment and any discrepancy with their supplied screenshot. Do not infer CSS sizes from the screenshot alone. Show side-by-side primary/secondary/disabled examples and explain when each is used.

Include real application page examples when available: current page screenshot plus a rendered local proposal under comparable viewport/state conditions; annotate which catalog objects appear and how they are used. Use safe sample content and inert controls; preserve field/action order. Add table and graph specimens with synthetic values clearly labeled. For graphs name the actual types inspected, preserve scales/units/series meaning, specify label/value/legend formatting and color roles, and mark other types unverified rather than inventing their usage.

## Outputs and review

When a full catalog/audit is requested, include the complete recorded object list, exact variants, consistency findings, usage, table/graph types, examples, unknowns and pending exceptions in its Markdown/HTML and requested PDF. Do not substitute only selected examples. A Phase 1 `STYLE-STANDARD` is a different document: define the selected rules, link the detailed catalog as provenance and demonstrate them through one shared stylesheet. A Phase 2 `AFFECTED-PAGES` groups the audit result by page and links rule IDs/style version.

The renderer writes `OBJECT-CATALOG.md` and `OBJECT-CATALOG.html` when a catalog is present. Use `render-catalog-pdf.py` for an offline PDF if Python with reportlab and Pillow is available; otherwise use the permitted document/browser PDF capability and record the method. Browser printing is a fallback, not a reason to omit the catalog. Copy evidence to its recorded local relative paths, embed images/fonts for offline use, render every completed PDF page and inspect it for clipping, missing images, stale crops and unreadable text. Use fresh revision folders and preserve older reviewed runs.

Before implementation, approve the intended standards and exceptions, map them to real tokens/components and page recipes, then compare actual application output with the accepted references. Catalog validation does not prove complete coverage, visual consistency, accessibility or permission to apply/release.

Record named symmetry groups and component variants rather than treating every geometric difference as drift. A data table, financial report and compact activity table may differ intentionally in alignment, density, totals and responsive handling while retaining the approved body-size token. Headers/footers need shared-frame and print/report variants with their consumers. Capture actual edge/gap/alignment measurements, fit, viewport and tolerance; approved geometry is distinct from a format-only recommendation.
