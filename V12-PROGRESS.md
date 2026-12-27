# V12 · Independent Visual Validation

**Development progress** · `████████████████████` 6/6 · 100% by phase count on `develop`. Phases differ in size. This is a development check-in.

**Where an owner stops today** · A V12 review enters owner Phase 5 only with current independent evidence for the accepted candidate. Release and instruction changes require their applicable separate decisions. Earlier four-phase reviews follow their original terms.

## Six implementation phases

Update each row with its actual checks, findings and remaining work before moving on. A full bar means the defined scope is implemented and reviewed. Validation gaps stay visible below.

| Development phase | Progress | Depends on | Completion criteria | Validation and open work |
| --- | --- | --- | --- | --- |
| 1. Foundation and workflow architecture | `████████████████████` Complete · 100% | Existing four-phase contract and evidence | Versioned transitions, persistent records, owner guidance, safe migration, progress and a closed release gate | Implemented. See the tests, resolved defects and environment limits below. |
| 2. Comprehensive visual design standards | `████████████████████` Complete · 100% | 1, shared CSS and frozen worksheet | Define reviewable rules for objects, relationships, geometry, states and responsive conditions. Preserve scoped approvals and exceptions. | Implemented. See the measured examples, approval tests and limits below. |
| 3. Enhanced discovery and auditing | `████████████████████` 10/10 · 100% | 1–2, approved standards and authorized snapshots | Reconcile discovery, individual occurrences, shared styles, measured relationships and condition evidence. Keep unknowns visible and edits separate. | Implemented. See the browser comparisons, interruption tests, scoped decisions and remaining limits below. |
| 4. Implementation verification and correction | `████████████████████` 10/10 · 100% | 1–3, selected changes | Verify approved versus implemented objects and affected consumers. Preserve scope during correction and retest. | Implemented. See evidence, scope limits, recovery and outstanding platform checks below. |
| 5. Independent cross-validation | `████████████████████` 10/10 · 100% | 1–4, accepted local candidate | Verify independent provenance, matching scope, complete coverage and resolution of discrepancies. Permit only eligible handoffs. | Implemented. See independent browser evidence, replay and gate tests below. |
| 6. Dashboard, reporting, documentation and release | `████████████████████` 6/6 · 100% | 1–5 and separate release authority | Integrate the owner experience, reports, history and protected release process. Respect existing project policies. | Implemented. See the visual, release, recovery and packaging checks below. |

## Five phases for application owners

These are the **owner** phases. The bars illustrate a synthetic review after independent completion and before the separate release decision. They count workflow milestones. Coverage appears separately in the dashboard.

| Owner phase | Example progress | Meaning |
| --- | --- | --- |
| 1. Define Visual Standards | `[██████████]` | Selected standards approved |
| 2. Audit Application | `[██████████]` | Selected local plan approved |
| 3. Implement and Verify | `[██████████]` | Local result accepted |
| 4. Independent Cross-Validation | `[██████████]` | Independent result replayed for this candidate |
| 5. Release and Protect | `[░░░░░░░░░░]` | Waiting for a separate owner decision |

