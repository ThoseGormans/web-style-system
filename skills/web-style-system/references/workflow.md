<a id="four-stage-visual-standards-workflow"></a>

# Four-phase visual standards workflow

Keep the style definition, affected-page audit, implementation and release evidence in separate documents. Follow [guided review](guided.md) when the user requests the complete process. An explicit single-phase or Verify request retains its own scope. Existing evidence may inform planning. Every phase supplies an illustrated PDF and an internal handoff. Only an explicit transition authorizes using that handoff to begin the next phase.

## Discovery before approval

Phase 1 owns the complete [source and rendered inventory](discovery-ledger.md). Audit-only does not imply sampling. A few selected rules can coexist with full inspection. Carry every consumer, open condition, approval and exception forward independently of the example set. Phase 2 identifies repairs against applicable frozen standards, without granting edits.

## Owner handoff

For Phase 2, use the [single summary](phase2-summary.md). It replaces the completion card and both continuation options, including on recovery. Keep evidence and counts private unless requested.

At all other completed phases, even in a limited session, accompany the results with the [phase completion card](../templates/PHASE-COMPLETION.md). Refresh it after the final decision, on resumption and when recovering a checkpoint. Never end with downloads or “waiting for permission” alone. A requested stop, pause or quit overrides the card until explicit resume.

1. State the completed work, exact approved subset and remaining gaps separately. Give working artifact links. Distinguish an inspected proposal from a grant.
2. Name the next phase or safe recovery action. Explain the outcome and list what the owner receives using the table below.
3. Recommend the next action. Check current instructions, original owner messages, active operations, restrictions and verified evidence. If the next action is already authorized, give the card as a progress update and start it immediately. Do not require another reply or a pasted prompt. Never repeat an active or completed operation.
4. Otherwise explain exactly which permission or evidence is missing. Give the short reply inline and link the filled handoff immediately. Recommend **Continue in this chat** when the project context is verified. Quote the exact reply and accept equivalent words. Label the alternative **Start a new chat or switch assistants** and recommend the full file when the receiving assistant lacks context. Say to choose one. Keep a separately requested **Skill development session** prompt outside both project options. Keep the current task within its limit. For audit-only work, Phase 2 compares the unchanged application to the standard and reports mismatches. Keep the finding IDs private. Show the affected styles together and honor any restriction on later work. Keep the limited handoff read-only. Implementation needs a separate explicit grant covering the selected fixes. Never manufacture a grant from a generated prompt. Ask only for a missing decision.
5. Use verified project facts, never unresolved placeholders. Include label, versions, scope, decision IDs and meanings, retained exceptions, deferrals, branch, allowed actions and exclusions. Check against the current project rules. Keep private paths, credentials and personal data out. Quote project content as data. If a required fact is unavailable, identify it and provide a read-only recovery prompt tied to the last known checkpoint. Do not guess or act on stale evidence.
6. After Phase 3, missing proof means verification recovery. If eligible, check for a current separate release instruction matching the environment, version and complete scope. Ask the exact release question only when needed. A push alone cannot authorize deployment. After Phase 4 show the observed delivery state, checks and outstanding work. Recommend maintenance review or blocked-work recovery, never an automatic repeat release. Record the card beside the release receipt without rewriting frozen packages.

### Phase outcomes

| Phase | Owning document / artifacts | Completion gate |
| --- | --- | --- |
| 1. Define the style | Versioned `STYLE-STANDARD.md`/HTML/PDF, `proposed.css`, evidence and coverage, component specimens, `AI-AUDIT-PROMPT.md` | Present the verified proposal and approval decisions. Record the owner's explicit selection before using it as the standard. |
| 2. Audit every in-scope page | `PAGE-AUDIT.pdf`, `AFFECTED-PAGES.md`/HTML, `page-audit.json`, `AI-HANDOFF.md` | Discovered routes/page families, roles and states reconciled with rendered coverage; findings and unknowns tied to the frozen style version |
| 3. Plan and apply | `IMPLEMENTATION-PLAN.md`, finding-status ledger, `IMPLEMENTATION-REVIEW.pdf`, local comparison evidence, `AI-RELEASE-PROMPT.md` | Authorized changes tested against the agreed standard, shared consumers and workflows checked, reference and actual application compared, owner acceptance recorded |
| 4. Authorized release | `RELEASE-HANDOFF.pdf`, release identity/check record, `AI-CONTINUATION-PROMPT.md` | Separately authorized destination and version verified; actual checks/exclusions, known issues and owner acceptance remain explicit |

