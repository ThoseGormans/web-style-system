# Phase 1 · Define a theme from source and rendered pages

Use this procedure when defining a site-wide theme with access to the application repository, or when the owner requests a full source and visual review. The two evidence sets answer different questions. Source identifies which views and rules can exist. Rendering establishes what a person actually sees. Phase 1 uses both to propose the standard. Phase 2 uses an explicitly approved version to identify page repairs.

### 1. Set the baseline

Read the project's instructions, designated branch, approved brand references and prior decisions. Record the revision and any queued work relevant to the render. Preserve the working tree, index and previous runs. Give this proposal a fresh version and run ID. Use the project's document paths or `docs/web-style-system/style-packs/<version>/` for reviewed artifacts and ignored `.local/web-style-system/<run-id>/` for private evidence.

At kickoff, initialize the worksheet using the [project command below](#build-and-check-the-worksheet). In audit-only mode pass --audit-only and keep application files untouched. Otherwise, where authorized, it saves the [Verify after edits setting](verify.md#turn-on-verify-after-edits) before review begins and honors a prior opt-out. Report the actual setting or the reason it could not be saved. The owner can start either a standalone or guided Phase 1 with a single request.

Record the requested breadth separately from the permitted CSS properties. Full discovery can support a typography-only proposal. An explicitly scoped review or URL-only starter can cover representative views. For a full request with missing source, roles, fixtures or renderer access, keep the original scope and record the gaps. Never silently apply a page cap from an earlier run.

Reconcile the [independent ledger](discovery-ledger.md) first. Scan-and-recommend requests default to full scope including read-only reviews. Make no inference about completeness from historic totals or illustrated choices.

### 2. Map the presentation source

Enumerate the application source in the current checkout, including relevant queued source files. Trace entry points, route registrations, layouts and nested views through shared components to their consumers. Follow actions that mount tabs, sheets, menus, dialogs, forms, portals and alternate views. Reconcile routes generated at runtime with navigation, configuration, feature flags and permission gates where accessible. List exclusions such as vendored dependencies or duplicate build output with a reason. Include first-party generated or runtime-only presentation when it is the effective source.

Maintain separate inventories for the public site, authentication, signed-in app, email templates, print styles and generated PDFs, where present. Identify the renderer for each. Trace tokens, theme selection, loaded font/icon assets, stylesheet order, scoped and inline declarations, style injection, responsive and print rules. For each relevant conflict, record the shared rule, local override, consumer, state and likely precedence. Use computed styles or output inspection to establish the winner. Label unresolved dynamic bindings and source-only hypotheses.

### 3. Review the running interface

Visit every in-scope page and distinct subpage discovered above. Reconcile new views found through navigation back to the source map. Inspect the entire scroll area, long content and transitions. In a complete review check 390 × 844 CSS pixels in portrait, a narrower mobile width and desktop. Honor an explicitly narrower request. Record actual viewport dimensions, browser engine, emulation, zoom, role, theme, scroll position and fixture. Identify any real-device or Safari checks separately.

Open safe controls to reach menus, dialogs, forms, tabs and alternate views. Check applicable empty, populated, loading, error, selected, disabled, focus, validation and permission states. Prefer seeded fixtures. Exercise state-changing paths only in authorized isolated local fixtures with disposable data and external writes, messages, payments and provider calls disabled. Record any state that cannot be reached safely. Keep sessions and credentials out of all evidence.

For email, render actual templates with synthetic data in the available preview or mail client and identify it. For print, inspect print output including page breaks. For PDFs, generate a local fixture document through the application's own generator and inspect its rendered pages. Identify missing client coverage or unavailable renderers separately for each system.

### 4. Reconcile coverage

Keep the matrix in the versioned review pack. Use one row per distinct page/subview, component and applicable state/condition, expanding rows where viewport or role changes the outcome. Repeated records can share a fixture when their presentation and behavior are equivalent. Retain all consuming routes and explain any unvisited record batches or unknown denominator. Use sanitized paths, fixtures and evidence IDs.

| Presentation system and page/subview | Component, state, role and viewport | Source file/line or binding | Rendered evidence and comparison IDs | Disposition, reason and approval impact |
| --- | --- | --- | --- | --- |
| App · record list (illustrative) | Table header, populated, member, narrow mobile | Record-list template → shared table header | Current C01 and proposed P01, same fixture and scroll | Reviewed for this condition |
| Email · invitation (illustrative) | Action link, long label, desktop email client | Invitation template → email action | Template available, client render missing | Blocked pending client access. Email typography remains open. |

Use **Reviewed** for inspected rendering, **Blocked** for an unmet prerequisite, **Uninspected** for an outstanding check, **Deferred** for an explicitly postponed check and **Excluded** for an owner-agreed scope boundary. Record a reason, next evidence and approval impact for each gap. Blocked, deferred and uninspected work stays in the requested denominator. An explicit scope change records the owner's decision and the excluded conditions separately. A reviewed current view can still lack a proposed comparison.

### 5. Define and demonstrate the candidate

Bind each rule to its purpose, token or selector, exact property values, applicable components, states, breakpoints, source and visual evidence. Use the [component decision sheet](../templates/COMPONENT-DECISIONS.md) for typography roles, borders, table cells, paginators, value formatting and control behavior. Also cover palette and usage, spacing and alignment, cards, headers and footers, icons, dialogs and responsive behavior. Identify existing approved rules with provenance, observed inconsistencies and new proposals. Give every justified exception a name, scope and rationale, including channel-specific limits for email, print or generated documents.

Build `proposed.css` as a review artifact. Load it only in an isolated preview of the actual component. Show **Current** and **Proposed** side by side with identical data, viewport, state, theme, scroll position and renderer. Add the approved reference where one exists. Point from actual objects to measured values, selectors and proposed changes. Compare like controls across pages and show buttons as actual component-only crops in the button catalog. Preserve wording, icons, meaningful fills, workflow and properties outside the selected scope. For a non-CSS renderer, identify the equivalent source binding or an unverified mapping. Record missing pairs explicitly.

### 6. Review independently, then present for approval

Use the project's designated specialists one at a time. Have a source reviewer trace the rules and overrides, a visual reviewer inspect matched pairs and an independent QA reviewer reconcile the coverage matrix, gaps and PDF with the final stylesheet. Use the project's role names when available. Record who reviewed which evidence, discrepancies, corrections and any unresolved impact. Recheck affected captures after corrections. If an independent reviewer is unavailable, label any self-check and keep the independent check open.

Deliver the following in the fresh version folder:

- **VISUAL-DESIGN-GUIDE.html**, **VISUAL-DESIGN-GUIDE.pdf** and **DESIGN-COVERAGE.json**. Follow [the guide procedure](design-guide.md) and present both guides together. A complete approval freezes the exact package. The individual review and decision export below apply when the owner prefers adjustments.
- **STYLE-STANDARD.pdf** with version, date and the status `Proposed — awaiting <owner>’s approval`, substituting the approver's name. Include exact values, named exceptions, labeled pairs, coverage by system, unresolved gaps and explicit choices for the owner.
- **proposed.css** with the same version. Record the file's SHA-256 in the standard, verify each published CSS rule/value against the delivered file and its preview, and document non-CSS bindings separately. Regenerate affected examples and the PDF if the CSS changes.
- The searchable standard, coverage matrix, specialist findings, **DECISION-REGISTER.json** and draft **AI-AUDIT-PROMPT.md** bound to this version. Link the pending proposal in the project's documentation index.

Embed the evidence, render every PDF page and inspect it at a readable scale for clipping, missing images, broken callouts and illegible text. Open the final file links. Present direct clickable links to the full PDF and stylesheet, their version, and any gaps that limit approval.

For a complete process, use the [guided review](guided.md) with the register. Present the entire initial package before explaining its first decision. Use an inspected visual for that decision, an accessible image link and its actual PDF page. After the choices are resolved, copy the exact review export into `worksheet.decisionHistory`. Reconcile rule values, named exceptions, tokens and handoff scope. Recapture affected specimens and label stale inherited evidence. Build a fresh version of the complete package, check the stylesheet and PDF hashes, and visually inspect every revised page. Re-present both links, accepted changes, deferred rules and coverage limits. Record the final answer for the exact version, hashes, rule IDs, exceptions and demonstrated scope. The combined approval authorizes the assistant to consume the handoff and begin Phase 2 within that scope.

For Phase 1 only, present the standard for explicit selection and finish at the handoff. Park proposals outside the approved scope. A later request can use the recorded selection.

### Build and check the worksheet

Run these commands from the installed skill folder with Python 3.11 or later. Replace `PROJECT_ROOT` with the target repository path, `WORK` with its ignored working directory and `PACKS` with its reviewed style-pack directory. Choose the actual owner, project name, version and scope. Supply the project-relative instruction file the assistant reads. The example uses Codex's `AGENTS.md`. For the complete guided process add `--guided`. Omit both project setup flags for URL-only reviews, requests prohibiting instruction writes, or an existing instruction requiring manual checks. For a disposable demonstration also pass `--mode fictional`. The helper reads local evidence supplied by the reviewer.

```text
python scripts/stage1.py init --project "Example project" --project-root PROJECT_ROOT --instruction-file AGENTS.md --owner "Design owner" --version v1 --scope full --out WORK/start.json
# Complete start.discovery.json independently. For audit-only add --audit-only to init.
python scripts/stage1.py inventory WORK/start.json --ledger start.discovery.json --out WORK/worksheet.json
# Save measurements in fresh private snapshots. Recheck each completed batch.
python scripts/stage1.py progress WORK/worksheet.json
python scripts/stage1.py css WORK/worksheet.json --out WORK/preview.css
python scripts/stage1.py check WORK/worksheet.json
python scripts/stage1.py build WORK/worksheet.json --guide-plan snapshot/plan.json --packs PACKS
python scripts/stage1.py render-pages WORK/previews-v1.json --packs PACKS --out WORK/page-review
python scripts/stage1.py render-guide WORK/previews-v1.json --packs PACKS --out WORK/guide-review
# Open the HTML and visually inspect both PDFs. Record the actual results before verifying.
python scripts/stage1.py verify WORK/previews-v1.json --packs PACKS --inspection WORK/page-review/inspection.json --guide-inspection WORK/guide-review/inspection.json
```

1. **Fill the rule record before running `css`.** Initialization lists the required worksheet topics and six presentation systems. Supply the site's actual values in `worksheet.tokens` with `name`, `value`, `role` and `useWhen`. Set `bodySizeToken` to the chosen size token. Each rule has an `id`, `name` (the object's role), `selector`, `topics`, `styles` and `useWhen`. Add rules for as many variants as the evidence requires. One example rule fragment follows.

   ```json
   {"id":"secondary-action","name":"Enabled secondary action","selector":".button-secondary",
    "topics":["button-text","button-secondary","actionable"],"purpose":"cancel","interaction":"actionable",
    "styles":{"font-size":"var(--body-size)","font-weight":"600"},"useWhen":"Cancel an open operation."}
   ```

   Record exceptions as `exception: {name, reason}`. Existing approved rules carry `status: "Approved"` and an `approval` reference. Observed rules describe an existing appearance. Print or native bindings may use `binding: "native"` with their real property names. Date, time and money examples carry `example: {input, context, display}`. Context identifies locale and applicable zone or currency. Each matched capture supplies the observed `displayText`.

   For a format-only control color, add `"controlColorScope":{"selector":".save:enabled","state":"enabled","properties":["background-color"]}` to that rule. Use 1 existing action selector with its applicable state. Match the rule selector and both capture states exactly. Include the button role or `actionable` topic and the corresponding `interaction`. Use `button-disabled` for a disabled button. List exactly the `background-color` and/or `border-color` properties present in the rule. Verify the actual selector targets only that action and state. A scope record does not grant approval.

   A base selector such as `.save` can identify the captured action. Explicit state selectors must match the interaction, including simple `:not()` conditions. Use `[aria-disabled="true"]` or `[aria-disabled="false"]` because `[aria-disabled]` matches both values.

   New previews and revisions emit only the variables their CSS uses. New packages use `stage1-build/4`. Each build checks the [object worksheet](object-inventory.md) against its manifest and saved hash. Verification uses the original CSS rules for older packages after checking their recorded hashes. Preserve the original package and create a new version for any change.

