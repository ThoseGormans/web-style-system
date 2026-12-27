# Track objects across the review

Include representative [approved page comparisons](design-guide.md#use-the-approved-baseline) automatically in the final PDF, with one example per available device or output format. Label these Approved and Implemented. Use Before and After for the separately verified original and updated pairs. Report missing historical evidence plainly.

Apply this procedure to every project. Use the normal guided checkpoint for the entire review. A limited audit stops at its authorized boundary. It cannot grant implementation, delivery or monitoring rights.

## 1. Keep the original inventory

Start the checkpoint before discovery so elapsed time includes the review. Use [independent discovery](discovery-ledger.md) and the [object worksheet](object-inventory.md). Inspect every permitted route, screen, dialog, menu, panel, tab and distinct view. Include authentication, empty, error, selected, disabled, expanded and keyboard states where applicable. Reconcile source, navigation and rendering. Record excluded, unavailable and blocked conditions explicitly.

Capture the full object inventory, including individual headings, type and fonts, labels, breadcrumbs, buttons, inputs, dropdowns, forms, icons, tables, cells and pagination. A partial sample cannot establish full coverage. Use the stable nonpersonal anchor when available or map the same logical occurrence to a stable objectId. Keep separate repeated instances on the same page distinct. Preserve that ID when its selector, state, theme, viewport, scroll or styling changes. A selector-only fallback stays a gap.

The controller assigns an instance ID from the channel, page, named view and object ID, separately from the existing observation IDs. Reuse pageId across conditions. Add a stable viewId for a different view. Use surfaceType page, screen, dialog, panel, drawer, menu, tab or view. Keep a persistent control outside a dialog on its original page. Use separate surfaces for the dialog's own controls. Keep componentId stable across consumers. Add these fields to discovery surfaces or frozen coverage rows.

For outputs use the existing email, print and generated-pdf channels. Identify reports and exports by surfaceType report or export in their actual rendering channel. Each template or individual output design gets its own pageId. Record the objects inside each output. Use an authorized native renderer or an isolated preview with comparable measurements and an inspected output. Never send mail, open customer files or use a live export without permission. When a renderer cannot supply comparable object evidence, record that limitation. A screenshot, generated file or successful download cannot establish which objects changed.

Example excerpt from a coverage row, in addition to the normal discovery context and evidence:

```json
{
  "pageId": "orders",
  "surfaceType": "dialog",
  "viewId": "edit-order",
  "componentId": "save-action",
  "componentSource": {"path": "src/SaveAction.tsx"},
  "objects": [{
    "objectId": "save",
    "objectType": "button",
    "button": true,
    "selector": "html > body:nth-of-type(1) > button:nth-of-type(1)",
    "styleIds": ["primary"],
    "styles": {"color": "#ffffff", "font-size": "14px"},
    "sharedStyles": {"color": {"path": "src/actions.css", "selector": ".primary"}}
  }]
}
```

Record objectType for ambiguous tags. Supported names include font, heading, label, breadcrumb, dropdown, table, pagination, icon, form, button, image, input, checkbox, radio, text, link, card, navigation, list, menu, dialog, panel, badge, tooltip, alert, tab and other. Share only confirmed declaration origins. Use [source boundaries and style counting](results-styles.md) for component definitions. Paths in these fields are project relative.

Approval freezes the original worksheet, current measurements, bindings and decisions. With repository access the controller also snapshots maintained stylesheets and named component definitions. This information stays private. Preserve the original pack and never rebuild an old baseline from the edited project.

## 2. Compare every occurrence

Run the normal audit reconciliation. Keep all per-condition observations, approved exceptions, keep-current choices, unknowns, inaccessibility, duplicate declarations and conflicting styles. Classify findings by priority, type and consumer. Use a11y for accessibility and fit for responsive layout issues. Count a distinct object as inspected only when all applicable rows were measured. One failed row prevents a compliant result.

Group equivalent changes in the one Phase 2 approval. Retain every original finding, check and linked occurrence under the group. Do not expand a narrower decision. Exclude intentional exceptions from the repair queue. When asking for approval, distinguish individual objects from observations at multiple widths.

## 3. Compare the actual implementation

Use a full measurement for every affected condition and attach additional objectChecks to the ledger for unchanged controls and other consumers. Use the same page, role, fixture, state, viewport, theme and scroll as before. Compare measured styles and button geometry against the original observations. Keep definition changes separate from the individual consumers. Run regression, accessibility and responsive checks. Recheck any failures. A verified finding requires the entire original check set, even when a narrower fix was authorized.

Use `guided.py objects CHECKPOINT` privately to inspect the current individual records, grouped decisions, verified changes and remaining gaps. No names, paths or object lists need to enter the owner message. A recheck replaces the current implementation measurement while preserving the original baseline.

## 4. Preserve the independent check in V12

Keep the accepted evidence and outstanding gaps for [Independent Cross-Validation](workflow.md#independent-cross-validation). Use the [private dashboard](owner-dashboard.md) to show independent coverage and the illustrated comparison when available. Existing four-phase reviews proceed directly from local acceptance to their original release step.

## 5. Deliver the owner summary automatically at release

Record the separately authorized outcome using the [existing release procedure](release.md). The release handoff remains the underlying receipt. On release-report and release-checks, the controller creates the owner overview and detailed report, retains private history and updates the interactive dashboard. This includes preparation-only, blocked and simulated outcomes. The owner never needs to ask for a report.

Run the usual `guided.py owner CHECKPOINT` step once. Present the [owner message](../templates/FINAL-RESULTS.md) with working local links. Inspect both PDFs, check image pairs and labels, and open the dashboard on phone and desktop. A failed or missing check stays open. If generation fails, check the existing PDF runtime, private storage and receipts, then use `guided.py dashboard CHECKPOINT`. Retry only the local report. Never repeat delivery. With no guided runtime, produce the same owner outputs from authorized evidence or disclose missing capabilities.

The private folder is `.local/web-style-system/v2/`. Keep dashboard.html and the final-results directory together. Each release result has its own overview.pdf, report.pdf, summary.json and private evidence.json appendix. V12 independent visuals add `comparison.html` and `visual-review.pdf` with a separate receipt. Preserve historical packages, including original screenshots. Refreshes do not create new observations. A changed receipt invalidates success. History is limited to other completed reviews of this project and the same real or fictional data mode.

## Counting and limits

- Count each object once, even when several properties or states changed. Count pages, additional views, output designs, shared definitions and individual consumers separately.
- Findings are the individual audit records excluding intentional exceptions. Resolved means a confirmed finding passed every original check. All others remain open. One finding can span categories. The exception measure counts distinct objects with a retained exception.
- The baseline is Phase 1. The compliance comparison uses the same objects assessed against approved standards in both Phase 2 and Phase 3. Verification coverage is the share of discovered objects successfully verified after implementation, including unchanged objects. A missing denominator gives Unknown.
- Report known changes only. Unavailable checks, partial populations, unsupported files and unknown counts stay visible. Keep blocked tests separate from failed, skipped and passed tests. Do not mix estimates into measurements. If an owner requests an estimate, label its method and uncertainty separately. Never infer changes from approvals, CSS rules, selectors, screenshots or time saved.
- Phase durations use checkpoint transitions in UTC, including waiting time. Review and implementation covers Phases 1 through 3. The legacy total includes Phase 4 release. Keep [V12 timing](v12-foundation.md) separate. Never assign an independent check or duration to a historical review. Missing or inconsistent timestamps give Unknown.
- Earlier checkpoints and frozen approvals remain usable. If individual IDs or original measurements are unavailable, preserve the known findings, tests and delivery facts. State the counting limitation. Do not ask for already settled decisions again.