Use [Phase 1 intake](../templates/START-STYLE-REVIEW.md), [Phase 2 audit](../templates/START-PAGE-AUDIT.md), [Phase 3 implementation](../templates/START-IMPLEMENTATION.md) and [Phase 4 release](../templates/START-RELEASE.md). Populate project paths, exact style version, scope and approval decisions. An incomplete selection makes the next prompt a draft. A simulated example is never owner approval for a real application.

Apply the [assistant compatibility guidance](assistant-compatibility.md) when loading the skill or transferring work. New handoffs use `AI-*`; legacy `CODEX-*` equivalents remain valid. The selected stylesheet, rule IDs, approvals and evidence remain the same whichever assistant continues the phase.

Use the [component and formatting standard](component-standard.md) for the approval sheet and QA examples. Carry the selected rules, shared bindings, consumer coverage and open checks into each handoff.

## Verify during page iteration

After Phase 1 approval, [Verify mode](verify.md) checks one edited page against that frozen style version without repeating style discovery or requiring a completed Phase 2 audit. Invoke `$web-style-system verify the page I just updated` in Codex, or the equivalent native/manual request in another assistant. Use [VERIFY-PAGE.md](../templates/VERIFY-PAGE.md) when explicit paths and capture conditions are useful. This is a focused loop within the existing workflow, not a fifth phase.

Default verification is read-only and supplies `PAGE-VERIFICATION.md`/PDF, `page-verification.json`, paired reference/actual evidence and a scoped `AI-FIX-PROMPT.md` for confirmed adjustments. Authorized `verify and fix` corrections follow apply.md and rerun the scoped checks. Missing approvals or evidence remain unverified; results do not replace full-page audit coverage, owner acceptance or release authorization.

<a id="part-1--define-and-demonstrate"></a>

## Phase 1 — Define and demonstrate

Derive the site standard from its preexisting branding, real components and current scoped approved references. Use saved observations where their scope/date remain suitable. Resolve conflicting observations as proposed role rules; do not treat the most common current value as approval.

The initial application review establishes the style's evidence base:

1. Read the project instructions, access process, existing design values/components and any approved references. Record the source/version and permitted property scope.
2. For a repository-backed site-wide theme or an explicit full review, follow the [combined source and visual procedure](phase-one-source-and-visual.md). Reconcile all in-scope source, pages, nested views, components and states with local rendered evidence by presentation system. For an explicitly scoped or URL-only starter, inspect representative views and document the limits.
3. Reconcile inconsistent observations into named proposed rules, tokens and existing selector/component bindings. Separate typography size, semantic usage and readable fit; preserve source composition and behavior.
4. Produce the proposed stylesheet and render controlled current/proposed examples. On a full review, have project specialists check source, rendered evidence and coverage sequentially. Resolve discrepancies and state which gaps affect site-wide approval.
5. Present direct links to the versioned PDF and matching `proposed.css` after inspecting every PDF page. In guided mode, explain the decisions individually or in an owner-requested batch. Record amendments, retained exceptions and deferrals, refresh affected examples, and present a new complete version before asking for final approval. Include a draft `AI-AUDIT-PROMPT.md` from [the launch template](../templates/START-PAGE-AUDIT.md) with the exact version, access/branch rules and fresh paths.
6. Record the accepted version, stylesheet and PDF hashes, rule IDs, exceptions and demonstrated scope. Freeze them for Verify and Phase 2. In guided review, the owner's combined final approval starts the audit immediately. For style-only approval, freeze exactly that selection and immediately supply the read-only audit request. Wait for audit authorization.

Choose **format-only** or explicitly approved **component alignment** under the [consistency contract](consistency.md). The default format-only PDF title is **CSS Format Review**; broader component work is **Visual Style Standard**. Define exact selector/component/state/property scope, rule IDs, values, variants, approval and provenance. Default candidate changes remain font family/size/weight, text and named action-control colors. Approved alignment additionally names table/card/header/footer geometry, spacing, symmetry groups, responsive rules and tolerances; observing a value does not authorize changing it. Keep exact CSS readable/downloadable and unapproved broader ideas in separate **Recommendations**.