2. **Render both sides before running `check`.** Load the exact preview CSS into the isolated application renderer. Retain its printed SHA-256. Use the [atlas sheet and callout fields](workflow.md#annotated-visual-atlas-pdf-helper). A pair contains a Proposed sheet and its Current `reference`. Record the same page, state, viewport, renderer, engine, fixture, user role, theme, scroll and crop context on both. Use each side's own measured bounds. Record legitimate visual differences in sheet/reference notes. For a missing counterpart use a single sheet and `comparisonGap` explaining why. Rejected captures belong in gap records.

   Each side's `provenance` contains `origin` (`application-render` or `fictional-render`), `system`, `kind`, `page`, `engine`, `renderer`, `role`, `fixture`, `theme`, `scroll: {x,y}`, visibly inspected `components` (selectors/bindings), `measurement`, `result: "accepted"` and `imageSha256`. Proposed captures also require `cssSha256`. New worksheets declare `captureProtocol: "measured/1"`. On each capture, record its actual `viewport` (width and height), `state` and `rasterScale` (raster pixels per coordinate unit) in `provenance`. Take these from the renderer and capture operation. A caption copied from the planned viewport can differ from what the browser rendered. Read hashes from actual bytes. Browser channels use `browser-capture` and computed measurements. Email, print and generated documents use `email-output`, `print-output` and `generated-pdf-output` respectively and may use `output-inspection`. Use the actual client/engine name for each.

   For each side, collect protected wording and order, action identities and order, colored icon identities and treatments, meaningful background fills, and compact metadata representation from the actual renderer. Under `provenance.preservation`, store separate SHA-256 fingerprints in `wording`, `actions`, `icons`, `meaningfulFills` and `metadata`. Hash the UTF-8 bytes of the same canonical JSON representation locally on each side. Use the hash of `[]` only for an observed empty category. Leave unmeasured categories open. Compare the rendered controls and workflows as well as these signatures.

   Callouts identify the object, rule, selector and measured font family, size, weight, color and alignment. Supply matching callout IDs and selectors on both sides, with each side's own measurements and bounds. Record unavailable properties and reasons under `unavailableStyles`. If a variant lacks the required evidence, give the rule an `evidenceGap` and retain the topic gap where applicable. For buttons use `presentation: "specimens-only"`, original labels, state and full-object crop bounds. Keep full controls and their labels visible on the specimen sheet and provide the source page context separately. Show both sides at one shared coordinate scale. Record `interaction`, `disabled` or `selected` where applicable. Identify a Cancel specimen with `purpose: "cancel"`. Keep enabled actions, disabled controls, read-only values and informational objects distinct. Verify the source identity, preserved wording, metadata, meaningful fills, icons and workflow against the actual capture.

3. **Reconcile the worksheet.** Give every required topic a matched demonstration or an explicit reason under `topicGaps`. Replace starter text with specific gaps and approval impact. For each applicable table variant annotate `tablePart` as `frame`, `column-header`, `row`, `numeric-cell`, `empty-state` or `pagination`. Include the numeric display and measured alignment, the empty state's observed zero row count (`renderedRowCount`), and the paginator's `pagingState` (`first`, `middle`, `last`, `single` or `empty`). Worksheet topics describe the approval packet. The coverage ledger separately accounts for all requested consumer pages and states.

   Each `coverage.systems` entry has `inventory` (`enumerated`, `unknown`, `absent` or `excluded`) and a `basis`. Each `coverage.rows` entry has `id, system, page, component, state, role, fixture, viewport, source, disposition`. Use `sourceGap` with a reason if the source is unavailable. A source binding records the reviewer's observation. To verify a local source link, include `sourceEvidence: {path, sha256}` for a sanitized UTF-8 excerpt in the private working folder, optionally with one-based inclusive `startLine` and `endLine`. A reviewed row names its Current evidence via `sheet`. A gap carries `reason` and `approvalImpact`; an exclusion also carries `ownerDecision`. Each shared-component consumer needs its own evidence. Keep loading and populated conditions separate. Track unknown inventory alongside the known denominator. PDF inspection images never enter this ledger.

4. **Build and inspect the handoff.** Build creates a fresh `PACKS/<version>/` with the illustrated PDF, matching CSS, searchable standard, decision register, draft audit prompt and build receipt. Each version is immutable. A stylesheet change requires regenerating the preview, remeasuring proposed examples, refreshing evidence receipts and building a new version. Use a fresh preview file and new inspection directory on each revision. For a guided revision, export the decision history before generating CSS. Approved rules and retained exceptions supply the executable declarations. Leave deferred choices in the register. If narrower final approval covers fewer rules than the stylesheet, use only the recorded selection and scope.

   Open **every** page PNG from `render-pages` at a readable scale. In `inspection.json`, enter the reviewer and set each page's `readability`, `clipping` (content fits) and `imagesAndAnnotations` results to `pass` or `fail` after inspection. To carry over a previous inspection, pass both `--previous-pdf` and `--previous-inspection` to `render-pages`. It renders the final PDF and compares each raster at its original page number. Inspect every pending or changed page, including pages whose annotations or captions moved. Fix a failed page and inspect the revised output. Verification rerenders the exact PDF, checks every page digest and reports inspected / final pages separately from reviewed / inventoried application conditions. Capture counts reflect unique accepted evidence. A ready document can report an incomplete review.

5. **Present the decision.** Give the owner the two direct links from `verify`, the named rule decisions and demonstrated scope, all consequential gaps and the CSS digest. To prefill the draft audit prompt, supply sanitized `worksheet.auditInputs` for `branch`, `origins`, `accessPolicy` and `outputPaths`. Unspecified inputs remain open. Keep the immutable draft with this package. Its activation comes from the recorded final approval of the stated scope and transition. Preserve project-specific reviewer findings and existing approval history alongside the packet.

The `css` command and PNG evidence checks work with the Python standard library. JPEG/WebP dimension checks use Pillow. PDF generation uses ReportLab and Pillow. Page rendering uses PDFium with Pillow or local Poppler (`pdfinfo` and `pdftoppm`). When a dependency is unavailable, deliver the steps you could verify and label the remaining document checks pending. The CSS generator handles its supported declarations, site tokens and simple media conditions. Record unsupported expressions or renderer-specific behavior for manual review. Automated checks establish consistency of supplied records. Source identity, visual meaning, complete discovery and readability still need direct inspection.
