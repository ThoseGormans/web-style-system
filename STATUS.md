# Web Style System development status

## V12 · Independent Visual Validation

Follow [implementation progress](V12-PROGRESS.md) for the six development phases. [New reviews](skills/web-style-system/references/owner-flow.md) use five owner phases and a [private dashboard](skills/web-style-system/references/owner-dashboard.md). Independent replay establishes eligibility for the separate owner release decision.

## Earlier four-phase releases

Earlier four-phase reviews include a visual design guide, individual object tracking and automatic final results. [Four-phase workflow](docs/README.md#earlier-four-phase-reviews) · [Cedar Studio examples](README.md#see-what-you-get)

The design guide and reporting changes reached `main` in [PR #20](https://github.com/ThoseGormans/web-style-system/pull/20). [PR #21](https://github.com/ThoseGormans/web-style-system/pull/21) added downloadable examples. Both changes were reconciled with `develop`. Existing installations can follow the [update instructions](docs/INSTALLATION.md#update-a-project-copy).

## Historical release candidate · Design guide and final results

The entries below describe the checks and decisions at the time. Later entries appear first.

Owners can review the proposed design on full pages, approve the package, and see which objects changed. The final report separates verified results from missing evidence. Older reviews keep their approvals.

Local validation covered 1,443 distinct tests across Windows and Linux. All four previously blocked checks passed in their dedicated environments. A repeated capture matched all 12 sample images. See [release checks](VALIDATION.md#release-candidate-checks) for coverage and limits.

At this checkpoint the previous release had been squashed on main. Its files matched the earlier develop snapshot. Reconciliation and owner approval were pending at the time and are now complete.

## V11.4 · Record final regression results | Built and tested


- `VALIDATION.md` and `docs/V11-4-VALIDATION.md` record 1,383 distinct passes. Linux passed 214 Node and 1,164 Python tests. Windows passed the exact 5 remaining tests, including Chrome 151. No failures or pending tests remain.
- All 310 runtime and test files matched across 7 copies. All 315 local links in the changed documents resolved.
- The audit withheld a repair while the widths conflicted. It proposed 1 text correction after the widths agreed. The final check verified all 4 buttons. The upgrade and rollback trial preserved 36 file hashes.
- The workflow files match `fff9094`. No application, approval or exception changed. No merge or deployment occurred.

## V11.4 · Verify all 5 platform tests and remove the temporary workflow | Tested


- Removed `.github/workflows/wss-v114-acceptance.yml`. All 4 Windows tests passed. Chrome 151 on Windows passed the unchanged inherited controls test. No platform tests remain pending.
- `docs/V11-4-VALIDATION.md` links the jobs, including the Linux session error and the successful retry. Chrome 158 passed 60 rendered cases across 3 widths. All 14 worksheet tests passed.
- `CHANGELOG.md`, `docs/OBJECT-WORKSHEET.md` and `references/object-capture.md` explain measurement conflicts. All 112 additional checks preserved the original evidence and decisions.

## V11.4 · Retry the browser test on Windows


- All 4 Windows replacement tests passed in run 50331785936. Linux ChromeDriver rejected session creation before the compatibility assertions.
- Updated the temporary `.github/workflows/wss-v114-acceptance.yml` to run the unchanged Chromium 151 test on Windows. Separate button checks use the Linux runner browser. The workflow passed syntax checks.

## V11.4 · Run the approved temporary platform checks


- `.github/workflows/wss-v114-acceptance.yml` targets 4 Windows tests, inherited controls in Chrome 151 and supplemental button checks.
- Validated YAML, shell syntax and embedded Python. Limited both jobs to the approved repository and starting revision. Results pending.

## V11.4 · Reject inconsistent button dimensions | Built and tested


- `verify_buttons.py` compares rendered width and height across the preview, inventory and geometry. The check allows 0.5 CSS pixels for rounding.
- `object_capture.py` withholds conflicting geometry from the worksheet. Other controls retain their own results.
- `tests/v114_objects_test.py` reproduced 15 failures. All 47 focused tests passed after correction. The 60px and 120px conflict now leaves 1 of 4 buttons open.

## V11.4 · Document the 6 corrections and verify the package | Built and tested

- `README.md`, `docs/README.md`, `docs/OBJECT-WORKSHEET.md` and `docs/process/01-define.md` through `04-release.md` explain how to find a missed button and keep prior choices.
- `CHANGELOG.md`, `REQUIREMENTS.md`, `VALIDATION.md` and `docs/V11-4-VALIDATION.md` record the scope, upgrade checks and remaining limits. All 610 local links resolved across 36 pages.
- The full retest passed 214 Node and 1,161 Python tests with 0 failures. The 5 skips require Windows or Chromium 151. All 371 package and test files matched the tested copy.
- The final staged copy passed all 214 Node and 63 focused Python checks. Reopening a synthetic approval from `6851da5` preserved all 32 file hashes. Live browser, native assistant and owner acceptance remain open. No application changes, merge or deployment.

## V11.4 · Connect the installed workflow to the worksheet | Built and tested

- `SKILL.md`, `references/phase1-bulk.md`, `object-capture.md` and `object-inventory.md` describe both inventories, decision limits, source evidence and the read-only view.
- `phase2-summary.md`, `implementation-evidence.md`, `phase4-protection.md` and `installation.md` cover reconciliation, full measurements, rechecks and upgrades.
- All 214 Node tests passed. A temporary linked test path prevented Node from starting the audit command. The installer requires real directories. Retesting from the actual installation passed all 50 V11.4 Python tests. Rollback restored 180 files. No saved decision changed. All 591 local links resolved.

## V11.4 · Preserve overlapping decisions through implementation | Built and tested

- `object_audit.py` holds a proposed property change when another decision protects it in the same view. Independent properties stay eligible.
- `phase2_review.py` shows 1 measured text size and its target. It omits raw labels and selectors.
- `tests/v114_audit_test.py` reproduced the overlap and the missing measurements. All 33 checks passed after correction. The simulated ledger verified 2 fixes and 4 buttons. A later change to a different button reopened that row.

## V11.4 · Give owners a private worksheet view | Built and tested

- `guided.py` and `object_view.py` can print a read-only HTML snapshot sorted by style and page. A filter isolates open rows. Unknown measurements and source locations remain explicit.
- `tests/v114_sheet_test.py` checks escaped content, missing rows, source lines and the unchanged approval. `install-package.mjs` and `tests/install_managed.test.mjs` protect the viewer during upgrades.
- All 214 Node tests and 8 focused Python tests passed. A disposable upgrade from 180 to 182 files preserved the saved decisions. Rollback restored every prior file.

## V11.4 · Build the repair list from measured worksheet rows | Built and tested

- `object_audit.py`, `guided_packages.py` and `phase2_review.py` reconcile measurements before the audit summary. Verified differences become pending proposals. Duplicate, unpaired and protected changes stay on hold.
- `guided.py` reads audit results beside original decisions. `page-audit.mjs` and `implementation_evidence.py` resolve objects beyond the preview. Old report replay uses the original comparison only for sealed records.
- `install-package.mjs` recognizes the exact 180-file package from `6851da5`. `install_managed.test.mjs` checks refusal of an incomplete upgrade.
- `tests/v114_audit_test.py` first reproduced 0 findings with a 14px label. Added tests exposed duplicate proposals, partial scope and a later selector missing from the preview. Retest passed 65 Python and 51 Node checks. Two confirmed differences shared 1 prompt and produced exactly 2 selected fixes.

## V11.4 · Show all open worksheet entries | Built and tested

- `phase3_review.py` and `verify_review.py` show every open row. The private comparison includes available images and all measured differences.
- `verify_metrics.py` keeps affected pages unverified when objects are open. `verify_dashboard.mjs` and `verify_dashboard.css` show open counts, evidence links and recheck scope.
- `tests/v114_visibility_test.py` and `tests/v114_visibility.test.mjs` first reproduced hidden differences and a false page match. All 82 Python and 23 Node checks passed on the staged copy.

## V11.4 · Check button geometry and other styled objects together | Built and tested

- `collect-dom.js` and `object_capture.py` retain separate control and component inventories beyond the 500-item preview. They validate optional stable identifiers and hold incomplete captures.
- `object_review.py` and `verify_buttons.py` compare visible controls, geometry and assigned styles. A new link or a clipped sibling now remains open.
- `tests/v114_objects_test.py` and `tests/v114_objects.test.mjs` cover missing observations, moved objects, protected dimensions and collection limits. Isolated tests passed 89 Python and 18 Node checks. The synthetic import retained all 502 objects.

## V11.4 · Protect the measured Phase 1 baseline | Built and tested

- `object_inventory.py` checks current values, IDs and geometry against the original evidence. It records verified source locations and override flags when supplied.
- `stage1.py` marks new worksheet builds and checks earlier receipts using their original format.
- `tests/v114_baseline_test.py` reproduced a retained 11px label with a 16px reference. The corrected build rejected the conflict. All 76 isolated tests passed.

## V11.4 · Refresh worksheet counts after a recheck | Built and tested

- `verify_phase4.py` uses the latest measurement for the current worksheet and revision. A recheck does not count as another edit.
- `tests/v114_recheck_test.py` first reproduced stale counts in both directions. The isolated retest passed 60 Python checks.
- A simulated page check went from 4 matches to 3 and back to 4. A cached repeat preserved 4 matches and 1 edit. The approval bytes stayed unchanged.

## V11.3 · Document the worksheet and record regression results | Built and tested

- `docs/OBJECT-WORKSHEET.md`, `docs/README.md` and `docs/process/01-define.md` through `04-release.md` show the owner how 1 missed button remains open.
- `SKILL.md`, `templates/GUIDED-DECISION.md` and the references `phase1-bulk.md`, `object-inventory.md`, `implementation-evidence.md` and `phase4-protection.md` describe private checks, preserved decisions and later edits.
- `docs/V11-3-VALIDATION.md` records 210 Node and 1,111 Python passes, 0 failures and 5 platform skips. The final package passed all 210 Node tests and 26 affected Python checks. All 584 local links resolved. Printed example panels fit 320, 390 and 860 pixels. Live browser, native assistant and owner acceptance remain unverified. No application edits, merge or deployment.

## V11.3 · Upgrade an original V11.3 checkout without losing prior choices | Built and tested

- `install-package.mjs` now recognizes the exact 175 files from `828bafe`. `installation.md` lists the known versions. A missing installer receipt on an original copy first reproduced a refusal.
- `install_managed.test.mjs` checks all 3 new modules and a changed file without a receipt. All 210 Node tests and the Python installation test passed.
- Direct preflight from the original V11.3 copy passed. Upgrade and rollback preserved approval and configuration bytes. CRLF conversion remained compatible. A single extra byte correctly stopped recognition.

## V11.3 · Use the same object decisions during implementation and later edits | Built and tested

- `guided.py`, `guided_packages.py`, `object_review.py` and `implementation_evidence.py` carry approved targets and original values forward. Verify every mapped object and flag missing, extra or changed controls. Keep current grants no edit.
- `verify.py`, `verify_state.py`, `verify_capture.py`, `verify_hooks.py` and `install-package.mjs` connect private worksheet checks to authorized edits, runtime identity and installation.
- `phase3_review.py`, `verify_review.py`, `verify_metrics.py`, `verify_phase4.py` and `verify_dashboard.{mjs,css}` show the affected object IDs, paired evidence, totals and incomplete checks.
- `object_review_test.py`, `object_summary_test.py` and `phase4_dashboard.test.mjs` cover omissions, scope, measured differences, stale totals and escaped labels. Resolved duplicate counts across styles and components and rejected a changed keep-current record. Staged tests passed (23 Node and 140 Python).

## V11.3 · Capture every observed button in Phase 1 | Built and tested

- `collect-dom.js` and `object_capture.py` retain and check structural button measurements past the 500-component sample. Hidden controls and unsupported surfaces remain explicit gaps.
- `object_inventory.py` and `stage1.py` generate and verify the versioned private worksheet. The original pack verification path still handles earlier receipts.
- `object-capture.md`, `object-inventory.md` and `phase-one-source-and-visual.md` describe the inputs and evidence limits.
- `object_capture.test.mjs`, `object_capture_test.py` and `object_inventory_test.py` cover collection, repeated controls, invalid bindings and receipt changes. Staged tests passed (4 Node, 69 Python including existing Phase 1 and guided tests). Browser tests used a simulated document.

## V11.3 · Guides and regression evidence | Built and tested

- README.md keeps the installation pitch and one start request. docs/README.md links the owner, troubleshooting and developer guides.
- BEGINNERS-GUIDE.md and INSTALLATION.md give short steps. ADVANCED-SETUP.md, REVIEW-EXAMPLES.md and TROUBLESHOOTING.md hold alternatives and recovery.
- PROJECT.md, PAGE-VERIFICATION.md and process/04-release.md explain the dashboard and checks.
- SKILL.md, central-styles.md, phase4-protection.md and verify-runtime.md connect setup, discovery, resumed work and automatic evidence.
- CHANGELOG.md, REQUIREMENTS.md, VALIDATION.md, docs/V11-3-VALIDATION.md and docs/v11-3/performance.json record scope, test results and 12 paired timing runs.
- Regression passed 202 Node and 1,069 Python tests. 4 Windows-only cases and 1 Chromium case could not run. No failures.
- Repeated all 202 Node checks and 27 integrated Python checks on the final package. Checked 516 local links across 24 Markdown pages.
- The installed upgrade preserved the original files and approvals. 4 separate watcher runs detected all 4 changes and reported incomplete browser evidence.
- Native editor delivery, browser timing, live layout and owner acceptance remain open. No QA or production deployment.

## V11.3 · Installed application checks | Built and tested

- install-package.mjs now rejects updates missing any new flow, protection or correction entry point.
- install_managed.test.mjs reproduced an unsafe partial package before the fix. The retest refused all 4 damaged updates.
- v113_installed_test.py checks discovery, a saved review, stale setup, recovery and installation identity across actual CLI processes.
- All 22 Node and 5 Python checks passed. The application approval, standard, plan, exception, opt-out, hooks and checkpoint retained their original bytes.

## V11.3 · Guided decisions and instruction review | Built and tested

- guided.py and owner_flow.py start or reopen the matching checkpoint and show the next action without granting permission.
- phase2_review.py and phase3_review.py simplify new replies. Earlier messages keep their original verification rules.
- phase4_protection.py and project-protection.mjs group possible conflicts and show both choices. They preserve settled rules and hold ambiguous text.
- owner-flow.md, guided.md and guided-records.md describe the flow. v113_guided_test.py and v113_conflict.test.mjs cover old and new checkpoints.
- All 137 Python and 19 Node tests passed. Review complex free-form instructions manually.

## V11.3 · One-command installation and upgrades | Built and tested

- install.mjs selects the project copy. install-package.mjs checks package contents, backup identity and recovery.
- install-runtime.mjs checks available Python and report tools without installing them or loading project startup files.
- references/installation.md explains setup, updates, recovery and opt-outs. tests/install_managed.test.mjs covers integrity and interruptions.
- 21 installer tests passed. Separate checks restored exact c626795 and dd9c2b3 files with LF and simulated CRLF line endings.
- Existing permissions remain separate from setup. A new check must confirm delivery after an update.

## V11.3 · Affected page performance | Built and tested

- verify_state.py parses identical sources once per snapshot and traces shared inputs once per distinct dependency set.
- Ambiguous imports, dynamic calls and missing Sass dependencies stay visible. Approval checks compare every recorded digest.
- tests/v113_performance_test.py adds dependency and cache checks. tests/v113_performance.py compares identical results across 12 paired runs.
- 126 tests passed. Local medians on 500 view variants changed from 40.656 to 26.698 ms for inventory, 1.385 to 0.290 ms for impact and 39.710 to 4.494 ms for approval validation.
- The timing trial excludes rendering and editor delivery.

## V11.3 · Scoped CSS corrections | Built and tested

- correction_engine.py checks every consumer before a correction. A new opt-out during a recheck causes rollback.
- correction_transaction.py and verify.py return the rules, changed values, affected views and restoration status for this run.
- tests/correction_pipeline_test.py adds scope, preview, rollback, interrupted work and shared declaration checks.
- 89 correction and verification tests passed. 3 Windows-only transaction cases could not run on Linux.

## V11.3 · Phase 4 dashboard | Built and tested

- verify_phase4.py separates complete comparisons from attempts and tracks automatic coverage, measured matches, timing and confirmed restorations.
- verify_dashboard.mjs and verify_dashboard.css show the check status first. Expand the counting rules and history when needed.
- phase4_dashboard_test.py and phase4_dashboard.test.mjs cover incomplete evidence, timing exclusions, rollback gaps and the owner view.
- 106 Python and 39 Node checks passed. The offline example opened 6 comparison images and 12 local links.
- Matched print views used the same fixture at 320, 390 and 630 pixels. Live browser layout and owner acceptance remain open.

## V11.3 · Project discovery | Built and tested

- project_discovery.py and style_scan.py identify candidate projects, frameworks, shared files, route patterns and stylesheets without executing application code.
- references/project-discovery.md describes discovery gaps and the handoff to the style inventory. No suggestion becomes an approval.
- tests/project_discovery_test.py covers new and existing projects, multi-project scope, ambiguous imports, unsafe links and private names.
- 121 discovery, style and preservation tests passed. 1 Windows-only test did not run on Linux. Confirm runtime routes during capture.

## V11.3 · Automatic check evidence | Built and tested

- verify.py, verify_hooks.py and verify_protection.py bind each fresh automatic result to its setup, revision and session.
- The doctor and self-test commands separate opt-outs, manual checks, configuration, missing evidence and active protection.
- tests/v113_protection_test.py checks restarts, different sessions, missing evidence, altered results and permission changes.
- 60 tests passed in an isolated snapshot. Two foreground watcher sessions detected two edits. Both reported incomplete browser evidence.
- The Codex and Claude callback inputs and positive status classification used fixtures. Live client delivery remains unverified.

## A shorter introduction for new users | Built and tested

- README.md leads with a shared button example, the install link and 3 benefits.
- docs/INSTALLATION.md includes a short first request and distinguishes regular installs from the Phase 4 preview.
- docs/EXAMPLES.md holds the 6 tested views, rollback evidence and dashboard example.
- docs/README.md links the setup, project, security and support guides.
- Checked 170 local links and assets on 6 pages, including 40 section links. All 22 previous destinations remain accessible.
- All 9 installer and publication tests passed. The offline previews fit 320, 390 and 860 pixels.

## Owner guide and regression evidence | Built and tested

- README.md, REQUIREMENTS.md and docs/README.md connect the benefits to Phase 4 and its measures.
- docs/BEGINNERS-GUIDE.md, docs/PAGE-VERIFICATION.md, docs/PROJECT.md and docs/process/04-release.md explain owner decisions and limits.
- docs/assets/phase4-orders.png shows the fictional 26px and 14px comparison from the sample review.
- In skills/web-style-system, SKILL.md and references/phase4-protection.md define startup, approvals, ongoing checks and recovery.
- The references central-styles.md, phase3-summary.md, guided.md, guided-records.md, release.md, workflow.md and verify.md route existing workflows to Phase 4.
- Templates START-RELEASE.md and PHASE-COMPLETION.md separate the dashboard and release result.
- tests/assistant_install.test.mjs verifies the new resources for Codex, Claude Code and portable installs.
- The full Python rerun passed 1,025 checks. Existing platform conditions skipped 4 Windows checks and 1 Chromium check.
- All 179 Node checks passed. Later targeted checks passed for the updated template, installer and dashboard text.
- Checked 395 local links and assets across 23 Markdown files, excluding 104 generated line anchors. All resolved.
- Reviewed offline README layouts at 320, 390 and 860 pixels. Inspected the sample page, report, email and both generated PDF pages.
- No live client, hosted GitHub rendering, customer data, mailbox, production or QA deployment. Human acceptance remains open.

## Shared stylesheet maintenance and dashboard labels | Built and tested

- skills/web-style-system/templates/DESIGN-PROTECTION.md calls for one approved shared change and protects frozen standards.
- skills/web-style-system/scripts/verify_dashboard.mjs uses singular labels for single edits, results, rules and affected views.
- tests/project_protection.test.mjs and tests/phase4_dashboard.test.mjs check both changes.
- 71 Python tests for setup and paired reviews passed. All 179 Node checks passed, including the new label check.
- The combined synthetic demo showed 1 edit, 1 approved replacement and 2 output differences. All 6 preview images and 12 displayed file links opened in the offline test.

## Phase 4 startup and ongoing design protection | Built and tested

- In skills/web-style-system/scripts, guided.py and phase3_review.py start a private dashboard at the approved handoff. Local preparation and release permission stay separate.
- phase4_protection.py connects the owner's decisions to the previewed instructions. A changed file requires a fresh review.
- verify_phase4.py, verify.py and verify_dashboard.py preserve edit history and publish matching HTML and JSON.
- verify_dashboard.mjs and verify_dashboard.css show changes, coverage, permission status and paired evidence for pages, reports and emails.
- tests/phase4_dashboard_test.py, tests/phase4_protection_test.py and tests/phase4_dashboard.test.mjs cover startup, consent, recovery, recorded counts and feedback.
- All 53 related Python checks passed. All 178 Node checks passed. A combined fictional project recorded 1 page edit and 2 output reviews.
- Recovered missing approval questions and separated permission from confirmed delivery. No changes reached an application or test site.

## Show the owner what differs | Built and tested

- Under skills/web-style-system/scripts, verify_reports.py and verify_review.py compare approved and current views. They describe measured differences in plain language.
- verify_metrics.py, verify_hooks.py and verify.py add the findings and validated review links to existing feedback.
- skills/web-style-system/references/visual-mismatch.md covers pages, emails, print and generated PDFs.
- tests/verify_review_test.py and tests/verify_stop_summary_test.py exercise supported, missing, stale and altered inputs. They also cover a PDF issue with button measurements.
- First regression exposed 3 problems. Corrected scaled PDF handling, origin checks and unnecessary imports during a local lookup.
- All 23 focused Python checks passed after recovery for an unreadable receipt. Inspected 3 fictional sample comparisons. No live client or browser check.

## Project instructions | Built and tested

- scripts/project-protection.mjs and scripts/project-verify.mjs check existing rules and update only the approved text. Both live under skills/web-style-system.
- templates/DESIGN-PROTECTION.md under that skill covers new and changed pages, reports, PDFs and emails.
- tests/project_protection.test.mjs covers preview, approval, refusal, changed files, duplicate prevention and recovery.
- All 23 Node checks passed for protection and project verification. No customer instructions changed during testing.

## README refresh | Built and tested from dd9c2b3

- README.md explains the benefit with a shared button color change and a separate rollback test.
- docs/assets/shared-action.svg illustrates the approved color change on Orders and Returns.
- docs/INSTALLATION.md collects installation steps, example prompts and previous installer results.
- docs/EXAMPLES.md collects the 4 phases, sample reports, video and local demo.
- docs/PROJECT.md preserves the feature history, test commands, license, credits and support links.
- docs/AI-COMPATIBILITY.md points readers to the new installation guide and history.
- An initial check caught a moved contribution link. The corrected draft passed all 141 local link and asset checks.
- 9 Node installation and publication tests passed. All 18 existing Phase 4 review tests passed on synthetic records.
- The local server returned 5 exact files and 5 correct header responses. It rejected 20 write requests and 3 invalid paths.
- The archived screenshots matched all 14 recorded hashes. No live site was checked.
- Offline Markdown previews at 320, 390 and 860 pixels fit the available width. Visual acceptance and live GitHub rendering remain open.
- The initial check identified missing dashboard startup and style decisions. The Phase 4 changes above address both.
- No application, workflow or release changes.

## Plain owner messages and Phase 4 verification | Built and tested on develop from 3d09631

- scripts/phase4_review.py checks destination evidence and produces a short result with a verified link only when the approved changes are visible.
- scripts/guided.py binds the address and required checks before acceptance, keeps the technical record private and prevents repeated delivery.
- scripts/phase2_review.py and phase3_review.py simplify new messages and preserve the exact wording of previously displayed approval requests.
- tests/phase4_review_test.py covers the new completion rules, changed observations, unsafe addresses and earlier approvals.
- tests/guided_test.py, guided_journey_test.py, phase2_review_test.py and phase3_review_test.py separate owner wording from private records.
- tests/assistant_install.test.mjs checks that the new helper and instructions are available in each installation.
- The new tests initially reproduced the unconditional follow-up, missing destination proof and unfiltered review links.
- Focused review and controller checks passed after correcting the link fixture, preserving earlier observations and removing ambiguous approval text.

- tests/guided_packages_test.py exercises the command line with generated reports, a simulated outcome and no further prompt.
- SKILL.md, agents/openai.yaml, README.md, REQUIREMENTS.md and docs/BEGINNERS-GUIDE.md describe availability, remaining checks and when the owner can finish.
- references/release.md and guided-records.md specify address and version checks, original outputs, owner review and recovery without repeating delivery.
- references/workflow.md, guided.md, phase2-summary.md, phase3-summary.md and assistant-compatibility.md keep evidence separate across clients.
- templates/PHASE-COMPLETION.md, GUIDED-DECISION.md, START-STYLE-REVIEW.md, START-PAGE-AUDIT.md, START-IMPLEMENTATION.md and START-RELEASE.md align the four phase endings.
- Final affected regression suites on Linux passed 222 Python and 57 Node tests with no skips. The staged credential scan found no matches.
- All 27 links on edited lines resolved. The two example PDFs absent from the partial checkout were checked at the original revision.
- Six synthetic outcomes passed 18 offline layout checks at 320, 390 and 1280 pixels. GFM conversion preserved the exact intended link or no link. The 390-pixel ready example was visually inspected.
- The local Chromium launcher lacked its executable. The fallback used Pandoc and PyMuPDF. It did not verify a browser session, live site, user access or human acceptance.
- Results came from isolated example files and generated reports. Previous Windows and browser evidence remains separate. Native editor delivery remains unverified.
- No customer application change, new workflow, merge or deployment. Existing approvals and restrictions remain in effect.

## Phase 3 and phase handoffs | Built and tested on develop from 4876dbe

- scripts/guided.py separates local verification, owner acceptance, corrections and the Phase 4 invitation. It never performs release operations.
- scripts/phase3_review.py selects up to 2 inspected image pairs, reports material limits and restricts release prompts to eligible test destinations.
- scripts/guided_packages.py limits correction edits to the requested items while retaining full verification scope.
- scripts/implementation_evidence.py derives required regression and security results from the source-bound test record.
- scripts/phase2_review.py supplies safe follow-up prompts for read-only and empty reviews. Authorized implementation stays local.
- SKILL.md, agents/openai.yaml, README.md, REQUIREMENTS.md and docs/BEGINNERS-GUIDE.md explain the owner experience.
- references/phase3-summary.md, phase2-summary.md, guided.md, guided-records.md and workflow.md describe the exact review sequence.
- references/apply.md, implementation-evidence.md and release.md retain private evidence and separate local approval from release authorization.
- templates/PHASE-COMPLETION.md, START-STYLE-REVIEW.md, START-IMPLEMENTATION.md and START-RELEASE.md identify the next permitted action.
- tests/phase3_review_test.py, guided_test.py and guided_packages_test.py exercise approval boundaries, recovery, scoped corrections and verified pairs.
- tests/implementation_evidence_test.py checks a measured mismatch and correction. tests/assistant_install.test.mjs checks the installed review resources.
- Corrections included an early delivery question, missing security evidence, missing image pairs and a release prompt that missed a local-only restriction.
- Final affected suites on Linux passed 203 Python and 57 Node tests with no skips. The staged credential scan found no matches.
- All 34 documentation links on changed lines resolved. The controller rejected changed security evidence and held the release invitation.
- The end-to-end example used disposable data, measured sample records and simulated inspections. No live application or human acceptance was tested.
- No application commit, push, merge or deployment occurred. Previous native editor delivery remains unverified.
## Phase 2 | Built and tested on develop from 72aac57

- scripts/phase2_review.py prepares the approved standards table, plain coverage limits and one scoped decision.
- scripts/guided.py preserves prior choices and delivers each owner view once. Only explicit approval creates a local plan.
- scripts/guided_packages.py checks earlier sealed reports against their receipts and current audit data.
- scripts/page-audit.mjs directs assistants to finish all available checks privately and use the new review.
- SKILL.md, agents/openai.yaml, README.md and docs/BEGINNERS-GUIDE.md describe the default owner experience.
- references/phase2-summary.md, guided.md, guided-records.md, workflow.md, central-styles.md and page-audit.md align discovery, recovery and approval.
- templates/START-PAGE-AUDIT.md, GUIDED-DECISION.md and PHASE-COMPLETION.md keep technical reports and alternate prompts out of Phase 2.
- tests/phase2_review_test.py and tests/guided_packages_test.py exercise synthetic audits, evidence changes, scope limits and approval.
- tests/page_audit.test.mjs and tests/assistant_install.test.mjs cover generated handoffs and portable installation.
- 185 Python and 57 Node tests passed across the affected suites on Linux. Counts exclude repeated runs.
- The final focused runs passed 12 owner review tests, 52 guided tests and 11 installation and publication tests.
- An earlier handoff lost its description of mismatches. Restoring it preserved the Phase 1 boundary.
- Recovery tests caught a stale companion check, changed proposal data and omitted specialist roles. The corrected cases passed.
- All 24 links on changed lines resolved. The staged change scan found no credential patterns.
- The tests used disposable records and simulated visual attestations. No live application audit or human acceptance occurred.
- Existing browser and Windows evidence remains separate. The earlier native delivery limitation remains open.
- No application change, Phase 3 grant, merge or deployment.

## V11.2 | Windows and browser tests passed, native delivery pending

- VALIDATION.md and docs/V11-2-VALIDATION.md distinguish the new platform results from earlier checks and owner review.
- docs/V11-2-KPI.md links the current Style Health views and reports the checks at 3 widths.
- docs/v11-2/verification.json records host versions, test counts, source revisions, jobs and the native preflight result.
- 1,097 distinct regression tests passed across hosts. The 5 Windows passes match the 5 Linux skips by test name.
- 151 installed files matched. All 62 local references and 14 PNG hashes passed. The documentation server returned the exact 20 evidence files.
- The server rejected 4 write methods and returned 404 for 3 missing or out-of-scope paths.
- Native delivery requires an authorized Codex host with trusted fixture hooks, a working sandbox and local ChromeDriver.
- The isolated profile needed trust. The empty thread failed on NETLINK_ROUTE. No trust changed. 0 of 3 receipts exist.
- Continue only the native trial and owner review. Prior approvals remain unchanged. No workflow remains from this test.
- No merge or deployment occurred. Managed CodeQL excludes fork pull requests.

## V11.2 | Verified live rollback and removed temporary automation

- Run 50088719900 on dcee299 tested a changed Cancel label color in Returns at 1280px. The comparator rejected 5,852 pixels.
- The transaction restored the original CSS. A fresh Chrome 158 check confirmed the restoration. Protected inputs stayed unchanged.
- Style Health displayed 56 measurements in 4 sections at 320px, 768px and 1500px. All 3 widths passed navigation and record checks.
- The browser showed no horizontal overflow. Refresh preserved 2 observations. A source edit hid stale totals.
- docs/v11-2/chrome-158/README.md links the comparisons. dashboard-rollback.json records the results and both dashboard PNG hashes.
- Removed .github/workflows/wss-v112-acceptance.yml after the approved tests. No deployment or merge occurred.
- Native delivery and owner review remain open. Existing approvals still apply.

## V11.2 | Browser comparisons and cross-platform regression passed

- Run 50087876536 tested 200c1b5 on develop. Chrome 158 verified 6 conditions for each of 2 operations.
- Cleanup saved 12 bytes with 0 changed pixels. The shared color changed 32,253 approved pixels and 0 unexpected pixels.
- docs/v11-2/chrome-158 records the 12 labeled training comparisons and trial.json. All hashes and changed pixel masks matched independently.
- The 60 button cases passed. Chrome 151 on Windows passed required fields and pagination across all 5 preference states.
- The isolated rerun passed 930 Python and 162 Node tests. Windows supplied all 5 Linux skips, including 4 file checks from run 50086524760.
- The native preflight registered all 3 hooks. The sandbox denied NETLINK_ROUTE and the local driver was unavailable. No receipts.
- .github/workflows/wss-v112-acceptance.yml now checks only the dashboard and a live browser rollback after an injected Cancel change.
- All application approvals remain unchanged. Owner review and native delivery remain open.

## V11.2 | Correct the browser samples after measuring the failures

- Run 50086945218 measured 14px and 15.390625px label clearance on the unmodified sample. The difference exceeded 1px.
- tests/style_live.py uses a 22px line at 16px. tests/button_browser.py also scales the line for 32px text.
- The recheck page reduces only outer spacing between samples. All 20 controls, expected defects, viewports and rule thresholds remain.
- 37 focused tests passed. The original button sample and the recheck control markup stayed identical.
- Both Chrome 151 downloads passed integrity checks. The Linux driver could not open the session.
- .github/workflows/wss-v112-acceptance.yml moves that compatibility check to Windows and retests the 2 corrected samples on Ubuntu.
- Keep the completed Windows file checks and single-button result. Record final results and remove the temporary workflow after testing.

## V11.2 | Native Windows passed and browser diagnostics remain open

- GitHub Actions run 50086524760 tested the 4 Windows file handle cases. All 4 passed on windows-2025 without skips.
- Chrome 158.0.8127.88 verified the single-button correction. The 6-case trial stopped during baseline geometry measurement.
- The inherited 320px button page measured 305 by 799 CSS pixels. Its viewport requires 320 by 710.
- The Chromium 151 archive check stopped before execution. Inspect all response checksums and check object metadata if needed.
- The temporary workflow now measures fixture variants and retries only the outstanding browser checks. No acceptance criteria changed.

## V11.2 | Temporary Windows and Chromium verification

- David approved a temporary test workflow on develop. The workflow tests code from 4c1675b.
- .github/workflows/wss-v112-acceptance.yml limits the trigger to the reviewed parent and this file on develop.
- The Windows job requires all 4 native file checks. The browser jobs use the current runner and the Chromium 151 compatibility target.
- The workflow uses read-only repository access, standard public runners and the existing pinned actions. It has no deployment steps.
- YAML, shell and Python parsing passed. No test outcome follows from workflow creation. Remove this file after testing.

## V11.2 | Guarded journal publication after a CSS change

- Resumed develop at 1271311. A simulated Windows reader caused the batch writer to undo a verified edit.
- style_transaction.py retries the journal update once for Windows errors 5 and 32 on the exact destination.
- It rechecks the saved record, grant, source identities and configuration. It never repeats a CSS edit or browser check.
- tests/style_transaction_test.py adds 6 portable checks and 1 Windows file handle check.
- 4 new checks reproduced defects before correction. 56 transaction checks passed. All 4 native Windows checks require a Windows host.
- A clean installation matched the source and compiled 77 Python scripts. Existing approvals stayed unchanged.

## V11.2 | Regression and owner review on develop

- Built and tested the supported scope at d73acb76dc178493d1a5435d9bcaf27a8a3c757a. No merge, deployment or application edits.
- README.md, CHANGELOG.md, REQUIREMENTS.md and SKILL.md now link the V11.2 workflow. references/central-styles.md explains permissions and recovery.
- VALIDATION.md and docs/V11-2-VALIDATION.md record the results, defects, security checks and open acceptance conditions.
- docs/v11-2/comparison contains 9 labeled PNG comparisons, a guide and evidence.json with counts and hashes.
- 924 Python tests and 162 Node tests passed. 0 failures. Windows accounts for 3 skips. The Chromium 151 check accounts for 1.
- The demo and clean installation matched. 49 relative links and 9 image hashes passed. The final documentation recheck passed 27 Python and 162 Node tests.
- Recorded cleanup reduced CSS from 448 to 436 bytes with 0 unexpected pixels. The negative replay restored the original file.
- The 6-case current Chromium trial, native editor delivery and owner acceptance remain open. The earlier browser images cover 3 conditions.
- Preserve earlier approvals and keep QA and production unchanged.

## V11.2 | Preserve the approved design in every capture

- style_render.py now checks mapped properties, visibility, fit, tolerances and approved button dimensions during preview and verification.
- tests/style_live_test.py reproduced a missing check for the existing 48px minimum. It also covers missing rules and clipped controls.
- 62 focused tests passed after the correction. A clean local installation compiled and identified 4 coverage gaps across 10 demo pages.
- The demo rebuild matched the tracked content. The first full run had 1,082 passes and 4 skips before this correction.
- Live browser checks and owner acceptance remain open.

## V11.2 | Page-specific conflict checks

- style_authority.py applies scope, exception and tolerance rules before reporting conflicts. It tracks evidence per affected consumer.
- style_cascade.js compares browser-normalized CSS values and reports uncertain winners as unverified.
- tests/style_cascade.test.mjs and tests/style_workflow_test.py cover equivalent colors, precedence, exceptions and missing pages.
- 34 Python tests and 5 Node tests passed after corrections. Browser observations in these tests used fixtures.

## V11.2 | Read-only discovery and selected semantic tokens

- style_scan.py and styles.py discover initial sources without an installation, hook, standard or write permission.
- styles.py can propose a new semantic token for selected matching literals after checking existing definitions.
- style_transaction.py refuses a shared file under local permission. It checks selected IDs and the reviewed entry.
- tests/style_onboarding_test.py covers empty projects, competing entries, unauthorized edits and altered preview evidence.
- All 85 focused tests passed after corrections. Live Chromium and owner acceptance remain open.

## V11.2 | Application authority and migration workflow

- style_authority.py indexes shared declarations and consumers. styles.py previews exact changes and protects owner approval records.
- style_transaction.py checks reuse permissions and interruptions. verify.py, verify_state.py and verify_hooks.py integrate project enforcement.
- tests/style_authority_test.py and tests/style_workflow_test.py check decisions, drift, permission limits, rechecks and rollback.
- tests/style_live.py adds 6 browser conditions. tests/style_live_test.py checks its offline setup and evidence export.
- 48 focused Python tests passed. A replay used prior Chromium 83 observations at 3 widths. Cleanup removed 12 bytes without pixel changes.
- An injected Cancel change triggered rollback. The corrected replay had 17,207 intended pixels and 0 unexpected pixels.
- The live trial stopped before navigation because the required browser executable is absent. No owner acceptance, merge or deployment.

## V11.2 | Full-page comparisons and scoped capture

- style_preserve.py freezes full pages and compares layout, behavior, accessibility and pixels. It rejects incomplete or altered evidence.
- style_render.py isolates approved static documents on loopback. verify_capture.py and style_cascade.js add opt-in browser observations.
- tests/style_preserve_test.py and tests/style_cascade.test.mjs cover protected originals, missed checks, changed controls, scope and CSS precedence.
- 45 Python and 2 Node tests passed, including simulated driver and real loopback checks. Current ChromeDriver remains unverified.
- No client installation, project permission, prior approval or release change.

## V11.2 | Stylesheet discovery corrections on develop

- style_scan.py distinguishes CSS spaces, quoted font names, inactive links, exact stylesheet URLs and conditional imports.
- The scanner identifies missing token definitions per page and protects generated files and runtime changes.
- tests/style_scan_test.py adds negative cases and checks safe shorthand parsing. All 28 scanner and 21 existing transaction tests passed.
- CSS discovery remains a source review. No browser acceptance or application change.

## V11.2 | Style Health evidence corrections on develop

- style_health.py rejects conflicting case counts and damaged history. It protects the previous index on a caught write error.
- verify_dashboard.mjs filters detail records and displays measured dashboard generation time.
- tests/style_health_test.py and tests/style_health.test.mjs reproduced counting, history and filtering defects before correction.
- All 12 Python and 5 Node focused tests passed. docs/V11-2-KPI.md explains the counters and earlier screenshot.
- No change to application approvals, release permissions or the pending browser checks.

## V11.2 | Inventory, transactions and dashboard

- style_scan.py maps stylesheet dependencies and flags review candidates.
- style_transaction.py restricts writes to approved token values and exact duplicate removal.
- style_health.py and verify_dashboard.py, .css and .mjs expose local metrics and history.
- tests/style_{scan,transaction,health}_test.py passed 40 checks. tests/style_health.test.mjs passed 2.
- docs/V11-2-KPI.md defines metrics. docs/v11-2/dashboard.png shows synthetic evidence.
- Integration and browser acceptance remain open.

## V11.2 | Centralized style management on develop

The starting point is develop at fef318e. The direct prerequisite patch carries forward V11.1 from 14fe9ba.
All 43 prerequisite files match their prior Git blobs before this status entry.
They include button measurement, correction restrictions, dashboard counters, tests, documentation and synthetic evidence.
Preserve the open current Chromium and native editor checks below. No acceptance or rollout is implied.

## V11.1 | Current browser and native editor preflight from b3b08ad

**Acceptance remains pending.** The 3 reviewed project hooks loaded with the watcher off.
The host denied editor sandbox startup. The standalone Chromium executable and driver were unavailable.
See [validation](VALIDATION.md) for the exact limits and [owner review](docs/v11-1/README.md) for previous captures.

This checkpoint updates STATUS.md and VALIDATION.md only. It preserves all earlier evidence and approval records.

## V11.1 | Rendered verification follow-up from 44e2af5

[Owner review and captures](docs/v11-1/README.md) · [Validation and open checks](VALIDATION.md)

Built and tested with embedded Chromium. Current ChromeDriver validation and acceptance remain open.
No merge, deployment, application changes or approval changes.

- collect-dom.js now checks clipping inside ancestor borders. tests/button_geometry.test.mjs covers the missed clipping case.
- tests/button_browser.py checks actual viewport sizes, clipping and document overflow. The fixture now fits narrow screens.
- tests/button_live.py exercises a scoped CSS repair, screenshot comparison, approval integrity and dashboard credit.
- docs/v11-1/ contains the screenshot comparisons and numeric results. VALIDATION.md describes the evidence limits.

## V11.1 | Button Alignment and Padding | Built and tested within the recorded scope

Base fef318e on develop. See [the standard](skills/web-style-system/references/button-alignment.md) and [test limits](VALIDATION.md).
Existing approvals remain frozen. No rollout, owner acceptance, deployment or application change.

- SKILL.md, references/{button-alignment,apply,audit,component-standard,design,verify}.md and templates/VERIFY-PAGE.md define the mandatory check.
- catalog-preview.mjs and render-review.mjs center draft controls. collect-dom.js and verify_buttons.py measure and grade rendered groups.
- page-audit.mjs adds inspection instructions. stage1.py holds new button proposals with failed or missing geometry.
- verify_capture.py, verify_hooks.py, verify_layout.py and verify_reports.py connect measurement to page edits, pairs and reporting.
- correction_checks.py, correction_engine.py and correction_metrics.py guard and count approved repairs.
- verify_metrics.py, verify_metrics.mjs, verify_dashboard.py and verify_dashboard.mjs validate evidence and display the 5 measures.
- tests/button_browser.py, button_geometry.test.mjs, button_standard_test.py, correction_dashboard.test.mjs and stage1_test.py exercise the changes.
- docs/V11-1-BUTTON-EVIDENCE.json retains numeric measurements. VALIDATION.md records limits and reproduction.

## Post-V11 finding 01 | phase completion

An owner received final standards approval and download links but had to ask what came next. The guided hold preserved permission boundaries while omitting the actionable request. [Owner handoffs](skills/web-style-system/references/workflow.md#owner-handoff) now accompany results in all four phases. Recover from current evidence and approvals. Continue authorized work without another confirmation.

## V11 | functionally closed by David at 3ad8392

[Closure review](docs/V11-CLOSURE-ASSESSMENT.md) · [independent measurements](docs/V11-MULTI-CATEGORY.md) · [acceptance matrix](docs/V11-ACCEPTANCE.md) · [regression and scanner scope](VALIDATION.md)

28 of 30 cases demonstrated within the declared conditions. The owner approved one control identity with multiple responsibilities. The independent post-context assessment detected 173/179 expected assignments (96.65%) across 96 elements in two fictional applications. Keep all misses and extra classifications. Case 19 remains deferred and case 28 is carried forward without credit. David accepted the dashboard and approval sheet visuals, usability, classification limitations, validation results and functional closure recommendation. Inherited platform limitations remain open. Local closure only. Earlier entries are historical.

## V11 contextual discovery follow-up from a15f3a5 | functional closure withheld

[Independent results and failure register](docs/V11-DISCOVERY-VALIDATION.md) · [closure and owner decisions](docs/V11-CLOSURE-ASSESSMENT.md) · [validation](VALIDATION.md)

27/30 demonstrated in scoped tests. Case 26 remains below the independent 95% gate. Final fresh score 97/140. Corrected recheck 116/140. One control can have several purposes. The current single-family inventory cannot satisfy all expected categories. Resolve how to present multiple purposes before changing that contract. No human observation, performance, platform or owner approval status has changed. Older checkpoint notes below are historical.

## V11 follow-up from 664653e | open

[Functional closure assessment](docs/V11-CLOSURE-ASSESSMENT.md) · [acceptance](docs/V11-ACCEPTANCE.md) · [owner experience](docs/V11-FIRST-USE.md)

27/30 demonstrated within the stated scope. Both additional scoped starts were used. The installed phrase launched review and restart recognized the approval. No new hook trust. Human first use is explicitly deferred, performance carried forward and independent discovery below 95%. No closure recommendation until discovery is resolved. David retains all final decisions. Earlier entries are historical.

## V11 native and platform follow-up — still open

[Acceptance matrix](docs/V11-ACCEPTANCE.md) · [native results and security](docs/V11-NATIVE.md) · [first-use protocol](docs/V11-FIRST-USE.md) · [paired measurements](docs/V11-FOLLOWUP-PERFORMANCE.md)

26/30 demonstrated in the stated test scope. Installed one-command onboarding and discovery coverage are partial. Unassisted novice use is pending. Performance missed its budget. David retains visual, usability and closure acceptance. No new release or trust authorization is implied.

Six ordinary editor edits produced one source-bound receipt each, with no watcher. Temporary trust removed. Feedback now separates style counts from behavioral failures and advice. Added hidden and missing second-row checks, a scoped exception test and feedback guard tests. Retain initial command failures, incomplete editor response compliance, Chromium interruption risk and all prior limitations. Earlier checkpoint sections below are historical.

## V11 local validation checkpoint — open

[Acceptance and recovery](docs/V11-ACCEPTANCE.md) · [coverage](docs/V11-COVERAGE.md) · [performance](docs/V11-PERFORMANCE.md). On the V11 feature branch only. 18 of 30 demonstrated in the stated scope, nine partial, two pending and one missed budget. No formal closure. The onboarding driver covers bounded fictional comparisons. Installed assistant entry, novice use and live editor delivery remain unproved. Retain legacy controls, limitations, approvals and all outstanding targets.

Updated preference_behavior, preferences and verify_capture to prevent a confirmed redirect hop before rendering a known fixture. Unknown response metadata is refused. Updated preference_discovery for three missed candidates and preference_runtime to distinguish separate deferrals. Added controlled response, adapter, shared adoption, driver recovery, inventory, benchmark and display tests. David retains visual, usability and closure decisions.

## V11 guided review and verification integration

The guided skill routes design setup to references/preferences.md. preferences.py and preference_runtime.py connect reviewed scope to Verify capture, state, hooks and artifact validation. Older style checks still apply. No new trust, editor delivery or source repair permission. Unsupported behavior remains unverified. Back up existing private evidence and check the installation fingerprint before any separately authorized hook trial.

## V11 scoped decisions and local views

Added preference_choices.py, preference_store.py and preference_view assets for explicit illustrated approval, scoped guidance, token output, historical recovery and result review. Existing approval authority remains unchanged. See docs/V11-COVERAGE.md. David's acceptance is pending.

## V11 interaction checks

Added preference_behavior.py and preference_probe.js with dedicated fictional browser and boundary tests. Only recognized isolated content qualifies for interactions. Unsupported behavior remains unverified. No application writes or hook approval.

## V11 discovery checkpoint

Local feature/v11-design-preferences from V10 closure 45f7700f87cd95efbf485d4d0fed42f101bd63ba. Structural coverage mapped across fourteen families in two fictional sets. See [controlled examples](examples/verify-v11/README.md). No product or platform acceptance implied.

## V10 functionally closed

David accepted functional closure at fd5522e9a68099b4579b87efe6c013be386b489a, including dashboard visuals and usability, validation results and [documented limitations](docs/V10-CLOSURE-ASSESSMENT.md). Source 148d246. All 22 cases have evidence and explicit limits. The additional 10% lookup budget remains unmet in six of twelve groups and the integrated check. All inherited targets and deferrals retain their original criteria. No QA deployment, production release or publication.

## V10 journal and regression recheck

Lookup now verifies the exact original policy bytes again after reading evidence. A new regression rejects a same-size replacement even with the timestamp restored. All 676 distinct Python cases passed across environments and runs, with five Git fixture errors in the main Windows run retained in the record. Node 139/139. See [timing](docs/V10-SCALE.md) for the open relative budget.

## V10 final source review

Fresh Chromium checked the executive dashboard at 320, 390 and 1280 pixels. The three-app integration retained six measured checks, three blockers and three gaps. Both archived V9 and current V10 completed 64 concurrent card checks. Earlier renderer timeouts remain open. Security review found no new confirmed issue in the scanned scope.

## V10 native and dashboard evidence

The [native record](docs/V10-NATIVE.md) now covers V10-19 through V10-21. Five authorized starts, one left unused. Exact trust removed. The three-application dashboard was checked again after the policy confirmation change. Performance and owner decisions remain separate.

## V10 filesystem recheck

All nine link cases at 5019d80 passed across Windows and offline Linux. Native validation, independent scanning and timing review continue. No privilege changes or release actions.

## Historical V10 checkpoint at 5019d80

Enterprise governance is opt-in. Built locally on feature/v10-enterprise-design-governance from 8c498411e9fc87edf938df2c4c99335809005271. [Operator guide](skills/web-style-system/references/enterprise.md), [acceptance evidence](docs/V10-ACCEPTANCE.md), [timing](docs/V10-SCALE.md) and [closure assessment](docs/V10-CLOSURE-ASSESSMENT.md). Local source checkpoint e800253. No QA, production release or owner acceptance.

At that checkpoint V10-19 through V10-21, links, scans, performance and owner decisions were pending. Existing approvals do not authorize new trial scopes or new risk acceptance. No real applications selected.

## V10 evidence coverage

Known adopted obligations remain in the denominator when only their proof goes stale. An unavailable scope still withholds the rate.

## V10 mobile review order

Blocked records lead with affected pages and the first corrective action. Full checkout and revision identifiers remain available below the obligations.

## V10 evidence and export

Live validation reopens registered V9 evidence. A separate offline dashboard presents simulated decisions. The selected-scope export requires an explicit preview and contains no screenshots. [Timing](docs/V10-SCALE.md) records nine relative misses in the repeat. No enterprise identity service or production approval.

## V10 executive dashboard

A read-only executive view and application drill-down retain the existing V9 reports. David retains V10 visual and usability acceptance.

## V10 outcome evaluation

Separate six review outcomes from raw measurements. [KPI definitions](docs/V10-KPI.md) describe the counting rules. Integration is in progress.

## V10 policy and authority

Optional catalog and scoped fictional role checks implemented. Real identity-dependent decisions remain unavailable. No V9 approval grants enterprise consent. See [policy decisions](docs/V10-POLICY.md).

## V10 baseline

Local branch feature/v10-enterprise-design-governance starts at V9 closure 8c498411e9fc87edf938df2c4c99335809005271. Enterprise participation must be explicit. All V9 approvals and inherited limits stand. No release authority.

## V9 functionally complete and formally closed

David accepted the dashboard visuals and usability, documented validation results and functional closure recommendation at f830fb86af7adf32b8d29f3b2f723ea9c8bb3ab9. See the [formal decision and outstanding requirements](docs/V9-ACCEPTANCE.md#formal-functional-closure). This local decision grants no publication or deployment authority. Earlier entries below record the history before acceptance.

### Pre-closure validation

Local functional validation supports closure with the recorded inherited limitations. See the [acceptance matrix](docs/V9-ACCEPTANCE.md), [live trials](docs/V9-NATIVE.md) and [performance evidence](docs/V9-SCALE.md). Three completed changed turns produced three primary receipts. One interrupted edit withheld current lookup until verified recovery. Temporary trust and adapters removed. No release, QA deployment or formal acceptance. V8 timing, token, browser and platform limitations remain open.

## V9 shared decisions

A deferred or rolled-back proposal now shows the retained pin separately. Repeated rollback follows recorded decision lineage. The approved Windows junction regression passed all seven directory cases. Live validation is underway.

## V9 local validation handoff

The local portfolio, independent shared-standard decisions, read-only dashboard, fictional applications and evidence checks are implemented on feature/v9-multi-application-management from bbecac0. See [acceptance matrix](docs/V9-ACCEPTANCE.md), [performance](docs/V9-SCALE.md) and [live trial requirements](docs/V9-NATIVE.md). A same-day pending decision now shows zero days and incomplete age coverage remains unknown.

Live automatic delivery, interruption recovery, nine OS link cases, independent scanner results and David's visual, usability and closure decisions remain open. V8 limitations and approvals stand. Local only. No QA or production release.

## V9 portfolio evidence and measurements

[Performance record](docs/V9-SCALE.md). Both isolated V8 comparisons met the added 10% lookup budget. Earlier development misses remain recorded. Snapshot medians for 10 and 50 applications met their budgets. UI reports event observations separately from independent native delivery.

## V9 identity-bound lookup and correction isolation

A portfolio open validates the same evidence as standalone lookup. Snapshot and fresh inspection remain separate. Rechecked the registered identity before the final source comparison. Local fictional trials preserved the existing correction policy for every project.

## V9 shared standards

[Independent adoption and rollback](docs/V9-STANDARDS.md) reuse application governance. Narrowed impact requires proof of the prior rules. Unknown dependencies retain conservative coverage. A changed verifier installation needs normal revalidation and any required trust approval.

## V9 registration and switching

Local association lifecycle implemented. Registration reads explicit roots only, with separate application and checkout identities. Linked Git worktrees, aliases and ambiguous reconciliations fail closed. No project mutation or correction grant on registration.

## V9 foundation from bbecac0

Optional local portfolio in progress. The three disposable applications use overlapping routes and identifiers, different brands and separate intended permissions. Registration and approval remain distinct. V8 closure and all carry-forwards stand.

## V8 functionally complete — owner accepted f7321f0

David formally closed V8 for the local scope and accepted the dashboard visuals, usability and Chromium interruption risks. The [closure record](docs/V8-CLOSURE-ASSESSMENT.md) supersedes earlier pending decisions. Existing approvals and safeguards remain in force. No release authorized.

## V8 prepared for David's functional closure decision after 24757cf

[Owner checklist, deferred validation, defects and performance](docs/V8-CLOSURE-ASSESSMENT.md) · [acceptance matrix and findings](docs/V8-ACCEPTANCE.md). This decision scope supersedes earlier open-work recommendations. Local exercises 15/15, platform coverage 10/31, shared outcomes 0/3. Desktop and mobile dashboard review and acceptance of browser interruption risk remain David's decisions. No formal closure, release, new trust or platform approval. Both ten-start allowances remain unused in this cycle.

## V8 driver response checks after 7cbcdf1

The verifier rejects incomplete or contradictory driver acknowledgements. Nine fresh Chromium 151 sessions closed cleanly. Sustained reliability remains open. No supervisor rollout or changes to automatic scheduling, storage, approvals or platform status.

## V8 follow-up after 7d7cde1

[Keep V8 open](docs/V8-CLOSURE-ASSESSMENT.md). Chromium aborted a navigation before server receipt despite a successful driver acknowledgement. The supplemental supervisor completed 63 events in its second run but failed the exit check. No runtime changes or new acceptance. The approved recorder session awaits local administrator interaction. The last complete comparative lookup result remains -11.28%. K02 10/31, K03 0/3, local cases plus targets 16/19. Ten native and ten conditional starts unused.

## V8 closure assessment after cce8607

[Keep V8 open](docs/V8-CLOSURE-ASSESSMENT.md). The disposable supervisor rejected overlapping work but failed the mixed correction trial. No runtime change. K02 10/31, K03 0/3, local exercises and targets 16/19 including the prior scoped lookup result. Native timing, token reduction and sustained reliability remain open. No new authorization, platform credit or visual acceptance. Ten native and ten conditional starts retained.

## V8 Windows ownership trials after af6ce70

[Driver tests and native timing](docs/V8-PERFORMANCE.md) reproduced a configuration timeout, incomplete shutdown and a blank navigation on earlier controls. Three incomplete workloads, no new five-cycle score. The corrected local harness restored verification-only mode after all three. No package changes or new approvals. Local criteria 16/19 including the prior lookup result, K02 platform checks 10/31 and K03 complete shared tasks 0/3. No weighted overall percentage defined. Sustained Chromium, native timing and token savings remain open. Android acceleration and iOS verification deferred. David retains final acceptance.

## V8 Chromium diagnostics after 2962ba9

[Correlated measurements](docs/V8-PERFORMANCE.md) matched 228 synthetic visits and 304 measured mixed requests. The mixed run failed during V7 enabled restore with two outstanding quit responses. No new lookup score. The last complete relative result remains -11.28%. Browser reliability, native median and token reduction remain open. No change to approvals, deferred platforms or trial balances.

## V8 offline lookup after 9337a9c

Deferred browser and correction imports on the read-only path. The [complete five-cycle workload](docs/V8-PERFORMANCE.md) met the relative lookup ceiling this run, 349.533 ms V8 vs 393.980 ms V4 (-11.28%). The slower control matters. Against the previous V8 installation the new one won 23/24 cold pairs. Keep monitoring variability. [Validation](VALIDATION.md) covers bundle ownership, exports and dashboard checks.

K02 platform coverage 10/31, K03 shared tasks 0/3. Local cases plus targets 16/19 counting this scoped lookup result. Five slow shutdowns, 27.191 s native median and unverified 60% token savings remain open. Ten native and ten conditional starts unused. Android acceleration and iOS verification deferred. David retains final visual and usability acceptance.

## V8 versioned report bundles after 311a0f4

New V8 platform reports use [versioned local bundles and portable exports](docs/V8-REPORT-STORAGE.md). Existing runs remain unchanged. [Validation](VALIDATION.md) includes corruption, interruption, mixed histories and dashboard links. Local feature branch only.

[Corrected five-cycle benchmark](docs/V8-PERFORMANCE.md) 356.474 ms V8 vs 285.833 ms V4, +24.71% against a 15% ceiling. The initial +7.40% preceded inventory hardening and does not establish acceptance. The new installation was faster in all 24 cold pairs against the previous 25-receipt installation. Full review, shared edit, copy and unchanged passing medians were within limits.

All four goals remain open. Native median 27.191 s, 60% token reduction unverified and prior Chromium failures under sustained load unresolved. No new metered trials or trust changes. Ten native and ten conditional starts unused. K02 10/31, K03 0/3, local cases plus targets 15/19. Android acceleration, iOS runtime and owner acceptance remain separate.

## V8 cross-batch accounting after 4476ae0

Added a local driver log diagnostic. [Performance evidence](docs/V8-PERFORMANCE.md) covers 192 matching captures, a simulated lost acknowledgement, rejected scheduling and storage experiments and the matched input budget. No production runtime or baseline changes. All four targets remain open. Relative lookup +25.23%, native median 27.191 s, 60% token reduction unverified and earlier intermittent browser failures unresolved. Ten native and ten conditional token starts remain unused.

Measured platform coverage 10/31, shared tasks 0/3 and local exercises plus open goals 15/19. Android acceleration and iOS verification deferred. Owner acceptance pending.

## V8 browser comparison after 0c8bd1f

Keep 151. The approved 159 comparison was 13.10% slower by median three-page batch. Both drivers exceeded cleanup deadlines in the separate reversed trial. No runtime change. Lookup +25.23%, native 27.191 s, token savings unverified and sustained reliability open. Coverage 10/31 and local exercises plus targets 15/19 unchanged. Both sets of ten starts unused. Android acceleration and iOS deferred.

## V8 deferred review imports after b952d18

Local only. Read-only projection now defers review calculations and UUID initialization. The unchanged five-cycle benchmark measured +25.23% relative lookup overhead after +35.53%. The 15% limit remains unmet. All 449 isolated sessions completed. Concurrent renderer reliability remains open after a V7 control timeout. Native median remains 27.191 s and 60% token reduction is unverified. Ten native and ten conditional token starts remain unused.

K02 remains 10/31, K03 0/3. Local exercises plus open goals remain 15/19. Android acceleration and iOS verification deferred. Owner acceptance pending. See [measurements](docs/V8-PERFORMANCE.md) and [checks](VALIDATION.md).

## V8 compatibility and performance diagnostics · December 14, 2026

After e5dc383. Added a regression for an older report changed in place without changing identity, length or modification time. [Validation](VALIDATION.md) records all 15 local exercises including explicit correction and opt-outs while V8 is disabled. The V7 rollback sequence preserved 18 receipts across 60 complete Chromium sessions. Windows 726 passes, one privilege error and one skip. Separate Linux link checks passed. Four local scanners found no new issues.

Overall measured platform coverage remains 10/31 checks (32.3%), with 0/3 complete shared tasks. The local-only scorecard is 15/19 (78.9%) counting 15 exercised cases plus four open goals. It includes web and synthetic controls. Neither figure establishes native completion. Android acceleration and iOS runtime deferred. Owner acceptance pending.

[Performance diagnostics](docs/V8-PERFORMANCE.md) retain the last comparable results of +35.53% lookup overhead and 27.191 s native median. The 60% token target remains unverified. A blank URL recurred in the original transport. No parser cache, navigation replacement or connection reuse shipped. No new account starts or trust changes. Ten native starts and ten conditional token starts remain unused. Local branch only.
## V8 repeated report images · December 14, 2026

After 1143739, PDF generation shares identical images only after checking every local input. Median generation fell from 989 to 659 ms and from 852 to 542 ms in two isolated comparisons. All 865 pages from the first native group matched the original renderer in normalized drawing commands and decoded images. [Validation](VALIDATION.md) records 725 Windows passes, one file-link error and one skip, plus separate Linux checks on 1143739. Four disposable scanners completed. No confirmed new findings.

[Performance](docs/V8-PERFORMANCE.md) keeps three targets open. Lookup rose from +25.44% to +35.53%. Native delivery rose from 21.595 s to 25.772 and 28.854 s across two groups. Ten ordinary edits verified automatically. Temporary trust removed. No shorter equivalent token workload qualified. Ten conditional starts remain unused. Final benchmark completed 263 records and 449 sessions. The rejected scheduling trial still exhibited shutdown timeouts.

Local feature branch only. Android acceleration, iOS evidence and owner acceptance remain pending.
## V8 bounded browser scheduling · December 14, 2026

After df7ec2a, long parallel reviews can start the next browser while the previous view validates images. Session limits and ordered publication remain intact. Two balanced comparisons saved 195 and 234.5 ms at median for eight views. Rejected a strict path shortcut after the original resolution-failure test failed. Preserved the original validator and added regression coverage.

[Performance evidence](docs/V8-PERFORMANCE.md) keeps all three goals open. Lookup +25.44% (381.278 vs 303.952 ms), native delivery 21.595 s median across five verified edits, 60% token reduction unverified. All five scoped native starts consumed and temporary trust removed. Ten conditional token starts unused. Two interrupted benchmark attempts remain recorded alongside a full 263-record run. Chromium shutdown reliability remains open.

[Validation](VALIDATION.md) records 139 Node and 585 Python passes, a Windows symlink privilege error and one skip. Android acceleration, iOS runtime and owner acceptance remain pending. Local feature branch only.

## V8 Windows verifier fingerprint · December 14, 2026

After f8f5f48, bounded file reads now serve both the installed verifier fingerprint and history validation. Final isolated comparison saved 4.344 ms at median over 12 matched pairs. [Performance](docs/V8-PERFORMANCE.md) records the slowdown investigation and five-cycle results. The 363.348 ms median passes 500 ms but misses the 15% ceiling (+27.24%). Five native card corrections on the first candidate delivered five verified receipts at median 21.870 s, above 20 s. The lower-context previews did not establish equivalence. All three inherited targets remain open.

[Validation](VALIDATION.md) records the independent review correction, 139 Node and 583 Python passes, one Windows link error and one skip. No active trial trust. Android acceleration, iOS runtime evidence and owner acceptance remain pending. Local feature branch only.

## V8 journal and native validation · December 14, 2026

After ec07be5, usability.py validates older records in bounded batches, discards their payloads and selects the latest review only after every digest passes. tests/v7_review_test.py covers substitutions and worker failure. [Validation](VALIDATION.md) records 139 Node and 582 Windows Python passes with one file-link error and one skip. The five native edits produced five verified corrections and receipts. Watcher inactive, temporary trust removed.

[Performance](docs/V8-PERFORMANCE.md) records 120 sustained captures, 449 matched benchmark captures and 88 native captures. All completed, which does not erase prior intermittent failures. A paired diagnostic saved 5.8 ms at median. The matched candidate missed the relative target (+38.14%, limit 15%). Native delivery 22.568 s missed 20 s. Compressed skill paths changed the available catalog, so no equivalent-session token starts were used. No 60% credit. Android acceleration, iOS runtime evidence and final visual acceptance remain deferred or pending. Local feature branch only.

## V8 visual finding history · December 14, 2026

Following ac5b9aa, platform_compare.py now retains an unresolved reference image difference across an incompatible capture and calculates recurrence from comparable verified images under the active decision. Five new v8_platform_test.py cases cover identity, recovery, numeric context equality, approval and expiry. [Validation](VALIDATION.md) records five fresh Chromium profiles, 139 Node passes, 580 Python passes and two Windows file-link limitations. [Timing](docs/V8-PERFORMANCE.md) records the additional history cost. The last matched relative lookup result remains 25.18% overhead against 15%. Editor timing, token reduction, Android and iOS runtime evidence and final owner acceptance remain open. Local feature branch only.

## V8 Windows reader follow-up · December 14, 2026

After 1b62560, verify_metrics.py now uses six workers on Windows for batches of at least twelve. governance_lookup_test.py covers ordering, exactly-once reads and late failure at the boundary. [Five matched cycles](docs/V8-PERFORMANCE.md) confirmed 449/449 complete Chromium sessions and 359.234 ms median lookup. The 500 ms budget passed but 25.18% relative overhead missed 15%. Native editor latency and token reduction remain open. [Regression evidence](VALIDATION.md) retains both Windows link limitations. Android acceleration and iOS runtime verification remain deferred. David retains final acceptance. Local only, no deployment.

## V8 carried findings · December 14, 2026

Fixed K09 history in platform_compare.py. The age and recurrence of each open difference now follow its own comparable profile and evidence. Added three v8_platform_test.py cases. Windows reader 27/27 and Node 139/139. Windows discovery 574 passed, one privilege error and one skip. Fresh web exercise and controlled audit passed within fictional scope. Native outcomes and final owner acceptance remain pending. No publication.

## V8 isolation and lookup follow-up · December 13, 2026

Runtime 18f1316 defers command parsing and report calculation imports during offline lookup. No driver or trust configuration changes. [Performance](docs/V8-PERFORMANCE.md) records 96 loaded captures across shared and isolated driver processes and a separate full five-cycle run with all 449 shutdowns confirmed. Prior intermittent shutdown failures remain on record. Median lookup 391.969 ms passed 500 ms but missed the relative limit (+39.35%). [Regression evidence](VALIDATION.md) retains the Windows link limitations. Native editor latency and token targets remain open. Android acceleration and iOS verification deferred. Final visual acceptance pending. Local branch only.

## V8 driver follow-up · December 13, 2026

Runtime 1047699 limits bursts of Chromium startup and viewport commands. [Regression and rollback](VALIDATION.md) passed within the recorded Windows scope except for the pre-existing file-link error and skip. The [matched trial](docs/V8-PERFORMANCE.md) confirmed viewport coordination but added 86 ms to median round time. The full workload stopped at two cleanup timeouts. Reliability and inherited performance targets remain open. Retained strict history validation after testing two alternatives. Android acceleration and iOS verification remain deferred. David retains final acceptance. Local branch only.

## V8 history follow-up · December 13, 2026

Runtime fb073a5 binds both journal owners through artifact validation. [Focused and regression checks](VALIDATION.md) passed except for the two documented Windows file-link limitations. Two [benchmark attempts](docs/V8-PERFORMANCE.md) stopped on different ChromeDriver timeouts. Fixed-history diagnostic lookup missed both limits. Keep concurrent reliability, lookup, native editor timing, token reduction and final visual acceptance open. Android acceleration and iOS remain deferred. No external publication.

## V8 concurrency follow-up · December 13, 2026

Runtime 94ccc60. Three-session rollback passed and the [five-cycle series](docs/V8-PERFORMANCE.md) completed all 263 records. This improves confidence in concurrent cleanup within the tested scope. Prior startup and navigation failures remain on record. V8 lookup median 401.591 ms missed the 317.782 ms relative limit. Native editor and token targets remain open. Android acceleration and iOS verification deferred, owner acceptance pending. Local feature branch only.

## V8 profile follow-up · December 13, 2026

Runtime b8aad23 distinguishes observed differences across profiles and retains original evidence in handoffs. Repeated-image comparison median fell from 72.616 to 29.612 ms in the [paired reader trial](VALIDATION.md). Serial Chromium rollback passed after a concurrent cleanup timeout. No change to the inherited targets, native platform prerequisites or owner acceptance.

## V8 follow-up · December 13, 2026

Local runtime c5e4269 fixes false recurrence across different profiles. [Validation](VALIDATION.md) records the populated comparison improvement, Windows limitations and two Chromium failures before a successful rollback. [Android](examples/verify-v8/android/TOOLCHAIN.md) compiled and signed locally. Software emulation remained offline. Native Android and iOS proof, final acceptance and all three inherited performance targets remain open. No publication or release.

## V8 local checkpoint · December 13, 2026

**Built and tested in part. Native verification and final owner acceptance pending.** Local branch feature/v8-cross-platform-consistency from eded64c. No push, deployment, QA or production release. All prior approvals remain limited to their original scope. No V9 work.

* Implementation and test snapshot 0f37c90. [Validation](VALIDATION.md) records the direct web results, synthetic controls, failures, local scanner limits and remaining host requirements. Node 139 passed. Windows Python 559 passed, one privilege error and one skip. No V8 Linux result.
* V7 → V8 → disabled → restored → V7 exercised on one fictional project. Verified guidance, offline lookup, three affected web views, opt-out regression and 15 retained receipts. No new paid trial or editor trust.
* [V8 timing](docs/V8-PERFORMANCE.md) records one failed attempt followed by 263 successful records and 428 captures and closes. V8 enabled lookup 367.404 ms versus V4 276.588 ms (+32.83%). The 15% relative limit, 20 s native editor card limit and 60% equivalent token reduction remain open.
* Resume using the [iOS](examples/verify-v8/ios/README.md) and [Android](examples/verify-v8/android/README.md) collection handoffs. Keep the nine missing references or captures and three incomplete shared outcomes visible until each has fresh proof. A mobile browser or a synthetic test does not verify a native app.

## V8 controlled audit and performance

The independent audit verifies five browser profiles and a separate set of synthetic reader probes. K01 9/9, K02 10/31, K03 0/3 with all three incomplete and no confirmed shared failures. K04 12/12, K05 0/1 false reports, K06 2/2 with zero extra consumers, K07 and K08 zero incidents in the named samples, K09 9/9. These are scoped, not native app results. K10 and the retained failed benchmark are in [V8 performance](docs/V8-PERFORMANCE.md). All three inherited targets stay open. See the [fictional exercise](examples/verify-v8/README.md) and [portable reference](skills/web-style-system/references/platforms.md).

## Keyboard follow-up

The 320 px supplemental test reproduced a clipped Next focus outline. The fictional web stylesheet now reserves 8 px of scroll clearance. tests/v8_web_access.cjs checked 24 keyboard stops, page scale, reduced motion and synthetic translated text. All five collection profiles and 15 view checks passed again against the new source.

## Retained platform differences

platform_compare.py now keeps observed outcome, measurement and accessibility differences visible across missing observations and separate display profiles. platform_evidence.py rechecks decision identity, scope and source artifacts on journal reads. Both regressions failed before correction. All 19 v8_platform_test.py tests passed afterward.

## V8 dashboard integration

The optional verify_dashboard.mjs and CSS view and v8_dashboard tests cover filters, keyboard controls, export, local evidence paths and scoped results. Ten dashboard tests passed. The final Chromium check on the reader's 390 px capture data passed 26 interaction and layout checkpoints across 1280, 390 and 320 px. Reconstructed proposal comparisons are private. David retains final acceptance.

## V8 web and reader integration

The maintenance web example, collector and independent v8_web_check.py reconciliation passed five Chromium profiles and fifteen captured views. Final hashes and local outcomes agreed across all five independent imports. Preserved proposals and acceptance scope. No mobile browser capture counts toward native evidence.

## V8 native handoff

Added isolated source overlays, UI tests and collection procedures under examples/verify-v8/ios and android. The offline exporter verified both synthetic bundle formats in four tests. No native build, rendering, input, persistence, accessibility or human approval credit. Both toolchains remain unavailable.

## V8 branch work · December 13, 2026

Fictional expectations frozen at f7efaab before development. Optional platform mapping, evidence, comparison and review scripts integrate with verify_state, verify_hooks, verify_metrics and local-result. The private journal and scoped image approvals are separate from web correction grants. The 17 synthetic reader checks passed locally, including 12 seeded outcome differences, three-platform coverage loss, refused damaged inputs, approval boundaries and interruption. These tests do not establish native runtime coverage. V7 approvals and all three open budgets remain in effect.

## V7 closed as functionally complete · December 13, 2026

David authorized functional closure on develop at evidence checkpoint `c736f74` for implementation `48f5f01`. His desktop and mobile dashboard acceptance and all earlier approvals remain in effect within their original scope. Automatic verification, local lookup and the V1–V6 workflows remain unchanged by this documentation update.

### Three performance targets carried forward

| Target | Required | Recorded result | Status |
| --- | --- | --- | --- |
| Local lookup against matched V4 | At most 15% overhead | 399.005 ms versus 284.286 ms, +40.35% | Open |
| Native card edit to verified receipt | Median under 20 s | 22.449 s, all five over budget | Open |
| Equivalent-session token reduction | At least 60% | Prior five pairs, 46,265 fresh versus 46,286 repeat tokens at median | Open |

The original workloads, evidence rules and thresholds still apply. See the [closure record](VALIDATION.md#v7-functional-closure) and [matched measurements](docs/V7-PERFORMANCE.md#chromium-startup-recheck-after-829d53f). The entries below preserve the history of testing and earlier limitations. Publishing to develop does not authorize a deployment, application pilot or follow-on development.

## V7 local validation · 48f5f01 · December 13, 2026

David's visual and usability acceptance stands. No publication, application pilot, deployment or new product version. Earlier results below are historical. See [validation](VALIDATION.md) and [performance](docs/V7-PERFORMANCE.md#chromium-startup-recheck-after-829d53f).

* Native V7 order-label trial 5/5 guided first-pass matches, one receipt each, median 7.053 s. Separate inherited card workload 5/5 verified repairs, median 22.449 s. Watcher off, temporary trust removed. Pre-edit command failures remain recorded.
* First matched series after the startup change completed five alternating cycles, 298 captures and closes without observed timeout. Prior failures retained. Guidance median 170.440 ms. Unchanged passing review 565.459 ms, reduction 83.72%.
* Three inherited targets remain open. Lookup 399.005 ms (+40.35% against V4, 15% allowed), native cards above 20 s, equivalent-session token reduction below 60% on prior evidence. Speech remains deferred.
* Node 133/133. Windows Python 540 passed, one privilege error and one skip. Linux link evidence from the previous snapshot only. Four scoped scans completed, no confirmed new security finding. No live interruption claim.

## V7 validation follow-up · December 13, 2026

Local develop implementation 82c22c4. David's dashboard acceptance and all previous approvals stand. The older checkpoints below are historical. No publication, deployment or application pilot.

* usability.py and verify_state.py now bind selected reports to the validated history digest, reject persisted previous values and check the complete export set. Four regression cases added in tests/v7_review_test.py. All 40 V7 tests passed.
* Node 133 passed. Windows Python suite failed with 539 passed, one file-link privilege error and one skip. Both original file-link tests and two controls passed separately on offline Linux. See [validation](VALIDATION.md).
* Native trial at d7e7a9e produced one automatic receipt per edit, 5/5 guided, 4/5 first-pass compliance against 95%. One incomplete result blocked completion. Read-only assistant review agreed with evidence. Scoped trust removed. Hardened reader checked offline only.
* Three fresh matched runs stopped on blank Chromium navigation, including one with V7 disabled. [Fixed-history lookup diagnostic](docs/V7-PERFORMANCE.md) exceeded both limits at 703.466 ms and +17.62%. No full new performance pass. V6 relative lookup, native card timing and 60% equivalent-session token reduction remain open. Speech deferred by David.
* Next investigate initialization before navigation without accepting blank routes. Repeat the unchanged full protocol. Fresh metered starts and native trust require separate authorization.

## V7 local checkpoint · December 13, 2026

Built locally on develop. David accepted the dashboard visuals and usability. Source checkpoint ea7e01e. Verified functionality and remaining limitations are recorded in VALIDATION.md, [the usability guide](docs/V7-USABILITY.md) and [the performance record](docs/V7-PERFORMANCE.md). No external publication, QA deployment, application pilot or production release.

* Final fictional development set 40/40, exposed retest 12/12, fresh blind passive confirmation 16/16. Safety review found zero unsafe suggestions among 26 reviewed proposals. Write evidence covers only the monitored sample.
* Node 133/133. Windows Python **failed** with 535 passes, one file-link privilege error and one skip. Capable-host testing outstanding.
* The native client trial with changed verification paths is outstanding. Five guided manual edits are separate evidence. Preserve Verify only, existing opt-outs, original approvals and local lookup.
* Relative lookup remains over budget. Native edit timing and equivalent-session 60% token savings remain open. Screen reader speech remains deferred and Unverified. No native trust, metered calls, new dependencies or publication authorized by dashboard acceptance.

## V7 guidance and history checks · December 13, 2026

After af89f11, local-result.py and usability.py move optional evidence validation before the final source and receipt checks and remove a redundant path resolution for strictly validated digest filenames. usability_metrics.py and usability_review.py count only active questions and distinguish repeated receipts at identical revisions. tests/v7_review_test.py verifies the boundaries. Five manual Chromium edits confirmed pre-edit guidance and repeated decision behavior. README.md and docs/V7-USABILITY.md describe the supported review. docs/V7-PERFORMANCE.md records the first comparison. Keep all three inherited targets open pending direct evidence.

## V7 dashboard accepted · December 13, 2026

David explicitly accepted V7 dashboard visuals and usability after receiving the 1280, 390 and 320 px comparisons and interactive fictional example. This applies to the reviewed design only. verify_dashboard.mjs and CSS add optional review details and filters. usability_fixture.py creates isolated fictional reports. examples/verify-v7 contains the independent browser probes and adjudication protocol. tests/v7_dashboard*, tests/v7_fixture_test.py cover the rendering and evidence boundaries. Outstanding technical trials and publication remain separate.

## V7 local review and guidance · December 13, 2026

The portable usability.py, usability_review.py, usability_reports.py and usability_metrics.py project scoped recommendations beside the original verification result. verify.py, verify_hooks.py, verify_metrics.py and local-result.py connect receipt publication, runtime fingerprinting, dashboard collection and lookup. tests/v7_review_test.py exercises scope, history and opt-out behavior. See SKILL.md and references/usability.md for owner questions and reversible setup. Existing style outcomes remain authoritative.

## V7 measured tasks · December 13, 2026

The portable usability_measure*.py modules and verify_capture.py add opt-in mapped observations alongside ordinary style checks. The portable verify-v7 exercises and development, boundary and disclosed holdout manifests support local Chromium replay. tests/v7_measure_test.py checks the measurement safety rules. This stage covers deterministic detection. Independent adjudication, decision history, reporting, performance and final acceptance remain separate.

## V7 evaluation freeze · December 13, 2026

Local development on develop from 37aaae0. David authorized V7 implementation and local commits only. V6 remains closed with its three outstanding performance targets. Original approvals and opt-outs remain scoped. No application pilot, external publication or release.

Before detector tuning, examples/verify-v7/expected.json fixed 40 unique development cases, 20 seeded problems (three blockers) and 20 valid controls. A separate 12-case holdout was sealed outside the package. These are intended outcomes, not measured results.

## V6 closed as functionally complete

On December 13, 2026, David closed the functional scope of V6 at develop commit `8196107`. This includes automatic correction, list controls and the Required Fields Standard. All existing approvals, opt-outs, safeguards and evidence requirements retain their original scope. Earlier status entries describe their respective checkpoints.

Three [performance targets](docs/V6-PERFORMANCE.md#open-targets-at-functional-closure) carry forward. Relative lookup and native edit-to-receipt timing missed their limits. The 60% equivalent-session token reduction remains unverified. Live screen reader speech remains separately deferred and unverified.

See the [closure evidence](VALIDATION.md#v6-functional-closure). No release or deployment is authorized. V7 remains on hold until David supplies its specification.

## Required fields and list acceptance from 8fb567a

David accepted the visual design and usability of the Required Fields Standard and V6A list controls on December 13, 2026. Keep the existing option 2 wording beside labels and legends. Preserve the original V6 dashboard approval, the four phases, previous decisions, opt-outs, correction scopes and release boundaries. This decision grants no application edit, rollout or deployment. Actual screen reader speech stays deferred and Unverified.

The reusable [standard](skills/web-style-system/references/required-fields.md) covers RF-01 through RF-33 and AC-01 through AC-12. [Run the isolated fixture](skills/web-style-system/references/verify-runtime.md#required-fields) with the installed skill. It exercises fictional data only. Optional results appear separately on the Verify dashboard, outside application totals. The browser exercise never operates a project form. Application field rules, token names, localization, permissions, service outcomes and accessible behavior still need their own evidence.

Refresh the whole skill and repeat setup in authorized projects before relying on the updated verifier. The installation fingerprint now covers the required-field Python modules. Preserve prior opt-outs and check the actual client hook trust after an upgrade.

### Performance decisions

- [Five-cycle comparison](docs/V6-PERFORMANCE.md#required-fields-and-privacy-filters-from-8fb567a) recorded 140 expected outcomes, 233 closed Chromium sessions and no driver timeouts. The [isolated privacy check](VALIDATION.md#privacy-filter-replay) improved, but the full lookup median was 367.5 ms against 307.7 ms for V4, +19.45 percent against a +15 percent limit. Cycle five also exceeded the 500 ms absolute target.
- [Five native card edits](VALIDATION.md#native-cards-from-8fb567a) without a watcher produced five verified repairs. The median edit-to-receipt time was 23.28 seconds. All five missed 20 seconds. Earlier intermittent failures remain documented.
- [Platform checks](VALIDATION.md#platform-regression) include 129 Node passes, 499 Windows Python passes plus two file-link limitations, and 39 isolated Linux passes. [Security review](VALIDATION.md#security-and-independent-review) covered the changes and their evidence boundaries.

**V6 performance acceptance remains open.** Preserve the original V4 baseline and edit-to-receipt boundary. Further lookup work needs to address the cost of reading larger histories with all ownership and artifact checks. Native timing needs faster full-fidelity capture and client processing. The [60 percent token target](VALIDATION.md#equivalent-session-limit) requires a lower first-call cost under an equivalent client protocol. No target or test was relaxed.

## V6 bounded evidence reads from bc28733

Changed only the shared SHA-256 read loop and added regression coverage. Refresh the installed skill and repeat setup to use the new fingerprint. Prior approvals including the original V6 dashboard remain scoped. No page or interface changes. No separate final visual decision inferred for the V6A list controls. Live speech stays deferred by David.

- [Native cards](VALIDATION.md#native-card-retest-from-bc28733) verified five of five automatic corrections without a watcher. No timeouts in 88 Chromium sessions. This improves on the previous four of five but does not exclude intermittent failures. All five edit-to-receipt durations exceeded 20 seconds, median 21.85 seconds.
- [Matched lookup](docs/V6-PERFORMANCE.md#evidence-reads-from-bc28733) met the absolute target at 372.2 ms. Relative to V4 it measured +18.50 percent against a +15 percent limit. All other matched workload medians were within budget.
- [Equivalent sessions](VALIDATION.md#equivalent-session-evidence) remain above the token budget before reuse is known. No additional equivalent-session starts. Local lookup has no model calls and remains a separate workflow.

**V6 remains open.** Keep the original baselines. Further work needs faster complete history validation, less time between file change and receipt, and a client capable of reducing context before its first model call. Do not count a local-only invocation as an equivalent Codex session.

## V6 scope decision after 3b63b81

David deferred live screen reader speech testing to future expansion on December 13, 2026. Spoken feedback remains unverified and is no longer a V6 completion requirement. No desktop unlock is needed for V6. Keep keyboard navigation, focus, accessible names and all other accessibility checks and evidence requirements. The relative lookup, native reliability, timing and equivalent-session token targets remain open.

## V6 driver capacity and Stop guidance from a2d6a79

The existing approvals, measurement baselines and scopes remain in force. No page styling changed.

- In verify_capture.py, a failed startup, malformed session identity or uncertain shutdown stops admissions for the remaining batch. Already admitted sessions still clean up. A rejected view with confirmed cleanup does not disable healthy sessions. correction_engine.py carries the same guard into rollback inspection. A restored source without trusted fresh measurements remains unverified.
- In verify.py and verify_hooks.py, blocked Stop responses now include validated counts and the scoped ledger location. Existing dashboard review, no-write instructions and blocking rules remain. The response omits dynamic next-action strings. Invalid counts or IDs produce a fixed fallback.
- verify_sessions_test.py, correction_pipeline_test.py and verify_stop_summary_test.py cover admission, rollback and response safety. The experimental Windows evidence reader was rejected. Artifact resolution, evidence hashing, historic checks, worker count and lookup semantics remain unchanged.


**V6 remains open.** The [five native card edits](VALIDATION.md#five-ordinary-card-edits) returned five receipts. Four repairs passed and one was withheld on a viewport timeout. The 24.58 second median missed 20 seconds. The [separate matched comparison](docs/V6-PERFORMANCE.md#driver-capacity-follow-up-from-a2d6a79) met the absolute limits and missed relative lookup at +25.49 percent against V4. The host-level reader experiment was excluded. No 60 percent equivalent-session saving or direct speech verified. Existing approvals remain scoped. No new visual acceptance was recorded.

## V6A shared list controls from 70d3168 · December 13, 2026

The revised prompt and mandatory list addendum continue the existing V6 checkpoint. The two December 13 revised prompt copies have identical SHA-256 digests. No previous acceptance, repair permission, baseline or release decision changes.

- [Fictional lists](examples/verify-v6-lists/README.md) reproduce two pager styles and a separate Gallery variant. The proposal is approved. David retains final visual and usability acceptance of the rendered addition.
- Discovery uses collect-dom.js and list_controls.py. After an edit verify.py inventories affected HTML, verify_capture.py checks approved roles and verify_lists.py reconciles those observations with the pinned model. verify_state.py handles extended references and verify_hooks.py fingerprints the added helpers.
- correction_checks.py requires complete list evidence before applying or crediting an existing presentation repair. Repeated shared CSS corrections restored both consuming pages. A deliberately incorrect ID sequence during the recheck triggered a verified restoration.
- list_metrics.py, verify_metrics.py, verify_reports.py and the verify_dashboard files show coverage and separate behavior results. The tests/list files exercise capture, fixture safety, unknown coverage, history attribution and rollback. See [validation](VALIDATION.md#v6a-shared-list-controls-from-70d3168).


**V6 remains open.** An ordinary native pager edit produced a verified receipt in 9.055 seconds without the watcher. Writing and trust were removed. The [five-cycle comparison](docs/V6-PERFORMANCE.md#v6a-matched-series-from-70d3168) met the absolute targets but missed relative lookup at +31.50% versus V4. Earlier native card timing and Chromium reliability limits remain. No equivalent-session savings or screen reader speech credit. The list addition preserves previous approvals and requires separate rendered acceptance.

## V6 three-session follow-up from 52258cb · December 13, 2026

**V6 remains open.** The [live card trial](VALIDATION.md#v6-three-session-native-regression-from-52258cb) produced five receipts. Three repairs passed with exact reference images. One timed out during viewport configuration and rolled back with fresh evidence. One was skipped after driver cleanup timeouts. The median across all edits was 23.44 seconds. The successful median was 22.21 seconds. Neither met 20 seconds.

The [rendering diagnostics](docs/V6-PERFORMANCE.md#three-session-live-cards-and-rendering-diagnostics-from-52258cb) found faster configurations that changed pixels. No alternative was adopted. The previous matched lookup result stands within its measured scope. Native reliability, timing, the 60% equivalent-session target and direct speech verification remain open. Temporary trust and write permissions removed. No approval, executable code or baseline changed in this follow-up.

## V6 short histories and native regression from ce545b1 · December 13, 2026

**V6 remains open.** Parallel history validation now starts at four entries, retaining the same worker limit and all evidence checks. In the [five-cycle matched benchmark](docs/V6-PERFORMANCE.md#short-history-candidate-from-ce545b1), lookup was 333.2 ms versus V4 at 314.8 ms. The 5.84% median overhead met the 15% budget in this series. The previous series and one current pair exceeded the margin. The larger manual card history improved by 13.4% in paired diagnostics but still exceeded 500 ms.

The [native regression](VALIDATION.md#v6-native-regression-from-ce545b1) tested ce545b1 before the batch change. Three of five edits repaired automatically, with no observed rollback. A blank page and cleanup timeout correctly prevented the other two. Native timing, Chromium reliability, the 60% equivalent-session target and direct screen reader speech remain open. Temporary native permissions were removed. Existing approvals retain their original scope.

## V6 journal follow-up from 755a0ce · December 13, 2026

**V6 remains open.** Brief Windows reader contention reproduced a rollback. A bounded publication retry now rechecks the checkpoint and staged evidence. [Five controlled manual Chromium repairs](VALIDATION.md#manual-chromium-contention-test) recovered from real sharing errors. All had 64 fresh matches. All exceeded 20 seconds during concurrent regression. Previous native failures remain in the record pending a fresh native trial.

The separate startup stress comparison had six aborted navigations. Four lookup alternatives lacked consistent benefit. The 15% relative lookup and 60% token targets remain unmet. Screen reader speech is pending an unlocked Windows desktop. Existing approvals and verification requirements remain in force.

## V6 follow-up from f92da77 · December 13, 2026

The local metrics privacy check now avoids repeated scans of long labels. The new long-label test exceeded 10 seconds before the change. Both focused tests passed afterward. The independent comparison agreed with the prior revision across 7,200 synthetic decisions. The change in `verify_metrics.py` and `verify_metrics_test.py` leaves path resolution, source checks, approval scope, journal reads and artifact digests intact. See the [follow-up record](VALIDATION.md#v6-follow-up-from-f92da77).

**V6 remains open.** The [matched candidate run](docs/V6-PERFORMANCE.md#matched-candidate-results-in-milliseconds) passed 140 commands. Lookup at 352.6 ms remained 26.51% above V4 against a 15% budget. All 245 browser sessions captured and closed, including setup. A separate configuration timeout and two native blank pages prevent a reliability claim.

On the original checkpoint, five of five table corrections and two of five card corrections succeeded. Three card edits rolled back, one with incomplete restoration evidence. Investigate journal publication under Windows contention and browser initialization separately. Five equivalent session pairs showed 21 more tokens per repeat. Initial input alone exceeded the 60% reduction allowance. Speech remains unverified pending an unlocked desktop. All prior approvals retain their scope.

## V6 candidate from 5b28327 · December 13, 2026

**Verified functional checkpoint with open performance limits.** [Measured evidence and outstanding checks](VALIDATION.md#v6-candidate-from-5b28327). No production write authorization. Existing V1–V5 decisions remain scoped as recorded.

- Discovery and upgrade checks preceded the fictional trials. The verifier retains the About gap.
- The portable scripts add explicit permission, measured CSS provenance, a recoverable transaction and a fresh review for each proposed correction. The default remains Verify only.
- Real Chromium manual trials covered both card sizes, saved and synchronized records, shared typography, buttons and the three dialog widths. Local lookup and the dashboard expose correction history separately from owner acceptance.
- David accepted the V6 dashboard visuals and usability on December 13. This does not grant automatic write permission to a project or extend any prior page approval.
- Both isolated Codex preflights passed. Live table turns A–C each produced one receipt with the watcher off. Verify retained the fault, Preview retained it with an exact diff, and Automatic restored 16 px with three new matches. The automatic edit took 21.491 s to receipt, including editor time.
- The four local scanners ran on the initial staged export. The five matched discovery and full dialog regression samples all passed the 10-minute fixture limits. Inherited Chromium reliability, V4-relative lookup, speech and equivalent-session token targets remain open.

### Validation checkpoint

- [Operating guide](docs/V6-CORRECTIONS.md), [fixture instructions](examples/verify-v6/README.md), [accounting](docs/V6-METRICS.md) and [timing evidence](docs/V6-PERFORMANCE.md).
- The V6 CLI, policy, source mapper, engine, checks, transaction and metrics scripts separate permission, repair and accounting. Verify, capture and hooks link measured declarations, edit ownership and receipts. The dashboard and local result expose read-only evidence. The skill and runtime guide explain the opt-in boundary. The fictional demo, exercise and correction tests cover cards, dialogs, denied writes, recovery and reporting.
- Both fictional workspaces passed live trials A–G and a separate recovery edit. Seven completed turns produced seven primary receipts. The deliberate interruption produced no receipt and stayed in the denominator. Card correction restored 64 matches across eight views. Both adapters, temporary project trust and hook grants were removed. No trial correction write grant remains after cleanup.
- A staged upgrade withheld stale clearance, required fresh setup, retained the old decision history and artifacts and produced the expected new Incomplete result. Report inspection and original approvals remain separate from V6 owner acceptance.

### Remaining gates

The exported package passed 127 Node and 446 Windows Python checks. The two Windows file-link gaps passed unchanged in a 20-test Linux subset. In the final nine-eligible-cause exercise, all nine verified with a separate skipped observation retained. No automatic project write grants remain active in the completed exercises. The staged sequential timing series stopped on a cleanup failure. The final two- and three-session series each completed 140 records and closed all 233 measured sessions. Three sessions met the 3 s detection target (2.437 s) and repair took 5.388 s. Two sessions missed detection (3.532 s). Lookup exceeded V4 by 30.49% and 25.43% respectively, above the approved 15%. Browser cleanup and blank startup URL failures recurred. No actual speech or equivalent-session savings proof was added. See [validation](VALIDATION.md#staged-v6-package-checks).

## V5 Chromium cleanup from 082a1d0 · December 13, 2026

**Tested with limits.** [Driver, history and matched performance evidence](VALIDATION.md#v5-driver-cleanup-and-history-investigation-from-082a1d0). A 26-second driver deadline allowed cleanup during a prolonged startup stall without extending the client waits. The verifier still refused the stalled capture. An actual stall recurred, so browser reliability remains open.

Five two-session pairs met the full-review and passing-reuse budgets. Lookup was 26.69% above V4, exceeding the 15% budget. The approved equivalent-session token target and screen reader speech remain unverified. Windows was locked. Existing approvals, evidence checks and native hook requirements stand.

## V5 locked-desktop trials from f1fa3a3 · December 13, 2026

**Tested with limits.** [Scheduling, browser and token evidence](VALIDATION.md#v5-scheduling-and-context-trials-from-f1fa3a3). The fastest lookup experiment remained 27.94% above V4. Chromium stalled again with pipe transport. Two more Codex options left prompt size unchanged. Kept the existing runtime, approvals and evidence requirements. Screen reader speech deferred while locked. No new account turns or native hook claims.

## V5 blank navigation follow-up from d3d96c0 · December 12, 2026

**Tested with limits.** [Navigation comparison and regression evidence](VALIDATION.md#v5-blank-navigation-from-d3d96c0). A blank startup URL during measurement now points to the driver log. Unexpected navigation still withholds evidence. No retries, browser scheduling changes, new dependencies or changes to existing approvals.

The updated capture path passed 45 focused captures. Intermittent Chromium failures, small-project lookup overhead, equivalent-session token savings and screen reader speech remain open. No new native delivery or visual acceptance claim.

## V5 startup follow-up from 689a1fb · December 12, 2026

**Tested with limits.** [Startup investigation and measurements](VALIDATION.md#v5-startup-investigation-from-689a1fb). Reproduced a three-session configuration stall before the local application received a request. Added a failure and cleanup regression in tests/verify_capture_test.py. Retained the original runtime, settings, approvals and verification requirements.

Delaying admission increased review time without proving a reliability gain. Alternative Python launch modes missed the lookup budget. The measured two-call token floor exceeds the target. Three-session reliability, lookup overhead, equivalent-session savings and speech remain open. No new native delivery or visual acceptance claim.

## V5 navigation follow-up from 741646b · December 12, 2026

**Tested with limits.** [Navigation evidence](VALIDATION.md#v5-navigation-from-741646b). Five consecutive three-session cycles completed with the existing driver configuration and five with a temporary pipe comparison. Neither reproduced the intermittent blank URL. Kept the original runtime and added regression coverage for rejecting unexpected routes before and during capture. Reliability, lookup overhead, equivalent-session token savings and screen reader speech remain open. All approvals stand.

## V5 filesystem follow-up from 6a36f79 · December 12, 2026

**Tested with limits.** [Evidence and measurements](VALIDATION.md#v5-filesystem-validation-from-6a36f79). The source scanner now hashes and parses the same bytes, handles overlapping source roots once and uses fewer filesystem calls. Refresh installed copies, repeat setup and verify after upgrading. No changes to approvals, visuals, trust, hook delivery or Codex defaults.

- Installed V5 lookup improved 24.57% against 6a36f79 on two matched 520-file projects. The eight-file project with 25 reviews showed no clear improvement. Lookup remained 43.40% over V4 against a 15% limit. Review and reuse met their budgets in this sample.
- All five two-session Chromium pairs completed. Three-session reliability remains open. Native delivery evidence remains historical.
- Node passed 123/123. Windows Python passed 357/359 including 42 governance tests. Both file-link cases passed unchanged on Linux.
- New prompt options provided no improvement over the previous compact preview. Equivalent-session token savings and screen reader speech remain unverified.

## V5 investigation from 42a67f8 · December 12, 2026

**Tested with limits.** [Measurements and failed attempts](VALIDATION.md#v5-follow-up-from-42a67f8). Retained additional history regression coverage and the prior runtime. No approval, visual, hook or installation changes.

- Six workers improved isolated reads but changed median complete lookup by only 0.02% over 20 paired comparisons. Kept four workers. The 15% overhead target remains open.
- Three three-session comparisons stopped early. A separate two-session comparison completed with the experimental reader but missed lookup budget. Browser reliability remains open.
- Short skill aliases preserved all 79 expanded entries and structured tools in five preview pairs, saving 4.74% of input text. No saved settings changed or model turns submitted. Live skill discovery and 60% token savings remain unverified.
- The retained version passed 123 Node tests and all 42 governance tests. Prior screen reader limitations and owner decisions remain unchanged.

## V5 follow-up from 65d4871 · December 12, 2026

**Tested with limits.** [Evidence and measurements](VALIDATION.md#v5-follow-up-from-65d4871). Timing files now use the bounded history reader. Invalid evidence still blocks a reliable result. Refresh the installed skill, repeat setup and verify after upgrading. No visual or approval changes.

- Completed-history lookup improved 2.84% against 65d4871. Lookup remained 56.25% above V4 against a 15% limit. Review and reuse met their budgets in this sample.
- One matched account pair used 51935 fresh and 51963 repeat tokens. The first repeat input alone exceeded the 60% reduction budget. Stopped after two starts. No general savings claim.
- Portable NVDA reported only the locked desktop. Speech remains Unverified until an unlocked session can check focus, failure and retry announcements.
- Node passed 123/123. Windows Python passed 352/354 including all 40 governance tests. Both file-link cases passed unchanged on Linux. Native hook evidence remains historical.

## V5 lookup follow-up from `e4bb59a` · December 12, 2026

**Tested with limits.** [Results and measurements](VALIDATION.md#v5-lookup-and-accessibility-from-e4bb59a). Deferred unused CLI, browser and host imports and reduced the startup cost of timing summaries. No change to evidence validation or approval scope. Refresh the installed skill and repeat setup and verification after upgrading.

- Ten alternating pairs on completed V5 histories showed a 4.36% median lookup improvement. Lookup was still 24.31% above V4 against a 15% budget. Review and reuse met their budgets in the five-cycle comparison.
- Two keyboard runs checked Windows events and Chromium accessibility data. Failure triggered one live-region event. Retry focused the status without a separate live-region event. Actual speech remains Unverified. No visual changes or new acceptance.
- Five paired prompt previews reduced text length by 10.37% with experimental formatting but lost visible skill paths and tool names. Defaults unchanged. The 60% equivalent-session token target remains open.
- Node passed 123/123. Windows Python passed 351/353 including all 39 governance tests. Both blocked file-link cases passed on Linux. The previous native trial remains historical.

## V5 performance follow-up from `c2fb5f3` · December 12, 2026

**Tested with limits.** [Validation and performance results](VALIDATION.md#v5-performance-from-c2fb5f3). Matched completed histories showed an 8.47% lookup improvement over the previous V5 build. Five alternating Chromium pairs met the review and reuse budgets. Lookup was still 34.88% slower than V4 against a 15% budget. One earlier V4 baseline timed out. Reliability under load remains open.

- `verify_state.py` and `verify.py` require strict resolution of existing state and receipt paths. `verify_metrics.py` and `verify_reports.py` avoid redundant work on optional files. Full dashboard and lookup histories now use up to four readers. `tests/governance_lookup_test.py` covers failure handling, redirection, ordering and serial parity. No weakening of checks, stored history or approvals. Refresh installed projects through setup and fresh verification after upgrading.
- Native Codex with watcher off delivered one automatic receipt for each of four completed edits. The deliberate interruption withheld clearance and remained visible after recovery. All temporary trust and services removed. Node passed 123/123. Windows Python passed 349/351. Both blocked file-link cases passed unchanged on an offline Linux guest.
- No visual changes. Previous owner acceptance stands. Screen reader speech and 60% equivalent-session token reduction remain unverified. Further performance work should preserve full evidence validation and isolate startup from historical checks.

## V5 lookup follow-up from `9039e2f` · December 12, 2026

**Tested with limits.** [Validation and timing evidence](VALIDATION.md#v5-lookup-from-9039e2f). On completed 30-row histories, median lookup fell 16.51% against the previous V5 build over ten alternating pairs. The overhead target against V4 remains open. Keep validating the entire comparable history. No historical results were cached or skipped to improve timing.

- `verify_capture.py` defers the browser transport import until needed. `verify_metrics.py` overlaps independent reads in larger governance lookups. `tests/governance_lookup_test.py` checks offline startup, serial parity and detection of damaged historical evidence. Refresh the installed skill and repeat setup and verification after upgrading because runtime identity changes.
- A fresh native Codex regression with the watcher off delivered exactly one receipt per completed edit, withheld clearance on interruption and retained the missed edit after recovery. Temporary trust, adapter and services removed. 123/123 Node tests and 345/347 Python tests passed. Windows denied one symlink test and the suite skipped another.
- Prior owner approvals remain in force. No visual, branch policy, workflow or deployment changes. Screen reader speech remains Unverified. Equivalent-session 60% token savings remain unproven.

## V5 verification follow-up from `852687a` · December 12, 2026

**Tested with limits.** See [validation](VALIDATION.md#v5-follow-up-from-852687a). The staged build passed 123 Node tests and 343 Python tests on Windows. Two Windows file-link cases were verified separately on Linux. In five matched cycles restoration was within budget (+4.60%) and lookup remained over budget (+41.30%). No driver timeouts in those cycles. Real Chromium with simulated hook events reproduced the intended outcomes, including interruption and recovery. A new live client run and repeat disposable scanner checks are pending. No trust settings, workflow or deployment changes.

The remote checkpoint and clean local develop agreed before editing. Prior V4 and V5 visual decisions, original fixtures and approved thresholds remain in force. Speech stays Unverified and the 60% equivalent-session token target remains open.

- Evidence integrity. `verify.py` and `worksheet_io.py` now parse the same bytes used for the ledger digest. `verify_hooks.py` includes the JSON reader and lookup entry point in the runtime identity. Re-run the existing project setup and fresh verification after upgrading.
- Performance. `local-result.py` and `verify_metrics.py` omit optional dashboard notes and host observations during lookup while retaining historical artifact checks. `verify_governance.py` reuses the revision digest. `verify_capture.py` allows more time for slow window configuration and driver cleanup without replaying commands or ignoring failures.
- Regression coverage. `tests/governance_lookup_test.py` exercises replacement between reads and historical corruption. `tests/verify_capture_test.py` covers runtime identity and timeout boundaries. The unchanged file-link tests and both controls passed on a fresh offline Linux guest. This supplies independent platform evidence only.

## V5 continuous design governance · 2026-12-12

**Tested with limitations. Dashboard visuals and usability accepted.** See [operation and rollback](docs/V5-GOVERNANCE.md) and the [V5 trial record](VALIDATION.md#v5-continuous-governance--controlled-windows-trials). No deployment. README and REQUIREMENTS point to the V5 contract. The skill and runtime guide explain opt-in, the disposable example reproduces the decisions, and VALIDATION records failures separately.

Final regression checkpoint on develop from `1f3801c`. 123 Node passes and 339 Python passes, one Windows symlink error and one related skip. Endpoint-free lookup and dashboard metrics reconciled. Five paired cycles completed. Full-review median decreased 7.58%, restoration increased 10.52% and lookup increased 75.08%. Keep the latter two budgets and intermittent driver timeouts open. Verify any future optimization against the same historical artifacts and interrupted edits. Final runtime changes have local regression coverage and no second live client run.

David approved the plan and both dashboard designs, then accepted the V5 dashboard visuals and usability after paired reviews at 320, 390 and 1280 px. This applies to the fictional dashboard shown, including its recurring issue and revoked exception. It grants no application, rule, reference or release approval. The V4 decision at `884a603` remains limited to the original fictional dialog at 320 × 710. Speech is Unverified and the 60% equivalent-session token target remains open.

- Decision checkpoint. `governance_decisions.py`, `verify_state.py`, `verify_capture.py`, `verify.py` and `verify_hooks.py` reuse the existing approval, exact conditions and automatic path. The new registry is opt-in. `project-verify.mjs` and `templates/VERIFY-AFTER-EDITS.md` preserve installation and scoped guidance.
- Evidence checkpoint. `verify_governance.py`, `verify_metrics.py`, `verify_reports.py` and `local-result.py` reconcile current obligations, exceptions, history and read-only lookup. `verify_dashboard.mjs` and `verify_dashboard.css` separate developer work, owner choices and gaps. The four `tests/governance*` suites cover these changes.
- Native checkpoint. Three ordinary Codex edits, three receipts, zero duplicates. One additional interrupted edit had no receipt. Recovery produced a fresh receipt. The separate lookup history correction is covered by local regression checks. See [validation](VALIDATION.md) for build boundaries and limitations.

## December 12, 2026 | V4 dialog accepted

David accepted the V4 fictional dialog visuals and usability at `884a603`
after the comparison and listening copy were presented. This decision
covers the dialog only. Existing approvals, references and release
permissions are unchanged. No deployment.

This follow-up updates STATUS.md and [VALIDATION.md](VALIDATION.md#v4-dialog-acceptance-and-mixed-workload-at-884a603)
only. Five fresh mixed cycles met their expected outcomes. The historical
intermittent failure did not recur. Narrator ran temporarily but speech
could not be observed. Keep speech unverified and retain the unmet 60%
equivalent-session token reduction target.

## December 12, 2026 | V4 browser reliability

From `52e6179`, [driver diagnostics](docs/V4-VERIFICATION.md#diagnose-a-failed-browser-review)
identify the failed operation and preserve the initial cause if cleanup
also fails. The verifier rejects malformed cleanup acknowledgements.
No new retries, timeout changes or changes to default concurrency.
Use the normal package upgrade and repeat setup for changed files.

[Local validation](VALIDATION.md#v4-browser-reliability-from-52e6179)
covers stalled and refused connections, full reviews, contrast failure
and recovery, keyboard navigation and Chromium accessibility data.
The earlier capture failure remains unexplained. No approval, visual,
hook or reference changes. Listening with a screen reader, David's final
decision and the earlier token target remain open.

## December 12, 2026 | V4 full reviews and listening exercise

From `24b8b45`, verify.py and verify_capture.py support
[optional concurrent Chromium sessions](docs/V4-VERIFICATION.md#optional-concurrent-chromium-sessions).
The default is still sequential. Each condition keeps an isolated browser.
The writer preserves plan order and checks the source before publication.
Separate file stems protect evidence when page IDs overlap. Tests in
verify_sessions_test.py cover limits, failure isolation, evidence identity,
serial fallback and collisions.

[Five full reviews per configuration](VALIDATION.md#v4-full-reviews-from-24b8b45)
showed lower median times on the fictional table and dialog with three
sessions. A separate trial lost capture and remained Incomplete.
The setting is intended for independent read-only routes only.
Use the existing upgrade procedure and repeat setup for changed files.

The V4 keyboard example adds a [private listening copy](examples/verify-v4/README.md#listen-with-a-screen-reader)
for checking error announcements and retry without a server. No approved
image, wording, dashboard, hook or owner decision changed. Actual speech,
David's visual and usability decision and the earlier token target remain
open. No release authorized.

## December 12, 2026 | V4 accessibility and current result lookup

From `29e66b6`, verify_access.py withholds keyboard credit for inherited
disabled state and leaves controls outside the active native modal
unverified. The fictional keyboard.py now inspects Chromium's accessibility
tree for focus, naming, error and success evidence. See the
[fixture guide](examples/verify-v4/README.md) for speech checks.

local-result.py uses a current-only mode in verify_metrics.py. It keeps
journal ordering and integrity checks and avoids reopening superseded
report artifacts when their ownership is explicit. Dashboard review
continues to validate the full history. New local_result_test.py regressions
cover chronology, missing inventory, interruptions and duplicates.
[Ten paired lookups](VALIDATION.md#v4-follow-up-from-29e66b6) cut median
time by 47.7% on the measured history. This does not measure token savings.

Follow the [upgrade instructions](docs/V4-VERIFICATION.md) for changed
verifier files. No approval or baseline changed. David's V4 visual and
usability acceptance, wording review and real screen reader listening
remain open. Prior native trials are historical evidence.

## December 12, 2026 | V4 comparison and accessibility

The separate dialog milestone reached develop at `f410e66`. The second
milestone extends verify_capture, verify_state and verify.py to bind
opt-in visual and accessibility checks to the same captured revision.
verify_visual and verify_access evaluate comparisons and scoped signals.
verify_reports, both metrics modules and the dashboard script and CSS
expose evidence, denominators and retests. The fictional example includes
an explicit keyboard exercise. visual_test.py and verify_metrics.test.mjs
cover missing evidence, true differences and history. No runtime dependency
or native hook change.

See [setup and rollback](docs/V4-VERIFICATION.md) and
[measured results](VALIDATION.md#v4-milestone-2-from-f410e66).
All seven ordinary native edits produced independent receipts with the
watcher off. Four turns ended in enforcement. Separate watcher and
read-only checks passed. Same-fixture medians increased. The 60% token
goal is unmet. Speech output, judgment about wording and David's final
V4 visual and usability acceptance remain separate. No release authorized.

## December 12, 2026 | V4 dialog verification

From `eca7377`, [the isolated dialog](examples/verify-v4/README.md) adds an
opt-in action pair. Capture and layout measure both controls together.
Metrics validate the geometry and keep group issues visible in dashboard
history. The new Python and Node regressions cover failures that individual
style checks missed. Existing approvals and the V3 dashboard acceptance
are unchanged. Final visual and usability decisions remain with David.

## December 12, 2026 | Local result lookup

From `14cba12`, the optional
[local command](docs/PAGE-VERIFICATION.md#check-a-result-without-another-model-turn)
answers a scoped status question without a model session or new review.
`scripts/local-result.py` inside the skill uses the existing receipt and
dashboard checks. It leaves native hook code and the installed verifier
fingerprint unchanged. Ten tests in `tests/local_result_test.py` cover the
new behavior. REQUIREMENTS.md and the user guide distinguish lookup from
verification and acceptance.

[Five measured lookups](VALIDATION.md#local-result-lookup-from-14cba12)
took a median of 255.03 ms. The earlier 60% Codex token target remains
unmet for equivalent model tasks. Choosing a local lookup avoids that
task entirely for a status question. All previous approvals stand.

## December 12, 2026 | Codex input and model calls

The [local prompt investigation](VALIDATION.md#codex-input-and-call-review-from-201ac63)
found that two experimental display options reduced preview text by 10.44%.
Actual token savings remain unknown. The options removed some discovery
information and were left off. The 60% target remains open.

The three ordinary edit records showed one completed Stop each. The
separate rejection test needed feedback to prevent an unsupported claim.
[Local result checks](docs/PAGE-VERIFICATION.md#check-a-result-without-another-model-turn)
explain how to read the outcome without starting another model task.
Only this file, VALIDATION.md and docs/PAGE-VERIFICATION.md changed.

## December 12, 2026 | Token reduction investigation

The [analysis of the five pairs](VALIDATION.md#v3-token-budget-from-8ec7571--december-12-2026)
shows why shorter verifier output cannot reach 60% savings under the measured
Codex protocol. The first request alone exceeded the entire repeat budget
in every pair. The target remains open.

For a routine manual recheck, the existing local command reused 15 checks
over five repeats without starting a model session. A source change forced
fresh Chromium measurements. This separate trial does not establish Codex
token savings. Only STATUS.md and VALIDATION.md changed. The approved
dashboard, automatic hooks, evidence format and owner decisions are intact.

## December 12, 2026 | Five paired reviews

[Five paired Codex measurements](VALIDATION.md#v3-paired-review-measurements--december-12-2026)
tested the same package as `5df2eac`. Reusing a passing review cut median
verifier process time from 4,781 ms to 406 ms (91.5%). Median client turn
time fell 47.3%. Median total tokens **rose 0.041%**. The 60% token
reduction target was missed for this workload. Ordinary editing sessions
still lack comparable usage evidence.

All five fresh reviews matched across the three tables. Five unchanged
repeats reused 15 checks with no new edits or receipts. Chromium opened
72 evidence targets across this trial and the separate negative test.
STATUS.md and VALIDATION.md record the results. No package, approval,
dashboard, test or release settings changed.

## December 12, 2026 | Real file links and a live Stop rejection

[Validation from `5df2eac`](VALIDATION.md#v3-validation-from-5df2eac--december-12-2026)
now covers the two unchanged Python cases Windows could not run. Both passed
as an unprivileged Linux user. The Windows result remains 266 passes, one
error and one skip. All 114 Node tests passed.

In a separate, deliberately prompted negative test, the local Codex client
blocked an unsupported success claim. Stop accepted the corrected Incomplete
response with the same receipt. The [ordinary edit trial](#december-12-2026--v3-live-verification-on-the-corrected-package)
still has three edits. The temporary trust entries and test adapter were
removed. This milestone changes only STATUS.md and VALIDATION.md. The accepted
dashboard, owner decisions, package and tests are unchanged.

## December 12, 2026 | V3 live verification on the corrected package

The [fresh native trial](VALIDATION.md#v3-live-retest-from-16a72d5--december-12-2026)
verified the scripts in `78219c5`. All three ordinary edits produced one
automatic receipt each with the watcher off. The 14 px change produced three
Adjust checks. Restoring 16 px produced three fresh Match checks. The 15 px
outage produced three Unverified checks. One earlier failed capture attempt
remains separate. The dashboard reconciled with both attempts.

David accepted the dashboard at `16a72d5`. All four local scanners ran.
The instruction-file race was fixed. All 114 Node tests and 266 of 268 Python
tests passed. Two file symlink checks still need a capable environment.
Live rejection of a false success claim and comparable token savings remain
unobserved. The temporary adapter and trust entries were removed. Original
approvals are unchanged. No deployment or release was authorized.

## December 12, 2026 | Instruction file checks and local scans

CodeQL identified a race in `project-verify.mjs`. A file replaced after inspection
could supply a different Verify preference. The reader now checks the opened file
and its path against the original identity before reading from that handle.
The writable check uses the same safeguards. The new replacement regression
failed before the fix and passed afterward. All 114 isolated Node tests passed.
The [scan record](VALIDATION.md#v3-local-scanners--december-12-2026) explains
the four remaining CodeQL alerts and the limits of the file checks.

## December 12, 2026 | V3 dashboard accepted

David accepted the V3 dashboard visuals and usability at `16a72d5`.
The [acceptance record](VALIDATION.md#v3-dashboard-acceptance--december-12-2026)
includes a fresh replay of the approved desktop and phone comparisons, nine
Chromium checks and 74 working evidence targets. The fictional examples retain
their own approval states. This decision covers the dashboard only.
Earlier pending dashboard decisions below are historical.

## December 12, 2026 | V3 follow-up checks

Continue from the [follow-up validation](VALIDATION.md#v3-follow-up-from-6822a37--december-12-2026).
Tested code `9cdf2e4` preserves readable reports and rejects unreliable rates,
costs and redirected sources. The independent manual Chromium trial confirmed
14 px Adjust, fresh 16 px Match and 15 px offline Unverified across three tables.
The archived V3 trial still reports 3/3 native deliveries. The fresh native
preflight stopped before editing because trust was blocked. The watcher stayed off.

The isolated suites passed 112 Node and 266 Python cases. Two existing file
symlink checks still need a capable environment. The passing repeat was 88.4%
faster than restoration in the new series. Live false-success rejection,
comparable token savings, unavailable scanners and David's visual and usability
decision remain open. See [recovery guidance](docs/PAGE-VERIFICATION.md#open-the-v3-dashboard).
The approved inputs are unchanged. No deployment or release occurred.

## December 12, 2026 | Journal and measurement recovery

In `verify.py` a retry of the same revision from the same intact checkpoint
now finds the original journal entry after an interrupted write. In
`verify_metrics.py` missing entries, restarted sequences and orphan receipts
with normal edit IDs suppress unreliable rates. Valid reports remain readable.
A V2 edit without branch information needs a validated result or the current
snapshot digest. Invalid usage or pricing no longer overrides independent
timings or valid token counts.

The new `tests/verify_metrics_test.py` cases reproduced a delivery increase
from 50% to 100%, duplicate observations, lost history after a restart,
a V2 branch attribution error and unsupported cost values. All passed after
correction. Independent reviewers rechecked the fixes. The isolated suite
had 112 Node passes and 266 Python passes with the same file symlink error
and skip. Five manual Chromium cycles measured 4939.14 ms for restoration
and 572.19 ms for a passing repeat. Earlier native receipts were replayed
separately. No new native delivery is inferred from the replay.

## December 12, 2026 | Windows directory containment

At `6822a37` a disposable nested Windows junction let `verify_state.py`
scan outside the chosen source. The new test failed before the correction.
The inventory now rejects a redirected directory before entering it.
Four focused cases passed under the ordinary Windows user, including
the three bad plans now tested independently, source containment,
PDF image containment and preservation of both dashboard files on a
redirected journal. Tests use `tests/directory_link.py` with disposable
targets. The two original file symlink cases remain blocked by Windows
privileges. Directory junctions provide additional coverage only.

## December 12, 2026 | V3 native trial and regression evidence

Start from `ff1e7bd` for the tested source and read the latest
[validation record](VALIDATION.md#v3-dashboard-and-native-regression--december-12-2026).
The live client used `01dc467`. Subsequent presentation fixes were checked
against the unchanged trial evidence. With the watcher off, three ordinary
edits produced three native receipts, no duplicates and six of nine current
browser measurements. The last offline result remains Incomplete. The earlier
V2 combined view retains its miss. Trial trust and services were removed.

The final isolated suites recorded 112 Node passes and 256 Python passes,
zero assertion failures, one inherited Windows symlink error and one skip.
The reviewed repeat was 90.3% faster than restoration. Token savings, live
false-success rejection, unavailable scans and owner acceptance remain open.
No release, branch creation or deployment is authorized by these results.

## December 12, 2026 | Final browser checks

At 320 px the tablet rule made the brand and sample label wrap. The failing
line-count check measured two lines each. The change in `verify_dashboard.css`
limits the rule to tablets. Chromium measured one line each in the new build.
`verify_dashboard.mjs` restores spacing between the history and timing labels.
Added calculator tests for equal dates, retry identity and comparable timing
samples. All ten calculator tests and 112 Node tests passed. The three archive
and example views plus the independent native replay passed Chromium checks
at all three widths. The frozen original native receipt set remains separate.

## December 12, 2026 | Dashboard guidance and replay validation

README, requirements, page verification, runtime guidance and the V3 example
now describe setup, one-command rebuild, filters, counting rules, upgrade and
rollback. A negative check caught a browser version on the simulated miss.
`replay.py` clears inherited timing and browser metadata and keeps the sample
refresh time from preceding newer records. Rebuilt all three views.
Independent totals passed, all 74 per-view file targets opened in Chromium,
and the nine browser exercises reported zero errors. No live trial or
production data is distributed with these examples.

## December 12, 2026 | Review and property labels

Independent review and a failing Chromium test showed the previous eligible
number over a later retry, and a single history for two properties. In
`verify_dashboard.mjs` the inventory now uses Latest review for other runs.
Each property has a timeline with its own value and selected check. Chromium
showed both font-size and color after the fix. All nine training views passed
the browser exercise again. Independent arithmetic confirmed the HTML and
JSON, including 22/28 required artifacts in the archived completed view,
22/37 with the miss and unknown artifact coverage in the fictional example.
The live session was already running on `01dc467`. Its package remains frozen.

## December 12, 2026 | Offline dashboard and training replay

`verify_dashboard.py`, `verify_dashboard.mjs`, `verify_dashboard.css` and
`verify_reports.py` now render the V3 views and V2 evidence filters. The archive
reader in `examples/verify-v3/replay.py` reproduced 3/3 and 3/4 native delivery
and built an isolated 9/10 fictional example. Each of the nine Chromium checks
(three scenarios at 320, 390 and 1280 px) passed after fixing date focus,
missing-result wording, selected page and filtered evidence navigation.
The ledger now records the preceding revision to avoid showing an image from
before a missed edit. The focused regression failed before this change and passed after it.

The isolated run before the last preceding-revision test had 109 Node passes,
255 Python passes, one Windows symlink error and one symlink skip. Further
review of multi-property timelines and the fresh live trial are still underway.
No owner acceptance or release decision is implied.

## December 12, 2026 | V3 journal and evidence projection

`verify.py` preserves distinct source revisions, interrupted edits and individual
reuse timings. `verify_hooks.py` fingerprints dashboard resources. The new
`verify_metrics.py` checks local evidence and sends only dashboard fields to
the shared calculator. `verify_dashboard.py` publishes the paired snapshot and
restores the previous JSON if HTML publication fails.

The regression for a second pending change failed at 1 instead of 2 before the
fix. Repeated aggregation, separate property histories and uncertain legacy
lifecycle also failed before correction. Seven calculator tests and nine
integration cases passed. The archived completed trial yielded 3/3 native
results, 6/9 measured and 1 verified. The V3 views and live trial remain pending.

## December 12, 2026 | V3 baseline and counting rules

At `fa808bb`, five manual Chromium cycles measured medians of 4532.52 ms full,
2042.25 ms one page, 4839.78 ms shared, 4836.57 ms unresolved repeat,
4807.37 ms restoration and 451.74 ms passing repeat. Five local dashboard builds
on synthetic one-page histories took medians of 90.93, 985.34 and 10825.20 ms
at 10, 100 and 1,000 edits. Chromium opening medians were 90, 117 and 559 ms.

`verify_metrics.mjs` and `examples/verify-v3/scenarios.json` establish the
counting rules separately from the UI. Five Node tests passed for the completed
and interrupted V2 arithmetic, ten-edit demonstration, recurrence, unknown rates,
producer attribution and date windows. V3 integration and live checks remain pending.

**V2 verification** — [Live results](VALIDATION.md#native-codex-edit-trial) · [Native trial procedure](docs/V2-CODEX-HANDOFF.md)

## December 12, 2026 | Native automatic verification demonstrated

Local Codex used the `5c60e0a` runtime with three trusted project hooks and the watcher off.
PostToolUse identified the three shared tables and excluded About. Stop issued one fresh
receipt per ordinary edit. Chromium measured three differences at 14 px and three matches
after restoration to 16 px. With the driver stopped, all three 15 px checks stayed Unverified.

The completed trial delivered 3 of 3 results with no duplicates. Including the earlier
coordinator interruption gives 3 of 4. The external coordinator now waits for the editing
thread and turn before closing the session. The reports, image hashes, native timing and
remaining limits are in [VALIDATION.md](VALIDATION.md#native-codex-edit-trial).

The client enforced the opening outcome and accepted an honest Incomplete response.
No live false success claim occurred. Two Windows symlink checks still need a capable host,
and token savings remain unmeasured. Temporary trust was removed. Visual acceptance and any
release remain separate owner decisions.

## Earlier December 12 checkpoint | Chromium and Windows corrections

The [earlier validation record](VALIDATION.md#local-chromium-and-native-preflight--december-12-2026)
continues from `743b5e7` on `develop`. Earlier checkpoints below describe their original environments.

- The fictional example retains the approved 16 px stylesheet. Windows checkout and edit handling now preserve the distinction between served source and approved bytes.
- The capture helper supports an explicitly selected local Chromium build. It checks the measured viewport and no longer passes a matching value when fit is unconfirmed.
- Commands tolerate brief writer contention. PDF reports embed their fonts. Dashboard thumbnails reserve space during keyboard navigation.
- Five manual Chromium cycles covered the three shared tables, an Orders copy edit and repeat behavior. A separate manual driver outage left all three tables Unverified and preserved the requested 15 px edit.
- All 102 Node tests and 65 focused Python tests passed. The full Python run had 238 passes, one error and one skip. Both symlink restrictions reproduced on the original revision.
- The first preflight stopped at project trust. The driver was ready and the watcher inactive. The later native trial above used a fresh installation after authorization.

## Earlier checkpoints

Base commit `d50705c` on `develop`. The owner requested this branch directly.
All examples use fictional data. Owner acceptance remains pending.

## 1. Audit coverage and finding links | Tested

- `skills/web-style-system/scripts/page-audit.mjs` rejects duplicate dimensions and missing links between findings and checks.
- The new `summary` command validates the input before reporting counts. Partial checks remain open. Exclusions appear separately.
- `tests/page_audit.test.mjs` covers duplicate dimensions, multiple roles, different states, missing links and scope totals.
- The 3 new tests failed before the fix. All 25 tests passed after the fix with Node 24.24.0.
- The original full test run passed 91 of 91 Node tests and 127 of 129 Python tests.
- PDF line wrapping split 2 warning phrases during text extraction. The PDF step tracks both failures.

## Rollback

Revert the relevant commit on an approved branch. Revert dependent changes in reverse order.
Keep previously approved style packs, saved decisions and inspection records intact.

## 2. Format-only CSS scope | Tested

- `skills/web-style-system/scripts/worksheet_rules.py` checks the control selector, state, interaction and allowed color properties.
- New stylesheets include only variables used by the selected CSS rules.
- `skills/web-style-system/scripts/stage1.py` uses version 3 build receipts. It checks historical hashes before verifying older CSS.
- `skills/web-style-system/references/phase-one-source-and-visual.md` describes the required color scope.
- `tests/worksheet_rules_test.py` and `tests/legacy_stylesheet_test.py` cover scope limits, extra variables and archived packages.
- The new cases exposed scope and variable errors before the fix. All 57 isolated tests passed after the fix.
- The run covered rule validation, archived stylesheets, Phase 1, evidence, guided review and package handoffs.

### 2a. Action states | Tested

- A second review found enabled actions could target disabled controls.
- `skills/web-style-system/scripts/worksheet_rules.py` rejects conflicting state selectors and ambiguous ARIA attributes.
- `skills/web-style-system/references/phase-one-source-and-visual.md` describes the supported selectors.
- `tests/worksheet_rules_test.py` exposed 31 failing cases across 3 tests before the fix.
- The isolated run passed 42 rule, worksheet evidence and historical stylesheet tests.

## 3. Owner reports and quick start | Tested

- `README.md`, `REQUIREMENTS.md`, `CONTRIBUTING.md`, `docs/README.md`, `docs/BEGINNERS-GUIDE.md` and `docs/AI-COMPATIBILITY.md` explain the 3 entry points, coverage and saved Verify preference.
- `docs/process/01-define.md`, `02-audit.md`, `03-implement.md`, `04-release.md` and `skills/web-style-system/SKILL.md` describe decisions and separate permissions.
- `docs/examples/cedar-studio/owner-review/` adds a README, page-audit.json and 2 unchanged copies of the archived project images.
- `scripts/stage1.py`, `scripts/worksheet_rules.py`, `scripts/render-visual-atlas.py` and `templates/STAGE1-WORKSHEET.json` put the next supported choice before technical details.
- `scripts/page-audit.mjs` and `scripts/render-page-audit-pdf.py` share coverage, saved decision groups, comparison evidence and owner scope.
- Under the skill, `references/page-audit.md`, `references/apply.md`, `templates/GUIDED-DECISION.md` and `templates/START-IMPLEMENTATION.md` explain the evidence, scope and QA rules.
- Updated phase labels in the workflow, audit, design, assistant compatibility, consistency, release, Verify, object, control, table, component and formatting references.
- The start, component and Verify templates use the same phase names. Historical anchors, records and CODEX handoffs remain available.
- `tests/stage1_test.py`, `tests/page_audit.test.mjs` and `tests/page_audit_pdf_test.py` cover the new reports.
- Regression cases caught partial checks counted as reviewed, omitted group scope, unsupported choices and missing image links before corrections.
- Preserved both original warning assertions. Added full-sentence checks and cases that remove a required word.
- The isolated build passed 102 Node tests and 155 Python tests. No tests skipped.
- Inspected all 13 Phase 1 fixture pages and 5 Cedar Studio audit pages. Compared both covers with their earlier versions.
- The Phase 1 fixture uses solid color blocks for geometry. Cedar Studio uses archived images. Neither proves live application coverage.
- Offline HTML checks covered both reports, long headings, long links, Tab and Shift+Tab at 3 widths. Browser styling needs separate confirmation.

## 4 and 5. Guided recovery, QA and local progress | Tested

- `skills/web-style-system/scripts/guided.py` reports the phase, last choice, next action and local counts. It checks current evidence before offering QA.
- `scripts/guided_packages.py` uses the audit counts and verifies archived receipts, source identity and selected consumers.
- `scripts/implementation_evidence.py` separates passed, failed, skipped and blocked tests. No external analytics or service was added.
- `references/guided.md`, `guided-records.md` and `implementation-evidence.md` explain recovery, project QA blockers and withheld deployment questions.
- `tests/guided_test.py`, `guided_packages_test.py`, `guided_journey_test.py` and `implementation_evidence_test.py` cover the changes.
- New failing cases exposed stale evidence, missing consumer checks, resumed choices, unknown test counts and older report compatibility.
- The positive QA fixture now supplies verified counts. The negative cases retain incomplete and stale evidence.
- The archived package tests use fictional records. They check original hashes and reject modified evidence.
- All 32 guided tests passed. The isolated full run then passed 102 Node tests and 167 Python tests.
- Each target project supplies its QA rules. Record any unmet conditions in `qaBlockers`. Eligibility only allows a separate question.

## 6. Integrated evidence | Tested

- `VALIDATION.md` records the isolated regression results, tool versions, comparisons, coverage and limitations.
- Verified all 269 local tests with 0 failures and 0 skips. The changed guides passed 360 relative link checks, including 90 anchors.
- The local secret pattern scan checked candidate files before each commit. The 2 archived images matched the existing Git blob hashes.
- The full pinned PDF toolset and browser CSS checks remain unverified. Both limits appear in the validation record.
- The 4 phases, read-only Verify mode and separate implementation and release decisions remain in effect.
- Built and tested. QA deployment, owner acceptance and production release have not occurred.

## V2. Source inventory and saved design decisions | Tested

Base `012b255` on the approved `develop` branch. All V2 tests use disposable fictional projects.

- `examples/verify-v2/` supplies 3 table pages, 1 independent page, a shared CSS import, a local plan and a fictional approval.
- `skills/web-style-system/scripts/verify_state.py` validates scoped inputs, hashes working files and tracks index changes separately.
- The inventory follows indirect dependencies and records uncertain coverage. The standard lookup reuses guided approvals without editing them.
- `tests/verify_state_test.py` covers shared styles, assets, visible copy, changed approvals, unsupported paths, writer contention and edits.
- The baseline installation saved the preference without a project hook. An ordinary 14 px edit required assistant interpretation.
- The staged-only regression first failed when local bytes reverted. All 8 inventory tests passed after tracking the index.

## V2. Rendered evidence | Tested with protocol simulations

- `skills/web-style-system/scripts/verify_capture.py` uses an explicitly selected local WebDriver and a source-bound test build.
- It checks the rendered context, scroll coverage, approved values, tolerances and image hashes. It refuses private form views.
- `tests/verify_capture_test.py` checks differences, missing evidence, stale records, dimensions, protected views and browser cleanup.
- The first run had no capture module. The next run found a missing path import. All 7 tests passed after correction.
- Synthetic measurements exercise 14 px against 16 px. They provide no live browser certification.

## V2. Completion checks, reports and local dashboard | Tested locally

- The portable command in `skills/web-style-system/scripts/verify.py` reconciles the source inventory before reporting an outcome.
- `verify_hooks.py` manages reversible project hooks. `project-verify.mjs` distinguishes the saved preference from active checks.
- `verify_reports.py` generates Markdown, PDF, conditional correction prompts and an offline dashboard from verification records.
- `verify_state.py` now separates conflicting staged content from normal working edits. An OS lock identifies a running watcher.
- `tests/verify_cli_test.py` exercises opt-outs, recovery, events, interruption, receipts, three-way comparisons and a separate watcher process.
- `tests/verify_state_test.py` caught a Git byte delimiter error. The initial command tests also exposed missing report output.
- Additional failures covered damaged reports, lost unknown dependencies, repeated notifications, missed checks, disabled hooks and stale captures.
- Fixed a missing dashboard count during retesting. All 32 Verify tests and 9 existing preference tests passed.
- The first Codex CLI trial could not start the sandbox. Native hook enforcement and visual acceptance remain unverified.

## V2. Ordinary edits and recovery | Tested with the local watcher

- A separate editing assistant changed the fictional shared header. The active watcher produced 3 receipts for 3 edits.
- The requests used 14 px, restored 16 px, then set 15 px offline. Each run covered Orders, Returns and Shipments.
- About has no import path to the header. The data files and approval stayed separate from the runner.
- Without Chrome or approved captures, all 3 browser outcomes stayed Incomplete. A limited Qt viewer measured 14 px and 16 px separately.
- A long report left the digest on a separate PDF page. The new regression checks 1 page for the offline training report.
- In the skill scripts, `verify_reports.py` keeps review details together. `verify.py` explains missing approvals.
- `verify_hooks.py` honors opt-outs before checking hook registration. `verify_state.py` checks pinned training records.
- `verify_capture.py` rejects wrong control states, reference dimensions, engine versions and malformed measurements.
- `examples/verify-v2/demo.py` serves only the pinned loopback fixture. A separate reference command requires its original 16 px CSS.
- `tests/verify_cli_test.py`, `tests/verify_capture_test.py` and `tests/verify_demo_test.py` cover these regressions and dashboard filters.
- A filter test initially redeclared the same variable. Isolating dashboard scope preserved the assertions. All 40 Verify tests passed.
- Actual loopback GET tests passed. Browser responses in the reference creation test were simulated.

## V2. Dated inspection records and missing assets | Tested locally

- `skills/web-style-system/scripts/verify_reports.py` reads optional dated review records without changing verification results.
- The dashboard checks the PDF, ledger and test evidence digests. Missing or damaged records display unknown values.
- `skills/web-style-system/scripts/verify_state.py` now flags unresolved font and image paths without a relative prefix.
- `tests/verify_demo_test.py` and `tests/verify_state_test.py` reproduced both failures. Both targeted tests passed after correction.
- The PDF count assertion now checks its label as well. The edit counter can have the same numeric value.
- The final disposable watcher replay produced 3 fresh one-page reports for 14, 16 and 15 px. All 3 PDF pages were inspected.

## V2. Narrow image fallback | Tested in the limited viewer

- The standalone comparison overflowed by 78 px at 320 px and 8 px at 390 px in Qt.
- `skills/web-style-system/scripts/verify_reports.py` provides a 280 px fallback image width. Responsive CSS still controls browser sizing.
- `tests/verify_cli_test.py` reproduced the missing fallback before the fix. Its simulated evidence test then passed.
- The exported dashboard passed forward and reverse Tab checks at 320, 390 and 1280 px with normal and extended labels.
- This viewer cannot exercise JavaScript or modern layout. Node tests cover filter behavior separately.

## V2. Installation, validation and rollback | Tested locally

- `README.md`, `REQUIREMENTS.md` and `docs/PAGE-VERIFICATION.md` distinguish saved preferences from active triggers.
- `skills/web-style-system/SKILL.md` and `references/verify.md` direct the assistant to check triggers and current evidence.
- `skills/web-style-system/references/verify-runtime.md` documents installation, opt-outs, diagnostics, input contracts, recovery and removal.
- `examples/verify-v2/README.md` describes the ordinary edit trial and a separate browser procedure.
- `VALIDATION.md` records host limits, baseline and candidate runs, PDF inspection, performance and the supported test results.
- Final isolated regression passed 102 Node and 208 Python tests with 0 skips. The independent upgrade preserved all 5 tracked inputs.
- The local watcher handled all 3 ordinary edits. Live native enforcement, real Chrome comparisons and visual acceptance remain open.
- No release, QA deployment, production deployment, application installation or change to main was authorized or performed.

## Live Codex diagnostics and completion checks | Tested locally

Base `ba63db6` on the existing `develop` branch. Only disposable training copies were used.

- The CLI reported an enabled hook feature. The live app server listed no project hooks and warned about project trust.
- The saved configuration alone said the adapter was ready. No project trust, hook trust or permissions were changed.
- `skills/web-style-system/scripts/verify_hooks.py` now inspects effective hooks through an explicit read-only Codex query.
- `skills/web-style-system/scripts/verify.py` separates configuration, effective registration and completion evidence.
- The verifier preserves turn ownership across background and manual results. A continuation cannot silently clear an incomplete review.
- Pending edits retain all observed dependency paths. A separate session cannot consume another turn's watcher result.
- `tests/verify_host_test.py` covers these cases. Initial results included 4 failures and 4 missing features across 10 checks.
- All 52 focused tests passed after correction. The installed probe reported project trust required and manual mode.
- The sandbox stopped the ordinary Codex turn before instruction loading. No native execution claim follows from the probe.

## Capture consistency | Tested with driver simulations

- `tests/verify_capture_test.py` first reproduced 3 false matches. One response changed after the initial approved measurement.
- `skills/web-style-system/scripts/verify_capture.py` now checks that the measurement remains stable through capture.
- The verifier checks browser version, positive extent, complete scroll offsets and all image dimensions before retaining a comparison.
- Partial evidence cannot become the next review's before image. All 12 capture tests passed after correction.
- These are synthetic browser responses. A live Chromium run remains unverified.

## Local regression and measured performance | Tested

- `skills/web-style-system/references/verify-runtime.md` documents the optional native hook query and receipt status.
- `examples/verify-v2/README.md` separates the native client trial from the background watcher trial.
- `VALIDATION.md` records the real Codex diagnostic, 3 ordinary edits, 5 timing trials per version and remaining browser limits.
- The corrected package passed 102 Node and 221 Python tests. Both suites reported 0 failures and 0 skips.
- The original approval, stylesheet and plan retained their bytes. Visual acceptance remains pending.
- No customer application, global configuration, release, deployment or change to main was part of this follow-up.

## Trusted hook reporting | Tested

Base `67bf21c` on `develop`. All trials used disposable examples.

- The live probe reported all 3 hooks trusted but still asked for trust.
- `skills/web-style-system/scripts/verify.py` separates trusted configuration, edit observation, report generation and completion.
- Disabled preferences remain manual. Pending changes retain their recheck instruction.
- `tests/verify_host_test.py` reproduced 3 failures and 1 missing field. All 14 host tests then passed.
- `skills/web-style-system/references/verify-runtime.md` explains how to interpret both receipt fields.
- No test inferred native execution from trust, a simulated callback or a manual review.

## Disposable native startup check | Tested

- `examples/verify-v2/demo.py` now checks native session startup separately from driver availability.
- `skills/web-style-system/scripts/verify_hooks.py` supports the explicit fixture check. The ordinary probe still lists hooks only.
- `examples/verify-v2/README.md` isolates the native commands from the watcher procedure.
- `tests/verify_demo_test.py` and `tests/verify_host_test.py` first reported 5 errors. All 24 focused tests passed after correction.
- The installed preflight reported 3 trusted hooks, an unavailable sandbox, no ready driver and an inactive watcher.
- It returned exit 2 and created no receipt. The ordinary edit and the Chromium trial remain open.
- Testing also exposed unwanted hook removal after a refused setup with missing local state. The next step tracks this defect.

## Setup recovery | Tested

- A disposable reinstall lacked its previous configuration. The rejected setup deleted all 3 existing hook entries.
- `skills/web-style-system/scripts/verify_hooks.py` now rolls back only files written by the failed attempt.
- It checks current contents before restoring prior bytes. It leaves independent owner edits in place.
- `tests/verify_cli_test.py` reproduced the deletion, changes to unrelated formatting and loss of concurrent edits.
- All 9 setup tests passed after correction. The installed retry refused the same registration with exit 3.
- All 13 checked files stayed byte-identical, including the hook file, owner instructions, approval and plan.
- Restoring the original disposable configuration allowed setup to continue. Codex still reported all 3 trusted commands.

## Native trial and timing evidence | Tested

- `VALIDATION.md` records actual Codex trust, the sandbox error, driver readiness, independent rendering and measured timings.
- `skills/web-style-system/references/verify-runtime.md` describes recovery when existing hooks have lost their project configuration.
- All 102 Node tests and 234 Python tests passed with 0 skips in an isolated copy.
- The native trial had 0 edits and 0 receipts. Five preflight checks reported the same missing prerequisites.
- A separate offline comparison showed changes and exact restorations for 3 tables. Chromium remains unverified.
- All 40 manual timing receipts stayed Incomplete without browser evidence. Automatic verification timing remains unknown.
- Temporary project trust was removed. The original approvals remain unchanged. No QA or production deployment occurred.

## Local Codex handoff | Documentation tested

- `docs/V2-CODEX-HANDOFF.md` records the checkpoint, isolated setup, 3 ordinary edit requests and evidence requirements.
- `STATUS.md` links directly to that procedure. The last runtime validation remains at `af38e2a`.
- The latest trusted preflight on that revision returned exit 2 in 331.27 ms. No edit reached a native turn.
- The sandbox and Chromium driver remained unavailable. Temporary trust was removed.
- The documentation check validated 11 links and exercised the setup commands in another disposable copy.
- An untrusted project correctly stopped at preflight. Diagnosis and removal preserved the original example files.
- Native edit delivery, Chromium rendering, browser timings and owner acceptance remain open.