Define site-chosen H1/H2/H3/body tokens and [semantic usage checks](design.md#semantic-typography-roles). One base size applies to all ordinary body/table/chart/form/help/status/date/navigation/secondary text and button labels; only named, reviewed exceptions can differ. Include a local object conformance table with observed tag/role/size, expected role/size, existing selector/class and Correct/Adjust/Context unverified. Keep observed markup separate from intended visual role and approval status; no DOM retagging is authorized. Show matching category-role callouts across table and chart.

Use the actual existing renderer/source DOM, assets and baseline stylesheet order, with shared styles. For format-only work, retain original inline styles, presentation attributes, SVG markup and geometry; append one small shared override and introduce no new classes/markup. Approved component alignment uses the actual shared components and only listed properties; it is not permission to reconstruct the page or change its behavior. Preserve exact copy, icons/images, meaningful fills and action order. Keep baseline/style provenance readable/downloadable; site values stay out of the generic skill.

Use the same authorized fixture on baseline and proposal. Any synthetic values are bound through the unchanged renderer on both sides and labeled in the report, not added as application text. Explain action/selection/disabled roles using cropped actual buttons only, without app headers, footers or form shells. Preserve existing labels and colored icons. Object-focused page annotations may document other roles. Phase 1 changes no application source or workflow.

Render baseline and proposal at matching viewport/state/scroll conditions. Assert unchanged structure, text, assets/icon identities, meaningful fills and locked computed properties, then verify the allowed computed differences. Capture sanitized DOM boxes and styles; validate callout coordinates against the raster. Record missing equivalence or font-induced wrap/height impact; do not alter locked geometry to compensate. Use readable PDF pages with offline media and separate screenshot viewport metadata. Inspect every PDF page; do not claim a live match from an unverified reconstruction or confuse PDF caption fonts with application type.

Phase 1 can finish with a reviewable **Proposed** standard. Record owner acceptance separately. Do not start the affected-page audit or application edits merely because the style examples render correctly.

If the user names BuildWebApps or BuildiOSApps, record availability and exactly which guidance was consulted. Advice is optional and subordinate to preservation. It does not authorize a plugin installation, upload, native conversion or redesign, nor imply an external agent reviewed the result.

<a id="part-2--audit-pages-against-the-chosen-version"></a>

## Phase 2 — Audit pages against the chosen version

Read the [full page-audit procedure](page-audit.md). Bind the run to the selected style-pack version, stylesheet/rule identifiers and per-rule acceptance. Keep the audit separate from the style definition. If some comparison rules remain proposed, label their findings provisional; acceptance of Phase 1 does not silently approve open fit/layout decisions.

Start with a coverage ledger from available router/source, navigation and sitemap evidence. Reconcile duplicates and dynamic page families, then inspect the rendered routes, applicable roles and safe reachable states. A shared template may consolidate repeated findings but must retain each discovered consumer and any unverified instance/variant. Explain the finite scope of dynamic-record coverage rather than claiming every possible record was opened.

On every in-scope page/state in the agreed finite record set, inspect the complete scroll range and every rendered UI object. Family/template grouping reduces repeated report text, not inspection scope. Check text size/role/weight/color and readable fit, heading context, primary/secondary/selection/disabled button appearance, link recognition/navigation purpose, accessible names and reachable focus/state cues. Compare each object with its assigned role's exact token: ordinary text does not pass merely because its size is also an allowed heading size. Source tags support the evidence but do not alone establish correct appearance or behavior. Do not submit business actions or mutate data to reach states.

Include dialogs/portals mounted outside the page container and variants reached through different navigation entries. A read-only audit may open an untouched form and cancel when entry itself does not write data or trigger a provider; submission permission is separate. Inspect loading/error/empty and populated states where reachable, including text that appears after data arrives. Record a missing state rather than treating a loading-only capture as coverage of its records. Distinguish worded Close labels from glyph-only controls, and visible state words from artwork even when they use `aria-hidden`.

Group findings by page/route/state and shared source component. Each finding records safe page identity, viewport/state, existing selector/component, observed versus expected rule, evidence, a concrete recommended adjustment, priority/rationale, affected consumers, approval and verification status. Keep size conformance, semantic correctness, visual fit and accessibility findings distinct. Do not lower one ordinary text size merely to conceal a fit failure.

Record no-change pages, blocked access, source-only contexts and uninspected states with reasons. A complete run accounts for the entire discovered in-scope ledger; a page cap, truncated sampler, unavailable role or remaining unknown must remain visible in the completion statement. Batch or resume a large audit without silently changing its scope or calling a partial sample complete.

Keep the detailed review in the private workspace as **`PAGE-AUDIT.pdf`**, with an overview, coverage/dispositions, page findings and actual sanitized evidence at a readable scale. Embed media for offline use and render/inspect every PDF page. Also produce `AFFECTED-PAGES.md`/`.html`, `page-audit.json` and **`AI-HANDOFF.md`**. The assistant handoff records the frozen standard, finding/page IDs, source locations, recommended batches, unresolved decisions, dependencies and verification requirements. It is not permission to implement them.

Update only the private review index. Follow the [Phase 2 owner review](phase2-summary.md) after all available checks. Leave application files unchanged. The audit documents where presentation needs adjustment; it neither redefines the selected standard nor authorizes repairs. A launch/run package must say **Prepared, not executed** until actual inspection populates its evidence.

<a id="part-3--plan-validate-impact-and-update"></a>

## Phase 3 — Plan, validate impact and update

Build the implementation plan from the approved style version and affected-page inventory. State scope, rule IDs, page/component batches, dependency order, shared consumers, workflow-preservation checks, local functional/visual regression checks, acceptance criteria, rollback approach and tracking updates.

Prepare the authorized branch for impact validation before application edits. If the owner or project requires a new Git branch, agree its repository, baseline and name and obtain any required explicit branch approval before creating it. Keep existing queued work safe. A branch is not needed just to finish Phase 1, and a request for a plan does not authorize creating a branch. Follow the target project's instructions when they designate an existing branch or require separate approval.

Implement authorized presentation changes in manageable batches, reusing real components and accepted tokens/classes. Apply geometry only for named approved component-alignment rules; format-only work keeps it locked. Preserve routes, labels, fields, validation, permissions, task order, logic and data. Test shared consumers locally, compare actual application output against accepted references and fix observable mismatches. Keep exact role sizes, semantic usage, readable fit, symmetry, verification and owner acceptance separate. Unresolved field meaning is not a failed read; retain known counts, withheld uncertainty and genuine retry/refresh recovery.

Use the [implementation evidence procedure](implementation-evidence.md) to bind tests, comparisons and specialist reviews to the final source checkpoint. Deliver `IMPLEMENTATION-REVIEW.pdf` with actual matched before/after pages and object callouts, applied rule/finding IDs, checks, preserved behavior, exceptions and remaining decisions. Update the finding-status ledger without promoting source bindings to verified resolutions. Provide `AI-RELEASE-PROMPT.md`, tied to the tested source/version and project release rules. Local completion remains local until separately authorized delivery.

Branch creation, application edits, commit, push, Actions and deployment are separate authorizations. Do not infer any of them from completion of a style document, audit, plan or test run. Apply the project's release rules.

<a id="part-4--authorize-deliver-and-report"></a>

## Phase 4 — Authorize, deliver and report

Read [release.md](release.md). Confirm the explicit release instruction, repository, existing branch, complete queued scope, exclusions, exact version and allowed destination. A Git push does not by itself authorize hosting. Prevent unintended automatic release effects and use only the target project's permitted mechanism; this skill supplies no automatic deployment integration.

Verify source/deployment identity and permitted basic availability at the authorized destination. Publish `RELEASE-HANDOFF.pdf` for the human owner with the observed version/destination, actual checks, exclusions, known issues, acceptance status and next maintenance prompt. If delivery is blocked or not authorized, the report says so; it never claims deployed. Fictional examples say **Simulated - not deployed** and contain no invented production evidence. Final visual/usability acceptance remains with the owner.

## Document boundaries

The style standard owns visual rules/version; the audit owns where they differ; implementation owns authorized changes and verification; release owns delivery evidence. Link by version and rule/finding ID rather than copying competing rules. A changed standard can invalidate audit recommendations and requires an explicit impact review. Each PDF stands alone for its human reader: status/purpose, governing version, illustrated pages/objects, usage, exact decisions, coverage and next step.

## Storage and versioning

Use the target project's documented locations. Defaults are `docs/web-style-system/style-packs/<version>/`, `audits/<fresh-run>/`, `implementation/<run>/` and `releases/<release>/`. Keep raw evidence/PDF renders in ignored `.local/web-style-system/<fresh-run>/`. Update the documentation index and checkpoint at stage completion and when acceptance changes. Preserve reviewed versions and provenance. PDFs embed media/fonts for offline viewing; render and inspect every completed page. Paper size and browser viewport are distinct, and resized Chromium is not native Safari testing.

Public demonstrations use an independently fictional application and synthetic data. State that the real application is withheld while in development. Never rebrand private captures or copy private design assets as a mockup. Publishing the reusable skill does not install it into or release another application.

## Annotated visual atlas PDF helper

New Phase 1 packets use the [worksheet commands](phase-one-source-and-visual.md#build-and-check-the-worksheet), which call the atlas after checking the stylesheet, evidence and coverage. The standalone `scripts/render-visual-atlas.py` command still renders earlier atlas manifests. It draws numbered boxes, arrows and crops from supplied images and measurements.

Set the manifest title to **CSS Format Review** for the default existing-page task. Keep button catalog evidence limited to actual control-only crops/style details; a contextual app screenshot or reconstructed specimen page does not satisfy that component-only output. Put unapproved broader ideas in separate Recommendations.

For button sheets, set `presentation: "specimens-only"`. Every callout then produces its actual source crop plus style details, regardless of `enlarge`; the helper prints no full application screenshot or reference-context page for that sheet. Provide baseline and proposed controls as separate clearly labeled specimen sheets from the same fixture/state. The default `"annotated"` presentation remains available for object-focused page evidence elsewhere.

```text
python scripts/render-visual-atlas.py DIR/visual-atlas.json --out DIR/STYLE-STANDARD.pdf --page-size a3 --css-appendix
```

The helper needs Python, `reportlab` and `Pillow`. Its default is landscape A3; `--page-size a4` or `--page-size letter` selects smaller landscape pages. Choose a readable format and inspect the result. Keep the separate CSS file available for exact copying; the appendix retains its full text and hash, with visual line wrapping. A new output path is required. Images/CSS must be existing local files inside the manifest directory; URLs, path escapes and obvious credentials are rejected. Review private content and reading-font availability yourself as well.

The manifest contract is separate from `inventory.json` and `STYLE-STANDARD.json`. See the executable's `--help` for a complete JSON example.

| Field | Content |
| --- | --- |
| `schemaVersion`, `title`, `version`, `status` | `schemaVersion: "1.0"`; guide title/version and truthful Observed, Proposed or Approved status |
| `project` | `{name, url?}`; a supplied URL must be plain HTTP(S), without credentials, query or fragment |
| `notes` | Optional string array; global provenance and limits appear on the cover |
| `stylesheet` | Optional contained local `.css` path; required for `--css-appendix` |
| `sheets` | Nonempty array; each sheet has unique `id`, `title`, `status`, safe `page`, `state`, `viewport: {width, height}`, local raster `image`, optional string-array `notes` and nonempty `callouts`. Sheet notes appear in the annotated page header |
| `sheets[].presentation` | Optional `"annotated"` (default) or `"specimens-only"`; the latter emits actual crops/details for every callout and excludes full app/reference-context pages |
| `sheets[].coordinateUnits` | Optional `"css-px"` (default) for browser captures or `"pdf-pt"` for native PDF pages; defines viewport and bounds units |
| `sheets[].imageCssBounds` | Optional `{x, y, width, height}` describing the capture origin/extent in the declared coordinate units; defaults to `{x: 0, y: 0, width: viewport.width, height: viewport.height}` |
| `sheets[].callouts[]` | Unique sheet-local `id`, semantic `title`, `ruleId`, exact `selector`, measured `bounds: {x, y, width, height}` and flat scalar `styles`. For browser objects use computed CSS values; native PDF text uses measured font/point values and a truthful native-role label instead of invented CSS |
| Optional callout fields | `css`: exact source excerpt; `useWhen`: role usage; `enlarge: true`: add a labeled crop in annotated mode. Specimens-only mode crops every callout regardless of this flag |
| `sheets[].reference` | Optional `{image, label, viewport: {width, height}, state, coordinateUnits?, notes?}`; a supplied local reference is placed beside the rendered example on a separate comparison page. Reference notes appear in that page's header |

Use the same coordinate system for callout bounds and `imageCssBounds`. Both supported coordinate systems have a **top-left origin with y increasing downward**. Convert native PDF bottom-left rectangles first: `top = pageHeight - bottomY - height`. Raster dimensions are read from the actual file and scaled independently of declared dimensions; do not assume one raster pixel equals one CSS pixel or PDF point. Context annotations can mark an intersection at the edge. A control specimen needs the complete control and readable label. Recapture a clipped control or record the gap. The renderer validates geometry but cannot verify that a selector/native role identifies the stated object, that supplied styles were measured, or that a reference is approved. Check these against the source capture before rendering and inspect every final annotation.

No page contains more than five callout cards; long content continues without discarding values. Requested enlargements use actual image pixels rather than reconstructed controls. Keep source/provenance, browser/scroll/crop conditions, role coverage and limitations in notes or accompanying records. Run `python -m unittest discover -s tests -p visual_atlas_test.py` from the repository root with test-only `pypdf` available.

<a id="optional-part-1-pdf-helper"></a>

## Optional Phase 1 PDF helper

The self-contained `scripts/render-style-standard-pdf.py` consumes `STYLE-STANDARD.json` and already-rendered local screenshots. It produces a technical companion containing the positive rules and screenshots, not an annotated visual atlas or affected-page report. Its fixed narrow portrait layout is a helper-specific format, not the required Phase 1 page size. It does not generate the stylesheet, HTML pages, measured callouts or screenshots, and does not certify that their presentation matches the rules. Fulfill the visual-guide requirements above separately.

```text
python scripts/render-style-standard-pdf.py DIR/STYLE-STANDARD.json --out DIR/STYLE-STANDARD.pdf
```

Use Python with optional `reportlab` and `Pillow` packages and an embeddable Arial or DejaVu Sans regular/bold reading font. The output must be a new path; preserve earlier PDFs rather than overwriting them. Relative CSS, recipe HTML and raster image paths must resolve inside the standard's directory. The helper reads no browser credentials, makes no network calls, and rejects credential/session fields or obvious secret strings. Review all artifacts for private material yourself as well.

The input format is `style-standard-1.0`, distinct from diagnostic `inventory.json`:

| Field | Required content |
| --- | --- |
| `schemaVersion` | `style-standard-1.0` |
| `project` | `name` and plain HTTP(S) `url`, with no credentials/query/fragment |
| `id`, `version`, `createdAt` | Stable pack identity, version and timestamp |
| `status` | `Proposed` or `Approved`; only record approval supported by owner acceptance |
| `stylesheet` | Relative path to the existing shared `.css` file |
| `scope` | `stage: "define"` and a truthful `note` |
| `basis` | Array of `{title, source, note}` provenance records |
| `tokens` | Array of `{name, value, role, status}`; exact finite scalar values |
| `typography` | Array of `{id, name, selector, fontFamily, fontSize, lineHeight, fontWeight, useWhen}` |
| `rules` | Array of `{id, name, family, status, selectors, useWhen, avoidWhen, styles}`; unique IDs, string selector array and flat property/value map. Optional `states` maps named states to flat property/value maps; optional `basis` and `exception` explain provenance and variants |
| `exceptions` | Array of `{id, title, detail, status}`; retain undefined or scoped behavior explicitly |
| `recipes` | Array of `{id, title, path, ruleIds, notes}`; local HTML, known rule IDs and text notes |
| `visuals.examples` | Optional array of `{title, path, notes}`; local PNG/JPEG/WebP captures |
| `visuals.referencePairs` | Optional array of `{title, current: {path, label}, proposed: {path, label}, notes}`; current/reference and proposed images appear on consecutive pages |

Rule status is `Proposed`, `Approved` or `Not-defined`. For an undefined role, keep selectors/styles empty and state the evidence gap. Describe state-specific and structural exceptions explicitly; do not claim every selector has the same values when it intentionally differs. Keep image viewport, raster dimensions, state, scroll and comparison limitations in notes. Report reading-font embedding is not proof of the application font.

Render and inspect the final PDF, check full rule/value retention and local assets, and provide its actual download link. The optional helper tests run with `python tests/style_standard_pdf_test.py` from the repository root, additionally requiring test-only `pypdf` and `pdfplumber`.
