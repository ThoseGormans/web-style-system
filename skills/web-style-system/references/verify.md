# Verify one edited page

After each scoped check, use [Quick Design Check and Automatic Session Handoff](quick-check.md) to explain the current result. Confirm the evidence and changed page scope before resuming. Recheck shared consumers and preserve active exceptions.

Apply [Button Alignment and Padding](button-alignment.md) to every action. Verify the rendered content before owner review.

Use this mode during page development after the owner approves Phase 1. It answers: **Does this updated page use the approved styles correctly?** It does not repeat style discovery or require the full Phase 2 audit. Read the [assistant capability guidance](assistant-compatibility.md) and project instructions first. Use [VERIFY-PAGE.md](../templates/VERIFY-PAGE.md) for a portable request.

For a difference, follow [the side-by-side review](visual-mismatch.md). Show the affected element and both views to the owner.
Explain what differs, why it matters and which shared style should change. Update the [private dashboard](phase4-protection.md#read-the-dashboard).
Use the same review for authorized report, PDF and email renders. Follow the owner's verification settings.

## Invocation and scope

`$web-style-system verify the page I just updated` selects this mode in Codex. In Claude Code use `/web-style-system verify ...`; other assistants load the complete skill and this reference. These are natural-language skill requests, not a new command-line executable.

Infer the current page, local runtime, candidate and style paths from the task and repository when unambiguous. Do not ask the user to repeat available information. If the page or approved style version is ambiguous, ask for that input while continuing independent source/context review. Limit the run to the selected page, its relevant states and explicitly included shared consumers. Keep the saved workflow unchanged. Verify cannot replace independent cross-validation.

Default to **read-only**: inspect and report without editing application code, styles or data. A `verify and fix` request must identify or inherit a concrete authorized presentation scope. Reuse that authorization without asking again, follow the implementation and check requirements in [apply.md](apply.md), and leave new rules or broader changes pending. Retain this mode's verification reports rather than automatically generating the full Phase 3 package or a release handoff. A style approval, failed check or fix prompt alone is not permission to implement. No mode implicitly creates branches, commits, pushes, runs Actions, merges or deploys.

## Turn on Verify after edits

Use the [V2 runtime guide](verify-runtime.md) to set up, diagnose or remove a project adapter.
Check the effective instruction file, active trigger and latest receipt independently.
A missing hook or inactive watcher requires manual verification before a success claim.
Use the same ledger below. Versioned V2 fields add trigger, edit identity, scoped pages and artifact digests.


When the owner starts or restarts Phase 1 in a project, default Verify after page edits to on. The [Phase 1 project startup command](phase-one-source-and-visual.md#build-and-check-the-worksheet) calls `activate` once for both guided and standalone worksheet setup. Use `activate` directly for project activation outside Phase 1. A saved opt-out stays off. An explicit request to turn this off uses `disable` when instruction writes are allowed. Installation, help, a status question, a one-time Verify and work on the skill itself leave project instructions alone. Honor requests that limit writable files or prohibit setup.

Read the target project's instructions first. Use the instruction file the active assistant actually loads, typically `AGENTS.md` for Codex or `CLAUDE.md` for Claude Code. Respect more specific instructions and an owner's existing preference for manual checks. For assistants that share an instruction file through imports, manage the setting once in that shared file. Separate files have separate preferences. Apply a requested multi-assistant change to each selected independent file and report the result for each.

Run the helper from the installed skill directory, supplying the project root and selected instruction file.

```sh
node scripts/project-verify.mjs activate --project PROJECT --file AGENTS.md
node scripts/project-verify.mjs status --project PROJECT --file AGENTS.md
node scripts/project-verify.mjs disable --project PROJECT --file AGENTS.md
node scripts/project-verify.mjs enable --project PROJECT --file AGENTS.md
```

On first activation the helper saves the [Verify instruction](../templates/VERIFY-AFTER-EDITS.md). Confirm the preference and report whether a hook or watcher ran. Never infer a live trigger from this preference. A dry run or failed write cannot establish that the setting took effect.

“Turn off Verify after page edits” uses `disable`. It replaces the active instruction with an off marker that survives later activations. Honor it immediately in the current chat. Other project review requirements still apply. “Turn on Verify after page edits” uses `enable` to restore it. A status question uses `status` and distinguishes on, explicitly off and no saved setting. Older versions removed the instruction on disable, so an absent marker cannot establish the owner's previous choice. When off, the owner can still request a one-time Verify. Report the affected file on changes and preserve earlier reports and approvals. If setup is blocked or the managed instruction has local edits, explain what was saved and leave the owner's text intact. A host that caches instructions may need to reload the project.

**On each edit.** Determine which pages the change can affect before editing, including visible copy, templates, assets, shared components, layouts and theme tokens. Capture the pre-edit view where possible. After a coherent edit is ready to render and before presenting it to the owner, run the usual read-only Verify on each affected page and relevant state within the approved scope. Several file saves for the same iteration can share one run. A subsequent edit, including a correction prompted by Verify, needs fresh evidence of the resulting candidate. Trace shared consumers and account for those unavailable to inspect. One screenshot cannot clear other consumers. Edits to reports or verification evidence alone do not retrigger the check. Explicit limits and stop/quit still apply.

**Resolve approval each time.** Use the project's approval index or recorded final decision. A newer proposal or the mere presence of `proposed.css` is insufficient. For a guided checkpoint, use `python scripts/guided_packages.py verify-standard PROJECT --checkpoint STATE.json`. For a frozen approval exported from that checkpoint, use `--approval P1.json`. The command validates the version and hashes and prints the selected rules, scopes and references. It does not advance the guided workflow. For a legacy or standalone project record, verify the equivalent approval, version and immutable stylesheet identity directly. Confirm that the record is still authoritative for this page. If the approved scope is partial, check just that scope. If no applicable approval exists, report the gap without starting Phase 1. The setting stays enabled for later edits.

## Bind the approved standard and candidate

Record these inputs before judging conformance:

- Exact approved Phase 1 version, specification/stylesheet paths and stylesheet digest or immutable revision, approved rule IDs, named exceptions and approval provenance. Validate a supported inventory with `validate-pack.mjs` when applicable; a valid record does not establish approval. A proposed or missing rule cannot become an approved requirement.
- Page or safe route, source checkpoint including relevant uncommitted file hashes, local origin, fixture/role and capture time. Record current source and measured selectors. Mark a locator from an earlier audit as historical until it is resolved in this render. Bind the report and evidence hashes to that candidate. Apply the [changed-control checks](control-quality.md) within the current authorization.
- Latest approved page or component references with their provenance and supported states/viewports. The page before this edit is useful regression evidence, but is not automatically an approved reference.
- Intended viewports, actual browser engine, zoom/device scale, theme, role, state and scroll conditions. Resizing Chromium is not testing Safari. Use the project's chosen sizes rather than inventing a universal phone viewport.

If approval is missing, report **Blocked: approved standard unavailable** and identify the needed decision. Observed styling may still be described, but cannot receive an approved-style Match. A partially approved pack permits checks of accepted rules; pending rules stay Unverified. Preserve their decision IDs rather than approving them by inference.

Inspect the actual current render from the requested candidate. Check that the local process uses the edited source, reload appropriately and wait for relevant data/fonts to settle. If browser access is unavailable, identify any supplied captures or measurements bound to this candidate, viewport and state. Report the specific observations they support with supplied provenance. Keep unsupported measurements, interactions and comparisons Unverified. When only source is available, report source-only coverage. Historical screenshots need fresh candidate evidence to support a current result.

Resolve the [approved component and formatting decisions](component-standard.md) for this page. Cover its complete table and pager, applicable text/date/money formats, media and controls. Compare known inputs under the effective locale, display zone and record currency. For persistence or duplicate effects, cite current local test evidence or mark the claim Unverified.

## Inspect the page and its objects

Inspect the full scroll range and every visible object on the selected page, not only the edited element or first viewport. Include late-loaded text, safe navigation-entry variants, dialogs/portals and relevant safely reachable states. Record loading, empty, error, disabled and other required states not observed, with reasons. A loading screenshot does not verify populated content. Use permitted fixtures or browser handoff for access; never execute a business submission to manufacture evidence.

Map each object to an approved role, rule and actual shared component/CSS binding. Measure the text leaf and the rendered control, not just its parent or declared class.

| Object family | Check against the site's approved rules |
| --- | --- |
| Titles and text | H1/H2/H3/body use in context; computed font family, size, weight, line height and color; approved exceptions; readable wrapping and contrast |
| Buttons and selections | Primary, enabled secondary/Cancel, destructive, selected, disabled and icon-only roles; label/body-size token, fill, border, text/icon color and safe focus/state cues |
| Links and navigation | Recognizable link or navigation treatment, current state, destination meaning, accessible name and reachable focus; distinguish commands from destinations |
| Tables and charts | Correct named variant, header/body size, weights/colors, chart label fit and contained scrolling. In tables, check [both axes of header and cell text in a tall row](tables-and-pagination.md#compare-text-placement-in-a-tall-row), including end-aligned numbers where approved. |
| Forms and feedback | Label/input/help/error/status styles, required/disabled cues, accessible names, focus and readable fit without submitting |
| Cards, imagery and frame | Approved card/header/footer variants, icons/logos/cropping and meaningful fills. Check accepted spacing, symmetry and responsive rules. For a reused detail summary, compare [first-line placement on both axes](consistency.md#text-placement-in-repeated-components) and wrapped metadata. |

Use the [heading decision](design.md#decide-what-deserves-a-heading) to judge whether the page title identifies the current task and the sections help someone find their way. When an approved treatment matches but a different hierarchy would better serve the task, keep **Match** for that rule. Put the proposed role, the page evidence and the reason in the owner decisions section. A confirmed mismatch with an approved role earns **Adjust**. Missing context leaves the role **Unverified**.

Use [control-affordances.md](control-affordances.md) to avoid false findings: Cancel is enabled secondary, a borderless icon button may be valid, and a navigation row need not look like an inline link. Do not retag markup or infer correct behavior from a screenshot. Check preservation of exact copy, icons/assets, meaningful colors, ordering, geometry and workflows within the project's approved property scope. Record suspected behavior defects separately.

Treat style conformance, semantic usage, readable fit, accessibility observations, reference comparison and owner acceptance as separate conclusions. Matching a font token does not pass clipping, a missing focus cue or an unverified role. Do not reduce text or recolor icons to conceal another problem. Missing styles become **Rule missing — recommendation pending**, never an invented variant.

If shared CSS/components changed, identify their known consumers. Include relevant authorized local representative regression checks and record remaining consumers as unverified. Do not silently expand to a full-site crawl, modify other pages or claim whole-site conformance from this run. A shared-style correction with unresolved impact stays open.

## Evidence and outcomes

For forms attach [one RF evidence row per assertion](required-fields.md#verify-evidence) to the scoped report. Include RF and AC IDs, revision, condition, viewport, fixture, evidence type, expected and observed results, Match / Adjust / Unverified, artifact, reason and next action. Preserve the original ledger schema and evidence. Include initial, incomplete Save, partial and full correction, deliberate resubmission and applicable service and server failures.

Report computed tokens, active element and visible position, description IDs, retained synthetic values and attachments. Count drafts, final requests, queue admissions and navigations separately. Distinguish presentation, exercised behavior, accessibility inspection and actual speech. In the RF-32 summary and dashboard show tested versus applicable cases and Adjust and Unverified counts by evidence type. Keep untested cases in scope and explain exclusions. Track invalid submissions, invalid queue admissions and duplicates against zero. Show Unknown when unmeasured. The [synthetic runtime](verify-runtime.md#required-fields) cannot establish application conformance.

For an enabled project, present the change to the owner on every applicable iteration. Show **Approved reference** and **Updated page** together, then **Before this edit** alongside the update when available. A three-panel view or two labeled pairs both work. Use one scale and match the actual viewport, engine, data, state and scroll. Describe the visible difference in a sentence. For a new page or a change already made, record why the pre-edit view is unavailable. A missing pre-edit view limits the change comparison; a missing approved reference limits conformance. Show each view that was actually captured and label its provenance. Supply an inline visual where supported plus clickable, sanitized image and report links. See [how to make the comparison image](verify-visual.md).

Capture the approved reference and actual updated page at matching viewport, theme, state and scroll conditions. Show them together, clearly labeled, with object callouts and observed/expected details. Component-only approved references can support their matching objects; they do not establish a complete page match. Record missing equivalence and legitimate dynamic/browser differences. Use actual button crops for button-only sheets; do not reconstruct controls or include unrelated application frames in those sheets.

Assign each object/rule check one outcome:

- **Match:** an accepted rule applies and inspected evidence supports the observed/expected result for this object and state.
- **Adjust:** inspected evidence shows a concrete mismatch with an accepted rule. Record the exact property or cue and proposed correction.
- **Unverified:** approval, rule, context, access, state, measurement or current rendering is missing. Include a reason and next action; unavailable values are `null`, not invented measurements.

Keep separate fit/accessibility concerns even when style conformance is Match. Overall result is **Needs adjustment** when a confirmed discrepancy remains, **Incomplete** when required checks/comparison are unverified with no confirmed discrepancy, or **Verified for the recorded scope** only when every required scoped check and comparison has evidence and no discrepancy remains. List partial coverage alongside Needs adjustment rather than hiding it. No result means owner acceptance or whole-site approval. If an authorized correction fails, report it and stop the correction loop when scope or evidence prevents progress; never keep editing unrelated properties to force a pass.

## Reports for this iteration

Use a fresh run directory under the project's existing convention. Suggested ignored evidence location: `.local/web-style-system/<run-id>/verify/`. Suggested reviewed, sanitized document location: `docs/web-style-system/verifications/<run-id>/`. A run ID includes enough time or sequence detail for multiple edits in one day. Keep private evidence local and link only material authorized for that report audience.

Produce these outputs without overwriting the previous run:

1. **`PAGE-VERIFICATION.md` and `PAGE-VERIFICATION.pdf`:** page/candidate and approved standard identity, scoped outcome, paired reference/actual captures, annotated key objects, observed versus expected values and CSS bindings, discrepancies, checks, missing coverage and owner decisions. Embed media/fonts for offline viewing and render/inspect every PDF page. If PDF creation or inspection is unavailable, deliver the editable report and record the PDF gate unfinished; do not claim a completed PDF. An explicit request for a quick text-only check can omit the PDF and must say so.
2. **`page-verification.json`:** an assistant-maintained evidence ledger using the contract below. This is not a new input accepted by `validate-pack.mjs` or the page-audit renderer; those helpers retain their existing schemas.
3. **Comparison evidence** referenced from the report, with sanitized capture conditions. Missing references/actuals are documented gaps; placeholder graphics never replace them.
4. **`AI-FIX-PROMPT.md`** when Adjust checks remain: exact candidate/style version, check/rule IDs, existing selectors/components, expected values, recommended properties, impact/consumers, preservation conditions and required re-verification. Mark proposed repairs awaiting authorization unless already covered. If only blockers remain, put their next actions in the report instead of inventing repairs. Do not generate a release prompt from this check.

The existing [annotated atlas helper](workflow.md#annotated-visual-atlas-pdf-helper) can render measured callouts and paired captures into `PAGE-VERIFICATION.pdf`. Prepare its separate manifest with actual evidence; put rule expectations/outcomes in callout explanations and summary/coverage in notes, and use a truthful status such as Needs adjustment. The helper formats supplied evidence, not the audit or conformance decision. Other permitted PDF tools are suitable when the report needs more narrative space.

Keep the ledger portable and explicit:

| Field | Required content |
| --- | --- |
| `kind`, `runId`, `mode` | `page-verification`, unique run ID, `verify` or `verify-and-fix` |
| `candidate` | Safe page/local identity, branch/revision, relevant dirty files, capture time |
| `standard` | Exact version, paths/digest/revision, approved rule IDs, exceptions and approval evidence |
| `scope` | Page, viewports, themes, roles/states, required checks and included shared consumers |
| `checks` | Stable ID, object/selector/component, intended/observed roles, rule ID, approval status, capture conditions, observed/expected values, Match/Adjust/Unverified, evidence, reason/recommendation; `ruleId: null` when missing |
| `comparison` | Approved reference and updated capture with paths, hashes, conditions, disposition and differences. For Verify after edits, also record the before-edit source/capture and hash or the reason it was unavailable. |
| `impact` | Changed shared components, known consumers, regression results and unverified consumers |
| `summary` | Scoped overall result, outcome counts, fit/accessibility concerns, coverage gaps, PDF status and owner acceptance separately |
| `fixes` | For authorized repairs only: exact properties/files, authorization source, check IDs and post-fix re-verification evidence |

Update the project's verification index/checkpoint without changing the approved standard or falsely closing broader audit findings. If a Phase 2 finding is referenced, attach this scoped evidence and retain its remaining consumers/states. End with the scoped outcome, actionable differences, limitations, paired views, report links and whether authorized corrections remain local. A completed verification never authorizes publication.
