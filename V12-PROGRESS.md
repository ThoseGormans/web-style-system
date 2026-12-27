# V12 · Independent Visual Validation

**Development progress** · `[█░░░░░]` 1 of 6 implementation phases complete on `develop`. Each block means one finished phase. Phases differ in size. No release has been published.

**Where an owner stops today** · New reviews save local acceptance in owner Phase 3 and wait at owner Phase 4. The separate visual check is still in development. An earlier four-phase review can continue on its original terms.

## Six implementation phases

Update each row with its actual checks, findings and remaining work before moving on. A full bar means the defined scope is implemented and reviewed. Validation gaps stay visible below.

| Development phase | Progress | Depends on | Completion criteria | Validation and open work |
| --- | --- | --- | --- | --- |
| 1. Foundation and workflow architecture | `[██████████]` Complete | Existing four-phase contract and evidence | Versioned transitions, persistent records, owner guidance, safe migration, progress and a closed release gate | Implemented. See the tests, resolved defects and environment limits below. |
| 2. Comprehensive visual design standards | `[░░░░░░░░░░]` Pending | 1, shared CSS and frozen worksheet | Define reviewable rules for objects, relationships, geometry, states and responsive conditions. Preserve scoped approvals and exceptions. | Unstarted. Validate examples, rule coverage, overrides, unknowns and earlier packs. |
| 3. Enhanced discovery and auditing | `[░░░░░░░░░░]` Pending | 1–2, approved standards | Reconcile conditions, objects and relationships with rendered checks. Retain unverified scope. | Unstarted. Test equivalent occurrences, unavailable views and interrupted batches. |
| 4. Implementation verification and correction | `[░░░░░░░░░░]` Pending | 1–3, selected changes | Verify approved versus implemented objects and affected consumers. Preserve scope during correction and retest. | Unstarted. Test evidence freshness, missed cases, recovery and regressions. |
| 5. Independent cross-validation | `[░░░░░░░░░░]` Pending | 1–4, accepted local candidate | Verify independent provenance, matching scope, complete coverage and resolution of discrepancies. Permit only eligible handoffs. | Unstarted. The gate stays closed. Test incomplete, reused, stale, conflicting and valid results. |
| 6. Dashboard, reporting, documentation and release | `[░░░░░░░░░░]` Pending | 1–5 and separate release authority | Integrate the owner experience, reports, history and protected release process. Respect existing project policies. | Unstarted. Test accessibility, responsive views, historical comparisons, reporting and authorized release controls. |

## Five phases for application owners

These are the **owner** phases. No application review was started for this work. The bars below illustrate the state after a local acceptance in a synthetic V12 test. They count workflow milestones. They do not indicate how many objects were inspected.

| Owner phase | Example progress | Meaning |
| --- | --- | --- |
| 1. Define Visual Standards | `[██████████]` | Selected standards approved |
| 2. Audit Application | `[██████████]` | Selected local plan approved |
| 3. Implement and Verify | `[██████████]` | Local result accepted |
| 4. Independent Cross-Validation | `[░░░░░░░░░░]` | Separate check pending |
| 5. Release and Protect | `[░░░░░░░░░░]` | Locked |

For the actual bars use [guided progress](skills/web-style-system/references/v12-foundation.md#owner-milestones). Use the [owner handoff](skills/web-style-system/references/owner-flow.md) and [explicit, reversible migration](skills/web-style-system/references/v12-foundation.md#reversible-migration). Existing reviews stay on their original version by default.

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

The independent checker, automatic discovery of every visual relationship and the finished five-phase dashboard remain future work. None of the checks above authorizes release.