For the actual bars use [guided progress](skills/web-style-system/references/v12-foundation.md#owner-milestones). Use the [owner handoff](skills/web-style-system/references/owner-flow.md) and [explicit, reversible migration](skills/web-style-system/references/v12-foundation.md#reversible-migration). Existing reviews stay on their original version by default.

## Implementation 6 · Dashboard, reporting, documentation and release

Started from `77a31c0c9d0db7c23b8aaaf6a47dc4962bec36e3`. The [private dashboard](skills/web-style-system/references/owner-dashboard.md) supports all five owner phases, with milestones, measured coverage, unknown totals, retained choices, current outcome and copyable next requests. The dashboard presents a dated offline snapshot. Refreshing against the saved checkpoint validates the evidence and report links again.

- V12 HTML and PDF comparisons identify the candidate, source and approved scope. They preserve the approved reference, implementation and independent observation with matched full views and close-ups. Prior reports stay readable. Missing or stale captures keep results open. Missing exports can be regenerated from the same sealed evidence.
- Release, local preparation and instruction changes have distinct decisions. New V12 result records seal the release PDF and destination checks in the journal. Delivery requires an exact authorized test address. A required hands-on owner check stays open until the owner answers the displayed test-copy request. Releases, simulations, blocks and preparation remain distinct in reports. Earlier four-phase reviews keep their original path.
- Updated workflow, protection and recovery guides, installer requirements, onboarding prompts and templates. The package was exercised with disposable installation fixtures. No application deployment, release publication, GitHub Actions initiation or target-project installation was performed.

### Implementation 6 validation · December 27, 2026

- Python discovered 1,372 distinct tests and 1,368 passed after stable reruns. This includes 17 new Python tests. Node passed all 241 tests, including four new dashboard tests. Full-run failures from changing code fingerprints and the old expectation that a pending V12 dashboard must stay closed passed in focused final reruns. All 304 Python sources parsed, the changed installer and dashboard scripts passed syntax checks and the changed-document file links resolved.
- Windows denied symbolic-link setup in `verify_state_test.py:203` and `verify_review_test.py:288` (WinError 1314). The PDF link case in `style_standard_pdf_test.py:141` also skipped. The dedicated Chromium 151 driver case in `preference_compatibility_test.py:68` skipped. Local hard-link, traversal, receipt replacement and offline Chrome checks passed.
- Offline Chrome 159 compared eight historical dashboard captures at four widths and two scroll positions. All matched. Eight historical comparison HTML captures also matched. Checked the V12 mobile and desktop layout, keyboard disclosure, zoom, focus return and copy fallback.
- The original overview and detailed PDF bytes matched the baseline, and all five historical detailed PDF page rasters matched. The new synthetic PDF showed a 10 CSS px gap against an approved 16 CSS px. A fresh corrected capture under the same 480 × 640 Chrome conditions matched the 16 CSS px reference. The report labels the fixture as a simulation.
- The release fixture exercised a valid separate decision, wrong destination refusal, a simulation and local preparation, protection decline/deferral, journal replay, supplemental destination checks and the actual owner reply. The dashboard fixture exercised pause and refresh, stale captures, simultaneous drift in a comparison and its receipt, and recovery of a missing illustration.
- The document dependency checker verified ten exact hashed pins and five direct requirements. npm reported zero advisories across the 389 optional video dependencies. Public PyPI metadata confirmed the two existing optional advisories below. Local CodeQL, Gitleaks, ClamAV and pip-audit were unavailable. The limited source and Git-history credential-pattern screen found only the deliberate rejection fixture in `tests/pack.test.mjs`. No hosted security scan, live customer deployment, physical device or screen reader was tested.

### Implementation 6 findings review

| Severity | Issue and impact | Disposition |
| --- | --- | --- |
| High | An initial or supplemental V12 destination receipt could credit hands-on owner review without the separate owner reply. | Fixed in `guided.py` and `phase4_review.py`. The initial pass is refused. A later pass replays the exact displayed request, unique reply reference and current destination evidence. Independently rechecked. |
| High | Release and protection needed separate, exact V12 decisions and a durable record of destination evidence. | Fixed in the handoff, protection and release helpers. Tests cover accepted and rejected decisions, receipt substitution and archived supplemental checks. |
| Moderate | A stale owner view could inherit an earlier release-success projection. | Fixed in `owner_results.py` and `verify_phase4.py`. The stale view shows open checks and withholds release links. Tests passed. |
| Moderate | Changing both a visual file and its local receipt could keep its link visible. | Fixed in `final_results.py`. Reproduce the export from sealed evidence before linking. Tested with a replaced file and matching false receipt. |
| High upstream | Optional pypdf 7.1.1 advisory. | Open maintenance. Validate a patched version at or above 7.2.0 in the locked document environment. |
| Moderate upstream | Optional Pillow 13.0.0 ImageMath advisory. | Open maintenance. The changed path does not use ImageMath. |
| Mixed upstream | GitHub default-branch alerts previously reported two high and two moderate. | Open maintenance. Individual alert details and overlap with the verified PyPI advisories remain unconfirmed. |

## Implementation 5 · Independent cross-validation

Started from `bec977840325b0e1c7a0182dd2aebccb8a54fbd3`. This implements **owner Phase 4**. The [operating procedure](skills/web-style-system/references/independent-cross-validation.md) covers assignment, exact candidate scope, discovery, fresh captures, measurements, reconciliation, correction, regression protection, release eligibility and recovery.

- The coordinator gives a separate reviewer a brief with approved scope, references and source identity. The reviewer saves cumulative observations before seeing original results. The guided journal binds the reviewer, timestamps, candidate, observations and reconciliation. The coordinator remains responsible for genuine separation and source provenance.
- Measured comparisons use exact view context, candidate inputs, approved values, retained appearances and visible occurrence identity. The report keeps observed differences, unavailable conditions and unresolved coverage. New routes or objects without an approved mapping remain open. Unknown totals stay unknown.
- A confirmed discrepancy can return to Phase 3 within the exact original edit scope. The prior acceptance and independent evidence are archived. The correction requires the relevant regression receipt, a fresh owner acceptance and a new independent review. Material disagreements remain open when evidence cannot resolve them.
- Owner Phase 5 eligibility requires live replay of the approved and independent evidence. The release decision is bound to the resulting candidate, displayed request and owner's reply. Historical reports and earlier four-phase checkpoints keep their original procedure. Earlier V12 packages without the measured handoff stay saved and cannot advance on an unstructured result.

### Implementation 5 validation · December 27, 2026

- Python discovered 1,355 distinct tests. After focused reruns, 1,351 passed, including 32 new cases. The full runs identified four transient source fingerprint or callback cases while the implementation was changing. They passed in the stable reruns. All 237 Node tests passed. All 300 Python sources parsed. The installer passed its syntax check and changed-document file links resolved.
- A separate reviewer worked from the approved reference and candidate. Offline Chrome 159 at identical light, populated, 1× and scroll-zero conditions measured the mobile label-to-field gap at 3 CSS px versus the approved 8 CSS px (390 × 844). The earlier desktop-only review measured 8 CSS px at 900 × 700 and missed the mobile discrepancy. Field height (44 CSS px) and action spacing (12 CSS px) matched in both views. A separate browser regression detected an earlier false pass for a 13 CSS px label against an approved 16 CSS px.
- The independent report renderer matched 16 of 16 historical audit and implementation screenshot pairs at four widths and two scroll positions. The new comparison was checked for responsive layout, zoom, keyboard interaction, focus return and local operation. The synthetic correction comparison matched its approved screenshot. David retains final visual and usability acceptance.
- Windows denied symbolic link setup in `verify_state_test.py:203` and `verify_review_test.py:288` (WinError 1314). The link case in `style_standard_pdf_test.py:141` also skipped. The dedicated Chromium 151 driver case in `preference_compatibility_test.py:68` skipped. Local hard-link, traversal, stale-receipt and offline browser checks ran.
- The document checker verified ten hashed pins and five direct requirements. Public PyPI release metadata confirmed the two open optional dependency advisories below. The npm audit reported zero advisories for 389 optional video dependencies. A limited local credential-pattern screen covered 831 candidate files and 2,656 historical blob and commit records. The only match was the existing rejection fixture in `tests/pack.test.mjs`. Independent review covered correctness, security, architecture and simplicity.
- CodeQL, Gitleaks, ClamAV and pip-audit were unavailable locally. No live project, hosted security scan, authenticated session, physical device or screen reader was exercised. The blind assignment is operator-attested. Local evidence can verify identity, ordering, hashes and consistency, but cannot prove a person or separate agent generated an observation.

### Implementation 5 findings review

| Severity | Issue and impact | Resolution |
| --- | --- | --- |
| High | A saved release grant could be projected without the actual owner reply after independent completion. | Fixed in the guided release boundaries, Phase 3 release decision helper and archived delivery replay. Verified with synthetic acceptance and authorization history. |
| High | A seal or later report could obscure earlier blind observations, allow an old session to count or omit a material discrepancy. | Fixed in the independent checkpoint replay. Saved observations and the exact seal are tied to their journal order. Prior material disagreements remain open. Replay and stale evidence tests passed. |
| Moderate | Comparison HTML or a changed review scope could prevent recovery. Independent returns could also retain the previous edit-attempt limit. | Fixed in guided status, recovery and implementation scope. The HTML link is withheld on mismatch. Correction and recovery tests passed. |
| Moderate | Missing control geometry or an unmatched structural occurrence could reduce independent coverage. | Fixed in the measurement engine. The control, exception, missing-condition and independent DOM tests passed. |
| High upstream | Existing optional pypdf 7.1.1 advisory. | Open maintenance. Test a patched version at or above 7.2.0 in the lock environment. |
| Moderate upstream | Existing optional Pillow 13.0.0 ImageMath advisory. | Open maintenance. The changed rendering path does not use ImageMath. |
| Mixed upstream | GitHub previously reported two high and two moderate default-branch dependency alerts. | Open maintenance. Individual details and overlap with verified PyPI advisories remain unconfirmed. |

## Implementation 4 · Implementation verification and correction

Started from `8dd0870244e64699ccd512a8e92f0368096076ee`. This implements **owner Phase 3**. The ten areas are permission, shared CSS, rendering, measurement, correction, equivalent occurrences, evidence, owner review, recovery and compatibility.

- [Measured implementation](skills/web-style-system/references/implementation-visual.md) ties the selected occurrences to the frozen guide, audit and approved CSS values. The edit list narrows with the owner's request. Verification still covers the full original selection, affected consumers and retained choices. An unchanged difference outside that selection remains visible.
- Private checkpoints preserve the original, expected and actual values, files and outcomes. Unknown totals remain unknown. Stale input checks, review holds, bounded attempts, missed-issue regression receipts and preserved earlier candidates support recovery. The illustrated report and explicit acceptance remain separate. The read-only handoff has no independent verdict or release permission.
- Scope is the existing measured CSS selection. The verifier checks all applicable worksheet measures, relationships and observed changes. It does not authorize edits for diagnostic findings alone. Proof of an edit requires an unambiguous substitution of an existing declaration. Changes to structure or token definitions require separate review. Only listed dependencies and supplied conditions can be proved.
- The existing optional automatic correction tool supports simple, measured, separately authorized cases on the original source with complete consumer evidence. It checks permission again and verifies or restores the trial. Use supervised work within scope for partial batches and complex cases. Unsupported or unavailable checks remain open. Never transfer old acceptance to an amended result.

### Implementation 4 validation · December 27, 2026

- Python discovered 1,323 distinct tests. After focused reruns, 1,319 passed, including 38 new tests. The full runs caught missing historical coverage fields and rejected changing skill files during verification. Both affected groups passed on stable files (119 and 112 tests, counted once). Node passed all 237 tests. All 293 Python sources parsed, the changed installer passed its syntax check and 142 changed-document file links resolved.
- Windows denied symbolic link creation in `verify_state_test.py:203` and `verify_review_test.py:288` (two setup errors, WinError 1314). The link case in `style_standard_pdf_test.py:141` skipped. WSL was unavailable. The dedicated Chromium 151 driver case in `preference_compatibility_test.py:68` also skipped. Separate hard-link, traversal, partial evidence, tamper and offline Chrome checks passed. The existing document lock environment limitations remain.
- A local credential-pattern screen covered 823 candidate files and 2,627 blobs and commit records reachable from the starting commit. Binary content was skipped. The only match was the existing rejection fixture in `tests/pack.test.mjs`. No credential exposure was confirmed. Independent agents reviewed correctness, security, architecture and simplicity and rechecked the fixes.
- Offline Chrome tested a real CSS token substitution, fresh measurement, matching reference pixels, size, gap, edge and width. A separate render tested structural identity and the shared rule. The guided synthetic package exercised review, pause, recovery, acceptance, changed evidence and the closed release gate. Tests of the transaction, the browser collector and the guided handoff were separate. No live project or client was edited.
- The historical audit page matched `8dd0870` in 20 of 20 Chrome image pairs across desktop, tablet and two phone widths, including scrolled and dialog states. Inspected the new implementation review, full pages, object crops, magnification, focus return and keyboard controls. The new three-way comparison has no earlier counterpart. Synthetic examples are illustrative. David retains final visual and usability acceptance.
- The optional video lock audit reported no advisories across 389 dependencies. The document input check verified ten hashed pins and five direct requirements. Public PyPI metadata for the ten document and four audio pins confirmed the two existing advisories below. No new dependencies, application installation, hosted scans, Actions or releases.
- Local CodeQL, Gitleaks, ClamAV and pip-audit were unavailable. No root lint, type-check or build script. Local checks cannot establish hosted scan status. No live authenticated application, physical device, screen reader or live automatic write was tested.

### Implementation 4 findings review

| Severity | Issue and impact | Resolution and evidence |
| --- | --- | --- |
| High | A design-only approval could outlive a narrower implementation selection in the optional Verify path. | Fixed for measured V12 in `verify_state.py`, `verify_capture.py` and `correction_engine.py`. Rechecked detached approvals, changed consumers, contexts, original source, pauses and narrower choices. |
| High | New trial code could credit changes outside approved properties or let a missing batch reopen edits. | Fixed in `implementation_visual.py` and `implementation_cycle.py`. Weight, height, baseline, geometry, copied evidence, empty change lists, stale receipts and repeated attempts now have rejection tests. |
| High | A missed issue could block acceptance without allowing recheck. Acceptance wording could also be routed to a correction. | Fixed in `guided.py`. Reproduced both with a measured package. The next check can reopen safely and the owner must request a specific adjustment. |
| High upstream | Existing optional pypdf 7.1.1 advisory. | Open maintenance. Test 7.2.0 or later in the lock environment. See implementation 1. |
| Moderate | Restoration of the exact prior mismatch could look incomplete and anonymous parents could disappear during automatic checks. | Fixed in the Verify collector and recovery checks. Browser census and restored worksheet tests cover aliases, extra gaps and changed identities. |
| Moderate | New coverage lookups could reject old packages. Prior verified CSS could be rejected as a follow-up baseline. | Fixed in `guided.py` and the implementation cycle. Legacy review tests and measured adjustment checks cover both. |
| Moderate upstream | Existing optional Pillow 13.0.0 ImageMath advisory. | Open maintenance. No ImageMath use in this flow. Monitor the upstream fix. |
| Low | A UTF-8 signature could prevent an authorized first declaration from matching. | Fixed in `implementation_scope.py`. Verified exact byte preservation. |

## Implementation 3 · Enhanced discovery and auditing

Started from `b5e57034677378b90503cf4895583a870be04ac0`. This implements **owner Phase 2**. The ten completed areas follow the implementation request. They cover discovery, inventory, measurement, responsive conditions, shared effects, coverage, read-only boundaries, owner review, recovery and compatibility.

- [Discovery](skills/web-style-system/references/audit-discovery.md) reconciles seven channels of reviewed local evidence with static routes, literal links, conditional views, shared consumers and the approved inventory. Unavailable and conflicting leads keep totals unknown. No application code is executed by the scanner.
- [Measured audits](skills/web-style-system/references/visual-audit.md) use an opt-in browser census or supplied renderer measurements. Each comparison uses a scoped worksheet row and matching context, image, inputs, units and approved tolerance or bound. A shared token identifies potential impact. Each occurrence still needs evidence.
- The read-only checkpoint rechecks receipts, tracks unchanged, removed and outstanding checks and preserves the existing elapsed-time history. Reconciliation writes a fresh register and paired visual examples in the private audit folder. The owner can narrow eligible CSS proposals before an explicit decision. Geometry and other diagnostic findings convey no implementation authority. Historical approvals and summaries retain their existing procedure.
- Implementation 4 will need the selected checks, immutable plan, visual register, shared consumers, approved references and fresh implementation evidence. No independent verdict was generated. The V12 release gate remains closed.

### Implementation 3 validation · December 27, 2026

- Python 3.12 passed 1,281 of 1,285 distinct checks across the full suite and focused reruns, counting the latest result per test. The two setup errors and two skips are listed below. All 29 tests in the final owner review, measured audit and installer rerun passed. Node 26 passed all 237 tests, including the offline browser census. No tests were added to the hosted workflows.
- Parsed 284 Python files, checked five changed JavaScript modules and verified relative documentation links. A limited credential pattern scan covered 813 files and 2,599 history objects from the starting commit and its ancestors. It skipped binary content. The only matches were existing synthetic cases in seven test files. No exposure was confirmed.
- The browser-to-register test exercised a synthetic page with six measurements, then introduced an unknown role and a changed source. Other tests covered nested and repeated objects, more than 500 elements, responsive variants, inaccessible views, native output, conflicting standards, equivalence, missing evidence, scoped approvals, exceptions, pause, resumption, historical replay and blocked release.
- Chrome 159 ran offline at 1440 × 960, 768 × 1024, 390 × 844 and 320 × 640. Eight historical summary and results comparisons matched the starting commit. The six historical PDF rasters matched. Reviewed the new private examples and four-page synthetic PDF, full pages, close-ups, keyboard focus, zoom, Escape and links. The new comparison page has no historical counterpart. David retains final visual and usability acceptance.
- Windows could not create symbolic links for `verify_state_test.py:203` and `verify_review_test.py:288` (setup errors, WinError 1314). The link case in `style_standard_pdf_test.py:141` skipped. The dedicated Chromium 151 driver required by `preference_compatibility_test.py:68` was unavailable. Separate hard-link, traversal and changed-file checks passed. Local document libraries differ from the lock as described under implementation 1.
- The ten hashed document pins and five direct requirements passed the input check. pnpm reported zero advisories for 389 video dependencies. Public package metadata for the ten document and four audio pins still lists the two optional library issues below. Local CodeQL, Gitleaks, ClamAV and pip-audit were unavailable. Managed CodeQL excludes fork pull requests. No hosted scan, workflow run, new installation or deployment was initiated. No separate root lint, type-check or build script is configured.
- This remains an assistant-operated audit. Evidence covers the supplied scope only. Real account permissions, live client behavior, unsupported renderers, physical devices and screen readers were not tested. Recheck original sources before reusing snapshots. The tool can detect changed local receipts but cannot authenticate the origin of a recording or infer unseen content.

### Implementation 3 findings review

Independent correctness, security, architecture and simplicity reviews informed the following changes. Severity reflects the potential effect before correction.

| Severity | Finding and practical effect | Status and verification |
| --- | --- | --- |
| High | Earlier page validation could count a reviewed child inside an excluded page. A new measured proposal could exceed the owner's scope. | Fixed for measured reviews in `page-audit.mjs` and `visual_audit.py`. Excluded, blocked and uninspected parents reject inconsistent checks. Historical reports keep their original format. |
| High | Existing optional pypdf lock advisory. | Open maintenance. The new code does not extract text from untrusted PDFs. See implementation 1 for the version and upgrade recommendation. |
| Moderate | New numbered choices could be indistinguishable across views or change meaning after reordering. An altered saved selection could expand a narrowed plan. | Fixed in `phase2_review.py`, `guided.py` and `guided_packages.py`. Show the view and dimensions. Bind the order, scopes, summary and selected checks. Narrowing, approval and altered receipt tests passed. |
| Moderate | New imported measurements could hide a conflicting anchor or omit a hidden object's gap. A shared selector could lose its occurrence in the handoff. | Fixed in `audit_capture.py`, `object_audit.py` and `results_tracking.py`. Reject conflicting identities and preserve exact paths. Checked with synthetic imports, live Chrome and the owner handoff. |
| Moderate | Existing optional Pillow ImageMath advisory. | Open maintenance. No ImageMath use in this path. Monitor for a patched version. |
| Low | Initial reporting could describe a measured difference as no change or round incomplete progress up. Navigation could obscure a section. | Fixed in the audit reports. Rechecked counts, narrow layouts and navigation locally. |

## Implementation 2 · Comprehensive visual design standards

Started from `ecee3dd406ca364b8d2b56d94d5827b56c8c524b`. This implements **owner Phase 1**. The next development phase will use the frozen [visual standards](skills/web-style-system/references/visual-standards.md), object worksheet, condition IDs, coverage gaps and read-only handoff.

- New guided worksheets support `visual-standards/1`. An occurrence connects the shared rule, token, source or override, measured example and reference objects to one view and condition. A numeric target needs units and a specified tolerance or an explicit bound. Unsupported measurements stay open.
- The local [capture helper](skills/web-style-system/references/design-capture.md) measures paired static examples. HTML and PDF [guides](skills/web-style-system/references/design-guide.md) show full pages, related object crops, current and proposed details, exceptions and gaps. The technician keeps the evidence register separately. Owners can approve the displayed package or request adjustments.
- The controller verifies the version, inspection, scope and decision receipts before exporting approved records through `guided.py standards STATE` or the audit handoff. A named amendment can replace complete, checked CSS properties on selected conditions. Partial replacements and ambiguous previous exceptions stay on hold. The prior decision and all remaining scope survive.
- Older packages retain their original behavior. No review is restarted or migrated automatically. No new discovery engine, implementation verifier, independent verdict or release authorization is included. Application instructions, shared styling, automatic verification and opt-outs remain in force.

### Implementation 2 validation · December 27, 2026

- Python 3.12 passed 1,252 of 1,256 distinct tests across the broad run and focused reruns, using the latest result per test. Two setup errors and two skips remain below. All 222 checks in the final affected suites passed, including the 15 standards tests, four guide rendering tests, historical approval, migration, pause, recovery and closed-gate checks. The first isolated installer test ran before the new reference was present. Two subsequent runs passed with the completed package.
- Local checks parsed 277 Python files and three changed JavaScript modules. Relative file link validation excludes the eight fill-in links in the owner message template. A limited credential pattern check across 803 candidate files and 2,571 blobs and commit records from the preceding 255 commits skipped binary contents. Only synthetic refusal cases in seven unchanged test files matched. No credential exposure was confirmed.
- Node 26 with installed Playwright and Chrome 159 passed all 232 checks. Synthetic fixtures covered repeated elements, safe selectors, exact computed properties, local-only inputs, changed files and unavailable objects. A separate Python test carried a nested layout through three Chrome widths, guide build, measurement and package verification.
- Offline Chrome compared the same fictional Cedar Studio guide against `ecee3dd` at 1440 × 960, 390 × 844 and 320 × 640. All six historical overview and page capture pairs matched byte for byte at matching scroll positions. The existing five-page PDF and page rasters matched. Reviewed the new seven-page PDF, narrow layouts, details links, keyboard inspector, 200% magnification and Escape. The new details section has no earlier visual reference. David retains final visual and usability acceptance.
- The prior Windows limitations remain. Two tests stopped during symbolic link setup in `verify_state_test.py:203` and `verify_review_test.py:288` (WinError 1314). The file link check in `style_standard_pdf_test.py:141` skipped. The dedicated Chromium 151 driver for `preference_compatibility_test.py:68` was unavailable. Chrome 159 exercised the separate offline checks. Local PDF library versions remain those listed for implementation 1. No live client, real account, physical device or screen reader was used.
- The lock check passed for all ten hashed packages and five direct requirements. The existing video project’s pnpm audit reported zero advisories for 389 dependencies. Public PyPI metadata for ten document and four audio pins still reports the two optional library advisories below. CodeQL, Gitleaks, ClamAV and pip-audit were unavailable locally. Managed CodeQL excludes fork pull requests. No hosted scan, Actions run, new scanner, external project installation or dependency change was requested or performed. No separate root build, type-check or lint script is configured.

### Implementation 2 findings review

Independent reviews covered correctness, security, architecture, compatibility and simplicity. Rechecks included the original failure cases.

| Severity | Finding and impact | Status and verification |
| --- | --- | --- |
| High | New `visual_standards.py` and `guided_packages.py` initially allowed layout targets in formatting-only work and incomplete amendments to displace prior scope. | Fixed. Require component authorization, prior receipt and full replacement coverage. Rejected, missing and exception cases preserve previous terms. Regression checks passed. |
| High upstream | Existing pypdf 7.1.1 font map advisory in the optional document lock. | Open maintenance. No untrusted text extraction in this change. Test and refresh to 7.2.0 or later in the lock environment. |
| Moderate upstream | Existing Pillow 13.0.0 ImageMath advisory. | Open maintenance. The changed rendering path does not use ImageMath. Monitor the upstream fix. |
| Medium | New guide bindings could mix subviews, rely on an unrelated sample, round exact measurements, accept a boolean in place of a number or disagree with a retained exception. | Fixed in the measurement, guide and frozen approval checks. Exact context, active selector, explicit limits, type checks and baseline preservation passed. |
| Medium | New `guided.py` extension checks could reject a new mapping or lose unchanged blocked rows. | Fixed. Only additive mappings are allowed on extension. Existing observations stay pinned. Independent recheck passed. |
| Low | Narrow comparisons, long PDF groups and unverified labels could make changes hard to read. | Fixed by stacking small-screen examples, keeping headings with content, repeating table headers and labeling measurement status. Rechecked in Chrome and PDF. |

## Implementation 1 · dependency review

Starting point • `325d5db` on `ThoseGormans/web-style-system`. Reviewed the tracked tree for phase numbers, names, steps, prompts, grants, package bindings, report projections, timers and stored records. The skill remains self-contained.

| Area | Dependencies and disposition |
| --- | --- |
| Selection and progression | [owner_workflow.py](skills/web-style-system/scripts/owner_workflow.py) owns the versions, labels, approval transitions, release keys and gate. `guided.py` and `owner_flow.py` use it for start, resume, approval, routing, handoffs, corrections and progress. `phase3_review.py` separates local acceptance from the release invitation. Both direct and pre-recorded acceptance reach the same hold. |
| Packages and evidence | `guided_packages.py`, `implementation_evidence.py`, `stage1.py`, `phase1_*`, `phase2_review.py`, design-guide and worksheet helpers retain package stages 1–3, hashes, inspection, tests and permission boundaries. `AI-RELEASE-PROMPT.md` and historical `CODEX-*` names remain private artifacts. A package cannot advance the controller. |
| Persistent observations | `results_objects.py`, `object_*`, `results_styles.py`, approvals, coverage and the existing worksheet supply canonical IDs and measurements. [visual_records.py](skills/web-style-system/scripts/visual_records.py) extends the private journal with measured boxes, relationships, independent observations, missed causes and regression evidence. `results_tracking.py` preserves unknown history and repeat-visit timing. |
| Release and protection | `phase4_review.py`, `phase4_protection.py`, `verify_phase4.py` and `final_results.py` retain stable imports. Protection changes, outcome recording, dashboard registration and publication require release eligibility. `project-protection.mjs` and `project-verify.mjs` still enforce file and consent boundaries. Old grant and preparation fields keep their original meaning. |
| Dashboards and reports | `verify.py`, `verify_review.py`, `verify_dashboard.py`, dashboard CSS and JavaScript preserve the historical `phase4.json`, `phase4-published.json`, `phase4` projection and private links. Versioned projections select timing labels in `verify_dashboard.mjs` and `results_pdf.py`. Historical identities remain stable. No new live V12 release dashboard exists. |
| Other readers | Verify, hooks, scoped corrections, central stylesheet transactions, preferences, usability, specialist, platform, portfolio and enterprise reviews retain their independent checks and opt-outs. They cannot promote a review. `install-package.mjs` checks new source files without requiring them in an older installation. |
| Guidance and examples | `SKILL.md`, agent defaults, workflow and guided references, owner decisions, phase summaries, protection and release templates distinguish versions. Published process examples, numbered Cedar Studio PDFs, sample builders, older validation records and release history keep four-phase numbering. No example was republished. |
| Regressions | Historical guided, Phase 3, Phase 4, protection and report tests still exercise the old record shape. New workflow, migration, real package, clarification, timing, PDF and dashboard tests exercise new behavior and refusal paths. |

## Validation · December 27, 2026

- **Results across local runs** · All 229 Node checks passed. Of 1,237 distinct Python tests, 1,233 passed, two had setup errors and two skipped. The final affected run passed all 201 tests, including all 16 new workflow tests. Counts use the latest result for each case. Staged changes passed `git diff --cached --check`.
- Node 26.14.0 with installed Playwright and Chrome 159 ran `node --test`. All 229 checks passed, including the two offline browser checks. The sandbox initially blocked Windows link creation. Local reruns used disposable fixture permissions.
- Python 3.12.14 ran `python -m unittest discover -s tests -p "*_test.py"` and focused reruns. The first run outside the sandbox covered 1,221 cases before the 16 new workflow tests. It had eight errors and three skips. Five local Git cases passed under isolated Git settings. A correction fixture saw the skill change during the run and passed with stable files. The optional capture passed with installed Chrome.
- Two existing tests errored at Windows file-link setup in `tests/verify_state_test.py:203` and `tests/verify_review_test.py:288` (WinError 1314). The same missing privilege skipped `tests/style_standard_pdf_test.py:141`. The dedicated Chromium 151 and driver required by `tests/preference_compatibility_test.py:68` were unavailable. Recheck these four cases in compatible environments.
- The closed-gate test detected an in-memory change forcing the gate open. With normal code, it rejects release, preparation, protection, simulated results and fabricated success. The real inspected-package test exercises the same local result on both workflows. No independent visual verdict was generated.
- Compared `325d5db` with the implementation using the same fictional data, UTC, offline Chrome, desktop 1440 × 960 and mobile 390 × 844. Overview, final results and scrolled timing sections matched byte for byte in all six capture pairs. Back navigation worked without browser errors or horizontal overflow. Legacy overview and detailed PDFs and all five page renders matched byte for byte. The synthetic dashboard omitted PDF links. PDF rendering was tested separately. These comparisons cover legacy output only. David retains visual acceptance.
- Optional local document libraries differed from the lock for ReportLab (4.4.9), pypdf (6.10.0), pypdfium2 (5.14.0) and pdfplumber (0.11.9). Pillow matched 13.0.0. The dependency-input check verified all ten hash-pinned packages and five direct pins. The optional video project’s pnpm audit reported zero advisories across 389 dependencies. The core Node skill has no npm runtime dependencies.
- CodeQL, Gitleaks, ClamAV and pip-audit were unavailable locally. No tools were installed, no code was uploaded for scanning and no hosted runs were requested. Managed CodeQL excludes fork pull requests. Local checks do not establish hosted scan status. No separate root build, lint or type-check script exists. The optional video authoring project was unchanged.
- A limited local pattern scan covered the 799 candidate files and 2,492 blobs and commit records reachable from the original 254 commits. It skipped binary content. The only matches were deliberate refusal inputs in unchanged `tests/catalog_pdf_test.py:105` and `tests/pack.test.mjs:57`, both in the tree and history. No credential exposure was confirmed. All 274 Python files and six changed JavaScript modules parsed. All 924 relative file links checked in changed Markdown resolved.
- Independent review covered workflow correctness, architecture, authorization, security and simplicity. Reviewers rechecked scoped acceptance, read-only recovery, historical behavior and the new milestone labels after fixes.
- Only local synthetic reviews were exercised. No live client, delivery, target project installation, real user account, physical device or screen-reader validation was performed.

## Findings review

| Severity | Finding and affected area | Disposition |
| --- | --- | --- |
| High upstream | Existing pypdf 7.1.1 pin in [document dependencies](tools/requirements-docs.txt). [Advisory](https://github.com/advisories/GHSA-vxwm-8m4v-3m2w) concerns memory use during font map loading. | Open dependency maintenance. No untrusted text extraction found in the changed flow. `usability_reports.py` extracts from its generated buffer and `verify_reports.py` counts pages. Refresh the lock to a tested patched version (7.2.0 or later) in the documented build environment. |
| Moderate upstream | Existing Pillow 13.0.0 pin. [Advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) concerns ImageMath arithmetic. | Monitor for a patched release. No use of ImageMath found. Neither dependency changed here. Advisory checks used public PyPI release metadata for the ten locked document packages and four audio pins. |
| Medium | New workflow edge cases in `guided.py`, `owner_workflow.py` and `phase3_review.py` could overstate acceptance, invite a correction from an acknowledgment or lose progress after tighter limits. | Fixed. Require the scoped accepted report, validate the saved decision, preserve stricter restrictions and refuse unauthorized edits. Damaged receipts trigger recovery. Another owner's acceptance stays pending in the new progress display. |
| Medium | New copy migration could reconstruct missing baselines, repeat a displayed choice or restart after a lost copy. | Fixed. Only actual approvals capture a baseline. Preserve prior display identity, reserve the destination, write a private exclusive copy and keep the source unchanged. Recovery and migration regressions pass. |
| Low | Legacy recovery phase label and new read-only guidance could disagree with the eligible next action. | Fixed. Use the verified step and retain read-only instructions. |

This historical checkpoint predates the independent checker and five-phase dashboard described above. Every project release still needs its applicable separate authorization.
