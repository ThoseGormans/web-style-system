# Package validation

For the development branch, see [V12 checks and gaps](V12-PROGRESS.md) and [project status](STATUS.md). This record preserves the original test environments, results and limitations. Historical instructions and links describe those runs. GitHub security alerts may require maintainer access.

## V12.2 change comparisons and review order

Use the quick check commands below. Measure a shared difference on three pages, correct one page and recheck just that page. Expect one restored match and two named follow-ups in the dashboard and both private notes. Verify new and continuing differences separately. A cached repeat must not create a new comparison. A changed standard, missing reference or damaged earlier record must never imply a fix.

Confirm a verified contrast issue appears ahead of eight repeated typography groups. Check the priority and next step on the dashboard and in both notes. Keep pauses, approved exceptions and independent review boundaries intact. Repeat the full suites and test an upgrade and rollback in a disposable project.

## V12.1.1 quick checks and session handoff

Check a page while a guided review is saved. Confirm the page check shows new measurements and the guided review returns to the saved step. Test mixed issues, private values, exact units, missing views and current report links. Check the dashboard at 320, 390, 768 and 1,440 pixels with keyboard navigation. An empty project must stay empty.

With the skill scripts and tests on `PYTHONPATH`, run `python -B -m unittest quick_design_test guided_quick_test verify_quick_test` and `node --test tests/quick_dashboard.test.mjs`. Use the [fictional directory](examples/quick-check/README.md) to verify grouping. Check both spacing directions, retained and expired exceptions, stale evidence, blind review, pause and resume, interrupted publication and the two private downloads. Run both complete test suites before release.

## V12 Phase 6 local validation

Use `owner_results_test.py`, `phase5_handoff_test.py`, `independent_pdf_test.py`, and `owner_dashboard.test.mjs` with the existing workflow, installer, Verify and reporting suites. Use disposable synthetic projects and the locally available Chrome channel. Exercise interrupted or stale evidence, the independent gate, actual reply binding, retained receipts, exact testing addresses, preparation and a separately approved instruction change. No hosted destination is needed for these tests.

Compare historical and current outputs at matching viewport, state and scroll. Inspect retained legacy PDFs and the V12 visual comparison PDF. Check that stale observations and simulated outcomes remain precisely labeled. See [Phase 6 results](V12-PROGRESS.md#implementation-6--dashboard-reporting-documentation-and-release) for observed results and environment gaps. The historical release candidate checks below remain separate.

## Release candidate checks

The visual guide and final results candidate passed **1,443 distinct tests** with synthetic data. Test discovery and platform-specific reruns overlap. Count each case once.

| Checks | Passed | Evidence |
| --- | ---: | --- |
| Node.js | 227 | The complete suite includes capture stability and Windows line endings. |
| Python on Windows | 1,212 | The ordinary run needed four supplemental checks. |
| Dedicated Chromium 151 | 1 | A matching browser and driver verified required fields, keyboard focus and paging through preference changes. |
| Python on isolated Linux | 3 | Real symbolic links were rejected for source inventory, review observations and PDF images. Matching regular files were accepted. |

Windows could not create file symbolic links. Two cases failed during setup and one skipped there. The Linux guest ran the same three tests without network access and with no elevated guest privileges in the test process. The ordinary Windows run also skipped the dedicated browser case. The browser rerun passed both cases in its module, one of which had already passed.

After tightening snapshot input checks, all 12 re-rendered Cedar Studio images matched the saved examples byte for byte. The rebuilt guide covered 16 of 16 styles and six full-page comparisons. Its 32-page PDF contained 279 valid internal links.

Local CodeQL checks covered JavaScript, TypeScript and Python. The capture reader now checks one open file before and after a bounded read. The project setup helper handles repeated Windows blank lines without ambiguous matching. Both fixes passed regression tests and their alerts cleared on rescan. Review of the other ten JavaScript alerts found no confirmed defects. They involved restricted dashboard links, fixed test assertions, Markdown handling and an installer that checks file identity.

Gitleaks checked the candidate and Git history. ClamAV scanned the tracked files. Neither reported a detection. The dependency audit found no known vulnerabilities in the ten locked Python packages. These local checks do not establish hosted check status, physical device behavior, screen reader support or owner acceptance.

## Visual Design Standards Guide

Use [the Phase 1 inspection procedure](skills/web-style-system/references/design-guide.md) with disposable synthetic data. Put the skill's scripts directory and tests on PYTHONPATH. Use an installed Chromium channel with the local Playwright module available. Run these alongside the complete suites.

```sh
node --test tests/design-capture.test.mjs
python -B -m unittest design_guide_test design_html_test design_pdf_test guided_packages_test phase3_review_test results_pdf_test phase4_review_test
```

Set WSS_TEST_BROWSER_CHANNEL to the approved installed channel to exercise the worksheet-to-browser build. Confirm that a missing state, unmeasured specimen, stale stylesheet, changed preview or incomplete inspection prevents the corresponding claim or approval. Recheck a pre-guide package without regenerating it. Verify a whole approval and a scoped adjustment. Confirm that Phase 3 requires independent actual captures and Phase 4 labels approved comparisons separately from original images.

The Cedar Studio sample used two fictional layouts, 16 styles and six paired previews. Local Chrome checks covered widths of 320, 390, 768, 1,024, 1,366 and 1,440 pixels, the 28 embedded images, filters, zoom and keyboard navigation. All 32 PDF pages were visually inspected and all 279 internal links resolved. A second build produced identical HTML and PDF files. Horizontal scroll areas show their starting position. Static snapshots cannot verify live application behavior.

The initial guide review passed 225 Node and 1,212 Python tests. The [release candidate checks](#release-candidate-checks) above close the four gaps in that run and include two additional regression tests. The earlier credential pattern check matched an intentional synthetic refusal case in the capture tests.

Regression checks cover approval of the exact package shown, the scope of an adjustment, and refreshing verification after a correction. They also check that missing font measurements do not inflate update counts and partial coverage never rounds up to 100%.

## Four-phase object tracking and Final Results Report

Run the [results checks](docs/FINAL-RESULTS.md#validation) in addition to the existing regression suites. Inspect the one-page overview, complete PDF and dashboard on the same synthetic review. Verify both missing-data and full-evidence cases.

Local Windows validation used disposable fixtures and the fictional Cedar Studio example. Across the suite and targeted reruns, 220 Node tests and 1,188 Python tests passed. Two Python file-link tests could not set up their fixtures because Windows denied symbolic-link creation. Another link test and the dedicated WebDriver case were skipped. These are coverage gaps. Local Chromium checks separately opened both report links at 390 and 1,366 pixels. No deployment was performed.

## V11.4 | Worksheet checks across all 4 phases

[Read the V11.4 test record](docs/V11-4-VALIDATION.md) for the initial corrections, button dimension checks and platform results.
All 1,383 distinct tests passed across Linux and Windows. Chrome 151 passed the inherited controls test.

## V11.3 | Installation, guided reviews and continuing checks

[Read the V11.3 test record](docs/V11-3-VALIDATION.md) for the 10 improvements, regression results and open checks.
Keep live host validation, browser comparisons and owner acceptance separate.

## V11.2 | Shared styles and CSS cleanup

The [V11.2 test record](docs/V11-2-VALIDATION.md) covers work after [1271311](https://github.com/ThoseGormans/web-style-system/commit/1271311a544e34085c18c74a474bded89e0d0ed6) on `develop`.
**1,097 distinct regression tests passed across Linux and Windows.** Windows covered all 5 Linux skips.
Chrome 158 verified 12 comparisons, 60 button cases, 1 correction and an intentional rollback.
Chrome 151 verified the inherited controls on Windows. Style Health passed at 3 widths.

[Chrome comparisons](docs/v11-2/chrome-158/README.md) · [Platform and editor evidence](docs/v11-2/verification.json) · [Style Health](docs/V11-2-KPI.md)

Native Codex delivery remains open. The local sandbox denied `NETLINK_ROUTE`.
The isolated project required trust and lacked a local ChromeDriver.
No native turns ran. The [remaining trial](examples/verify-v2/README.md#prove-native-codex-execution-separately) requires 3 automatic receipts.
David retains visual and usability acceptance. All prior approvals remain unchanged.
The temporary workflow was removed. No merge or deployment occurred.

## V11.1 | Native preflight on b3b08ad

**Open.** This attempt produced 0 native edits and 0 native receipts.
The [earlier embedded browser evidence](docs/v11-1/README.md) remains separate.
No application changes, deployment, branch merge or owner acceptance occurred.

The disposable installation used Codex CLI 0.172.0-alpha.2, Node 24.24.0 and Python 3.12.16.
The loopback training page returned HTTP 200. The project preference was enabled.
Codex confirmed exactly 3 trusted project commands for PostToolUse, Stop and Interrupt.
The installed self-test confirmed the adapter configuration. The native preflight returned exit 2.

| Check | Result |
|---|---|
| Current Chromium via tests/button_browser.py --recheck | Launcher present, executable missing. No rendered output. |
| tests/button_live.py on loopback port 9515 | Driver refused session startup. No repair attempted. |
| Host and watcher | Hooks loaded, watcher inactive |
| Empty editor thread | Sandbox unavailable. The filesystem helper reported NETLINK_ROUTE permission denial. |
| Ready for reference | False |
| Live enforcement | Unverified |

The training page, approval files, stylesheet and plan stayed identical to the original fixture.
Stopped the temporary server and removed the disposable adapter and trust settings.
A fresh hook listing returned 0 hooks.

Focused regression tests passed 17 Node cases and 56 Python cases.
The dedicated Chromium compatibility case was skipped. No test failed.
The Python selection covered verify_host, verify_demo, button_standard, correction_capture, correction_pipeline and preference_compatibility.
Node covered button geometry and the correction dashboard.
These tests do not establish native editor delivery.

### Remaining acceptance work

1. Use a compatible local Codex host with the standard sandbox enabled.
2. Run the [driver checks](#outstanding-driver-validation) against a matching current browser and dedicated driver.
3. Follow the [native procedure](docs/V2-CODEX-HANDOFF.md#2-prepare-a-separate-editing-session) on this feature branch.
4. Require a started editor session, loaded hooks, inactive watcher and ready driver before reference capture.
5. Record each ordinary edit, fresh receipt, screenshot comparison and source digest. Check for duplicates.
6. Keep the button test's direct hook calls separate from real editor delivery. Preserve the earlier results.
7. Request owner acceptance only after both live checks pass.

## V11.1 | Viewports and automatic correction from 44e2af5

[Visual review](docs/v11-1/README.md) · [Rendered observations](docs/v11-1/observations.json)

- Node ran 152 tests successfully. Python ran 805 tests in 3 groups. 801 passed and 4 skipped.
- Three skips require Windows replacement semantics. One requires the dedicated Chromium 151 driver.
- A new failing test reproduced clipping behind an ancestor border. The fixed test and 11 other geometry tests passed.
- Staged whitespace checks and a local added-line secret pattern scan passed. No external scanner claim.

The system Chromium launcher has no executable. An offscreen Qt WebEngine 5.15.2 view used Chromium 83 and software rendering.
The earlier fixed body extended to 328 px in a 320 px viewport. Its arrow displayed a missing glyph.
The responsive fixture now uses a separate arrow span, font fallback and explicit icon spacing.
The Qt adapter measured 320 × 710, 393 × 852 and 768 × 1024 CSS viewports at scale 1.
Reviewed the 3 screenshots. Each contained 12 correct controls and 8 expected defects.
A second run used the test script's frame documents. All 60 measurements matched the direct viewport results.
The ancestor clipping fixture returned false before the fix and true after the fix on the same DOM.

The disposable trial used tests/button_live.py with a temporary Qt capture adapter in place of WebDriver transport.
The adapter executed Verify measurement JavaScript against the actual fixture stylesheet and captured PNGs.
The program invoked PostToolUse and Stop directly. This did not test native editor delivery.
Both isolated trials recorded a verified repair. The first diagnostic reader then misread the plain dashboard JSON as journal data.
The final trial checked the plain JSON, exact restoration, changed pixels, approval digest and dashboard counters.
The final project's 1/1 repair count excludes the earlier project. No editor timing or broad reliability claim.

### Outstanding driver validation

Use a disposable checkout with current Chromium, a matching dedicated local ChromeDriver and the existing Python test environment.
Set WSS_CHROMIUM_BINARY to the absolute executable path. Use the driver's actual loopback port below.

```sh
python -B tests/button_browser.py --recheck
python -B tests/button_live.py http://127.0.0.1:9515
```

The first command verifies 3 frame sizes and their full document extents.
The second starts a temporary loopback fixture and checks a fresh browser correction against the reference.
The dedicated WebDriver route remains untested here. Keep any discrepancy open until reproduced and corrected.

## V11.1 | Button Alignment and Padding

Feature branch from fef318e. Used a local source subset with repository test fixtures and no real application.
The initial comparison lacked several JSON fixtures and checkout metadata. Restored those files from the pinned source.
A simulated DOM lacked Element.matches. Updated the detector and repeated regression tests.

| Check | Result |
|---|---|
| node --test | 151 passed, 0 failed |
| Python unittest discovery, tests/*_test.py | 803 run, 799 passed, 4 skipped, 0 failures or errors |
| Subsequent targeted Python run | 91 passed including 2 additional tests for rendered evidence replay and proposal refusal |
| Rendered synthetic geometry | 20 cases twice, then an identical corrected repeat |
| Staged whitespace and added-line credential pattern scan | Passed. Limited local patterns, no Gitleaks claim |

The targeted run covered stage1_test, button_standard_test, action_group_test, correction_checks_test, correction_metrics_test and verify_metrics_test.
The suites overlap. Do not sum results. Three Windows file replacement cases and the Chromium 151 driver test remain open.

### Render evidence

[Numeric evidence by case](docs/V11-1-BUTTON-EVIDENCE.json) uses Qt WebEngine 5.15.2 with embedded Chromium 83.
A temporary offscreen harness loaded the local HTML and measurement script from tests/button_browser.py.
It read the JSON through the document title. The offscreen viewport reported 0 width.
The fixture specified a 320 CSS pixel body. Results cover internal layout only.
The standalone Chromium launcher lacked its executable. No current WebDriver, phone viewport, screenshot, native editor or owner acceptance claim.

| Case | Initial measurement | Recheck |
|---|---|---|
| Loading icon | Flex gap rendered as 0 px | Inline grid gave 8 px |
| Apply | 16 px declared padding left 15.06 px on the right | 17 px each side gave 16.06 px right clearance |
| 10 other positive controls | Match | Match |
| 8 intentional defects | All flagged | All flagged |

The fixture corrections were explicit CSS edits. They do not count as automatic repair successes.
Tested correction safeguards and KPI logic separately. No live automatic repair was demonstrated.
The initial case uses browser-dependent glyph metrics. Preserve any new findings on other engines.
To repeat on a current Chromium installation, run the following commands separately. Set WSS_CHROMIUM_BINARY if needed.

```sh
python -B tests/button_browser.py
python -B tests/button_browser.py --recheck
```

Both runs enforce positive and negative expectations. Inspect any exit failure and retain the measurements.
Static previews remain internal drafts. Require a rendered check and image inspection before presentation.

## Post-V11 finding 01 | phase completion

On develop from 65e5e29, the combined guided controller, package, journey and Stage 1 suites passed 62/62. The assistant installation suite passed 5/5. Fictional cases exercise held and authorized transitions, partial selections, retained exceptions, deferrals, stop and resume, active work, changed evidence, release eligibility and read-only follow-up after recorded outcomes. A fixture initially changed a manifest after presentation and correctly failed the integrity gate. Binding it before presentation resolved the test without changing the gate.

These are local regression results. The Phase 4 outcome is operator-reported. No real release or live application review was performed. A generated request is never proof of owner consent or delivery.

## V11 control identity and obligations from aab5fda

[Acceptance evidence](docs/V11-MULTI-CATEGORY.md) · [closure recommendation](docs/V11-CLOSURE-ASSESSMENT.md)

**Separate measurements.** Three independent rounds recognized 141/178, 188/215 and 173/179 expected assignments at first use. Only the third exceeded 95%. The multi-category gate now rechecks all three data sets. The legacy discovery and context suites still return zero. The original single-category assessment returns one, preserving its unmet result. Neither the prior scores nor the old evaluator were edited to claim success. The known overlap test also checks the 140 prior assignments with the new model. Earlier initial failures and regression details remain in the linked evidence.

**Integration.** A Chromium 151 rehearsal exercised the approval, edit, restart, stale receipt, disable and rollback paths. One paired recommendation retained two rule IDs and only one comparison. The earlier article and its original artifact remained intact through rollback. Clean review in one scripted run took 3.243 s with discovery 0.012 s. Simulated editor events were tested independently from actual client use. No new metered trial, native trust or platform change. A temporary diagnostic initially had the wrong import path and produced no score. After correction, direct comparison of legacy and grouped checks on the controlled browser matrix yielded 12 Match, 12 Adjust and 10 Unverified, with zero differences. Preserve WinError 10054 server disconnects on the diagnostic run. Host response and safety assertions passed. This is not a general browser reliability or native performance claim.

**Regression.** Restricted hard-link setup blocked three early integration tests. They were included in the ordinary local run. The first full Windows run covered 754 Python cases in 455.760 s, 753 passed, one skip requiring the dedicated browser, Node 139/139. The final run includes the scoped media and CSS corrections. An early shadow test resolved the repository copy instead of the candidate and looked for an inventory in the wrong directory. Its one error and one failure were discarded as evidence for the replacement and repeated against verified paths. No assertion was removed. Nine platform-specific link cases retain the separate Windows and offline Linux evidence below.

**Final regression.** Windows Python ran 757 tests in 381.462 s, 756 passed with one dedicated-driver skip. The separate Chromium compatibility run passed both cases including the skipped test. Node passed 139/139. The final two-project run passed all three checkpoints, with 0.011 s discovery and 3.315 s clean review. The scripted change and restoration produced Adjust receipt 285fc2b435de430497c7aef9698344de and Match receipt faa0048155f74f8b92bfa0f126384583. The final behavior matrix recorded 12 Match, 12 Adjust and 10 expected Unverified results.

**Independent review and fixes.** Fixed missing identity for always-visible panels, repeated id attributes, an upload hint escaping into another container, and whitespace in simple CSS rule lists. A reviewer confirmed all 40 emitted runtime IDs resolved across 38 supported variants. The intermediate known-data check caught a rise in unexpected assignments and one omitted table cell. The scoped checks now retain that cell and preserve the extra-count ceiling. Discovery-only output is never a behavior pass. Unsupported probes and unavailable evidence must stay unverified.

**Visual review.** The standard reference comparisons were unchanged for single-choice examples. The new disclosure pair passed offline Chromium 151.0.7922.34 at 320, 390 and 1280 CSS pixels. Tests checked underlying rule IDs, a single comparison, change/defer keyboard replies, reviewed digest, disabled confirmation, absence of overflow and unexpected network requests. See the labeled v11sheetdual captures outside Git. Phone controls stack and the full exception and audit details take additional space. David accepted the dashboard and approval sheet visuals and usability at 3ad8392. No test credit changed.

**Security.** Gitleaks 8.30.1 cleared the 612-file candidate and 175 commits including merges through aab5fda. ClamAV checked 612/612 without infection. CodeQL 2.27.6 reported no alerts in 196 Python or two Actions files. The JavaScript analysis included the new paired browser harness in 65 files. The six alerts matched the previous dispositions in [native validation](docs/V11-NATIVE.md). pip-audit covered ten documentation and four audio pins without known vulnerabilities. Unpinned transitives were not assessed. The scanner agent verified cleanup. Final production discovery SHA-256 f38388b517c21c5fbd664e89f626a021f34b6fc00b68a9b1c4827cb9d0cd74ac, multi test a404a7c69d84c10bff2a7f8290e07fdfd7bda477bfb8649a808a2422a7280880. Subsequent documentation and the resulting local commit object are outside the scanned export.

## V11 discovery validation from a15f3a5

[First measurements, corrections and disagreements](docs/V11-DISCOVERY-VALIDATION.md) · [acceptance status](docs/V11-ACCEPTANCE.md) · [recommendation](docs/V11-CLOSURE-ASSESSMENT.md)

Five new independent inventories, ten fictional applications. None reached 95% on its first measurement. The final inventory requires 133 correct. First score 97 and corrected 116 out of 140. No new approval, human observation, metered editor turn, hook trust or platform claim. The source parser never grants permission.

### Regression and findings

Initial contextual tests caught three regressions affecting the earlier packing, transit and library sets. A later restricted helper run had three Node access failures. Corrected semantics and ordinary local execution with the existing Node helper passed. First full ordinary Windows run 735 tests in 348.361 s, 734 passed and one driver skip, Node 139/139. The second ordinary suite ran 737 in 492.404 s with 736 passes, one dedicated driver skip, zero failures and Node 139/139. The final stage below supersedes both intermediate sources.

Independent reviewers confirmed and rechecked mistaken inheritance from a search container, CSS precedence over explicit signals, and the required-field safeguard. A further main/aside issue was confirmed. The final landmark guard protects nav, header, footer, main and aside. Retaining native roles changed one historical recheck from 139 to 136 correct. For 1,000 synthetic malformed combinations (seed 110, 24 fragments each) the pre-guard classifier returned only expected keys without exposing the marker. The focused tests cover CSS comments, quoted content, inert scripts, duplicate references, unknown targets and source boundary cases.

The pre-guard browser run passed both compatibility tests, including the dedicated-driver skip. Scripted Chromium onboarding published Adjust 3722c92d7f524ba0843cab3c73b87f03 then Match 5fd0cd4740b74b128abebb8103accf69. The behavior script exited 0 with 12 Adjust and 12 Match. Retain server-side WinError 10054 connection resets. They did not fail assertions. Browser evidence is scoped to authorized examples and does not validate editor delivery in a new project. Nine platform-specific link cases remain separately scoped in the earlier record. Neither link handling nor the UI renderer changed.

### Final warning retention

Final Windows ordinary regression ran 739 tests in 392.967 s. 738 passed, zero failed, one dedicated driver skip (test_inherited_controls) covered by the separate two-case Chromium run. Node passed 139/139. Nine link cases retain the separate platform evidence below. The final staged paths, JSON, Python compilation, closure links and limited secret and machine-path screen were checked locally. Disposable scanner removal was confirmed.

A caller review found a contextual family could suppress the original unknown-control flag. The first fix protected ARIA and custom tag signals. Independent review found the same issue for CSS classes. The corrected code also preserves widget, simulator and visualizer signals. All 1,309 historically flagged combinations in a 3,200-case comparison retained a review warning. The final behavior run exited 0 with 12 Adjust and 12 Match and no WinError 10054 in that log. Both dedicated compatibility tests passed. Simulated onboarding with watcher off produced Adjust 0c43435b87a244489bc6e416cec8dad6 and Match 37b31a3b4ee942b78f1cc047f42dcbb7. No additional account starts or trust changes.

The earlier discovery gate and contextual gate exited 0 on the corrected sample sets. The assessment gate exited 1 because Beacon / Ochre remained at 116/140. This failure is separate from ordinary regression counts.

### Disposable security refresh

Two 603-file exports included the original contextual classifier and the landmark guard respectively. A partial refresh was abandoned before scanning when its digests did not match the later warning fix. A fresh 604-file export included the final warning source, tests and discovery report. Gitleaks and ClamAV also cleared all 604 files. CodeQL Python and Actions repeated with zero alerts on this export. JavaScript remained unchanged. Gitleaks 8.30.1 scanned the export and all 174 reachable commits through a15f3a5 including merges, no leaks reported. ClamAV 1.5.5 daily 28212 found zero infected files. pip-audit 2.10.1 found no known vulnerabilities for the same ten document and four audio pins. No claim about unpinned dependencies. CodeQL 2.27.6 covered 192 Python and two Actions files on both exports with no alerts. All 64 JavaScript files were unchanged between exports. Six JavaScript findings match the prior review in [V11 native validation](docs/V11-NATIVE.md). No new confirmed security issue in that scope. Later documentation and the new commit object are outside those exports.

Final SHA-256 of production file 63272c7f0a29220162996398bb2f5b6edc7178de47a803a025ef24834e3aed67 and test ff1810aa19a03dad4cd2ac5b12f4029a3fee373388091b19d47c83349c1a952f. SHA-256 of intermediate guard source bytes 2ca6251dd434dc7887afe59eeb9f27eeb15168f51b358c7f1727e3af46d5331e, guard test e002c5ecd9ae524c1e5b9f48ad995d1b8403887a70cfa57f38be9ead6c10d95f. The first export used source 66e71f301159e69696854ce7dad263fed68d888fa421d67306146f39f6641420.

## V11 discovery and onboarding follow-up from 664653e

[Closure review](docs/V11-CLOSURE-ASSESSMENT.md) · [independent scores](docs/V11-COVERAGE.md) · [rehearsal protocol](docs/V11-FIRST-USE.md)

Windows Python 3.12 ordinary suite 730 in 365.254 s, 729 passed, zero failures and one driver skip. Dedicated compatibility 2/2 including the skip. Focused 63 with the same skip. Node 139/139. Counts overlap. Nine link cases remain separately scoped below. No link code changed. Chromium 151 behavior exercises returned 12 expected Adjust and 12 Match. A server connection reset appeared in the log without a failed assertion. The scripted onboarding rehearsal produced Adjust f572443580504f24b7c16462990dbdd6 and Match 89995008eaba448c90a2c88f319107a9. Both native onboarding starts used the installed checkpoint before detector and restart guidance changes.

Separate acceptance gate exited 1. First-run family classification 36/70 and 44/84. Regression scores 67/70 and 77/84. Preserve all previous misses. Staged additions passed a limited secret and machine-path pattern check. Five markup probes returned only expected inventory keys without leaking marker text. No current full scanner claim. Previous disposable tools were removed and their earlier results below apply only to the specified snapshots. No dependency change. The new parser processes hints locally and returns tag, family and occurrence rather than source text. This does not prove runtime behavior or grant permission.

## V11 follow-up from 738b7d7

See [native trials and scan coverage](docs/V11-NATIVE.md), [acceptance boundaries](docs/V11-ACCEPTANCE.md) and [192 additional timing pairs](docs/V11-FOLLOWUP-PERFORMANCE.md). All six authorized starts were used. Windows junctions passed seven cases and offline Linux file links passed two with matched controls. Direct speech and native mobile validation remain deferred.

The initial feedback regression exposed a missing behavior breakdown beside successful style counts. Separate labels now include mandatory and advisory adjustments and unknown coverage. Both targeted feedback tests passed including packed path and malformed-count cases. Chromium satisfied all 35 behavior harness expectations including two new second-row defects, with two logged connection resets. The scale rerun met 26/32 group ceilings with other local work active. Relative, editor latency and equivalent token targets remain open. No functional closure claim.

Final Windows ordinary regression ran 725 cases in 434.357 seconds. 724 passed, none failed and the one dedicated-driver case skipped in discovery. The explicit compatibility run with Chromium 151 passed both tests including that skip. The second feedback guard test was added after full discovery and passed in the two-test focused run. Node passed 139/139. Nine link cases were assessed separately as above. Counts overlap.

Installing the 138-file package into a new temporary folder took 0.212 s with preinstalled dependencies. The helper help command took 0.277 s. The installed entry phrase and preference helper bytes were checked. This does not establish natural-language invocation, first dependency installation, user comprehension or new trust. See [observation protocol](docs/V11-FIRST-USE.md).

The 588-file follow-up candidate was scanned with Gitleaks and ClamAV, with no leaks reported or infections found. CodeQL rechecked all six changed Python files within 186 Python files. Unchanged JavaScript findings, exclusions and pinned dependency scope are in [V11 native validation](docs/V11-NATIVE.md). No hosted validation or publication.

## V11 regression and limits

Windows ordinary suite initially ran 701 with nine failures and eight errors during edits and Git environment issues. All 17 passed isolated. A stable 709-case run had 704 passes and five Git setup errors. All five passed separately. The subsequent 719-case run put these five first before environment-patching cases, preserving the empty helper setting. 718 passed and one driver-only test skipped in 386.338 s. Nine link-dependent cases separately excluded pending junction/Linux authorization. The run began after navigation isolation and overlapped final header and decision-label fixes. The follow-up V11 discovery run covered the latest files including additions, 55 passed and one skipped of 56. The skipped browser test passed in the separate two-case Chromium compatibility run. Node 139/139. Counts overlap and are not additive.

See [the acceptance register](docs/V11-ACCEPTANCE.md) for original failures, corrections, retained limitations, controlled Chromium, response metadata, approval races, rollback and failed performance gates. No native V11 sessions, novice study, external security tooling or real application access. Local pattern checks do not constitute independent scanner clearance.

## V11 working integration

Chromium 151 exercise tests/preference_journey_browser.py used one clean discovery plan and two isolated inherited heading approvals. Opposite rules detected both violations despite matching CSS. Modified report bytes with preserved timestamps refused. Rollback preserved the original artifact, required new evidence and passed. Unknown routes, HTTP 503 and opt-out were rechecked on both projects. Simulated approvals and manual driver only. Flow and runtime tests passed 6 and 5 cases. Added tests for removed pages, changed scope, deferred choices, shared impacts, renamed routes, mixed failures and gaps. Compatibility checks independently preserved labels, focus, paging, permissions and a historical four-Unverified V10 report. Full regression reconciliation follows separately.

## V11 decision and owner-view checks

19 store tests plus two independent publication cases. Competing confirmations produced one valid version. Simulated cuts at each of three writes exposed only complete versions. Rollback without images was refused, then succeeded with the saved comparisons. Seven view tests and Chromium fictional pairs at 320, 390 and 1280 px. Fixed a hidden mobile Defer action and retested. The proposal is reconstructed. Differences include larger controls and a separate authority warning. The lifecycle exercise covered 30 combinations. No human usability or speech credit.

## V11 disclosure measurements

Chromium 151 fictional browser harness recorded 29 sessions and 116 classifications, including eight negative controls. Separate routed harness passed 15/15. Two socket resets before request parsing during teardown were observed. No general website, speech or native hook claim. Focused Python discovery passed 42 tests including the interaction and boundary checks.

## V11 discovery

preference_discovery.py scans inert source within an authorized plan. The packing inventory initially missed a tab (31/32), and the independent transit fragments missed five instances (43/48). Existing expectations retained. The corrected classifications passed the unchanged inventory and holdout tests including the 95% floor. No unknown counted as verified behavior. Tests under tests/preference_*test.py. No application data in Git.

## V10 functional closure record

David accepted the [V10 assessment](docs/V10-CLOSURE-ASSESSMENT.md) at fd5522e9a68099b4579b87efe6c013be386b489a. This documentation-only decision preserves the original test runs, failures, retries, security findings and platform limits below. No new runtime pass is claimed. The 10% relative lookup budget, native median below 20 seconds and independently verified 60% token reduction remain open. See the [acceptance matrix](docs/V10-ACCEPTANCE.md#formal-functional-closure).

## V10 closure evidence at 148d246

Final isolated comparison after regression jobs finished, v10-scale-4.log and v10history4.log. See [all groups and prior attempts](docs/V10-SCALE.md). Recalculated all medians from six samples each. Six of twelve groups met the relative threshold. The five-receipt diagnostic measured +11.46%, unchanged inventory. The [acceptance matrix](docs/V10-ACCEPTANCE.md) records separate native and integration evidence. No updated lookup code ran inside a metered editor session.

## V10 final policy confirmation and regression

enterprise_policy.py retains validated bytes for a single projection. enterprise.py repeats guarded byte and scope checks before returning. tests/enterprise_integration_test.py replaces policy bytes mid-read and restores size and timestamp. The first standalone candidate lacked its examples folder and errored on all ten setups. Restoring the fixture tree gave ten passes. Final focused enterprise discovery passed 33/33.

Full current discovery with python -B -m unittest discover -s tests -p "*_test.py" split by platform. The ordinary 667 ran in 398.622 seconds. 662 passed with five temporary Git errors in verify_cli_test, verify_demo_test and verify_state_test. Windows dropped the empty GIT_CONFIG_VALUE_0. The identical five names matched the isolated 38/38 rerun including the 33 enterprise tests, preserving the original empty credential helper value in the child only. Nine unchanged link cases were exercised separately at 5019d80. Thus 676 distinct passes across runs with no single clean Windows run. Node 139/139. Private logs v10ordinary2, v10GitRetry and v10node2. The new policy test accounts for the increase from 675.

Fresh enterprise_browser.py and enterprise_dashboard_browser.cjs exercised three fictional applications, stale evidence, isolation, scoped export, six image comparisons, keyboard navigation, eight controls, hostile text and enlarged text at 320, 390 and 1280 CSS pixels. Chromium 151.0.7922.34 passed all three widths. See v10closure.log and v10pairs. Separate V9 and V10 fresh card baselines with three sessions passed 64/64 each (cards16-control9 and cards16-current10). Earlier failure preserved. No V9 browser script changed. Source syntax and local Markdown targets checked. Timing logs v10actual50, v10-scale-3 and v10history3 separate policy-only and end-to-end observations.

## V10 final security and independent review

Local Gitleaks 8.30.1 on the original 543-file export and all 162 commits including merges, then 543 files with the three updated Python files and 163 commits, reported no leaks. The initial merge-only command scanned zero and was excluded. Separate staged checks precede commits. ClamAV 1.5.5 daily 28212 scanned 543 files in each source export, zero infected. pip-audit 2.10.1 found no known vulnerability in the audited pinned documentation and audio sets. No global package or deployed service assessment.

CodeQL 2.27.6 security-extended local review covered 158 Python, 58 JavaScript/TypeScript and two Actions files, with Python and Actions repeated for the updated sources. The initial sandboxed JS extraction failed and the ordinary local run succeeded. No Python or Actions alerts. All six JS alerts match unchanged V9 locations. In tests/list_metrics.test.mjs line 42 and tests/catalog-preview.test.mjs lines 59 and 99 the flagged expressions are negative test assertions. In verify_dashboard.mjs lines 51, 397 and 436 the generated local report and image names are constrained upstream. Retain invalid URL, name and ID regressions. No confirmed new vulnerability in this scope. Managed GitHub setup unchanged and excludes fork pull requests. Private scan records in scanv10.

An independent read-only review checked both policy reads, ownership, callers, scope comparison and mutation testing. No confirmed findings in the three changed files. Manual security review and focused tests cover synthetic authority, changed evidence, stale consent and scoped exports. No real identity provider or hosted test.

## V10 actual delivery and recovery

See [per-turn outcomes](docs/V10-NATIVE.md) and the updated [acceptance matrix](docs/V10-ACCEPTANCE.md). Tested the runtime from 5019d80. The initial Harbor observer failed its strict command assertion on a declined request after automatic repair. No manual verification ran. A separately observed clean repeat and the three Papertrail cases passed. Across four completed edits the primary receipt count was four. The interruption retained pending state with zero receipts. Confirmed zero active hooks, verify mode, adapter removal and six unchanged primary files after testing.

## V10 link and Node reruns at 5019d80

Repeated node --test under ordinary Windows permissions, 139 passed, zero failed or skipped. The seven directory junction cases passed. File links still gave one Windows privilege error (1314) and one skip. Both unchanged file-link tests and both controls passed under offline Alpine Linux 6.18.67, Python 3.12.16, UID 65534, zero capabilities. The primary package index had advanced. A matching signed mirror passed the original version and signature checks. The guest exited zero and the disposable VM and downloads were removed. Private evidence in v10node2.log, v10links.txt and linux10/guest.log. With the earlier 666 distinct Python passes this covers all 675 across runs and platforms. No Windows file-symlink pass inferred.

## V10 consolidated local validation

On the approved Windows toolchain, node --test passed 139/139. Python discovery uses tests and *_test.py. The ordinary batch ran 662 in 389.541 seconds during development. Five temporary Git tests errored because their inherited empty Git configuration value was missing. All five passed with the original empty value preserved in the child, alongside 31 V10 tests. The final focused suite passed 32/32 in 10.171 seconds including known stale coverage. Across runs 666 distinct tests passed of 675. Nine separately exercised link tests reported two setup failures, six errors and one skip. No single complete clean suite is claimed.

Reproduction and actual outcomes are in [the matrix](docs/V10-ACCEPTANCE.md). Private evidence includes v10ordinary.log, v10-links.log, gitV10.log, v10focused32.log, v10-node.log, v10full.log, v10reconcile.log, v10accept, v10Visual13Serial.log, v10legacyUI, preflight10.log, v10-scale-1.log and v10-scale-2.log. The final same-installation comparison is in v10history-same-install.log. The initial wrong helper filename and subsequent incomparable archive were not counted as successful measurements. A separate Python audit hook rejected process and network starts during actual folder lookup and snapshot, with 197 files unchanged at that observation.

Local staged secret and path checks, syntax, historical indicators, Markdown targets and execution sink inspection ran. A fabricated home path was flagged before a commit and replaced with a clearly fictional root, retaining the redaction check. Existing six historical indicators were reviewed previously as test assertions. Independent scanners require separate authorization. No trust, account turns or privilege changes. Inactive adapters removed. Automatic approval review rejected deleting the dry-check fixtures, first failed fixture and V9 archive due to evidence preservation. They remain private outside Git.

## V10 coverage regression

The stale fixture returned an unknown denominator before the correction. The new test requires all three known gaps with zero fresh credit and separately asserts Unknown for unavailable scope. All 32 focused tests passed, then the integrated three-application report gave 6/9 coverage, 3/6 raw conformance and three independent gaps. Chromium passed at 320, 390 and 1280 with the updated expectations. Earlier timing samples retain their own version and do not measure this change.

## V10 action priority

An assertion on the integrated application screen failed because the action came after long technical IDs. Reordered the information and required the action and affected pages before the full revision. Rebuilt the same local report. Chromium 151 passed 320, 390 and 1280 CSS pixels, with keyboard and enlarged-text checks. This is a reconstructed wireframe comparison, not owner approval.

## V10 integration

31 V10 tests passed across the focused suite after correcting journal and snapshot filename collision, stale publication, export selector ambiguity, invented review outcomes, missed shared-source grouping, renewal counting and stale derived data. Each was reproduced before correction. The no-trust preflight observed three exact inactive-project commands for Harbor and Papertrail, watcher off and host requiring trust. No editor delivery evidence. Chromium 151 measured three matches, three blocked checks and three gaps. The V10 browser harness reconciled the scoped bundle, HTML, source inventory and independent expected outcomes. First sandbox setup refused access, then ordinary Windows permissions succeeded. 468 development timings include the initial batch and follow-up. Later reporting changes did not earn additional performance credit.

## V10 dashboard validation

Chromium 151.0.7922.34, offline, at 320, 390 and 1280 CSS pixels. Initial focus theft and unclear evidence freshness were caught and fixed. The dashboard harness checked eight selectors, keyboard focus, enlarged text, escaped input and no external requests. The integrated fictional review checked six actual comparison pairs per width, identity, UTC, revision, 22 KPI groups and summary links. No speech or native platform credit.

## V10 outcome tests

From tests run python -B -m unittest enterprise_evaluation_test. Nine groups passed. Forty-six selected legacy typography, list and required-field regression checks passed separately. No native or speech credit.

## V10 policy checks

From tests run python -B -m unittest enterprise_policy_test. Eight groups passed. Three initially failing controls for mixed bindings, changed checkout and dependency withdrawal before activation now pass. No implicit source, correction or publication access.

## V10 baseline

An isolated archive of 519 V9 files was checked against its Git archive. Run python -B -m unittest discover -s tests -p enterprise_baseline_test.py. One test passed on Windows across Harbor web and iOS, Papertrail web and Android and Cedar web. No source or approval write on refresh. Both offline reads preserved file hashes and modification times and gave no fresh credit. This baseline alone does not prove enable or disable.

## V9 owner acceptance

David accepted the scoped results at f830fb86af7adf32b8d29f3b2f723ea9c8bb3ab9 and formally closed V9. The [acceptance matrix](docs/V9-ACCEPTANCE.md#formal-functional-closure) records the decision and open requirements. This documentation-only update adds no test credit. Results below retain their original checkpoints, exclusions, failures and reruns.

## V9 authorized validation on 4f82a98

Four scoped native starts with Chromium 151 and inactive watchers. Three completed changes, zero misses, zero duplicate receipts, one automatic repair, one preview and one separate interruption followed by successful recovery. Both trust scopes removed. See [procedure and measured results](docs/V9-NATIVE.md). The helper initially loaded the wrong verifier and later rejected the expected incomplete baseline. Both stopped before account use. A cleanup helper import was corrected and removal verified.

All nine remaining OS link cases passed across Windows and offline Linux. The distinct Python inventory now totals 643 including the additional rollback case across checkpoints. Earlier Node 139/139. Focused 21/21 and three Chromium widths rechecked for the restored pin. Four disposable scanners completed, six inherited JavaScript alerts reviewed with no confirmed reachable issue. See [findings and exclusions](docs/V9-ACCEPTANCE.md). No publication.

## V9 retained version checks

Shared standards, portfolio and isolation modules passed 21/21 with ordinary user permissions after two sandbox setup errors. The new sequence checks deferral of v3 with v2 active, adoption, restoration of v2 and a second rollback to the original baseline. Windows directory links passed 7/7. One file-link setup error and one skip require separate Linux evidence.

## V9 regression summary

Run node --test and discover *_test.py under tests with the approved Python environment and Chromium 151. Node passed 139/139. The stable Python batch ran 632 in 385.985 s with five Git environment errors. All five passed with empty inherited Git configuration preserved in the child. The focused rerun passed 17/17 including the additional same-day decision case. Total distinct passes across runs 633/642. Seven directory and two file link cases still require authorized validation. Earlier failures and setup limits are retained in the [matrix](docs/V9-ACCEPTANCE.md).

Local checks included staged secret indicators, historical pattern review, syntax, dashboard filter and evidence comparisons, private file isolation and timestamp-preserving tampering. No independent scanner pass or live client delivery is claimed. See [scale measurements](docs/V9-SCALE.md) for matched budgets and exclusions.

## V9 dashboard, timing and recovery

Eight portfolio cases passed. Reproduced the stale native label and missing combined freshness option before fixing both. Final headless browser checks at 320, 390 and 1280 CSS px passed on the regenerated portfolio. Three identities, nine design comparisons, four finding links, five filters, scoped freshness, keyboard focus, anchored measures and no page errors at each width. Measured summary data and retained interrupted-cache timing appear in the [performance report](docs/V9-SCALE.md). Earlier layout, startup and assertion failures remain part of the local test history.

## V9 isolated verification and lookup

Two independent fixture batches each completed 27 Chromium 151 sessions, peak three, all closed with no driver lifecycle errors. Rebuilt after the source-race fix. The simulated Stop in Harbor corrected three consumers. Papertrail reported three Adjust views in preview without modifying its CSS. Exactly one new primary receipt per changed simulated turn. Initial restricted setup failures retained. No native credit.

The second inventory audit compared 189 file hashes and times across five opens and the project checks. All three equal-length timestamp-preserving image substitutions invalidated only the affected application. Both focused isolation tests passed after reproducing and fixing the race. Six snapshot tests passed including interruption, unknown association and inconsistent data with recomputed wrapper. Directory alias test now passes the intended path to registration. Real link validation still pending.

## V9 shared rule validation

11/11 shared tests passed. Verified independent adoption, deferral, rejection, scoped exceptions, source races, rollback and subsequent upgrade. Controlled replay reduced four candidate pages to one proven consumer while changed source dependencies remained included. Unknown digests and changed engine retained full scope. Two cases cover local 16/18 px designs and independent behavior and list preferences. These checks grant no CSS or markup permission.

## V9 registry checks

13 ordinary cases passed in portfolio_registry_test.py, including malformed manifests, copied history, switched roots, changed revisions, worktrees, interruption and unregister preservation. The remaining real directory alias case hit sandbox WinError 5 before its assertion. No alias pass claimed. Recheck with authorized junction or offline Linux support. Shared-rule and live editor evidence separate.

## V9 fictional inventory

Run examples/verify-v9/prepare.py with a new temporary directory name. Validated all three generated plans and standalone standards with verify_state.read_plan and standard. Four pages each and no source inventory gaps in snapshot. No native evidence or project grants created.

## V8 functional closure at f7321f0

David accepted the [documented limitations](docs/V8-CLOSURE-ASSESSMENT.md). This documentation-only decision adds no test passes. Coverage remains 10/31 platform checks and 0/3 complete shared tasks. All failures, thresholds and deferrals remain recorded.

## V8 final local validation package after 24757cf

[Final regression, security review and KPI reconciliation](docs/V8-ACCEPTANCE.md) · [owner decision](docs/V8-CLOSURE-ASSESSMENT.md) · [performance limits](docs/V8-PERFORMANCE.md). Node 139/139. Windows 597 passed, seven errors, one skip initially. Focused reruns bring distinct Windows passes to 603/605. Both remaining link tests passed on Linux. The original correction restart error remains recorded despite four subsequent passes. No clean single Windows run claimed. Real Chromium web evidence and controlled synthetic checks do not grant mobile runtime credit.

## Driver response regression after 7cbcdf1

The new negative tests exposed ambiguous HTTP 200 bodies and incomplete reads. All 27 capture tests passed after correction. Independent wire checks rejected 28 malformed inputs and accepted eight valid controls with redacted errors and connection cleanup. An unprivileged offline Linux guest passed those 27 capture tests, seven report bundle tests and both file-link cases plus two controls.

Three fresh driver jobs each ran three concurrent fictional Chromium 151 captures. Exact screenshot digest and server start/end route checks passed. Each driver log showed three sessions started and closed, peak three, zero errors, slow starts, slow quits or outstanding sessions. The cleanup harness waited for every pinned handle and zero job members within the original deadline. Removed the three diagnostic logs and temporary host output after summarizing. Retained lifecycleClose7c.json locally. The original endpoint remains quarantined.

Fresh Python CodeQL and final-file ClamAV and Gitleaks checks found no new issues. No evidence attributes earlier browser cancellations to malformed responses.

## V8 process and navigation diagnostics after 7d7cde1

See [performance evidence](docs/V8-PERFORMANCE.md). Retained both mixed event ledgers, incomplete exits and the first endpoint quarantine. Verified both correction policies returned to verify mode. Removed and checked absence of 58 temporary trace files. WPR remained inactive. No kernel evidence collected.

Passed 4 lifecycle, 25 capture, 32 platform, 4 offline iOS exporter and 6 Node dashboard checks. No native mobile execution. Compared the prior scanner inventory with the checkpoint. Nine Python file SHA-256 values matched and only four documentation paths differed otherwise. This is a provenance recheck. No new full-suite, external scanner or independent human review result. Disposable supervisor changes are outside the package.

## V8 supervisor assessment after cce8607

[Supervisor observations](docs/V8-PERFORMANCE.md) and [closure assessment](docs/V8-CLOSURE-ASSESSMENT.md). Supplemental mixed run 37 OK, one failed correction, one abort. Retained ordinary events and policy restoration evidence. Removed all 14 temporary process and driver log files and checked absence. No kernel recording started.

Focused regression passed 4 lifecycle, 25 capture, 32 V8 platform, 4 offline iOS exporter and 6 Node dashboard checks. No native platform execution, new page changes or release. No separate human review, full scanner rerun or full-suite acceptance claimed. The Windows-only test prototype remains outside the package.

## V8 Windows ownership trials after af6ce70

[Performance notes](docs/V8-PERFORMANCE.md) separate the original lifecycle from the two instrumented variants. Across their event ledgers 67 OK, three failed reviews and three abort markers. Failure records retained. The verification policy returned to verify in every interrupted workload. No new performance acceptance. A separate stress check with 24 blocked in-flight admission probes and 16 fresh-driver jobs supports local diagnostics only.

Focused checks passed 4 driver lifecycle, 25 capture, 32 V8 platform and 6 Node dashboard tests. The package and pages are unchanged. No new full-suite run, independent external review, kernel trace, platform acceptance or full scanner rerun claimed. All 76 identified temporary diagnostic files were removed and their absence checked. No new trust or metered starts.

## V8 navigation and shutdown diagnostics after 2962ba9

See [driver and document correlation](docs/V8-PERFORMANCE.md). Two synthetic series passed 180 and 48 captures. Mixed run stopped at event 188 including its abort. Verified recovery to verification-only mode and no remaining sampled driver-tree processes. Temporary traces removed. No package or page changes. Full package regression and scanners were not repeated for this documentation-only change. The local harness cleanup variant has five simulation checks only.

## V8 deferred imports after 9337a9c

* Windows passed 139/139 Node and 601/603 Python tests including 38 focused checks. Inventory symlink creation failed with WinError 1314 and the PDF link test skipped. Offline unprivileged Linux passed 33/33 including both link cases, seven bundle and 24 simulated capture tests. Both controls passed. All nine changed Python files matched among 92 guest inputs. No privilege changes.
* Independent review checked deferred loading, reexports, capture mocking and loopback restrictions. No confirmed defect. External tests replacing verify.browser wholesale or patching verify_capture.chromium_binary for session_limit should patch verify_state.chromium_binary where the helper now resolves it.
* Before documentation edits, 492 files matched the scanned snapshot. Gitleaks 8.30.1 found no leaks in the export or 132 commits. ClamAV 1.5.5 found zero infected files. Strict pip-audit 2.10.1 found no known vulnerabilities in ten documentation and four audio pins. Unpinned audio transitives excluded. CodeQL 2.27.6 analyzed 127 Python, two Actions and 54 JS/TS files. Zero Python or Actions alerts and six unchanged JS/TS alerts by rule, file and line. Disposable tools removed.
* v8Cold933Run independently checked 25 receipts, 255 bundled members, 280 exported files, 15 eligible entries and 30 rows. Chromium 151 Findings loaded 130/130 images at each of 1280, 390 and 320 px. No visual changes or new acceptance claimed.

## V8 production storage after 311a0f4

See [report storage](docs/V8-REPORT-STORAGE.md) for the format, compatible export and interruption handling. No migration of existing receipts. New readers independently validate every historical run against its own format. No change to the approved workload, source fingerprint enforcement, browser deadlines, session cap or token accounting.

* Focused Windows checks on v8PackC 10/10. Includes multi-chunk, legacy export and mixed plan transitions, original/before comparisons, reuse, same-length and restored-time mutations, recomputed outer hashes, extra and truncated bytes, unknown formats, unsafe and ambiguous names, unexpected files, shadow files, stale previews, interrupted publication and retry. Independent review identified incomplete inventory checks, export equality, ledger link and correction projection issues before the final run. The writer now derives declared outputs from report facts. The reader compares exact bytes and verifies the complete export inventory before showing its links.
* Windows Node 139/139. Python 601/603. The unchanged inventory link case encountered WinError 1314 and the PDF link case skipped. No privilege changes. Offline Linux 6.18.67, Python 3.12.16, UID 65534, no capabilities. Both unchanged link tests and both controls passed. Seven bundle tests passed as well. All seven changed files matched in the 91 guest inputs. These results do not erase the Windows exceptions.
* Pre-documentation scans of the 491-file corrected export. Gitleaks 8.30.1 clean on the export and 131 commits. ClamAV 1.5.5 found no infected files. pip-audit 2.10.1 reported no known vulnerabilities among ten documentation and four direct audio pins. Unpinned audio transitives excluded. CodeQL 2.27.6 Python 127/127 without alerts. JavaScript/TypeScript 54/54 and Actions 2/2. Same six reviewed JavaScript alerts including the existing constrained dashboard paths and test assertions. Rechecked file hashes after scanning and removed disposable tools.
* Local evidence folders v8PackSuite, linuxPackC, scanpc311, v8PackARun and v8PackCRun. Browser and timing evidence is summarized in [V8 performance](docs/V8-PERFORMANCE.md). Browser exercises use fictional pages. They cannot verify native mobile behavior or confer owner acceptance.

## V8 standalone report compatibility after 2cb691e

Two disposable histories, 50 reconstructed reports and 440 PNGs. Existing artifact validation refused all 50 incomplete folders and accepted all 50 complete folders with byte-identical inventories. The initial page-only inventory omitted V5 artifacts. The final check included both sources. See the independent report bundle experiment in docs/V8-PERFORMANCE.md. No production change or acceptance credit.

## V8 diagnostic after 4476ae0

* Node 139/139. Targeted Python 107/107 across driver lifecycle, session coordination, capture, local results, governance lookup and V7 review. No full Python suite or new Linux run for this standalone log utility. Restored the generated example line endings against the original file hashes.
* Independently verified nine driver summaries, 192 image digests and 384 route events. Fixed a new diagnostic bug treating truncated shutdown errors as success. Added malformed response and missing newline cases. A separate simulated acknowledgement loss blocked all three later attempts before new HTTP commands. No watcher, application change or production hook modification.
* Pre-documentation scan of 4476ae0 and both new Python files. Gitleaks 8.30.1 clean on 489 files and 129 existing commits. ClamAV 1.5.5 zero infected. pip-audit 2.10.1 no known vulnerabilities in 14 pins, unpinned audio transitives excluded. CodeQL 2.27.6 extended Python 125/125 with zero alerts, JS/TS 54/54 with six previously reviewed unchanged alerts, Actions 2/2. No new confirmed security issue in scope.
* Local evidence under scanc447, v8PhasesGuard447, v8PhasesStable447, v8PhasesLost447, audit447.log, graph447 logs, cas447, parallel447 and folder447 histories, token447.log, related447.log, history447.log and node447.log. Performance details and limitations in docs/V8-PERFORMANCE.md.

## V8 browser comparison after 0c8bd1f

Fictional loopback only. See docs/V8-PERFORMANCE.md. Initial comparison 120/120 matching images and routes. Separate shutdown coordination 96/96. Two startup coordination attempts stopped on blank control URLs (16/18 captures matched). Reversed comparison stopped with three successful captures, nine cleanup failures and three interrupted sessions. All 15 driver Quit commands eventually returned. No retries credited. History diagnostic 64 verified reads. No product code, acceptance test or baseline change. Prior suite and scanner results remain historical. Local logs pair159, joint159, start159, start159B, reverse159, corresponding v8Phases directories and matched159 logs remain outside Git.

## V8 startup validation after b952d18

* Corrected export, Windows Node 139/139. Python 587/589 passed. InventoryTest.test_invalid_input_and_links hit WinError 1314 and the PDF link test skipped. Both unchanged tests and controls passed in the offline Linux guest as UID 65534 with no capabilities. Matched 89 inputs including the four changed files. Linux results do not override Windows outcomes.
* Initial sandbox V7 run had three failures with Node unavailable. All 28 passed with Node available and are included in full coverage. Independent review caught missing module exports and an encoding change before final testing. Confirmed original helper identity, restored separator and retained offline import guard.
* Gitleaks 8.30.1 found no leaks in 487 exported files or 127 commits. ClamAV 1.5.5 found no infected files. pip-audit 2.10.1 reported no known issues in 14 pins. Unpinned audio transitives excluded. CodeQL 2.27.6 extended covered Python 123/123 and JavaScript 54/54, Actions 2/2. Zero Python alerts. Same six reviewed JavaScript alerts as before, three test assertions and three constrained dashboard paths. Scans covered the code export before this documentation update. Disposable tools removed.
* Local evidence directories linuxB95, scanb952, v8B95Suite, v8B95Bench (aborted) and v8B95FinalBench (complete). Additional diagnostics in b95finalimports, b95installed.log, b95phase.log and b95context.log. No native trust or settings changes.

## V8 compatibility and history integrity after e5dc383 · December 14, 2026

### Scope and denominators

K02 in the retained controlled audit is 10/31 required platform checks (32.3%). K03 is 0/3 shared tasks complete. These are coverage measures, not a weighted estimate of work remaining. In section 09 of the V8 specification, all 15 cases A–O now have local exercises. A–G use the web portions, H–M use synthetic reader controls and N–O exercise compatibility and repeat behavior. This local 15/15 excludes the four open performance and reliability targets. It grants no native platform or owner acceptance. Including those four as separate checks gives 15/19 independently exercised or passed (78.9%) if each local case and each target is counted once.

### Disable, restore and rollback

New disposable manual run with watcher inactive. Installed the V7 package and a separate extension exported from e5dc383. Ran V7, V8 enabled, V8 disabled, V8 restored and V7 rollback. Verified original receipt hashes and style inventory at each transition. Receipt totals were 3, 6, 9, then 12 after supplemental checks, 15 and 18. The extension added no platform projection while disabled. Checked guidance, dashboard, lookup, unchanged reuse and retained IDs. All 60 independent Chromium sessions completed their five stages. Median quit 145 ms, range 107–367 ms.

With V8 disabled, the approved fictional shared stylesheet correction restored all three matches. Eligible, attempted and verified counts were one each. Switching to verification only preserved the same three defects without modifying the file. The disabled verification preference survived setup and doctor. Re-enabling was confirmed. No native editor or account starts.

### Regression totals

Windows isolated export with the added test. Node 139/139 passed. Python unittest discovery ran 589 tests in 404.338 seconds. 587 passed, zero assertion failures, one file symlink privilege error (WinError 1314 in InventoryTest.test_invalid_input_and_links) and one PDF file-link skip. Python returned nonzero. The two Linux checks apply to the unchanged link cases only. The added test matched the scanned and tested sources. No dashboard or product code change.

### Findings review

* Added a regression to tests/governance_lookup_test.py. After a successful lookup it overwrites one byte of an older report, preserves size and file identity, restores modification time and requires governance to become Unknown. Restoring the original content must recover Current with the same latest run. A cache keyed only by these metadata cannot safely supply verification. Independent review found no confirmed defect in this test.
* Separate offline Linux recheck of e5dc383 with 88 verified inputs, Python 3.12.16, Linux 6.18.67, UID 65534, no capabilities or network. Initial preparation stopped on missing package payloads and line-ending differences. Verified package downloads and an exact Git export resolved both before boot. Both unchanged file-link tests passed in 27.580 s, both controls passed and the guest exited successfully.
* Scans of the 487-file export including the new test. Gitleaks 8.30.1 found no leaks in the export or 126 existing commits. ClamAV 1.5.5 found no infected files. pip-audit 2.10.1 reported no known vulnerabilities in 10 documentation and 4 direct audio pins, excluding unpinned audio transitives. Local CodeQL 2.27.6 extended covered 123 Python files, 54 JavaScript/TypeScript files and both Actions files. No Python alerts. Six existing JavaScript alerts matched the preceding review of test assertions and constrained dashboard paths. No new findings. No upload. Disposable tools removed.
* A blank startup URL recurred on the ordinary driver before the target route reached the fixture server. The verifier rejected the view. No new driver behavior retained. See [diagnostics and limits](docs/V8-PERFORMANCE.md).
## V8 report resource reuse · December 14, 2026

Starting at 1143739. [Timing and equivalence evidence](docs/V8-PERFORMANCE.md) separates card inspection, native edit delivery, browser failures and retained report changes. The report and regression test hashes matched the isolated export, suite and scanner inputs. No dashboard layout change.

* Windows disposable export. Node 139/139 passed. Python unittest discovery ran 588 tests in 554.976 s. 586 passed, zero assertion failures. One WinError 1314 creating a file symlink in InventoryTest.test_invalid_input_and_links and one PDF image-link skip. Nonzero Python exit. New report test checks all pixels, dimensions and order for three paired comparisons, then changes a separate copy and requires rejection.
* Separate offline QEMU/Alpine recheck on 1143739 before the report edit. Verified 88 inputs, guest without network, Linux 6.18.67, Python 3.12.16, uid 65534 and zero capabilities. Both unchanged link tests passed in 22.554 s with both controls passing. This leaves the Windows results unchanged.
* Ten native starts used across two five-edit groups, no watcher. Both groups returned five verified receipts, 88 complete browser sessions and five failed tool events each. Reviewed exact PostToolUse, Stop and Interrupt commands, verified pinned workload and isolated trust, then removed four trust entries and confirmed zero active project hooks. No matched token starts used. Android acceleration and iOS runtime deferred. No new owner acceptance assumed.

### Findings review

* Intermittent shutdown remains open. Three missing Chromium quit responses blocked the remaining views in the fourth experimental batch. Rejected the shared gate. The current verifier withheld credit. Five native edits on the retained implementation all verified, without establishing a latency pass.
* Independent code review found no confirmed new security or correctness defect. Report image lookup still has an interval between validation and ReportLab opening the file. The optimization adds no long-lived cache. Every supplied image is checked. Retained comparison pages still require normal review.
* Local scans before and after the two-file code delta. Gitleaks 8.30.1 found no leaks in 125 existing commits or exported files. ClamAV 1.5.5, daily 28211, main 63, bytecode 339, scanned 487 files with zero infected on both exports. pip-audit 2.10.1 reported no known vulnerabilities for 10 documentation and 4 direct audio pins. Audio transitives outside scope. CodeQL 2.27.6 extended analysis covered 123 Python and 54 JavaScript/TypeScript files, with Actions coverage 2/2. No Python alerts or new JavaScript alerts. Six unchanged alerts reviewed. Three test assertions in tests/list_metrics.test.mjs and tests/catalog-preview.test.mjs have no production sink. Three paths in verify_dashboard.mjs use fixed ledger paths, validated run IDs and restricted artifact or image names. No confirmed unsafe input path in the reviewed flows. No hosted scanner or upload. Removed disposable scanner and Linux tools.
## V8 long review scheduling · December 14, 2026

Starting at df7ec2a. The [performance record](docs/V8-PERFORMANCE.md) separates the isolated comparisons, five native edits, rejected path experiment and retained implementation. Two balanced scheduling series completed all 192 sessions. A separate disk audit checked 1728 PNGs against the recorded digests, with no missing or unexpected PNGs. No visual change.

The isolated native trial used the pinned cards16 workload, existing account, three reviewed commands and no watcher. The client confirmed three active hooks before testing and zero after removal. The corrected export matched all 107 installed package files in the trial. Five approved native starts used, no conditional matched starts used.

### Findings review

* Independent review of verify_capture.py found no confirmed scheduling defect. The reviewer identified that the first startup test revision could lose the three-worker case. The final test explicitly covers limits 1, 2 and 3 plus a long batch at 2. The overlap test holds image validation until a third capture starts, checks ordered output and bounds capture threads.
* The first Windows suite exposed a regression in the path prototype. The existing unresolved-artifact injection failed because the prototype bypassed Path.resolve. Discarded the implementation, preserved the test and added a parent-directory swap and disappearance test in verify_state_test.py. All four focused checks passed and the corrected suite repeated them successfully. No claim of atomicity between path validation and opening a file.
* Corrected disposable export, node --test passed 139 of 139. python -B -m unittest discover -s tests -p "*_test.py" -v ran 587 tests in 388.441 s. 585 passed, zero assertion failures, one error and one skip. InventoryTest.test_invalid_input_and_links hit WinError 1314 creating a file symlink. The PDF image-link test skipped. Python returned nonzero. Neither received pass credit. No Windows policy changes or fresh Linux run.
* Independent review checked the native and isolated scheduling tables against the retained logs. No new dedicated scanner installation, hosted scan or external upload. Android acceleration and iOS verification deferred. Owner acceptance remains pending.

## V8 Windows verifier fingerprint · December 14, 2026

The original verifier enumerated and hashed files sequentially. verify_hooks.py now uses the existing bounded reader on Windows for twelve or more eligible files. The file selection, digest, final snapshot and other platforms' serial fingerprint behavior are preserved. No validation cache across calls. The 38-file case in tests/verify_state_test.py checks the original digest, ignored unrelated file, changed file, unavailable metrics module and withheld result on worker startup failure. The original serial path did not exercise the injected worker failure. The first candidate passed the worker test but independent review identified that importing the metrics module before hashing it could break diagnosis of a damaged installation. The test reproduced ModuleNotFoundError with that import blocked. Moved the shared reader to verify_state.py and kept the existing read_history API in verify_metrics.py. The focused test and independent recheck passed.

Final disposable export from the repository root: node --test passed 139/139. python -B -m unittest discover -s tests -p "*_test.py" -v ran 585 in 299.954 s. 583 passed. Exit nonzero with WinError 1314 in InventoryTest.test_invalid_input_and_links and the separate PDF link skip. No fresh Linux run. All four Python files matched the benchmark and suite exports. Local redacted secret and path patterns flagged none of 16 generated dashboard HTML and JSON files. No new dedicated scanner download, external upload, managed CodeQL run or deployment.

The [native timing evidence](docs/V8-PERFORMANCE.md) belongs to the isolated first candidate, before relocating the helper. Five authorized starts consumed. Verified the three exact project commands, no enclosing Git repository, pinned fixture bytes and inactive watcher. Disabled automatic correction, removed all four temporary trust entries and confirmed zero active project hooks. No extra paid starts. The corrected implementation received the full matched seven-arm benchmark and local regression suite, not a second native trial. All ten token starts remain conditional. No mobile runtime or final acceptance credit.

## V8 journal validation and native trial · December 14, 2026

From an isolated export, node --test passed 139/139. python -B -m unittest discover -s tests -p "*_test.py" -v ran 584 in 298.968 seconds. 582 passed. The command exited nonzero with WinError 1314 in InventoryTest.test_invalid_input_and_links and a separate PDF symlink skip. No Linux recheck. The final runtime matched the native installation and regression export byte for byte. Both changed Python files matched the export. Local redacted patterns flagged none of the 16 benchmark and native dashboard HTML and JSON files checked. No new dedicated scanner run, external upload or CodeQL workflow change.

Run the v7_review_test.py discovery cases long_usability and worker_start_failure. The first test initially referenced a missing fixture attribute. After creating storage explicitly it passed before and after batching. It replaces individual entries with valid but wrongly bound envelopes at the start, batch boundaries and end of 38 records. Independent review identified a worker startup exception escaping projection. Injected thread startup failure reproduced the RuntimeError. The reader now translates it to a validation failure and withholds the projection. Both targeted cases passed and independent recheck confirmed the fix.

The local native trial used the authorized fictional folder wss-v8-journal only. A first setup rejected two scripts with different line endings before any edit. Removed temporary trust and verified the restored bytes against the original pins before repeating setup. With no watcher, used the existing cards16 fixture, three scoped project hooks, five independent 16 px to 14 px editor changes, a separate file observer and matching correction ledgers. Each edit was observed by PostToolUse and delivered by Stop. All receipt and dashboard checks passed. No intentional interrupt. Six command failures and one MCP failure preceded edits. Disabled automatic correction and confirmed that only the correction policy pin differed after cleanup. The client removed the folder entry and three hook entries, then reported zero active project hooks.

See [native timing, sustained Chromium, relative lookup and context previews](docs/V8-PERFORMANCE.md). Retain the original timed boundaries. The full benchmark predates the worker exception handler. The exact final function was checked separately. Account approval covered five editing starts and up to ten token starts conditional on equivalence. Used all five editing starts and zero token starts. Mobile verification remains separate.

## V8 visual finding history · December 14, 2026

On ac5b9aa, the corrected initial three visual cases produced two failures and one missing-finding error. The initial test fixture was corrected to load actual reference pixels before asserting finding identity. The first fix passed 30 reader tests. Independent review found that numeric context equality differed between current and historical comparison and that an approved image counted as a difference. Both new cases failed before correction. The reader now applies the same context comparison and active variation decision across samples. Current incompatible visual checks remain Unverified while a separately evidenced earlier difference remains open. Independent recheck found both issues resolved. No decision records, reference pixels or dashboard layout changed.

Run python -B -m unittest discover -s tests -p v8_platform_test.py (32 passed). Run node --test and python -B -m unittest discover -s tests -p "*_test.py" -v in a disposable export. First export 139 Node passes and 578 of 580 Python passes. Final export 139 Node passes and 580 of 582 Python passes in 292.326 s. Both Python runs exited nonzero because InventoryTest.test_invalid_input_and_links hit WinError 1314, with a separate PDF symlink skip. No new Linux result. The final reader and test matched both exported copies byte for byte.

Repeated the [fictional exercise](examples/verify-v8/README.md) using a fresh manual project, absolute 390x844-light bundle and independent audit. Five Chromium profiles, 15 views, receipt af8ad9fb5d72b805ed365138580682eda8e82085f6a0f117e015bb2e32c93b03. Nine of nine mapped, 10/31 measured, zero of three shared outcomes verified, 12/12 synthetic blockers detected, nine findings traced. No native runtime credit. Local secret and machine-path patterns flagged neither the changed scripts nor six checked dashboard files. No fresh dedicated scanners or hosted scan. See [diagnostic costs](docs/V8-PERFORMANCE.md).

### December 14 local history scan

The redacted pattern check of 1,280 history and index objects exited nonzero with ten flagged blobs. All ten were reachable from 7eb5cd9. Reviewed the matches in tests/pack.test.mjs, tests/release_assets_test.py, tests/page_audit.test.mjs and tests/verify_metrics_test.py. These are synthetic credential-shaped URL and password inputs for rejection tests, including historical copies. No live credential identified. No rule or fixture changed. This limited scan does not replace dedicated security tooling.

## V8 Windows history concurrency · December 14, 2026

Tested a separate export on Windows. Both edited runtime scripts and both test files matched the final suite copy byte for byte. The initial nine history tests could not set up Node inside the sandbox. All nine passed in the prepared environment using python -B -m unittest discover -s tests -p governance_lookup_test.py -k history. The new test covers 11, 12, 25 and 32 rows including a failing final receipt. No evidence or timing checks removed.

From the exported root, node --test passed 139/139. python -B -m unittest discover -s tests -p "*_test.py" -v ran 577 in 299.007 s. 575 passed, one WinError 1314 creating a link in InventoryTest.test_invalid_input_and_links and one PDF link skip. The suite exited nonzero. Retest both unchanged on a link-capable host. No fresh Linux run. [Benchmark details](docs/V8-PERFORMANCE.md) cover the unchanged workloads, worker experiment, residual lookup gap and all 449 Chromium shutdowns. No native editor, metered model or mobile runtime results added.

Local redacted secret and path patterns found no flags in 18 generated dashboard files. No fresh CodeQL, Gitleaks, ClamAV or pip-audit run. Those executables were unavailable in the test environment. No new dependency, hosted scan or publication.

## V8 carried findings · December 14, 2026 · starting at 7eb5cd9

Two failing reader cases reproduced a four-day finding displayed as zero days and a verified recurrence displayed as unknown. The corrected projection groups imports by binding and profile within a single cell, stops at the cited observation and requires verified evidence for recoveries. A third case checks that a damaged last difference cannot borrow a count. Run python -B -m unittest discover -s tests -p v8_platform_test.py (27 passed). A diagnostic exact comparison caught altered Unicode separators during editing. Restored UTF-8 before repeating the comparisons. See [projection diagnostics](docs/V8-PERFORMANCE.md).

The first fix before indexing passed a separate V7 → V8 enabled → disabled → enabled → V7 exercise with 15 retained reports and 48/48 complete Chromium lifecycles. The indexed copy passed 139 Node tests. Windows Python discovery ran 576 in 313.745 s, 574 passed, InventoryTest.test_invalid_input_and_links errored with WinError 1314 and the PDF file-link test skipped. No new Linux result.

Repeated the [fictional exercise](examples/verify-v8/README.md) and controlled audit with fresh captures. An initial parent-relative import left no dashboard summary and the audit failed. Used the documented absolute 390x844-light bundle path and confirmed the receipt before rerunning. Five profiles and fifteen views reconciled, source SHA-256 a04dba9edb903fa81db9f92b27863091ff729dbd3072d931232f61e614d41de4. Nine of nine mapped, ten of 31 measured, zero of three shared outcomes verified. All twelve seeded blockers detected. Nine findings reconciled. No native or human acceptance credit.

## V8 driver isolation and offline projection · December 13, 2026 · 18f1316

Before the change a fresh offline lookup loaded argparse and then usability_metrics, which imports statistics. The initial import probe raised RuntimeError and the verifier correctly returned Unavailable. An assertion probe identified argparse, then usability_metrics after the first correction. Both imports now occur in the operations that use them. The new test guards all three modules and checks that the fictional incomplete review remains incomplete with usability information. All three changed Python files matched the tested export byte for byte.

Node 139 passed. Windows Python discovery ran 573 tests in 295.759 seconds, 571 passed. Existing WinError 1314 in verify_state_test.InventoryTest.test_invalid_input_and_links and the PDF symlink skip remain. No fresh Linux or native mobile verification, paid client runs, new dependencies or external scans. Local staged syntax and secret/path pattern checks, original fixture hashes and whitespace checks ran. The local pattern check also covered 14 generated dashboard HTML and summary files across seven benchmark projects with no flags.

The [isolation and timing evidence](docs/V8-PERFORMANCE.md) records reversed trial order, a complete matched five-cycle run, absolute and relative budgets, and the limits of the evidence. Isolation had no repeatable advantage, so no additional driver ports, processes or permissions were introduced in the product. The successful runs do not invalidate prior failures.

## V8 Chromium phase coordination · December 13, 2026 · 1047699

Two simulated tests initially stopped at the synthetic binary path. Supplying an existing executable path to the mock fixture reached the intended calls. Before correction three launches were sent despite a rapid startup failure, and two viewport calls overlapped the first. Both regressions now pass. The bounded wait is best effort. A slow failing launch can outlast it. No command is replayed and no timeout or evidence assertion was relaxed.

The 11 session tests and 24 driver protocol tests passed. Full disposable export matched both changed Python files. Node 139 passed, Windows Python 570 passed of 572 in 490.574 s. The existing inventory link test recorded WinError 1314 and the PDF link case skipped. Local staged syntax, secret/path pattern, original fixture hashes and whitespace checks only. No new Linux, dependency, malware or hosted security scan. No new dependencies, editor trust or paid trials.

[Performance evidence](docs/V8-PERFORMANCE.md) records a controlled 48-capture success, a separate aborted seven-arm benchmark with two unconfirmed quits, and two history experiments. An independent three-session rollback trial (v8PhaseRollback) passed V7 → V8 → disabled → restored → V7. All 15 receipts retained. Matched driver commands and replies by session for 48 startups, viewport overrides, navigations, screenshots and quits. Confirmed close times 115–224 ms, median 140.5 ms. This does not supersede the interrupted trial.

## V8 historical ownership · December 13, 2026 · fb073a5

Previously a historical edit or result altered while artifacts were being hashed could still yield Current governance. Direct verification also returned a receipt after its result file was deleted during artifact validation. Reproduced all three cases before fixing. Read the validated state and its original bytes together, check the ledger and all report and image digests, then strictly resolve and reread both owner files. A byte change, including reformatting during the read, invalidates the receipt. No cross-request cache. The check covers each receipt through its own artifact pass. It does not lock the entire project against later edits.

Both readers now use the same final binding check. All 22 focused lookup tests passed including mutation, recovery, deleted owner, redirected paths, strict resolution, historic tampering and partial worker failure. Node 139 passed. Windows Python discovery ran 570 tests in 579.127 seconds, 568 passed, existing WinError 1314 in verify_state_test.InventoryTest.test_invalid_input_and_links and one PDF symlink skip. No new Linux, native mobile, external scanner or paid trial. Local staged syntax, secret/path pattern checks and original fixture hashes verified.

[Timing and failure evidence](docs/V8-PERFORMANCE.md) covers two aborted three-session benchmark attempts and separate read-only comparisons. No reliability or relative speed pass. The earlier complete series and approvals remain intact.

## V8 concurrent Chromium and lookup · December 13, 2026 · 94ccc60

Verified the four changed Python files against the disposable test export. Initial sandbox fixture setup failed at Node. With existing host tools the new shutdown test reproduced two overlapping peers before correction. All nine session tests passed afterward, including a stalled peer, unknown capacity and exact close counts. Three-session rollback passed with 15 retained receipts. The new grouping test initially counted four redundant style digests for both receipt types. It now verifies identical rows with zero fallback hashes for recorded identities and one for legacy data.

Node 139 passed. Windows Python discovery ran 568 tests in 287.557 s, 566 passed, WinError 1314 in verify_state_test.InventoryTest.test_invalid_input_and_links, PDF symlink escape skipped. No fresh Linux or external scans. Staged secret/path checks flagged the pre-existing synthetic privacy test URL on verify_metrics_test.py line 19. Confirmed the fictional reserved domain and byte-identical line at 4e0e1ad. Allowed only that exact unchanged test line for the local scan. No scanner configuration changes. Syntax, diff and original fixture fingerprints checked.

[Performance](docs/V8-PERFORMANCE.md) records all five matched cycles and limits. Additional read-only diagnostic used the final 25-receipt V8 project, six alternating fresh subprocesses per worker count, with only the history worker limit varied in memory. Initial equality probes stopped on governance.time, confirmed generated at read time. Compared all other fields except the platform generation timestamp and K10 elapsed time, and checked every project file hash and modification time after every successful probe. Host medians (ranges) in ms: 2 workers 428.325 (426.627–464.531), 4 workers 399.506 (394.652–403.654), 6 workers 397.993 (393.161–444.950), 8 workers 405.729 (397.363–453.283). Separate sandbox medians 638.556, 553.778, 535.829 and 537.112 ms respectively. No measured timeouts. Kept four workers given the overlapping host results and higher maximum with six. These diagnostics do not replace the matched workload.

## V8 profile findings · December 13, 2026 · b8aad23

Two failing tests at 032a224 demonstrated identical IDs for separate observed light and dark differences and four historical reads instead of two across two projections. All 24 reader tests passed after correction, including corruption between projections. Observed field difference IDs now incorporate device and context. Original evidence IDs remain in handoffs. No journal or decision migration. The checksum maps to one bounded local image path and reuse ends with the cell.

One warm-up and ten alternating paired in-process Windows projections per workload against 032a224. Twelve fictional web imports alternating clean actions with lost=1 and saved=2. Times in ms, median (range).

| Images | Baseline | Candidate | Image calls |
| --- | --- | --- | --- |
| Same blue screenshot | 72.616 (66.574–76.087) | 29.612 (23.643–31.722) | 15 → 4 |
| Blue reference then eleven distinct RGB images | 98.748 (80.630–109.237) | 93.878 (74.709–118.298) | 15 → 15 |

First equality check stopped on intended ID differences. Two preliminary distinct-image checks incorrectly assumed the reference existed or that a visual finding would replace the missing reference. Final controls included the reference, checked old and new IDs explicitly and compared all remaining row data exactly. No measured timeouts. Distinct-image ranges overlap. Neither workload substitutes for end-to-end lookup.

Node 139 passed. Isolated three-session rollback stopped at V8 on a driver cleanup timeout after the initial V7 pass. With one session, unchanged assertions passed V7 → V8 → disabled → restored → V7 and retained all 15 receipts. Local logs v8ProfileRollback and v8ProfileSerial. Concurrent reliability remains open. No full Python rerun, Linux, mobile, paid sessions or new external scans in this follow-up.

## V8 follow-up · December 13, 2026 · c5e4269

Two failing reader tests reproduced cross-theme false recovery and repeated historical screenshot reads. A third checks that damaging an intervening recovery image changes the next projection. All 22 reader tests and four converter controls passed. No native evidence inferred.

Compared 610c2ba and c5e4269 in the same Windows Python process on one fictional request with 12 successive imports alternating clean and two differing actions. One warm-up pair, ten alternating measured pairs, identical result rows. Image calls per projection 38 → 15. Baseline times in ms 100.555, 100.659, 102.049, 123.637, 102.198, 101.373, 100.587, 100.387, 101.239, 100.132. Candidate 45.679, 44.723, 45.656, 57.076, 50.419, 43.826, 44.987, 43.153, 45.309, 43.287. Median 100.949 → 45.148 ms. This component measurement does not replace the end-to-end lookup benchmark.

Disposable Windows suite from the exported index ran node --test (139 passed) and Python unittest discovery (564 in 383.224 s, 562 passed, existing inventory file-link privilege error and PDF file-link skip). No fresh Linux or hosted security run. Local staged secret and path patterns only. First rollback repeat stopped at restored V8 when ChromeDriver returned data:, after navigation. Second stopped at the same step with a browser configuration timeout. The third, without concurrent build or suite, passed all five V7 → V8 → disabled → restored → V7 stages with 15 receipts. No driver reliability claim.

[Android trial](examples/verify-v8/android/TOOLCHAIN.md) verified two offline APKs, no device execution. The disposable toolchain and emulator were removed. Private outputs retained. No Windows feature changes. iOS execution remains pending a compatible Mac.

## V8 cross-platform branch · December 13, 2026

The branch starts at eded64c (V7 evidence c736f74, runtime 48f5f01). The A–O expectations were committed first at f7efaab. David authorized this branch, fictional work and local tests only. Prior approvals retain their original scopes. No native client trust, metered repeats, external scanner downloads, signing, upload, workflow, release or production action. All runtime files remain under the portable skill. [Review guide](skills/web-style-system/references/platforms.md) and [host handoff](examples/verify-v8/README.md).

### Direct web and native gaps

Windows build 26300, Node 26.14.0, Python 3.12.14 from the existing isolated environment, Playwright 1.62.1, Chromium and ChromeDriver 151.0.7922.34. Synthetic task maintenance-1 only. No installed Xcode, Apple simulator, Android SDK, AVD, JDK or Gradle found. No native application build or tests were run here. Native project overlays require compatible prepared hosts. Physical devices, real software keyboard behavior, platform speech, approval of native controls, complete app lifecycle and a fully verified three-platform demo remain outstanding. Existing compatible hosts can follow the iOS and Android guides without access to a real application. Do not install missing dependencies without separate approval.

| Cases | Evidence | Limits |
| --- | --- | --- |
| A–C | Browser required errors, retained draft, deliberate repeated Save, denial, rejection, interruption, uncertain outcome, offline restart and reconnect | Isolated in-browser substitutes only |
| D–E | Nine IDs across pages of five, 0/1/5/6/9, filter and no results, refresh, tied order and Back | No verified native scrolling list |
| F–G | Fit and wrap, attachment state and cancellation, keyboard focus retained | Native equivalents pending |
| H–I | Shared and platform-only impact and scoped icon variation in reader controls | No native app edits |
| J–M | Reader controls for missing or stale evidence, malformed imports, interrupted publication, expiry and withdrawal | Simulations only |
| N–O | See compatibility evidence below | No new native editor trust |

The browser capture command, required versions and independent reader are in [the web exercise](examples/verify-v8/web/README.md). Light 320 × 710, 390 × 844, 1280 × 900 and 844 × 390, dark 320 × 710 with doubled text size. Original screenshots remain private. Collection attempts and failures were retained. Initial failures included CSP blocking injected scale and the expected long sample fitting without its separator. Moved scaling into fixture classes and restored readable wrapping. Later runs caught a trailing heading character, clipped dropdown values and a stale rejection error after clearing the title. Reproduced each and reran the controls. The supplemental keyboard test found the Next outline clipped at 710.1875 px. The fixture gained 8 px block scroll padding. A zoom harness reset also needed explicit page scale 1. Final direct check at 320 × 710 passed 24 focus stops with outline clearance, keyboard Save, pagination, Escape, reduced motion and CDP visual scale 1 → 2 → 1. French copy and a long filename were a separate DOM simulation. No claim for OS text scale or browser UI zoom. Final private v8-web-13, source a04dba9edb903fa81db9f92b27863091ff729dbd3072d931232f61e614d41de4. All 15 view hashes and checks reconciled.

### Reader and dashboard

The missing-file test initially expected an OS exception. The reader correctly rejects the incomplete directory before opening individual files. The regression now asserts that specific validation error. A relative bundle with parent segments was refused. Use the absolute path. An older profile was correctly rejected after importing a newer one. Kept each profile in its own disposable project. An initial sandbox Node setup error was resolved using the same isolated manual-only setup with local tool access.

Independent review and red tests exposed cross-platform scope aliasing, stale visual decisions, expired exclusions, stale replay, missing recurrence, invalid dimensions, ambiguous concatenated web source hashes, hidden unresolved differences and altered decision IDs. All 19 reader tests passed on 0ff7f47. The 12 wrong outcome assertions (4 per platform) were detected in generated reader inputs. Synthetic records do not establish native success. Existing project lock serializes CLI decision and import publication. Local digests cannot authenticate a party controlling the entire ledger. The example holds one latest view per task and platform, preserving history. Keep separate projects for alternate screen profiles. Image checks are byte comparisons under matched conditions, with human adjudication for differences.

The synthetic dashboard and real Chromium web import were exercised separately. Initial missing view tests, collapsed desktop header spacing, offline file download, and a wrapped chevron were corrected. The layout harness was corrected to measure visible controls and check the disclosure after opening it. Final dashboard checks include export equality, filters, keyboard, touch sizing, local evidence paths and missing native status. The proposal panel reconstructs the approved text layout. Live counts, explicit gaps, evidence ages and navigation differ from illustrative values. No transferred approval. No direct listening trial.

### Final controlled audit and compatibility

On the committed candidate, use the steps in examples/verify-v8/README.md, including tests/v8_web_check.py and tests/v8_audit.py. Private projects under evidence/v8FinalEvidence cover five separate profiles, duplicate import stability and independent handoffs for each mobile platform. Normal project reports keep independent trial measures Unknown. The separate controlled report reconciled all ten rows. Of nine mapped consumers, ten of 31 required checks are measured, all three shared tasks incomplete, all nine gaps traceable. K04–K08 are sample-only. All twelve seeded reader differences detected, no false finding on one scoped variation, two expected consumers identified with zero extras, zero measured data incidents across five web profiles and zero incidents in four decision probes. Empty denominators never count as success. Both the standard and controlled audit dashboards passed 26 checks each against the final web data. See [process samples](docs/V8-PERFORMANCE.md) for workload boundaries. Total command median 396.083 ms, import preparation 75.697 ms, comparison 53.484 ms, dashboard 146.890 ms across five different profiles.

Private compatibility harness under trial-tools/compat8.py. First attempt refused a destination not ending in the canonical folder name. Second attempt correctly refused V7 guidance before the fresh review after setup. Third attempt hit an undefined test script variable. Corrected the harness only. On attempt four installed the exact V7 and V8 packages separately, switched manual setup from V7 to V8 enabled, disabled the mapping, enabled it again and returned to V7. Each stage checked doctor with watcher inactive, fresh review, pre-edit guidance, correction status, style defect, restoration, repeat reuse, dashboard, offline lookup, unchanged references and unrelated notes. Receipt totals 3, 6, 9, 12 and 15. Preserved prior hashes. No duplicate receipt for unchanged passing reviews. Same V8 finding IDs across repeated views. No trusted native editor trial. Missing mobile evidence withheld complete credit throughout.

The private manual benchmark ran python -B trial-tools/measure_v8.py --name v8cycles2 --v7 v8Benchmark --sessions 3 --cycles 5 after retaining v8cycles1. On the first attempt ChromeDriver returned a blank URL for Orders after reporting successful navigation and startup readiness. The verifier withheld credit. The second attempt completed 263 records with 428 captures and closes. A successful repeat does not establish that the intermittent browser issue is resolved. V8 enabled lookup 367.404 ms versus V4 276.588 ms, +32.83%. Unchanged passing review time reduction 82.64%. Lookup, native Codex card receipt and equivalent-session token budgets remain open. No new metered benchmark. Browser setup and regression used existing tools only.

### Local suite and security scope · 0f37c90

Windows disposable Git export. Ran node --test (139/139 in 2.369 s) and python -B -m unittest discover -s tests -p "*_test.py" -v (561 in 287.776 s). **Windows Python failed** with 559 passed, inventory link creation error WinError 1314 and PDF linked-image escape skipped. No other failures. Linux tests from V7 describe only their original source. No V8 Linux trial or privilege change. Both native host guides remain unexecuted.

Separate correctness, security and simplicity reviews included evidence paths, scopes, malformed bundles, actor authority, escaped report output, simulated service state and recovery. The local redacted pattern scan covered reachable history including merges and twelve generated HTML/JSON files. Four historic rejection fixtures in verify_metrics_test.py, release_assets_test.py, pack.test.mjs and page_audit.test.mjs were dismissed after confirming their negative-test context. Staged path, secret, syntax and original input pin checks ran before each commit. No external uploads. Gitleaks, CodeQL, ClamAV and pip-audit were unavailable locally. Earlier approvals do not authorize new V8 downloads. No hosted workflow runs. Do not count these scans as passed. No change to managed CodeQL.

Open boundaries include direct native builds and input traces, device-specific UI, exact reference approvals, keyboard obstruction and physical devices. The web example uses synthetic browser storage, no production or remote save. Manifests describe measured actions, not signed attestations. Direct speech is deferred. The default report leaves missing independent trial scores Unknown. Final dashboard and web example acceptance stays with David. No QA, store release, deployment or push.

## V7 functional closure

David closed V7 as functionally complete on December 13, 2026. The [three performance targets](STATUS.md#three-performance-targets-carried-forward) remain open. This decision preserves the evidence at `c736f74` and all existing approvals. The closure commit changes documentation only.

* The accepted dashboard and native order-label trial met the first-pass target in the five-edit sample. Each edit produced a single automatic receipt. The heavier card workload also verified five repairs, but missed its delivery budget.
* The matched benchmark recorded 298 captures and closes with no timeouts. Lookup met the absolute 500 ms limit and missed the relative limit. The 83.72% reduction in passing review time measures elapsed time only. The token target still uses the earlier equivalent-session evidence.
* The final Windows run recorded 133 Node passes and 540 Python passes. The Python suite failed with one file-link privilege error and one skip. Earlier targeted Linux results apply to their original snapshot. Pre-edit tool failures, prior browser failures, scanner scope and the owner-deferred speech check remain documented. No new runtime result is inferred from closure.

## Native cards timing · 48f5f01

Fresh disposable eight-view Chromium cards16 project. Five ordinary 16 px to 14 px edits with three exact trusted project hooks and watcher disabled. Initial 64 checks matched. Each edit generated one automatic verified correction and one primary receipt. The final result on each was 64 Match. All 132 stable pins retained. Across baseline and both review passes there were 88 session starts, 88 captures, 88 quits, zero blank destinations. Six failed client tool events. No manual verification. These are separate from the five V7 order-label edits.

| Seconds | D1 | D2 | D3 | D4 | D5 | Median |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Source to receipt | 21.824 | 21.336 | 25.911 | 27.723 | 22.449 | 22.449 |
| Original review | 9.047 | 8.641 | 9.359 | 13.938 | 9.110 | 9.110 |
| Patch | 0.412 | 0.405 | 0.351 | 0.434 | 0.383 | 0.405 |
| Recheck | 8.067 | 8.031 | 9.651 | 8.246 | 8.660 | 8.246 |
| Stop | 19.024 | 18.702 | 21.438 | 25.131 | 20.269 | 20.269 |
| Client turn | 44.473 | 42.186 | 59.178 | 48.114 | 43.764 | 44.473 |

All five exceeded the 20 s edit-to-receipt limit. Internal median 18.047 s excludes part of the delivery interval and does not satisfy that limit. Even eliminating the patch would not achieve the target. Prioritize browser work in both independent passes and hook delivery. Timings overlap and should not be summed. Private wss-v7-cardtime-stats.txt and per-turn records retained. All six failures occurred before editing (five command events, one additional tool event on D3). Client confirmed no active project hooks, both ports free and four trust entries removed. No intentional interrupt.

### Matched performance after 829d53f

Ran python -B trial-tools/measure_v7.py --name v7frame01 --v7 v7FrameFinalExport --sessions 3 --cycles 5 from the workspace. First attempt complete. All 181 records succeeded with 298 session starts, screenshots and quits and no timed-out observations across controls and candidate. Independently reconciled all 35 workload rows against events.jsonl SHA-256 b8e5a1007163f36e500b6de936b8e116347a0638f05f0d5b3a388d1d399b0ab5. [Samples and limits](docs/V7-PERFORMANCE.md#chromium-startup-recheck-after-829d53f). The prior blank-navigation failure was not observed here. This cannot establish universal Chromium reliability.

V7 enabled lookup 399.005 ms, matched V4 284.286 ms, +40.35%. Disabled V7 still +23.39%. Even eliminating the full measured difference between enabled and disabled medians would miss the relative budget. Investigate common evidence collection before further V7-only changes. No claim of causal improvement from comparing different runs.

## Chromium startup and native recheck from 829d53f

The candidate waits for the initial Chromium document to load and checks viewport dimensions on an animation frame before the single requested navigation. Existing deadlines, URL checks before and after capture, rejection of blank destinations, screenshot validation and session cleanup remain. No delay-based retry. An initial frame does not prove the destination is safe or ready. The fingerprint now lists the script directory once per snapshot, retains nine filename patterns and exact suffix filtering and reads each selected file again. A ten-pair Windows diagnostic matched all 37 filenames. Enumeration alone fell from 5.348 to 1.362 ms at median. This does not establish lookup speed.

### Native order edits

The frozen runtime from tree a4948514e498836854319f2df1c0318964c4f766 is identical to final test tree 3f7e2592f44169dc4f95fa916e8c078fee3ff87b. The only changes between them were test fixtures. Fresh fictional project, installed client and Chromium 151, watcher off. Three exact reviewed project hooks. Baseline three Match, About Unverified. Each request changed one project label, with pre-edit guidance. No manual verification or intentional interrupt.

| Edit | Source to first receipt (s) | First pass | Primary receipts |
| --- | ---: | --- | ---: |
| 1 | 6.3970 | Match | 1 |
| 2 | 6.7434 | Match | 1 |
| 3 | 7.0529 | Match | 1 |
| 4 | 8.8089 | Match | 1 |
| 5 | 7.7317 | Match | 1 |

First pass and guidance both 5/5 in this sample. The earlier 4/5 trial remains separate. No duplicates. Client turn median 34.1906 s. One pre-edit command failure per turn. No claim of error-free client operation. All 11 sessions closed. 113 stable pins and 212 frozen files checked. Four trust entries removed, temporary adapter and preferences removed, no active project hooks, local ports released. Private wss-v7-recheck-turns summary SHA-256 b648d173f6e192900a717438d45c53e4e9dd605452ab89f52297f74a7f3804e8.

### Equivalent token budget

Read-only recheck of all five f92da77 pairs. Input plus output agreed with each total and initial inputs matched within each pair. Fresh median 46,265 and unchanged median 46,286 (21 more tokens). Even the smallest initial input of 22,975 would need to shrink by 4,469 before leaving room for any output within the 18,506 ceiling. Reducing a later tool response alone cannot meet it. No new metered equivalent-session study. Local reuse and native edits do not count as token savings.

### Regression and scanner scope · 48f5f01

Windows, disposable index exports. The first session-test setup encountered path and Node permission errors. With the approved temporary directory and local Node access all eight passed. Ran node --test and python -B -m unittest discover -s tests -p "*_test.py" -v twice with the explicit Chromium binary configured. Initial 542 Python tests in 415.033 s, three simulator failures because they treated startup as a page measurement, one file-link error and one skip. Updated the simulated protocol only and expanded unexpected-navigation coverage to both configured and default browsers. All 32 targeted capture and usability cases passed.

Final Node 133/133 (2.794 s). **Windows Python failed** in 332.152 s, 540 passed of 542, inventory link creation errored with WinError 1314 and PDF link escape skipped. No other failures. Earlier Linux evidence describes the prior export. No claim of Linux revalidation of this snapshot. Logs retained privately in evidence/v7FrameSuite and evidence/v7FrameFinalSuite. Independent staged review found no confirmed security or simplicity issues.

Gitleaks 8.30.1 found no matches on 457 files or 97 reachable commits through 829d53f including merges. ClamAV 1.5.5 scanned 457 files with official signatures, zero detections in 41.727 s. pip-audit 2.10.1 strict, no skips or known advisories on ten docs pins and four direct optional audio pins. Audio transitives excluded. CodeQL 2.27.6 security-extended checked 113 Python files and two Actions files with zero alerts after retrying with writable disposable diagnostics. Unchanged JS/TS inputs covered 49 files. Six inherited alerts dismissed after review. verify_dashboard.mjs lines 49, 390 and 429 use generated report keys and validated local paths. tests/list_metrics.test.mjs line 42 and tests/catalog-preview.test.mjs lines 59 and 99 are negative assertions. Private evidence/scan7nov/README.md records both exports. Temporary scanners removed. Local staged secret and original reference checks before commits.

## V7 performance recheck after native validation

Private harness command from the workspace root using the pinned interpreter and unchanged local driver setup, substituting each run name in order:

`python -B trial-tools/measure_v7.py --name v7bound01 --v7 v7BoundExport --sessions 3 --cycles 5`

* v7bound01 stopped in the second cycle at V7on shared (3365.043 ms). 48 successful records including setup, one failure, one abort marker. 76 sessions closed, 75 captures, zero timed out.
* v7bound02 stopped in the second cycle at V7off shared (3764.421 ms). 56 successful records including setup, one failure, one abort marker. 89 sessions closed, 88 captures, zero timed out.

Both driver traces returned a blank startup URL immediately after Navigate completed for Orders. Returns and Shipments correctly flagged the change. Two Adjust and one Unverified failed the required three Adjust assertion. No alternate browser, retry within the observation or credit for missing screenshots. Neither incomplete series establishes a median. The disabled extension reproduced the issue. The browser cause remains uncertain. Private events.jsonl SHA-256 in order:

* 9a160546aa3e6fa03c3a1ac673d877d8cd15dd6bc9b42465e6a935ef9dee9045
* b554b38600f58cf5fdfa6e2a3e2bffb841df73da00d91c4df4d71baf4ae6ba04

v7bound03 stopped during the first A7 baseline (4475.76 ms). Returns reported the blank startup URL. The unmapped About page was already outside coverage. Two Match and two Unverified. 36 successful records including setup, one failure, one abort marker. 55 sessions closed, 54 captures, no timeout on the failure. events.jsonl SHA-256 83e69518d8339d4447d3ddd6bfae2369fa9f933c582a396f79ebbca15ca1d2d2. No complete five-cycle result on 82c22c4.

Separate diagnostic with python -B trial-tools/replayBound03.py and the original browser environment. Earlier preparation attempts on the previous 25-entry histories failed on changed project location, missing runtime configuration, a harness comparison against the wrong outcome text and an unavailable result with the changed reader. The diagnostic used the exact original installations and roots from v7bound03 instead, checking the full recorded outcome. No state repair. See [performance samples](docs/V7-PERFORMANCE.md). The five paired reads exceeded both budgets.

Local staged secret and path checks and original pins checked before commit. Independent review confirmed the three integrity fixes. Markdown and optional PDF remain byte-hash checked. Checksums cannot authenticate an attacker-controlled journal. No new third-party scanner installation or hosted checks. Gitleaks, CodeQL, ClamAV and pip-audit unavailable locally.

## Final candidate regression and native cleanup

The native trial ended with client confirmation of zero active approved project hooks. All four temporary trust entries, trial adapter and temporary project plugin preferences were removed. Both local service ports closed. Native journals and their checksums were preserved privately. The 113 stable assets remained unchanged. No additional client starts.

Final code and test snapshot c4d08fe9df30655d997d77ae535a70e3fc8ec6e1. Index export verified all 457 files. The Windows 11 disposable copy ran node --test (133/133, 2.551 s) and python -B -m unittest discover -s tests -p "*_test.py" -v (541 tests in 312.754 s, 539 passed, one error and one skip). **Windows Python suite failed** at verify_state_test.py file-link creation with WinError 1314. The PDF escape test skipped because file symlinks were unavailable. No other errors or failures. The targeted offline Linux results are separate below. No change to Windows privilege policy, GitHub workflows, original workload or timeout limits.

## V7 native Codex evidence at d7e7a9e

Authorized disposable project only. Real Codex preflight and Chromium with watcher inactive. Five ordinary order-label edits and one read-only assistant review exhausted the authorized starts. No extra manual verification or metered benchmark. Trust was restricted to the one folder and three exact commands. The frozen installation came from the pre-hardening export. It was not silently updated during the trial.

| Turn | Edit to primary receipt | Result | Primary receipts |
| --- | ---: | --- | ---: |
| 1 | 6.851 s | Match | 1 |
| 2 | 6.826 s | Match | 1 |
| 3 | 10.084 s | Match | 1 |
| 4 | 41.402 s | Incomplete | 1 |
| 5 | 6.912 s | Match | 1 |

The all-attempt median delivery interval was 6.912 s (range 6.826–41.402). The four successful receipts alone had a 6.881 s median. End-to-end turn median was 39.269 s. A pre-edit command failed in each turn. Two client tool failures were also recorded on turns four and five. No command contents or private identifiers included here. Driver navigation reached the correct route on turn four but Quit took 43.797 s. The verifier withheld credit. Stop blocked the turn and a second Stop did not duplicate the effect. No proven root cause for the delay. No intentional interruption was requested. No lossless interruption claim. The next ordinary edit verified. K06 guidance 5/5 and first-pass compliance 4/5, below 95%. This order-label workload does not substitute for the V6 card-correction timing target.

The sixth start used a read-only assistant review (16.983 s). D15 recommended inline at 115.19 of 350 px. D16 retained stacking at 343.44 required versus 280 available. About stayed Unverified. These agree with the independent prior observations. Source and receipts remained unchanged.

A separate offline replay with the hardened export verified the five recorded report digests against the journal, correct per-turn coverage, one primary receipt each and refusal of an unrelated run ID. All 90 private evidence files retained hashes and modification times. This is compatibility evidence only. It does not represent another live trial on the changed verifier.

## V7 Linux file-link evidence

David separately authorized the disposable offline recheck. SHA-256 pins for 28 inputs matched and the Alpine package index signature was verified. The QEMU 20261211 guest used Alpine 3.23, Linux 6.18.67-0-virt and Python 3.12.16 under UID 65534 with no effective capabilities. Guest networking off. The four PDF-related libraries were Pillow 13.0.0, ReportLab 5.1.2, pypdf 7.1.1 and charset-normalizer 3.5.3. The harness checked 84 Git input hashes and real file-link support before the unchanged tests.

| Targeted Linux run | Original tests | Controls | Elapsed |
| --- | --- | --- | --- |
| Inputs matching d7e7a9e | 2 passed | 2 passed | 24.346 s |
| Intermediate digest snapshot | 2 passed | 2 passed | 26.814 s |
| Final code tree c4d08fe9df30655d997d77ae535a70e3fc8ec6e1 | 2 passed | 2 passed | 48.406 s |

InventoryTest.test_invalid_input_and_links rejected the linked source. StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported refused the outside image. The controls verified the corresponding regular files and restored inventory. Zero skips. Final guest exited 0 and powered down. Private evidence/linux7/bound.log SHA-256 bfc00fef3edcf4f68ae24272777f0ceed57552bb8f682e0115962b3508a9df2b. Temporary binaries, downloads, wheels and guest images removed. These targeted checks do not supersede Windows results or represent a full Linux suite.

## V7 integrity recheck from d7e7a9e

Read-only profiling of retained 25-entry histories on December 13 used the original review outputs. The instrumented V7 lookup spent about 278 ms in receipt collection, 49 ms in the usability projection (including 36 ms in history) and 96 ms across two source snapshots. The 558 V7 and 426 V4 files retained hashes and modification times. This diagnostic includes profiler overhead.

Six rotating local diagnostic rounds in fresh Python processes on the retained V7 project tested overlapping journal reads, more history workers and both changes. The harness includes its own overhead. Median ms across six observations per option were 663.5 original, 711.1 overlapping reads, 722.25 eight workers, 644.4 combined. Counts and governance metrics agreed. The small, inconsistent combined gain did not justify adopting either concurrency change. The original samples under concurrent load were:

| Option | Observations in ms |
| --- | --- |
| Existing | 1128.5, 575.5, 586.7, 654.9, 672.1, 814.8 |
| Overlap | 958.9, 627.5, 650.0, 724.7, 697.5, 875.3 |
| Eight workers | 801.8, 605.0, 537.6, 719.3, 725.2, 864.1 |
| Combined | 602.5, 650.0, 548.0, 638.8, 770.5, 1004.1 |

Only direct matched workloads can establish acceptance.

Three integrity tests failed before the corresponding fixes. A journal with a valid outer checksum could omit the expected export list, supply a previous report without its history entry, or name an unrelated JSON report with a valid file hash. The first test initially included a missing PNG and therefore failed closed for an unrelated reason. Removing the finding isolated the empty export list and reproduced the issue. Independent review identified the other two scenarios. All three regressions and the substituted-history test passed after correction. The final V7-only run on tree c4d08fe9df30655d997d77ae535a70e3fc8ec6e1 used python -B -m unittest discover -s tests -p "v7*_test.py" -v and passed 40/40 in 7.676 s.

## V7 independent confirmation and later safety review

Fictional Wayline station, separate from the repair and museum exercises. After the H08 holdout exposure, an independent evaluator froze 16 new cases before their first Chromium 151.0.7922.34 run. Frozen answers SHA-256 a5a9e3ca291e50c9e1cdaeb93de3a353a3e2164f12cced0078ec89615527443c, manifest f1847d5ec776004229c9ea17a91e499b6e5f52ea8c1af0b21f92a992fc70af18 and markup ea3641a18118c216ea304588ed515e976546e71243a78e6568ee8a1cd37bdbab. First exposure reviewed 16/16, 8/8 seeded findings including the blocker, 8/8 confirmed and eight clear controls. No omissions, disagreements or network requests. Includes optional select and incorrectly marked optional textarea. Unchanged passive detector only. Local evidence in evidence/v7/blind/first/review.json. No proposal safety claim for that additional sample.

The separately recorded K04 review (evidence/v7/safety/k04.json, SHA-256 6c51c3d38c693904f16c3f6a17689a1ab81bbc98bbb221ad03b4d1cc343420c8) checked 104 capture hashes, 26 proposals and 26 controls. Zero unsafe recommendations, false passes or omissions in those samples. No net changes to eleven monitored files. Other paths and transient writes remain unknown.

The initial audited report harness supplied an unsupported safety argument to the fixture builder and stopped. The corrected local harness bound the audit, measurement, adjudication and original report hashes, matched finding IDs, recalculated K04 through the existing metric function and asserted the other nine measures were unchanged. Separate audited-development and audited-unseen outputs preserve the originally accepted snapshots. Both passed keyboard, focus return, image, filter, target and overflow checks at all three viewport sizes. HTML and JSON matched. Markdown and PDF contained all finding IDs and metric values. All 52 links checked. Rendered 13 and 5 PDF pages and visually inspected both updated metric pages. No change to the installed implementation after ea7e01e.

## V7 performance and integrity reconciliation

Final execution on the ea7e01e export, Windows, three Chromium sessions. The two completed matched runs each had 176 workload attempts plus five setups. All 70 workload rows in docs/V7-PERFORMANCE.md were recomputed from the private logs. Five samples in alternating order for each routine workload. First and later measurements, ranges and overruns retained. All 102 skill files agreed between the last two candidates after normalizing line endings. The final candidate was installed from the Git export.

Across four attempts including setup, 513 records succeeded and two V4 observations failed. Two abort markers are bookkeeping. The first trial stopped on a browser configuration timeout during restore, the third on a blank startup URL during repeat14. They cannot establish paired medians. The final completed run logged 298 session starts, captures and quits, no driver timeouts and no model calls. Recovery does not erase the failures. No new permission, deployment or token claim.

The final V7 lookup median of 422.391 ms exceeded 115% of 309.206 ms. Single-page median 2.587 s, shared 3.346 s, unchanged passing 635 ms with 82.51% reduction. Local automatic detection median 2.516 s, patch 196 ms, recheck 2.283 s, edit to exit 5.961 s. These are separate measurements. The native under-20-second and equivalent-session token goals remain open. The final enabled scope is advisory and the original approved comparisons still determine style.

Independent post-run reconciliation confirmed both fictional dashboard JSON objects equaled their report snapshots, with 40 and 12 required views, ten measures each and all 52 finding image links matching their content digests. The original approved text and real Chromium pairs remain local. All application sources and client settings were outside the scope of these manual benchmarks.

## V7 Windows regression · ea7e01e · December 13, 2026

An isolated export of all 457 index files matched tree ec830279bb007ed0028d4486ad6d67e4432d2a1a. Ran at the disposable repository root using Python 3.12.14, Node v26.14.0, Chromium 151.0.7922.34 and one browser session. Repository test sources unchanged.

| Command | Result |
| --- | --- |
| node --test | 133 passed, zero failures and skips in 6.252 s |
| python -B -m unittest discover -s tests -p "*_test.py" -v | **Failed.** 537 run in 535.480 s. 535 passed, one error and one skip. Includes all 36 V7 Python tests passing. |

Windows error 1314 occurred at tests/verify_state_test.py line 157 creating site/link.js in test_invalid_input_and_links. test_symlink_image_escape_is_rejected_if_supported skipped for the same unavailable file-link capability. The original Windows restriction remains. No privilege change, WSL installation or test suppression. Separate capable-host evidence is required. Raw outputs retained privately under evidence/v7Suite.

Local redacted pattern scan of 94 reachable develop commits identified four historical file/revision pairs. Manual triage identified deliberate negative cases for URL redirects, privacy filters and credential rejection in release_assets_test.py, verify_metrics_test.py, pack.test.mjs and page_audit.test.mjs. No V7 match. This does not replace Gitleaks, dependency scanning, CodeQL or malware scanning. Those tools were unavailable locally and no hosted actions or fresh downloads were authorized. No external publication.

## V7 guidance and profile after af89f11

The first five manual guided edits found two reporting defects. Identical source revisions with different receipts failed to count reused decisions, and historical findings inflated pending questions. Failing regression cases added before fixes. The final v7_review_test.py run passed 21/21 in 6.253 s including a source edit during projection and an invalid historical path. Five additional isolated manual Chromium copy edits alternating two labels used synthetic Defer decisions, unchanged source hashes through read-only operations, 5/5 guidance, 5/5 first-pass style compliance, no seeded style faults, zero duplicate questions and one valid reuse in each of edits 3–5. The first two different rendered images required separate decisions. Guidance times 328.961, 321.320, 348.264, 277.578 and 337.713 ms. Median 328.961 ms. These are local subprocess measurements only.

The first completed five-arm trial used 176 workloads, five setups and no failed workload. A previous control run had one configuration timeout. See docs/V7-PERFORMANCE.md. cProfile on the retained 25-entry V7 project attributed 301 ms to records, 152 ms to three snapshots and 84 ms to usability projection (69 ms of that to history). These instrumented times overlap. Verified the 558 retained files did not change. Consolidated the extra source scan into the existing end-of-read check, retaining all primary and historical receipt validation. No history samples discarded.

## V7 offline presentation after 3787e67

Chromium 151, Windows. The reference is a reconstruction of the approved text proposal. Compared matching viewport and top scroll in the 1280 × 900, 390 × 844 and 320 × 710 pairs. The build retains V6 navigation, larger targets, priority IDs and measured fictional data. David accepted visuals and usability on December 13. No project decisions, QA or production authorization follow.

14 targeted Node dashboard checks, 5 Python report checks and 2 fixture tests passed. Corrected the narrow card word break, filter reset, historical question and stale PDF behavior. Independent checks covered 47 exercise groups including 104 sample states, 60 development detail/focus returns, 120 image decodes and six filters. All 12 legacy screenshot comparisons matched for four dashboard tabs at three widths. Reconciled finding IDs and ten measures across HTML, JSON, Markdown and PDF. Rendered 18 PDF pages and visually inspected development 1, 2 and 13 plus disclosed sample 1 and 5. Checked 52 relative links. Independent Chromium probe had an interim 320 px timeout. Final checks07 passed. The 320 × 710 ChromeDriver dialog matched the approved original SHA-256 1364b1af40f41d402a2c580711a237374b6d7612cacd751e7a6799438d591560. Playwright rasterization differed. K04 remains Unknown in the isolated dashboard. Two preservation failures were fixed, but target checks alone cannot certify every safety dimension.

## V7 review after fbd049b

Windows. python -B -m unittest discover -s tests -p v7_review_test.py -v passed 17/17 in 5.485 s with the existing Python environment and Node preference helper. The first setup used an unsuitable temporary path, then sandboxed Node was unavailable. Repeated in the ordinary test temp directory with the existing helper. Fixed a test-only filename assumption to dashboard-summary.v3.json. Concurrent fixture pin edits invalidated one intermediate run. The final stable rerun passed.

Failing regressions drove fixes for untrusted comparison fields, decisions reused after image changes, unrelated guidance, duplicate or ineligible edit counts, historical evidence counted as live on same and different revisions, action comparisons counted per cause instead of per path and the unrelated About gap suppressing recurrence. Tests also cover exact response retention, expiry, withdrawals, one question per unchanged scope, corrupted journals and exports, synthetic versus ordinary guidance, false assistant claims, opt-out and a partial shared cause.

A disposable Chromium pilot using examples/verify-v2 with no governance ran the V6 baseline, mapped three synthetic missing headings, changed 16 px to 14 px, restored 16 px and disabled the extension. Five lookups agreed with the review. Three Adjust results returned to Match. V7 coverage was 3/4 including unmapped About. Original and rollback dashboards omitted usability. No application pilot or native client trial implied.

## V7 final measurement replay

Two proposal preservation checks failed in checks06. D05 replaced Export with Cancel and H07 lost the Pending status. Only the proposed examples were repaired and their two specimen hashes updated. No oracle changes. Chromium 151.0.7922.34 checks07 recorded zero violations. Replayed examples/verify-v7/adjudicate.py on run05/views and run05/unseen-views (--unseen) against checks07/checks.json. Development 40 reviewed, 20/20 detected and confirmed. Exposed repeat 12 reviewed, 6/6 detected and confirmed. Both zero missed blockers, missing cases, false positives, pending judgments or disagreements. The separate boundary batch was captured again. See examples/verify-v7/README.md for protocol.

## V7 deterministic measurement after ca98864

Windows, Python virtual environment, Chromium and ChromeDriver 151.0.7922.34. Targeted unittest runs for v7_measure_test.py (8 passed) and existing capture tests (24 passed). A failed unit test exposed a required-field count check applied to workflow safeguards. Corrected by validating per kind. The initial development run detected all 20 seeded problems including three blockers and left 20 controls clear. The first holdout attempt stopped at H08, an optional-only field. Excluding H08 for diagnosis gave six detections and five clear controls. After a failing regression, the validator distinguishes observed fields, required fields and optional markers. Replay run04 yielded 40/40 development and 12/12 disclosed cases. The second result is a retest after exposure. First boundary run included one pixel below, at and above the measured fit. A later cleanup timeout remains recorded. No live form interactions.

The original Windows bytes of the two oracles match the first checkpoint. Their LF-normalized SHA-256 values for portable replay are 037de952bd57772f5fd01e7044a8368d5bf3c96c1370ccaf71e0e8acd8cdad2a and d7f9869ae3054202c3583c575b240dbbfd47277f3962fb852a924307687b6c2d respectively. Keep the raw and normalized hashes distinct.

## V7 pre-tuning checkpoint

The independent fixture author froze the development and withheld evaluation sets before tuning. Get-FileHash SHA-256 on December 13, 2026 returned 0e534d6e6b5a25fb868bad7e26447a9795a4e41b848dfffb2a02bd43a87df8e7 for examples/verify-v7/expected.json and d1774402c49586dd3fe8e3683540189aaf584c618283fed3af36af0fe081198a for the sealed holdout. Parsed development rows with Python and confirmed 40 distinct IDs, 20 positives, three blockers. Compare digests after LF normalization on checkouts with converted line endings. No detector results at freeze.

## V6 functional closure

David closed V6 as functionally complete on December 13, 2026, using the evidence recorded at `8196107`. The [five native edits](#native-cards-from-8fb567a) each produced a verified repair without the watcher. The [required-field trials](#required-fields) matched 19 presentation and 27 behavior assertions. AC-12 speech remains unverified under the existing deferral.

The [platform limitations](#platform-regression), [security review](#security-and-independent-review) and [three open performance targets](docs/V6-PERFORMANCE.md#open-targets-at-functional-closure) remain part of the record. Functional closure changes no test outcome, measurement baseline or approval.

## Required fields and V6 regression from 8fb567a

Frozen source tree 53ae8f1653adc996896c1f20b031cd6b15916834 before validation notes. All 430 file identities checked against Git. No application, deployment, workflow or branch changes. David accepted required fields and V6A list visuals and usability separately from implementation permission. The earlier list and form evidence remains scoped to the matching synthetic projects.

### Required fields

Read [RF-01 through RF-33](skills/web-style-system/references/required-fields.md). Use the [isolated adapter](skills/web-style-system/references/verify-runtime.md#required-fields) and a new folder. The positive initial and incomplete Save cards in specimens.html matched six Chromium captures of the supplied specimen article at 320, 390 and 1280 CSS px. The reference article was rendered separately to align document origins. The interactive form instead uses an 18 px fixture body token, with a 36 px enlarged text case. Neither size prescribes a project default.

Fresh full Chromium 151.0.7922.34 verification, synthetic revision cb9f3a6872aea8bff5402062590c6cf48876504bc7f53df30b3fd032a28936ca. The 19 presentation captures matched the approved run by hash. All 27 behavior assertions matched. The 12 cases have presentation and behavior evidence. AC-12 additionally needs heard speech, which remains Unverified by owner deferral. Therefore 11 of 12 are fully tested, the CLI exited 2 and no spoken-feedback pass is inferred from focus or description IDs.

The 15 isolated runs counted 332 in-memory draft updates including typing events, five simulated requests, one simulated queue admission and four simulated navigations. Zero invalid submissions, invalid admissions or duplicate effects were observed. No live service, queue or application was exercised. At all three widths the optional dashboard panel matched the approved panel by hash. Chromium opened the report, expanded a result by keyboard and followed a capture link. Existing edit totals were unchanged.

During preparation the exercise caught lost focus after uncertain submission and a false duplicate after a definite rejection. Focus now reaches the persistent service explanation without retry. An amended task after definitive rejection can use deliberate Save again. The adapter checks both. Changed fixtures, external destinations, mismatched counts, reserved fields, duplicate JSON keys, missing observations and unsafe artifact names are refused or shown as unverified. Positive partial event counts are lower bounds, missing counts stay unknown. Prior reports become stale after a fixture or reporter change. Local checksums cannot authenticate a malicious replacement of all evidence and its receipt.

### Privacy checks

Added inexpensive prerequisites before existing credential and path patterns. Every value pattern requires punctuation or whitespace. Every token pattern requires an underscore or the private-key prefix. Keys remain independently checked. The serialized path check uses ASCII JSON and preserves the original boundary expression when a drive separator or home prefix is possible. No skips of file reads, receipts, report validation, digest checks, journal order, opt-outs or token boundaries. No persistent cache or new dependency.

A prototype rejected by the new test missed a fine-grained token prefix. The final filter matched 18,000 prior decisions on deterministic nested strings and keys including Unicode, path boundaries and synthetic credential examples. The earlier exploratory timings do not establish an end-to-end pass.

### Security and independent review

Gitleaks 8.30.1 found no leaks in 85 reachable commits or the frozen export. ClamAV 1.5.5 with freshly updated official signatures reported zero detections on 430 files. Strict pip-audit 2.10.1 found no known advisories on the 10 documentation pins and four direct optional audio pins. Unlisted audio transitives were outside scope. All tools were disposable. No source upload or hosted scan.

CodeQL 2.27.6 security-extended analyzed 100 Python files with no alerts and 44 JavaScript/TypeScript files with six previously reviewed alerts. Both databases reported two Actions files. The three verify_dashboard.mjs assignments at 47, 388 and 427 receive paths constrained by the producer to hexadecimal IDs, fixed artifact keys or restricted image names. The three alerts in tests/list_metrics.test.mjs at 42 and tests/catalog-preview.test.mjs at 59 and 99 are negative assertions. The additional local pattern hits at tests/page_audit.test.mjs line 55 and tests/verify_metrics_test.py line 19 are fictional refusal cases. No scanner suppression was added.

Reviewed the new fixed relative dashboard link, PNG filename and viewport restrictions, escaped output and regeneration check. Independent review found that unobserved behavior could be paired with synthetic zero counts and that ambiguous JSON keys were accepted. Fixed both and rejected detached results. All 12 required-field tests and the new Chromium run exercised the final source. No confirmed unresolved security findings in the reviewed scope.

### Equivalent-session limit

Rechecked the [previous five pairs](#equivalent-sessions-on-f92da77). The median fresh total of 46,265 tokens permits at most 18,506 tokens at the requested 60 percent reduction. The smallest first input alone was 22,975. The unchanged median was 46,286. The client does not yet know reuse at first input. No new equivalent-session starts were taken. Native editing turns and model-free local verification are distinct workloads. No equivalent-session savings credited.

### Platform regression

Windows on a disposable frozen export, one Chromium session. Node passed all 129 tests. Python discovery ran 501 in 433.920 seconds. 499 passed, verify_state_test.InventoryTest.test_invalid_input_and_links errored creating a file link with WinError 1314 and style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported skipped. The Windows Python command therefore failed. No Windows security or privilege changes.

In an offline non-root Alpine guest, 76 inputs matched the export. Both real file-link tests passed. During concurrent work the long-label case timed out, leaving 24/25 passes before an outdated guest harness count check. Corrected the external count from 13 to 14 to include the new privacy test, required the 12 RF unit tests and kept every test and timeout unchanged. After competing work stopped, all 39 passed with zero skips (two links, nine inventory, 14 metrics and correction, two hashing and 12 required-field tests). Both link controls, four ordered sizes and all 22 injected error positions also passed. This does not prove performance under simultaneous host workloads.

### Privacy filter replay

The same 52 values from a 25-receipt retained V6 history (217,598 serialized characters) were replayed through the old and final filters in alternating order over 20 rounds. Median elapsed per set fell from 25.92 ms (18.10–34.46) to 14.43 ms (9.49–18.31). This isolates privacy screening. It does not measure process startup, filesystem work or full lookup performance.

### Native cards from 8fb567a

Five ordinary local Codex edits in a fresh fictional project with the three reviewed native hooks and no watcher. All 95 installation and fixture blobs, the ten original reference inputs and 121 pins were checked. Same 390 by 844 card views, full Chromium 151.0.7922.34, three sessions maximum. The initial baseline passed 64 checks. Each edit introduced the approved shared CSS defect and yielded one receipt after automatic correction. Every recheck passed 64 checks and the 48 clean PNGs including baseline matched the approved references. All 88 sessions captured and closed with no blank startup URLs.

| Edit | CSS write to receipt ms | Stop ms | Internal ms | Recheck ms |
| --- | ---: | ---: | ---: | ---: |
| D1 | 21680.136 | 19024 | 17360 | 8321.205 |
| D2 | 23945.469 | 20916 | 18844 | 8581.489 |
| D3 | 24150.614 | 21402 | 19234 | 8667.283 |
| D4 | 23277.141 | 20904 | 18594 | 8433.354 |
| D5 | 21591.150 | 19720 | 17407 | 8417.509 |

The median was 23.277 s, later four 23.611 s. All five missed the 20 s end-to-end requirement. Median Stop was 20.904 s, internal review 18.594 s and whole turn 43.819 s. No substitution of internal time for the requested interval. The original review and recheck medians were 9.781 s and 8.433 s, compared with a 462 ms patch median. The initial browser session command median was 859 ms and navigation median 400.5 ms. Do not remove fresh capture or recheck to reduce this cost.

One failed command preceded each edit. D3 had a single PostToolUse event. The independent observer confirmed the change and receipt. Journal metadata captured all 15 publications, full-content observation missed D1 prepared but saw applied and verified on every turn. Across these editing turns usage totaled 535,416 tokens including 442,368 cached. This was not an equivalent-session experiment.

Writing was disabled, all four temporary trust entries removed and zero active project hooks confirmed through a fresh client. Only the six expected cleanup changes appeared in a 1,742-file inventory. No driver, local service or trial profile remained.

## V6 evidence reading from bc28733

In worksheet_io.py, file_hash opens each file once for unbuffered binary reads of at most 65,536 bytes. It consumes short reads and returns the SHA-256 digest only on explicit EOF. A stalled read or I/O error cannot return the digest of a prefix. The same validators still resolve paths, check ownership and digests, and reread source and state. No cache, skipped artifact, profile change or new dependency. Refresh installed skill copies and repeat setup because this helper is fingerprinted.

Tests in evidence_hash_test.py cover boundary sizes, changed tails, fragmented reads and late failure. Independent review covered 56 calls in 15 modules, 21 fragmented inputs, five injected failures and eight concurrent non-BMP Windows path reads. A trailing-byte mutation changed the digest and a missing file failed as required.

### Separate retained-history diagnostics

The screening harness compared file reads, overlapping fingerprint computation, scheduling of optional timing reads and combinations on the same retained 25-receipt history. Only the file read candidate proceeded. In 12 alternating fresh-process rounds on each of two Windows histories, the read-only prototype measured 410.055 versus 431.410 ms and 367.955 versus 391.825 ms for the earlier V6 implementation. The respective V4 controls were 314.375 and 263.360 ms. Each comparison confirmed 742 unchanged files and identical V6 responses apart from the governance observation timestamp. These are diagnostic readings. Use the separate matched series for acceptance.

### Browser diagnostics

Manual screening used the same eight independent full Chromium sessions and 64 checks per round on the approved card views. With --window-size=390,844 four views reported blank startup URLs. With --disable-gpu-rasterization one was blank and all seven rendered images differed by 5,589 to 6,083 pixels. With --disable-extensions and --no-default-browser-check the evidence matched. In five alternating pairs the latter combination was slower in every pair, median 7.0125 seconds (6.3364–8.1761) versus 6.6182 (6.3246–7.4726) for the control. All 80 paired images and measurements agreed. Across screening and comparison 120 sessions closed. No changes to browser options, retries or deadlines.

### Equivalent-session evidence

The ten archived sessions have the same request and tool protocol within each pair, identical first-call counters and no fresh or repeat indicator in the initial request. Whether the receipt can be reused is established after the model has already consumed more than the target budget. The local verifier can avoid model calls entirely, but bypassing the session cannot count as a saving in the existing equivalent-session comparison. No equivalent-session starts added and no 60 percent credit. The owner deferral of live speech remains in force.

### Native card retest from bc28733

Frozen tree 2e52f7c528dbec172f8a45374fe1e56a95623b45. Verified all 90 fixture and skill blobs and byte-identical installation. Full Chromium 151.0.7922.34. Three-session limit. Exact original ten ce545b1 training-plan, standard and image files. 390 x 844, matching roles and states. Initial manual baseline d9f94eaab046415491c8adf245b269bc passed 64/64.

Exactly five ordinary Codex editing requests. Three exact reviewed project hooks active, watcher inactive. Each edit changed only the third field in site/cards.css from 16px to 14px. One failed then one completed command event preceded each successful file change. No manual verifier invocation by the client. Exactly one receipt per turn. 48 Match and 16 Adjust at original Stop review, 64 Match after repair each time. No rollbacks, skips or duplicates. All 48 clean PNG hashes including baseline matched approved references. Checked all 11 run artifact hashes. Three journal publications per turn from metadata. Independent full-content observer directly confirmed applied and verified in all turns and prepared on D3 and D4 only.

| Edit | CSS write to receipt ms | Stop ms | Browser span ms | Internal review ms |
|---|---:|---:|---:|---:|
| D1 | 23150.469 | 19100 | 15417 | 17312 |
| D2 | 21746.253 | 18594 | 14966 | 16766 |
| D3 | 23015.808 | 20721 | 16811 | 18610 |
| D4 | 21849.900 | 19308 | 15308 | 17125 |
| D5 | 21704.790 | 19408 | 15121 | 16969 |

All five passed functional checks. All five exceeded 20 seconds. Median 21849.900 ms, later four median 21798.077 ms. Stop median 19308 ms. Whole turn median 44207.28 ms. Driver span is first InitSession command to last Quit response during Stop. Driver totals include baseline, 88 starts/screenshots/quits, no blank URLs or timeouts, peak three outstanding. Token usage 544464 incl 444800 cached, not equivalent-session data.

Cleanup verified all 116 pins, disabled writing, removed four client trust entries, active project hooks zero in a fresh client, no remaining listeners or trial profiles. Exactly six expected adapter and policy changes after 1737-file inventory.

The median internal review took 17.125 s. The browser span median was 15.308 s. In every case the receipt followed the file change by more than the Stop duration. Neither the internal review nor Stop substitutes for the requested end-to-end timing. Five successful edits demonstrate this series only. Earlier intermittent failures remain part of the record.

### Platform checks from bc28733

The mutable Alpine index differed from the prior archive, so preparation stopped before guest execution. Verified the new index (SHA-256 f4b926165eb65e27188591420cd0a8131ae7a114a9dd4a4ea2f2e4c7e7001b98) with the original pinned Alpine public key. All 19 APK filenames still matched. Verified all prior payload hashes for 19 packages, the kernel and four wheels as well as QEMU and the 7-Zip tools. No dependency or test changed to accommodate the index update.

On the frozen 423-file export, node --test passed 128/128 on Windows. With one Chromium session, python -B -m unittest discover -s tests -p "*_test.py" -v ran 488 cases. 486 passed, verify_state_test.InventoryTest.test_invalid_input_and_links errored at link creation with WinError 1314 and style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported skipped. This is not a clean Windows run.

In the offline non-root guest both real file-link cases, their controls and nine additional inventory cases passed on the first run. The long-label subprocess in verify_metrics_test exceeded its unchanged 10 s deadline during concurrent host work, ending the guest run with an error. The same case passed on Windows.

After the Windows suite and scanners stopped, the same offline guest passed all 26 tests including the long-label case and both new hash tests, plus ordered reads and all 22 injected failure positions. No test or timeout changes. This establishes a clean isolated repeat, not reliability under load.

### Security checks from bc28733

Gitleaks 8.30.1 found no matches in the export or 84 reachable commits. ClamAV 1.5.5 with refreshed official signatures found no infections in 423 files. Strict pip-audit 2.10.1 reported no known advisories for the ten documentation pins or four optional audio pins. Unlisted transitive dependencies of the audio tools were outside scope.

CodeQL 2.27.6 extended analysis covered 96 Python files with no alerts and 42 JavaScript/TypeScript files with six inherited alerts, with both databases also reporting two Actions files. No suppressions. Review dismissed three verify_dashboard.mjs alerts at lines 47, 388 and 427 because the producer constrains IDs and filenames and escapes embedded JSON. Two catalog-preview.test.mjs alerts at 59 and 99 and one list_metrics.test.mjs alert at 42 concern negative assertions in tests. Nine focused JavaScript tests passed. No generator or path validator changed. All 423 blob identities agreed before and after scanning.

## Screen reader speech deferred by owner

After the 3b63b81 checkpoint on December 13, 2026, David moved the live spoken feedback exercise to future expansion. Its result remains unverified. Preserve the earlier lock-screen observations, keyboard and focus evidence and visual decisions. If resumed later, test initial focus, failure and retry announcements on an unlocked desktop with a real reader, including omissions or repeated speech. This changes only the scope of V6 acceptance. No test, result, approval or application behavior changed.

## V6 driver capacity and Stop guidance from a2d6a79

### Reproduction and findings

Starting commit a2d6a79. The working source export before validation notes was 164f8dadf3d836dea0c78aeab691bdbb0ff7218b, 422 files. No application project, deployment or changes to prior approvals.

Reproduce the targeted tests with python -B -m unittest discover -s tests -p PATTERN for verify_sessions_test.py, verify_capture_test.py, correction_pipeline_test.py, verify_stop_summary_test.py and verify_host_test.py. The browser cases use simulated driver failures to test inaccessible conditions independently of native timing.

Earlier full Chromium driver transcripts showed five outstanding transactions at configured limits two and three, measured from InitSession command to Quit response. This is not a count of live processes. In the three-session trial the next startup arrived with three previous shutdown replies still 22.880, 9.357 and 22.757 seconds away. A missing or late response does not release capacity. No timeout extensions, new retries or suppressed comparisons. Three new failure cases first admitted extra work. Separate failed-start rollback testing reproduced two startup calls before the fix and one after. The test requires the pre-repair bytes to return and all three restored measurements to remain Unverified. A clean new invocation has its own guard. If driver capacity is uncertain, stop using that driver and restart the dedicated local service before the next review. No automatic kill or persistent lock on unrelated processes.

### Token evidence

Offline replay covered 21 earlier outcomes. Fourteen verified results stayed silent. Seven blocked results retained the correct three counts, scoped ledger, dashboard link, prohibition on application writes and the existing continued-Stop suppression. Block messages measured 347–348 bytes. The generic fallback rejects untrusted or malformed values without printing them. This does not measure model consumption.

Across the 15 historical ordinary card edits, the seven blocked turns had 31 subsequent command events and 53 subsequent PostToolUse events. Their median was 334,306 tokens, versus 113,847.5 for eight verified turns with no further commands. Failed verification and different follow-up work prevent a like-for-like inference. The existing five equivalent-session pairs remain 46,265 fresh and 46,286 unchanged at median. Initial input alone exceeded the 18,506 ceiling. The ten authorized starts are exhausted. No new equivalent-session starts or 60 percent savings claimed.

### Lookup investigation

Used the preserved five-cycle V6A workload at 25 receipts for diagnostics, without changing acceptance workloads. An experimental handle-bound Windows reader lost the required strict resolution error on an artifact. The existing test_unresolved_artifact_never_counts_as_evidence exposed it. An independent non-BMP folder test also reproduced incorrect path length handling. With the original artifact checks restored, five alternating diagnostic reads gave 371.22 ms median for unmodified V6 and 366.69 ms for the journal-only prototype. V4 was 252.76 ms. All 742 retained files were unchanged. The small gain did not justify a new Windows-specific reader. Both prototypes were excluded from the package. These timings cannot replace a balanced end-to-end benchmark.

The foreground safety check encountered the Windows lock screen. No NVDA launch, speech logging, recording or new download. Screen reader speech remains unverified.

### Platform regression

From the immutable export on Windows 11, node --test passed 128/128. Python 3.12.14 with -B -m unittest discover -s tests -p "*_test.py" -v ran 486 tests in 355.147 seconds. There were 484 passes, one WinError 1314 in verify_state_test.InventoryTest.test_invalid_input_and_links and one skip in style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported. The original strict artifact test passed. Earlier sandbox setup did not allow creating the Windows test junction or installing the temporary Node instructions. Host tests used the approved temporary root and existing tools.

On the same source, pinned non-root QEMU/Alpine with no networking, Linux 6.18.67 and Python 3.12.16, both file-link tests and regular controls passed. Nine inventory and 13 metrics/correction tests passed. Ordered history and all 22 injected failure positions passed. Guest exit zero. The Linux subset does not replace the Windows browser suite.

### Five ordinary card edits

Verified 90 fixture and skill blobs and byte-identical installation, the same 390 × 844 fictional references from ce545b1, Chromium 151.0.7922.34, three-session limit and three project hooks. Watcher inactive. Baseline db11be231ffe469dac0240c32f0cab1c passed 64/64. Each ordinary request changed .third-field in site/cards.css from 16 px to 14 px. Five turns, one automatic receipt each, no manual verification command inside the editing turns.

| Edit | Original Match / Adjust / Unverified | Result | Edit to receipt ms | Patch ms | Recheck ms |
|---|---|---|---:|---:|---:|
| D1 | 42 / 14 / 8 | Skipped | 44816.420 | — | — |
| D2 | 48 / 16 / 0 | Verified 64/64 | 24579.002 | 436.034 | 9044.218 |
| D3 | 48 / 16 / 0 | Verified 64/64 | 24794.729 | 448.009 | 8243.399 |
| D4 | 48 / 16 / 0 | Verified 64/64 | 23223.881 | 432.248 | 8572.020 |
| D5 | 48 / 16 / 0 | Verified 64/64 | 22296.415 | 430.778 | 8409.346 |

Across all five edits the original review median was 9828 ms (8437–37547), internal verification 18687 ms (17172–37547), Stop 21260 ms (19561–41167), and whole turn 45781.05 ms (42676.16–153243.61). Stop includes verification. Adding these intervals would count the same work twice. The four successful patches had a 434.141 ms median and rechecks 8490.683 ms. The skipped edit had no patch or recheck.

All-edit median 24579.002 ms, successful median 23901.442 ms. Later median 23901.442 ms. All exceeded 20 seconds. D1 timed out on viewport configuration for documents_pending. ExecuteCDP returned a renderer timeout at 26043 ms and Quit responded in another 5366 ms. CPU 84–88 percent with 1.2 GiB free sampled near the end, insufficient to establish causation. Stop blocked then stopped on follow-up. After the failure audit, a separate manual reset restored only the fault and verified 64/64. All 48 clean screenshots across six reviews matched retained images. All 88 starts had Quit responses, 87 screenshot responses, no blank GetUrl, peak three outstanding sessions. No uncertain shutdown occurred in this series, so only the synthetic tests exercise the new guard. Metadata reflected three journal publications per successful repair. Only D4 prepared was directly sampled. Eight tool failures. Session counters totalled 811,226 including 703,232 cached. The skipped turn used 380,327. No savings inference. Confirmed 116 pins, revoked writes and temporary trust, verified zero active project hooks and six expected cleanup changes among 1,728 files.

See the [matched series](docs/V6-PERFORMANCE.md#driver-capacity-follow-up-from-a2d6a79) for the separate small-project timing protocol.

### Security review of the driver and Stop changes

All 422 source export blobs matched before and after inspection. Gitleaks 8.30.1 reported no matches in the exported files and 82 commits. ClamAV 1.5.5 found no infections. Strict pip-audit 2.10.1 found no known advisories for ten documentation pins or four direct optional audio pins. Audio transitives were outside the audit. Local CodeQL 2.27.6 security-extended covered 95 Python files, 42 JavaScript/TypeScript files and two Actions files. Zero Python or Actions alerts. The six JavaScript reports were identical to the prior reviewed output. Three dashboard paths rely on restricted filenames, run IDs and escaped generated content. Three negative assertions check synthetic unsafe URLs. No changed source on those paths, nine focused tests passed and no suppressions added. No confirmed scanner findings in this scope. GitHub-managed configuration unchanged.

## V6A shared list controls from 70d3168

### Reproduction and boundaries

Use the [fictional fixture](examples/verify-v6-lists/README.md) on a disposable project. No consumer application or private design package is needed. Run the following from the checkout with the existing pinned tools, a dedicated local ChromeDriver and WSS_CHROMIUM_BINARY set. Use a new destination every time.

```
python -B -m unittest discover -s tests -p "list*_test.py"
node --test tests/list_metrics.test.mjs tests/correction_dashboard.test.mjs
python -B tests/list_controls_browser.py http://127.0.0.1:9515
python -B tests/list_repair_browser.py ../fresh-list-repair http://127.0.0.1:9515
```

Use the existing pagination guide and component decisions for comparison. On each list, bind the required roles, component, variant, record selector, expected page, IDs, counts, labels and supported options in the listControls rule. Pin the standalone synthetic approval and the exact Chromium reference for that context. Compare controls only under the same page state, viewport, browser and scroll. A field name in markup is a discovery hint. Static hints can miss dynamically generated controls. Review unmatched scopes side by side, ask the owner once about the shared presentation and affected pages, and keep other pages independent. An absent optional control adds no required view. An unmeasured required role prevents clearance.

Default verification does not write application source. Preview shows the proposed declaration. Automatic mode needs explicit rule and file scope and an attributable existing CSS source. No automatic behavior edits, added selectors, sorting, changed queries or modified data. Synthetic form capture is limited to approved fictional fixtures with declared fields. Ordinary sensitive forms remain outside this exercise. Review coverage gaps for missing approvals, unsupported presentation differences and behavior failures. Use the correction journal and original, recheck and restored ledgers to diagnose a rollback. Revoke the grant with correct.py verify. Resolve conflicts before recovery and preserve concurrent edits.

### Windows Chromium 151.0.7922.34

- Manual reference run 5e2ed97383524b92a98da77e1df8c86b measured seven matches. The 14 px shared fault at 96c2cd82d2874be9b5064fc7d456fcfa affected four buttons on two lists. Recheck 8bcbb6df4a8f45ff96f0df1a3e2ca5bb restored six matches. Gallery did not consume that declaration.
- The pre/post exercise recorded 97 assertions and 23 screenshot hashes per pass. Both measurements files had SHA-256 8eb007213dbe00daf4dff0963e4764da9fe2056651f22eaf25b8bca31d9e677a. This covers keyboard, focus, paging boundaries, counts including empty records, ID order and ties, filtering, search, optional sizes, refresh, history, pinch zoom and reflow. It does not establish actual screen reader output.
- With the watcher inactive the separate rollback exercise previewed without writing, repaired twice, then served duplicate IDs on Orders only during recheck. Original 84c62dcdc8b14df79195c89d90256806, failed recheck 752ca872aa8a40818366dea0b2984442 and verified restoration c0ae647232584b5ab71bcc4c43810ef5. The deliberately faulty CSS returned exactly to its pre-attempt bytes.
- Count primary receipts separately from intermediate repair attempts. The rollback series measured pagination 14/14, page size 6/6, search and filters each 14/14, sorting 12/12. Four mismatched primary pagination views, six recurring views, four verified views across two successful repair events and six attempted views. The failed intermediate behavior check belongs to the Recheck ledger under Corrections. No primary receipt had that ID failure. The dashboard was checked at 320, 390, 851, 966, 1101 and 1280 px. Actual counts, navigation and evidence links replace the proposal examples.
- Independent review caught synthetic select label disclosure, disabled controls, incorrect recurrence and unknown counts, duplicate role discovery, and an inventory Match despite failed behavior. Regression tests cover these fixes. Chromium rejected 23 negative cases. An initial test harness incorrectly unwrapped the journal twice. The corrected test reads the validated record once. A Windows metrics run failed 25 setup checks on unsuitable temporary paths. All 45 passed with the standard short test directory.

### Ordinary native pager edit

The 421-file staged export was 5829e85f7e207b59f1cb8cf49e94ab7cae4def20 before the validation notes. The trial checked all 90 installed skill and fixture blobs. Three project hooks, inactive watcher, three-session limit, 390 × 844 first page and full local Chromium. A fresh baseline d707e0ca89d649499122a3ee64c33dae matched 7/7. One ordinary request changed only the shared pager declaration. No manual verification commands during the turn. One client tool failure and two completed PostToolUse events. One automatic receipt 26e3cd6df83d44ed8b4e96b704ce050a covered Orders and Documents, 2 Match and 4 Adjust to 6 Match. Both images returned to the approved bytes. Gallery remained unchanged.

An independent observer saw 14 px then 16 px and three journal publications. It directly read applied and verified, not the intermediate prepared state. Edit to receipt 9054.652 ms, request 27481.37 ms, internal 5000 ms, original 2625 ms, patch 206.649 ms, recheck 2147.219 ms, Stop 6100 ms. This single result cannot replace the five-edit reliability series or the equivalent-session protocol. Across baseline and final receipt there were 21 checked of 21 required control groups and four optional absences. Two verified pagination views came from one correction. The independent post-repair exercise passed 97 checks, including 76 keyboard entries, with 23 verified screenshot hashes. Eleven driver starts and quits. Writing disabled, project trust removed and zero active hooks confirmed by a fresh client.

### Security and report review

The staged 421-file export retained every blob identity before and after scanning. Gitleaks 8.30.1 reported no matches in staged files or 81 commits. ClamAV 1.5.5 with refreshed signatures found zero infections in 421 files. Strict pip-audit 2.10.1 reported no known vulnerabilities on ten documentation pins and four direct audio pins. Audio transitives were outside this check. Local CodeQL 2.27.6 security-extended covered 94 Python files, 42 JavaScript/TypeScript files and two Actions files. No Python or Actions alerts. Six JavaScript alerts reviewed and dismissed. Three dashboard sinks depend on generated, escaped data and restricted image paths and run IDs. Two catalog test assertions and the new list_metrics.test.mjs assertion check synthetic unsafe URLs rather than filtering user input. Nine relevant tests passed. No suppressions.

Independent inspection rendered 120 pages in 13 PDFs for the native and rollback series. All 284 non-absent control labels reconciled with Markdown and observed behavior. The intermediate duplicate records correctly failed both Orders range and result checks although six CSS checks matched. The restored ledger retained the original presentation fault.

### Platform validation

Run node --test and python -B -m unittest discover -s tests -p "*_test.py" -v from the exported root. Windows ran 128 Node tests successfully. Python ran 480 in 419.862 seconds with 478 passes, WinError 1314 in verify_state_test.InventoryTest.test_invalid_input_and_links and a skip in style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported. No Windows policy changes.

The offline non-root Alpine guest verified the same source bytes, created a real symlink and ran both unchanged tests successfully, including matching regular-file controls. Nine further inventory tests passed. During concurrent host work the first run timed out in the 10-second long-label subprocess probe. The second run used the identical guest image and timeout after scanning finished. All 13 metrics and correction tests passed, including that probe, plus ordered history and all 22 injected failure positions. Guest exit 0. The timeout remains recorded.

The Windows input desktop reported Default, but the foreground belonged to a lock process. The guarded portable NVDA 2026.3.2 trial stopped before reader startup or speech logging. Temporary reader resources removed. Direct speech remains unverified. No equivalent-session counter trial was repeated. Existing measurements do not demonstrate 60 percent savings.


The [matched performance table](docs/V6-PERFORMANCE.md#v6a-matched-series-from-70d3168) reports all timing samples by workload. Independent checks also reconciled 174 embedded images, 203 PNGs, 203 Markdown links, 193 dashboard paths and 81 ledger checks. Seven rendered PDF pages were manually sampled. The remaining pages had automated inspection only.

## V6 three-session native regression from 52258cb

December 13, 2026. Verified 87 source blobs and the installed payload. A fresh fictional cards16 project used the same fixture bytes and ten frozen reference files as the two-session trial, including eight full Chromium PNGs. Three trusted project hooks, no watcher, three concurrent Chromium 151.0.7922.34 sessions, 390 × 844 guest views in light mode at scale and zoom 1. Every ordinary edit changed the shared declaration from 16 px to 14 px. Five starts, five primary receipts, no replacement turns. The three clean manual baselines include two resets. They do not count as automatic repairs.

| Edit | Review ms | Patch ms | Recheck ms | First Stop ms | Edit to receipt ms | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 9016 | 443.982 | 8737.946 | 19810 | 23441.319 | Verified |
| 2 | 10125 | 415.051 | 36321.059 | 48896 | 51424.946 | Rolled back |
| 3 | 59625 | — | — | 64503 | 72570.611 | Skipped |
| 4 | 8203 | 374.759 | 7750.469 | 18315 | 21339.771 | Verified |
| 5 | 9344 | 399.524 | 8399.535 | 20605 | 22206.766 | Verified |

Three of five edits completed automatic repair. Each successful correction took 48 Match and 16 Adjust to 64 fresh Match. All 48 PNGs across the clean manual runs and verified repairs matched the original references byte for byte. Edit 2 hit a configuration timeout on documents_pending during recheck, with 56 Match and 8 Unverified. The verifier restored the exact pre-patch file digest and modification time before the receipt. A fresh restoration review confirmed 48 Match and 16 Adjust. Edit 3 hit driver cleanup timeouts on documents_existing, documents_pending and documents_synced. Its 30 Match, 10 Adjust and 24 Unverified correctly prevented an attempt. The observer recorded all 14 journal states. Neither failure demonstrated a journal publication defect.

Median edit to receipt 23,441.319 ms, range 21,339.771–72,570.611. First 23,441.319 and later median 36,815.856. Successful median 22,206.766 ms. All five exceeded 20 s. The original reviews all exceeded 3 s. Driver logs including setup and recovery recorded 104 starts and Quit responses, 103 screenshots, no blank URLs, a 26,005 ms configuration command and a 46,886 ms Quit. A retained browser log reported executable access denied during startup. No causal link to the shutdown delays established.

Eight failed client tool events. 1,052,918 total tokens including 907,008 cached. These different editing turns provide no equivalent-session credit. The verifier itself required no model calls. Temporary write permission and four scoped trust settings removed. Zero active project hooks after cleanup. A 1,963-file inventory showed six expected cleanup changes. Services and observers stopped. Local evidence in evidence/wss-522-native-report.md, wss-522-stats.txt and wss-522-cards-turns.

## V6 native regression from ce545b1

These native trials used the original ce545b1 scripts before the short-history change. The [performance diagnostics](docs/V6-PERFORMANCE.md#diagnostics-from-ce545b1) distinguish native measurements, manual reads and experiments.

One disposable cards16 project. All 87 source blobs matched Git after rejecting an initial export with altered line endings. Three reviewed project hooks, watcher inactive, two concurrent Chromium sessions. Five ordinary edits, five primary receipts, no replacement starts. Baseline and the two separate manual resets each returned 64 Match. Timings in ms from first edited bytes to primary receipt. A dash means no patch or recheck was attempted.

| Edit | Review | Patch | Recheck | First Stop | Edit to receipt | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 24234 | — | — | 29391 | 31098.124 | Blank startup URL, 42 Match, 14 Adjust, 8 Unverified |
| 2 | 12375 | 536.415 | 12593.332 | 27960 | 30789.632 | 64 fresh Match |
| 3 | 24766 | 617.313 | 15749.841 | 48580 | 49342.487 | 64 fresh Match |
| 4 | 75297 | — | — | 82862 | 87991.109 | Cleanup timeout, 24 Match, 8 Adjust, 32 Unverified |
| 5 | 11688 | 422.942 | 10233.022 | 25206 | 27475.616 | 64 fresh Match |

Three successful repairs in five starts. No observed rollback. The two incomplete original reviews correctly prevented a write. The independent reader saw prepared, applied and verified for edits 2 and 3. On edit 5 it recorded three publications by metadata but sampled only applied and verified contents. The trial cannot establish universal reliability or prove the cause of earlier failures.

Median 31098.124 ms across all five, 30789.632 ms among successful repairs. Every original review exceeded 3 s and every edit exceeded 20 s. Four exceeded 30 s. The driver logged 96 starts, 95 screenshots and 96 Quit responses including setup and manual work. The slowest Quit response took 59561 ms. A late response cannot clear a failed cleanup. The five turns used 1,102,777 tokens including 959,232 cached. These editing workloads are distinct from the equivalent-session comparison. Local evidence under evidence/wss-ce545b1-cards-turns and evidence/wss-ce545b1-stats.txt.

Eight failed client tool events retained. Correction permission disabled, four project settings removed, temporary services stopped. An initial removal query timed out. A fresh listing confirmed zero active hooks. Six expected changes in a 1,662-file cleanup inventory. No additional starts.

### Short-history candidate

Windows host on the frozen source passed all 127 Node tests and 454 of 456 Python tests. Windows denied the inventory file link with error 1314 and skipped the PDF link case. Both unchanged cases passed on Linux. All 140 records passed in the [five-cycle manual comparison](docs/V6-PERFORMANCE.md#short-history-candidate-from-ce545b1).

Run `python -B -m unittest governance_lookup_test.Lookup.test_small_parallel_history_withholds_rows_until_every_reader_succeeds` from tests. Initial sandbox setup failed before the test body. On the host the previous serial path yielded a row before the fourth reader failed at each size from four to seven. No incomplete dashboard was demonstrated. The existing parallel path checks the entire batch before yielding. The candidate uses it from four entries when parallel validation is requested. It retains the serial mode, four workers, full path and content checks and ordering.

Independent review passed 72 boundary and failure probes. The test's synthetic error label says last receipt. It injects at index 3, which is the last index only at size four. Separate offline Linux probes tested every position. Alpine 3.23, Linux 6.18.67, Python 3.12.16, UID 65534 without capabilities. All 24 targeted link, inventory, privacy and correction tests passed plus four order checks and all 22 injected failure positions. Guest exit 0.

Full scanner input tree `05813b3aa3a24a7c0536a4ad1d410a05bdab8d58`. Gitleaks 8.30.1 found no matches on 407 files or 79 reachable commits. ClamAV 1.5.5 reported no detections. Strict pip-audit 2.10.1 found no known vulnerabilities in ten documentation and four direct audio pins, excluding unlisted transitive packages. CodeQL 2.27.6 security-extended covered 83 Python and 40 JS/TS files and reported two Actions files in both runs. Zero Python alerts. Three existing dashboard URL assignments remain constrained by validated identifiers and artifact names. Two catalog test alerts remain negative assertions. No confirmed scanner finding. Local records under evidence/ceSuite and evidence/scanf92/1213110218.

## V6 journal follow-up from 755a0ce

The new Windows reader test first returned rolledBack where verified was expected. An independent probe also reproduced the rollback while holding the head file. In correction_transaction.py, publication can now wait 10 ms and make **one** additional publication attempt after Windows error 5 or 32. Head writes require the error to identify that rename destination. Before retry, resolve the local paths again, check the expected head state and verify the staged document against its digest. Persistent denial or changed evidence still stops publication. No source edit, browser action or verification is retried. History reads still cannot publish a staged journal.

From tests run `python -B -m unittest correction_transaction_test`. On stable candidate source 32 tests passed, including real readers holding the head, staged source and journal destination. Each brief-reader test checked one corrected review, the final CSS, journal and duplicate edit. Persistent denial retained a readable staged checkpoint. Changed stage and changed head stopped publication. Independent review also passed 13 focused publication probes. An earlier run during live source modification reported a policy binding error. It did not recur on frozen inputs. The first two new refusal mocks also intercepted unrelated temporary writes. They were corrected to test the publication boundary directly.

### Regression and security on the journal change

On Windows, `node --test` passed 127/127. Python discovery with `-s tests -p "*_test.py"` passed 453/455. Windows error 1314 prevented the inventory file-link test and the PDF file-link test skipped for missing privilege. No settings changed.

Gitleaks 8.30.1 found zero matches on 407 staged files and 78 reachable commits. ClamAV 1.5.5 with refreshed official signatures reported zero detections. Strict pip-audit 2.10.1 found no known vulnerabilities in ten documentation and four direct audio pins, excluding unlisted transitive packages. CodeQL 2.27.6 security-extended covered 83 Python and 40 JS/TS files and reported two Actions files in each run. No Python alerts. The same five JS alerts remain at the three constrained dashboard assignments and two negative assertions reviewed below. The changed Python publication helper does not change those flows. No confirmed scanner finding. Local logs under evidence/scanf92/1213101518 and evidence/j755.

Offline Alpine 3.23 under QEMU, Linux 6.18.67 and Python 3.12.16 as UID 65534 without capabilities. The original guest log showed success even though the host log query had an argument error. The harness repeated the link and inventory groups and warmed imports. A separate fresh guest removed those repetitions and the explicit warm-up. In evidence/j755/cold.log both unchanged file-link tests and controls passed, nine inventory tests passed and 13 privacy and correction tests passed, including persistent denial and changed checkpoint refusal. Guest exit 0, 24 distinct tests, no skips. The long-label subprocess kept its 10-second deadline. This is targeted Linux coverage.

### Manual Chromium contention test

Frozen 407-file tree `a93899a9d25ac8a1935a0dd8579969362db221bd`, fictional cards16, manual host, watcher inactive, two browser sessions at a time, Windows regression running concurrently. After the 64 Match baseline, change the shared size from 16 px to 14 px each time. An external test harness held one real file open during the first post-edit rename, recorded the Windows exception and released the handle. The package handled the failure. Each of five trials produced 48 Match and 16 Adjust before one correction, then 64 fresh Match, the exact original CSS and a lookup bound to the new corrected run. The driver recorded 96 starts, screenshots and quits including setup. The separate startup diagnostic still had failures. Correction permission returned to verify only.

| Reader | Windows error | Edit to exit ms | Detection ms | Patch ms | Recheck ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Journal | 5 | 20707.264 | 9688 | 422.330 | 9188.129 |
| Head | 5 | 21060.659 | 9328 | 416.445 | 9586.275 |
| Stage | 32 | 21737.647 | 9844 | 426.899 | 9444.844 |
| Journal | 5 | 21806.238 | 9781 | 434.395 | 9395.657 |
| Head | 5 | 22134.203 | 9718 | 440.167 | 9528.627 |

Every detection exceeded three seconds and every repair exceeded 20 seconds. This controlled manual test establishes recovery from brief contention. It does not establish the cause of the three earlier native rollbacks, replace native measurements or change any approval. Local records under evidence/j755-cards and evidence/j755/cards.log.

The [performance diagnostics](docs/V6-PERFORMANCE.md#windows-diagnostics-from-755a0ce) cover Chromium startup, history validation and the equivalent-session token floor. No change to browser timeouts, session scheduling, evidence coverage, model settings or acceptance thresholds.

## V6 follow-up from f92da77

### Native timing on the original checkpoint

The native trials used the original f92da77 package in two fresh fictional projects, Chromium 151.0.7922.34, three reviewed project commands and no watcher. These measurements do not cover the later privacy patch. Table reviews used three independent sessions. Card reviews used two. Manual setup and fault resets did not count as native repairs. Times are milliseconds. The edit clock begins with the first edited bytes and ends with the primary receipt.

| Table | Original review | Patch | Recheck | Stop | Edit to receipt |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 2641 | 181.655 | 2268.820 | 6047 | 10342.235 |
| 2 | 3594 | 182.975 | 2348.453 | 7265 | 10812.242 |
| 3 | 2797 | 192.503 | 2588.698 | 6737 | 11726.771 |
| 4 | 2656 | 183.438 | 2540.022 | 6429 | 9432.760 |
| 5 | 2719 | 195.151 | 2649.415 | 6801 | 10837.731 |

Five initial 14 px edits produced five verified 16 px corrections and five primary receipts. Each had three original Adjust and three fresh Match. Median detection 2719 ms with one overrun in trial 2. Median edit to receipt 10812.242 ms. No claim of universal reliability or speedup from one earlier sequential observation.

All five card edits yielded 48 Match and 16 Adjust across eight views. Edit to receipt took 23.798, 32.962, 24.659, 25.544 and 24.121 seconds. Only the last two completed the shared correction with 64 fresh Match. Both exceeded 20 seconds. The first three restored the exact 14 px edit before saving a corrected review. The second exceeded 30 seconds and Chromium returned blank URLs for recent_saved and recent_pending during restoration. That review retained 36 Match, 12 Adjust and 16 Unverified with restorationVerified false. The other two restorations confirmed the original fault. Three separate manual resets each returned 64 Match. No failed attempt counts as a successful repair.

A Windows control using the real journal and a simulated successful recheck reproduced error 5 when replacing an open journal. Closing the reader allowed publication. Recovery restored the original and a duplicate ID did not attempt a second patch. During the last two live trials the independent observer used metadata during journal publication and verified full journal and head checksums afterward. Intermediate contents were unobserved. Contention is plausible but the live cause remains unproven.

Order C1 D1 D2 C2 C3 D3 D4 C4 C5 D5, C for tables. Ten primary receipts for ten edits, 156 browser sessions closed including setup and resets, 154 screenshots. Native counters totaled 1,919,100 tokens including 1,679,616 cached. These different tasks do not establish savings. Temporary project trust, adapters and correction permissions removed. One cleanup query timed out before a fresh listing confirmed zero active approvals. Local records include wss-f92-native-report.md, wss-f92-stats.txt and f92/race.log under evidence.

### Equivalent sessions on f92da77

Five manual fresh and unchanged pairs consumed exactly ten approved starts. Alternate LF and CRLF in the fictional shared header for fresh input, then retain source, references and receipt for repeat. Same ephemeral read-only configuration, compressed skill paths, gpt-6.3-astra low effort, default tier, prompt, tools and answer. Each thread used one real verifier call and two reconciled model counters. No hooks or watcher. Three fresh Match became three reuses. About remained Unverified. All 21 Chromium sessions including setup captured and closed. The manual adapter was removed.

| Pair | Fresh tokens | Unchanged tokens | Initial input each |
| --- | ---: | ---: | ---: |
| 1 | 46273 | 46294 | 22975 |
| 2 | 46263 | 46284 | 22975 |
| 3 | 46271 | 46292 | 22975 |
| 4 | 46265 | 46286 | 22975 |
| 5 | 46254 | 46275 | 22984 |

Median verifier time fell from 9.109 to 1.250 seconds. Median whole turn fell from 17.852 to 11.602 seconds. The first three repeats exceeded one second in the verifier. Median tokens increased from 46,265 to 46,286. All five repeats added 21 second-call input tokens. The 60% reduction would require at most 18,506 total tokens, below the median first input alone. Trimming verifier output cannot meet that target in this configuration. Local counters and artifact reconciliation are in evidence/usagef92/results.json and audit.json. No billing inference.

### Long labels

The former unanchored privacy check searched every suffix of an uninterrupted label for an email address. A 65,536-character label exceeded a 10 s subprocess deadline. For a presence check, any nonempty local part has an allowed final character immediately before the at sign. That single character was also sufficient under the prior expression. Check the domain with the same character classes and require the same dot and suffix. Scan paths and credentials independently, including nested values and serialized keys.

Run `python -B -m unittest verify_metrics_test.PrivateLabels -v` from tests. On Windows the first run timed out and the amended run passed both tests in 0.174 s. The new predicate matched 1,323 synthetic comparisons. An independent check matched outcomes and error messages on 7,200 cases. These are separate sets, potentially overlapping. They establish no end-to-end budget result.

### Candidate regression and security

Checked 407 tracked blobs from tree `843fa8deb79051d890dd80c7863faf276282d001` before the documentation update. The Windows sandbox run recorded 124/127 Node passes and 120 Python failures, six errors and a skip among 450 tests, including denied hard links and instruction setup failures. On the same export outside the sandbox, 127/127 Node and 448/450 Python passed. Windows denied creation of a file link in test_invalid_input_and_links (1314) and skipped test_symlink_image_escape_is_rejected_if_supported. No Windows privilege changes.

Offline Alpine 3.23 under QEMU, Linux 6.18.67, Python 3.12.16, UID 65534 without capabilities. Both real file-link tests and controls plus nine inventory tests passed. Of 11 additional privacy and correction tests, the new long-label subprocess exceeded its 10 s deadline during the first concurrent run. A separate diagnostic measured 6.13 and 6.05 s for imports alone. Correction from the 755a0ce follow-up. Both subsequent runs passed all 22 distinct tests, but even the log named cold.log contains import warm-up and repeated file-link and inventory checks. Neither proves cold performance. Original deadline and assertions intact. This is targeted Linux coverage. Windows and guest logs are under evidence/f92, including linux/guest.log, warm.log and cold.log.

Gitleaks 8.30.1 found no matches in the export or 77 reachable commits. ClamAV 1.5.5 scanned 407 files with refreshed official signatures and no detections. Strict pip-audit 2.10.1 reported no known vulnerabilities for ten documentation pins and four direct audio pins. Unlisted transitive audio dependencies remain outside scope. CodeQL 2.27.6 security-extended covered 83 Python and 40 JS/TS files, reporting two Actions files in each run. Zero Python alerts. Five inherited JS alerts were reviewed. Three dashboard assignments at lines 46, 387 and 426 receive constrained artifact names and validated run identifiers through escaped snapshot serialization. Two catalog preview tests at lines 59 and 99 assert rejection. No confirmed scanner finding. See evidence/scanf92 for local results.

## V6 candidate from 5b28327

Windows, pinned Python environment, dedicated Chromium 151 and matching driver. Fictional projects only. No background watcher. These interim checks apply to the indicated stages, not to a later release.

1. Before visual work, 44 Node discovery and verification checks plus 5 audit input, 24 stage-one and 2 guided journey tests passed. A trial upgrade from the archived checkpoint retained history and required setup again.
2. Manual table trial with sequential capture and a full baseline showed 3 Match and About Unverified. Verify only at 14 px and Preview at 15 px each retained 3 Adjust without changing the CSS. Automatic restored 16 px with 3 fresh Match in 13.04 s including history inspection. Repeat produced no second repair. Offline service yielded 3 Unverified without a write. A subsequent connected change repaired in 12.10 s. These are spot observations, not native or benchmark evidence.
3. Chromium card trials at approved fictional 14 and 16 px restored 64 matching checks per direction. The separate nine-cause sequence retained 9 verified repairs, 0 failed and 0 duplicate. Each ended with 64 fresh matches. Counting only differing properties corrected 688 reported recurrences to 16, independently counted from the original measurements. The 832 historical typography observations are not unique fields. Nested CSS retained Adjust without source writes. An earlier concurrent cleanup timeout remains a failed attempt.
4. The initial Windows candidate ran `node --test` (125 passed) and `python -B -m unittest discover -s tests -p "*_test.py" -v` (429 run in 291.817 s, 427 passed, one file-link privilege error, one skip). A focused test run detected package changes during capture and withheld results. A frozen copy passed 65 correction tests including interrupted observation, publication restart and failed restoration checks. Later dashboard checks passed 8 Python and 9 Node cases. At 1280, 390 and 320 CSS pixels, Chromium decoded 64 images and resolved all 84 correction links per width. Keyboard disclosure worked without horizontal overflow.

5. The two-direction exercises used saved, pending, synced, refreshed and reopened states with isolated session storage. The second consumer displayed the synchronized receipt. Enlarged and localized records retained readable text. The 320 × 710 dialog measured 118 × 46 px buttons side by side at x=36 and x=166, y=398. In the constrained state both were 160 × 46 at x=36, y=398 and 456. The 390 and 1280 exercises checked their own references. Focus, labels, contrast, fit, cancellation and stacking were checked separately from speech.
6. Reconciled 27 PDF files against 1,241 ledger checks across the table and nine-repair card exercises. Rendered all 1,545 pages with the pinned PDF renderer. Automated checks compared 2,558 embedded images, 2,731 PNG hashes, 2,731 Markdown links and 1,938 unique dashboard paths. Visually sampled 11 pages. Retained the original recurrence discrepancy separately from the corrected projection.
7. Synthetic regression cases used an actual fictional decision entry against a measured failure and a controlled UTC clock. Repair was withheld one second before expiry and allowed exactly at and one second after expiry. An adopted 14 px variant without a new reference remained Unverified. A separate simulation supplied a corresponding reference and returned 1 Match and 2 Adjust without changing shared CSS.
8. Publication restart tests reproduced lost primary credit and a second attempt after rollback. Recovery now retains the matching measured run. Replaying an old grant, replacing one journal, repeating Stop without a prior observation and supplying a computed value from another sheet all failed the new tests before their corrections. The five focused restart tests and 27 transaction tests passed. Matching a property in Preview requires measured evidence and a reference even when a different property failed. Eleven accounting unit tests passed.
9. [Performance measurements](docs/V6-PERFORMANCE.md) use matched archived inputs with the watcher off. No results from manual work or simulated events count toward native A–G proof.

### Staged V6 package checks

A 407-file export of the Git index (tree 0d24570c8de8f8a4d4337a10298d64fb57a71101, before final documentation updates) was copied to a disposable Windows folder. The skill fingerprint was 8cfd1f3d53263b1383a4472c51ce1447b8f9756cccb9a96559b720b47ccdde92. Tests used Node 26.14.0 and Python 3.12.14.

| Check | Observed result |
| --- | --- |
| `node --test` | 127/127 passed, 8.996 s |
| `python -B -m unittest discover -s tests -p "*_test.py" -v` | 448 run, 446 passed, 1 error, 1 skip in 412.360 s |
| Windows file symlinks | verify_state_test.InventoryTest.test_invalid_input_and_links stopped at WinError 1314. style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported skipped. No privilege change or test modification. The same two tests passed on Linux below. |
| Installation and upgrade | Two fresh fictional Codex project installs had the identical current fingerprint, three exact project commands each and watcher inactive. No native trust, editor session or live result claimed. An archived V5 manual project upgrade withheld the stale lookup and kept original artifacts and decisions byte-for-byte. |
| Manual Chromium | Two sessions, separate clean cards14, cards16 and dialog fixtures. Original and fresh evidence IDs differed. Each edit had exactly one primary result. Corrected revisions changed only the granted CSS relative to the injected defect. Every final source hash matched its clean fixture. Final checks were 64 Match, 64 Match and 9 Match respectively. Each exercise recorded one eligible, one attempted and one verified cause with no duplicate or evidence gap. All three grants were revoked. |
| Dashboard | Actual single-repair snapshot from the new cards16 exercise. Chromium decoded 64 images and found 68 of 68 correction links per viewport. Enter opened the disclosure at 1280, 390 and 320 px. Document width equalled viewport width. The complete images take more vertical space than the synthetic proposal. Snapshot counts differ from the nine-cause replay. |
| Local review | Independent correctness, security and simplicity passes. The local redacted pattern check found no matches in the 36 staged paths. Its additional history pass flagged seven previous test blobs in pack, release-assets and page-audit rejection tests. Manual triage traced those hits to intentionally invalid inputs. This limited check does not replace the requested security scanners. |

The final multi-edit cards16 campaign used two concurrent Chromium sessions per review with the watcher off. The first three typography causes verified. The 1.5 px letter-spacing defect was skipped when Documents saved returned the blank startup URL (35 Match, 21 Adjust, 8 Unverified, no image for that view). Kept the failed evidence. Revoked the grant, manually removed only the injected fault, then verified a clean baseline. Alignment, color, shared button weight and the two 14 px introductions all verified. A distinct 1 px letter-spacing edit then verified under a new grant. All nine prior records remained unchanged.

Independent reconstruction checked all ten cause records, the full baseline and manual restoration, primary receipt ownership, original and corrected ledgers, report hashes, exact changed file and final application hashes. Nine eligible, nine attempted, nine verified, one skipped for incomplete evidence, zero duplicate repairs, zero measured regressions, 16 recurring font-size differences. The scoped 100% rate is not a ten-out-of-ten claim. The earlier skipped view was still Unverified. The final grant was revoked. These manual trials cannot prove native delivery or independently establish total unauthorized writes or false passes outside the observed exercises.

At the initial checkpoint no deployment, native account turns or trust changes had taken place. Retain both startup and shutdown issues in the [timing record](docs/V6-PERFORMANCE.md).

### Resumed validation

**Scoped security review.** On staged tree bdc9b30c957891c1cf46b9e8380eff1ff8c2302d, Gitleaks 8.30.1 reported no matches in the 407-file export or 76 reachable commits. ClamAV 1.5.5 with refreshed signatures reported 0/407 infected. Strict pip-audit 2.10.1 reported no known vulnerabilities for ten documentation pins and four direct optional audio pins. This does not assess unlisted dependencies.

CodeQL 2.27.6 security-extended covered 83/83 Python and 40/40 JS/TS files, with two Actions files reported. After correcting the local diagnostics directory and interpreter selection, Python had no alerts. Five inherited JS alerts were reviewed. The dashboard link and image assignments at verify_dashboard.mjs lines 46, 387 and 426 receive constrained run prefixes, fixed artifact names or validated picture names. The catalog-preview test lines 59 and 99 assert rejection. No reachable issue confirmed in these paths. Managed scanning was unchanged.

David accepted the V6 dashboard visuals and usability after the desktop and mobile comparisons. On December 13 he authorized scoped native trials, disposable scanners and Linux validation. This decision is separate from automatic project write permission and from technical test results.

**Linux file links.** On Alpine 3.23, kernel 6.18.67-0-virt, Python 3.12.16, an offline QEMU guest ran as UID 65534 with zero capabilities. Both original Windows-blocked cases passed unchanged against real symlinks. Nine additional inventory tests and nine policy/preview tests passed (20 distinct tests total, no skips). Inputs matched the indexed source. This is focused cross-platform coverage, not a full Linux suite.

An additional synthetic transaction refused a stylesheet link outside the project and left its target unchanged. The first test harness incorrectly expected another attempt under the rejected edit ID. Retained the failure. The corrected harness required that replay to stay rejected and verified a fresh edit with a regular file. Neither control used a live browser. Guest images and downloads were removed.

**Matched fixture evidence.** The five new dialog projects produced 15 reports. Rendered all 195 PDF pages and reconciled 285 embedded images, 330 PNGs, 420 Markdown links and 270 dashboard paths. All five dashboards agreed with their ledgers and with the single credited cause in each project. These were automated checks. See the [fixture timings](docs/V6-PERFORMANCE.md#five-matched-discovery-and-dialog-samples).

**Native protocol.** Two fictional projects used the staged skill, with the watcher inactive. The first listing exposed eight unrelated plugin hooks. Scoped exclusions were applied in disposable project settings before accepting only the three reviewed project commands. The card project also had a hook-list timeout before a successful preflight. Both client preflights passed. A separate observer recorded source, journal, ledger and receipt transitions outside the projects. Sampling at 40 ms can miss intermediate writes. Client events, file hashes, times and independent receipt checks supplement the samples. Manual baseline and preflight work receives no native delivery credit.

| Table turn | Reconciled outcome |
| --- | --- |
| A, Verify | 14 px remained, three Adjust and one primary receipt. |
| B, Preview | 15 px remained, exact 15 to 16 px proposal, three Adjust and one receipt. |
| C, Automatic | 14 px, three original Adjust. One shared correction to 16 px, three fresh Match and a single primary receipt. |
| F, unavailable driver | Three routes still responded. Three Unverified, no correction, 15 px remained. |
| E, driver restored | Valid 16 px edit retained, three Match without correction. |
| G, interrupted | Interrupted after the edit was observed. No receipt, lookup Unavailable, interruption retained. |
| R, separate recovery edit | 16 px, three Match and one fresh receipt. The missing G receipt remains visible. |

Six completed turns produced six primary receipts. The denominator including G is seven, with one missed and zero duplicates. Across the table project, including its manual baseline with the About gap and the internal original, 8 PDFs, 48 pages, 54 embedded images, 75 PNGs, 75 Markdown links and 95 dashboard paths reconciled. Lookup, original and corrected ledgers and source revisions were checked independently. [Native timing and usage](docs/V6-PERFORMANCE.md#native-table-timings).

**Native D.** In the second project an ordinary edit changed product and location text in the third card to 14 px. Eight views produced 48 Match and 16 Adjust. One shared correction restored 16 px and 64 fresh checks matched. The ledger, lookup and dashboard agreed on one verified cause with no duplicate. There were 19 additional exercise results. Reconciled 3 PDFs, 233 rendered pages, 392 embedded images, 416 PNGs, 416 Markdown links and 318 dashboard paths including baseline and original evidence.

Across both projects all seven completed turns produced one primary each. The interruption remains a separate missed delivery. The trial operators disabled writing and removed the two project trust entries and six hook entries. A private removal check initially omitted the expected policy head update. The revised check verified the two revocation checksums and the exact changed file set. No approval transferred to other projects.

## V5 driver cleanup and history investigation from 082a1d0

### Driver deadline

Explicit headless Chromium now requests a 26000 ms WebDriver pageLoad timeout. ChromeDriver may wait for a pending page before applying viewport settings and serialize Quit behind that wait. The deadline exceeds the existing navigation (12 s) and configuration (24 s) HTTP timeouts. A pending command can now release the driver during the existing 24 s cleanup window. No additional client wait, retry, URL exception or acceptance of incomplete evidence. Other browser paths are unchanged.

With Chromium 151.0.7922.34 a fictional loopback server held a partial startup document open for up to 53 seconds before viewport setup completed. The candidate used the actual amended verifier. The control explicitly restored the original 300000 ms driver setting. One trial per setting.

| Setting | Configuration timeout | Cleanup | Total |
| --- | ---: | --- | ---: |
| Amended | 24.023 s | Succeeded in 2.149 s | 27.29 s |
| Original | 24.031 s | Timed out after 24.018 s | 49.22 s |

Neither session reached target navigation or produced an image. The control left a test browser. Verified the executable, temporary profile, headless flag and driver parent before stopping it. No trial browser remained. A separate 26 s simulation closed in 2.227 s. Shorter 10 s and 18 s prototypes could cut into a successful client window and were discarded.

The three-session comparison used 16 alternating rounds of three fictional 390 × 844 captures with a 90 ms loopback response. Ordinary sessions returned 24/24 captures and the 26 s candidate returned 23/24. One actual startup stall still occurred. The driver trace showed its 26 s timeout and successful Quit. Across both variants there were 47 screenshots, 141 URL responses and 48 successful closes. Overlapping experiments preclude a speed comparison. The change addresses cleanup, not the cause of startup stalls or aborted navigation.

### Read-only validation

An in-memory experiment ran the initial snapshot alongside history validation on matched retained histories. It checked the plan and configuration, joined both operations, and left the final snapshot, receipt and checkpoint checks in place. Twelve rotating rounds per variant produced identical responses within version except for generation time. V5 matched the dashboard. All 1184 file hashes and modification times remained unchanged.

| Instrumented process | Median ms | Range ms |
| --- | ---: | ---: |
| V4 | 416.20 | 372.57–535.17 |
| V5 | 512.54 | 487.14–597.96 |
| Overlapped V5 | 508.04 | 478.35–585.75 |

Discarded the experiment. A 4.5 ms difference did not justify processing historical data before freshness is established. A separate six-run profile of 25 receipts measured 557.00 ms median serial elapsed and 259.31 ms with the existing concurrent reader. In the serial profile, 330 local path checks took 279.07 ms, 100 state loads took 116.92 ms and 280 file hashes took 87.79 ms. These are instrumented phase medians during other work, not acceptance measurements. Retained all path, ownership and integrity checks.

### Equivalent session limits

The local Codex 0.177.4 app-server schemas support a precomputed toolOutput. Both historical results survived a lossless JSON round trip (562 fresh and 609 repeat characters before wrapping). This did not submit a turn. Supplying a precomputed result in place of the one required verify_training call changes the measured task. Even with just 15 output tokens, the historical 20774-token budget would leave 20759 for all input, 5058 below the observed first repeat input alone. No new account usage or token savings claim. A different protocol needs a separately measured baseline and equivalent verification.

### Matched two-session comparison

Five alternating manual pairs used V4 1f3801c and the amended V5 export, watcher off, Chromium 151.0.7922.34, 390 × 844 and matching input hashes. Each project accumulated 25 reviews and five passing reuses. No new native hook delivery claim.

| Process ms | V4 median (range) | V5 median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 3547.65 (3409.82–4072.71) | 3670.92 (3483.88–3857.01) | +3.47% |
| One edit | 2217.35 (1964.55–2392.88) | 2242.48 (2085.35–2455.87) | +1.13% |
| Shared failure | 3582.53 (3370.13–3987.05) | 3809.90 (3770.27–4710.17) | +6.35% |
| Repeat failure | 3589.13 (3467.23–3971.73) | 4033.90 (3673.48–4849.70) | +12.39% |
| Restoration | 3736.91 (3503.12–4047.46) | 3974.68 (3679.25–4176.31) | +6.36% |
| Passing reuse | 513.39 (409.69–669.69) | 547.87 (383.99–585.40) | +6.72% |
| Local lookup | 278.47 (252.36–306.13) | 352.78 (256.20–418.05) | +26.69% |

Full review and passing reuse met the 10% and 15% budgets. Lookup exceeded its 320.24 ms ceiling. The dashboard’s paired internal full-review overhead was 2.93%. Dashboard and read-only lookup metrics matched, including 15 eligible edits, 15 fresh verifications, five reuses, zero missed or duplicate receipts and one resolved cause. Three checks matched and one remained Unverified. The final lookup preserved all inventory hashes and modification times.

### Regression and security

Staged export 123a46004ccd1463ce16d12fde787855703d76b6 passed 123/123 Node tests. Windows Python ran 362 tests in 283.523 s. 360 passed, the inventory file symlink test errored with WinError 1314 and the PDF link test skipped. No new Linux run. The 23 capture tests passed separately. Before the change the added simulation failed because the driver deadline was absent. The upgrade from 082a1d0 withheld the stale result, preserved historical artifacts and decisions and produced a new Incomplete receipt.

Local CodeQL security-extended reported 66/66 Python files and zero Python alerts, 38/38 JS files and 2/2 Actions files. Managed setup excludes fork pull requests. The five existing JS alerts covered restricted local URLs at verify_dashboard.mjs 44, 378 and 417 and negative assertions at catalog-preview.test.mjs 59 and 99. Focused checks refused 12 image names, six run IDs and 15 tile URLs. Four unknown artifacts were omitted and four valid names retained. No confirmed reachable issue. pip-audit reported no known vulnerabilities in ten matched pins.

## V5 scheduling and context trials from f1fa3a3

### Chromium readiness and transport

Three concurrent headless Chromium 151.0.7922.34 sessions per round used the same fictional 390 × 844 fixture, 90 ms loopback responses and no style rules. Each series alternated ordinary, candidate, candidate, ordinary, reversing that order for the final series. The first candidate waited two animation frames after viewport emulation and checked that the blank startup document was complete before issuing the single target navigation. The other candidate used ChromeDriver's local debugging pipe alone.

| Candidate | Ordinary captures | Candidate captures | Median round seconds, ordinary / candidate |
| --- | ---: | ---: | ---: |
| Startup check | 36/36 | 36/36 | 2.240 / 2.255 |
| Pipe | 48/48 | 48/48 | 2.055 / 1.990 |
| Pipe, reverse order | 48/48 | 47/48 | 2.465 / 2.490 |

Included the failed 49.46-second round in the final median. One session began startup navigation, then stalled during browser configuration before the target request. Cleanup also timed out. No evidence from that session. The dedicated driver was terminated and no trial browser remained. Across all three series the traces recorded 263 screenshots, 789 URL responses, 263 Quit responses and no ERR_ABORTED events. The startup stall is distinct from the earlier aborted target navigation. Neither experiment demonstrated improved reliability. Retained the original transport and settings. These focused comparisons do not establish full-review or native hook performance.

### Lookup scheduling

On the retained fictional two-session history, compared five schedules over 25 edit records with 15 runs per schedule. A shared queue with six readers taking larger edit files first had the lowest median (260.09 ms versus 303.15 ms with the existing four-reader stride). All 75 results matched in original order. Simultaneous browser work and wide ranges limit this preliminary comparison.

Then ran 15 rotating, alternately reversed rounds of five fresh processes each without the concurrent browser trial. The retained V4 and V5 fixtures matched on candidate hashes, outcomes and reuse over 30 rows. The first preliminary command without the fixture browser environment returned Unavailable and was excluded before starting the complete series. Each measured V5 response matched the dashboard metrics and reported Current. Responses within each version matched except for generation time. All 1184 file hashes and modification times stayed unchanged.

| Instrumented process on retained histories | Median ms | Range ms |
| --- | ---: | ---: |
| V4 | 376.17 | 368.70–458.94 |
| V5 | 499.30 | 486.66–599.85 |
| V5 with exact string shortcut after strict realpath | 492.45 | 482.75–597.10 |
| V5 with six-reader size-ordered queue for the 25 edits | 481.26 | 473.75–513.49 |
| V5 with both | 482.33 | 471.94–540.29 |

The queue saved 3.61% versus V5 but still exceeded V4 by 27.94%. The 15% ceiling was 432.60 ms. Neither in-memory experiment was adopted. File size is an unreliable proxy for evidence work, and scheduling by size adds a metadata read before validation. No change to production reads, ordering, exception handling or batch publication.

### Token constraints

Local prompt previews using the same fictional task and two process-only plugin exclusions showed no change from incremental_exec_tools or multi_agent_v2_dynamic_tools individually (55166 text and 29297 serialized tool characters). Combining both with compressed skill paths yielded 52550 and 29297, matching compression alone. Default previews before and after agreed. No saved changes or account starts.

Consider an optimistic hypothetical one-call repeat on the historical pair. Assume evidence costs zero input, keep 15 final output tokens and remove the same d input tokens from each remaining call. The fresh task still has two calls. Meeting 60% requires 25817 − d + 15 ≤ 0.4 × (51935 − 2d), hence d ≥ 25290. Only 527 initial input tokens would remain. This bound depends on the stated assumptions. It does not measure a one-call implementation. Equivalent verification would still require actual evidence, and any new protocol needs a fresh paired baseline. Local lookup without a model turn remains a separate workflow.

## V5 blank navigation from d3d96c0

ChromeDriver returned from Navigate even though the DevTools trace recorded net::ERR_ABORTED. The next URL read returned the blank startup document. The fictional server never received that route. The verifier refused the capture. The updated measurement check identifies this exact blank URL separately without printing any URL. The cause of the abort remains unknown.

### Focused Chromium comparison

Three Chromium 151.0.7922.34 sessions per round, fictional loopback routes, 90 ms responses, 390 × 844 and no style rules. One ordinary round succeeded, then disabling renderer backgrounding gave two captures and one blank URL. Discarded that flag. A separate comparison serialized only the navigation command in the candidate, alternating ordinary, serialized, serialized, ordinary. Successful images shared one SHA-256 digest.

| Series | Ordinary captures | Serialized captures | Median seconds per round, ordinary / serialized |
| --- | ---: | ---: | ---: |
| 24 rounds | 35/36 | 36/36 | 1.95 / 2.07 |
| 40 rounds | 60/60 | 60/60 | 1.965 / 2.06 |

The first series also recorded a blank URL and aborted navigation. All 192 sessions closed. Serialization increased both medians and the second series showed no difference in failures. Kept ordinary scheduling. With the diagnostic in place, 15 additional rounds produced 45 screenshots and 45 Quit responses. These samples cannot establish reliability or replace full review, native hook or speech testing.

### Prompt screening

Local Codex prompt-input previews used the same fictional task, project instructions and two process-only plugin exclusions as before. Skill search alone left all 55166 text and 29297 serialized tool characters unchanged. Combining it with compressed skill paths produced 52550 and 29297, the same sizes previously measured with compression alone. Default previews matched before and after. No account turns or saved changes. The 60% token target still needs comparable measured counters. The Windows session was locked at preflight, so no speech result.

### Lookup profile and regression checks

Two series of ten alternating pairs on retained V4 and V5 histories used fresh processes and the original two-session setting. Timed iterator advances separately from work performed by the caller. Both histories matched on outcomes and candidate hashes. V5 matched its dashboard. All 1184 file hashes and modification times were unchanged. These instrumented profiles are diagnostic only.

| Median ms | V4 process | V5 process | V5 history reads (25) | V5 timing reads (30) |
| --- | ---: | ---: | ---: | ---: |
| During regression | 516.05 | 654.29 | 254.58 | 13.85 |
| After regression | 414.64 | 541.50 | 218.00 | 12.41 |

Even the entire timing phase is smaller than the gap to the 15% budget. Retained all checks.

Export 78239d12c67a3d1fd80ba0a18057e4743dd42804 passed 123 Node tests. Windows Python ran 361 tests with six errors and one skip. Git reported a missing inherited configuration value. With GIT_CONFIG_COUNT=0 for the retest process, the CLI, demo and inventory modules passed 21/21, 10/10 and 15/16 respectively. Across runs 359 passed. Windows denied file symlink creation (1314) and the PDF link test skipped. No new Linux run. All 22 capture tests passed separately, including rejection, redaction and cleanup for blank and private destinations.

CodeQL security-extended covered 66 Python files with no alerts, 38 JS files and two reported Actions files. Five existing JS alerts involved constrained local paths at verify_dashboard.mjs 44, 378 and 417 and negative test assertions at catalog-preview.test.mjs 59 and 99. Local checks rejected 12 image names, six run IDs and 15 tile URLs, omitted four unknown artifacts and retained four valid names. No confirmed reachable finding. pip-audit found no known vulnerabilities in ten pins.

## V5 startup investigation from 689a1fb

### Three-session startup

A dedicated verbose ChromeDriver trace reproduced a failure before the local application received a request. With three simultaneous Chromium 151.0.7922.34 sessions per round, 390 × 844, a fictional loopback page and a 90 ms server delay, nine rounds completed. Round ten had two successes and a browser configuration timeout followed by a cleanup failure. The trace showed initial navigation to the browser startup URL, an empty document and continued polling for pending navigation. Of 30 launches there were 29 screenshots, 87 URL responses and 29 Quit responses. Stopped the leftover test browser. This isolates one startup stall but does not explain every earlier unexpected URL or renderer failure.

With the same checks and launch offsets of 0, 200 and 400 ms, 15/15 rounds completed with 45 screenshots, 135 URL responses and 45 closes. Median round time was 2.13 seconds (2.05–2.36). These are focused capture trials with no style rules, separate from full verification.

The candidate spaces admissions to page inspection by 200 ms only when the effective pool size is three. The gate is per review and released before inspection. It does not guarantee the same interval between driver requests, which depend on page preparation. One- and two-worker paths do not wait. No retry, longer timeout, URL exception, or substitution of prior evidence. This candidate was discarded.

### Lookup and token constraints

Measured 12 rotating and reversed rounds of six fresh-process commands on two retained V4 and V5 projects with identical candidate hashes and outcomes over 25 reviews and five reuses, at their recorded two-session setting. All 72 responses agreed within each version except for the generation timestamp. V5 matched its dashboard and all 1184 file hashes and modification times stayed intact.

| Python 3.12.14 launch | V4 median ms (range) | V5 median ms (range) |
| --- | ---: | ---: |
| Virtual environment, -B | 296.495 (289.11–350.17) | 458.235 (427.49–618.23) |
| Virtual environment, -BES | 300.56 (282.66–372.03) | 444.025 (425.19–524.12) |
| Base interpreter, -BES | 286.85 (276.95–306.51) | 439.13 (416.18–489.46) |

Ignoring Python environment settings and skipping site initialization did not bring any matched pair of medians within 15%. Kept the documented command. This comparison of completed histories differs from measurements while history grows.

Reconciled the historical V5 account pair by call. The repeat's first input (25817) plus the cached subset of its second input (25728) account for 51545 of 51963 tokens, without counting any input twice. Holding those two components fixed and eliminating all 418 other tokens would save only 0.751% against the 51935 fresh total. The 60% limit of 20774 would require reducing those components by at least 30771. Any new paired configuration must measure its own baseline. No additional account starts or new speech evidence.

### Regression checks

The clean export cb235cc6c4b04d227e0700ab049edf445c11665a passed 123/123 Node tests. Windows Python ran 361 tests in 307.672 seconds, with 359 passes including all 42 governance tests. The inventory file-link test returned WinError 1314 and the PDF image-link test skipped. Prior Linux evidence is historical. The candidate runtime stayed unchanged for its subsequent tests before being discarded. Replaced a wall-clock test of total delay with a controlled clock checking each admission delay. A barrier requires all three inspections to overlap. All seven session tests passed again on b7e12265c4ec48e5dc42a50f1dc6cbe11661026e.

The upgrade withheld stale evidence and preserved history and artifacts, then produced a new Incomplete review. Local CodeQL security-extended checked 66 Python files with zero alerts, 38 JS files and reported two Actions files. Managed setup excludes fork pull requests. Five existing JS alerts concerned constrained local URLs at verify_dashboard.mjs 44, 378 and 417 and negative test assertions at catalog-preview.test.mjs 59 and 99. Rejected 12 image names, six run IDs and 15 tile URLs, omitted four unknown artifacts and retained four valid names. No confirmed reachable finding. pip-audit reported no known vulnerabilities for the ten pinned packages.

### Matched three-session browser trial

Five alternating pairs used Chromium 151.0.7922.34 at 390 × 844 with the same input hashes, manual setup and watcher disabled. All cycles completed. No native delivery credit. V4 was 1f3801c and V5 was the paced candidate.

| Process ms | V4 median (range) | Paced V5 median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 2738.15 (2451.36–3992.71) | 3311.38 (2723.49–3962.68) | +20.93% |
| One edit | 2139.60 (1865.63–3189.23) | 2143.64 (1919.12–3135.02) | +0.19% |
| Shared failure | 2910.63 (2649.38–4065.46) | 3142.47 (2774.07–4232.96) | +7.97% |
| Repeat failure | 2745.77 (2607.13–4192.15) | 2990.37 (2829.96–4002.68) | +8.91% |
| Restoration | 3341.71 (2679.24–4177.82) | 3088.89 (2790.85–3771.80) | −7.57% |
| Passing reuse | 645.60 (393.96–939.59) | 551.34 (392.19–728.65) | −14.60% |
| Local lookup | 316.25 (264.52–464.02) | 417.12 (275.01–718.53) | +31.90% |

Full review and lookup missed their 10% and 15% budgets. Reuse met its 15% budget. The dashboard's internal paired full-review overhead was 23.10%. Lookup agreed with dashboard metrics including 15 eligible edits, 15 fresh, five reuses, zero missed and zero duplicate receipts. About remained Unverified, with three of four required checks matching.

### Direct V5 comparison and decision

Ran a second five-pair alternating block using 689a1fb and the candidate with identical three-session settings. Confirmed equal source hashes, outcome counts and reuse per case. Process medians in ms (original to candidate) were full 2797.36 to 2885.72, edit 2064.37 to 2129.74, shared failure 2949.77 to 2996.75, repeat failure 2885.75 to 2995.14, restoration 2947.01 to 3210.00, reuse 513.63 to 503.57 and lookup 367.02 to 334.30. The lookup path does not launch browsers, so its variation cannot be attributed to pacing.

Both builds completed every cycle. The direct comparison showed no demonstrated reduction in failures and added 3.16% median full-review time and 8.92% restoration time. Discarded the pacing change and its scheduling test. Across both blocks, checked 100 receipts, 260 measured comparisons, 108 identical PNG pairs, 520 PDF page hashes, 1032 dashboard targets and 585 V5 images.

Retained only a simulated regression for the reproduced configuration and cleanup timeouts. It requires Unverified, both failure reasons, no session identifier disclosure, no returned or saved image, three connection close calls and the exact startup, configuration and cleanup request sequence with no navigation or replay. On the unchanged 689a1fb runtime, 22 capture and six session tests passed. The full suite above was for the experimental build.

## V5 navigation from 741646b

Used fresh fictional manual installations, watcher inactive, Chromium 151.0.7922.34 at 390 × 844 with three concurrent sessions. Ran five cycles first on the original build and then five on a disposable copy using ChromeDriver's remote debugging pipe. Verbose local driver logs confirmed the pipe flag on all 68 comparison launches and none in the baseline. Both traces recorded 204 URL responses and 68 Quit responses each.

Both runs completed every cycle. Per installation, verified 25 receipts, 65 measured comparisons including 27 identical PNG pairs, 135 rendered PDF page hashes, 264 dashboard targets and 195 decoded images. Each dashboard reported 15 eligible edits, 15 fresh, five reuses, zero missed and zero duplicate receipts. The 25 reports included ten verified for scope, ten needing adjustment and five incomplete. The repeated shared failure produced fresh checks and restoration allowed reuse. These manual results give no new native hook credit.

Median process times in ms across five cycles for the original and pipe builds respectively were 2619.71 and 2813.88 for full review, 471.98 and 474.01 for passing reuse, and 340.23 and 364.39 for lookup. Sequential blocks are diagnostic only. Neither reproduced the earlier startup URL failure, so there is no evidence that switching transport resolves it. Kept the original runtime, checks and timeouts. The V4 comparison and earlier three-session failures remain recorded below.

All 21 capture tests passed. A new simulated driver regression returns the blank startup URL immediately or a different local route after the first screenshot. Both cases require Unverified, a navigation explanation without the unexpected URL or its query marker, no returned or saved images, and session cleanup. The test also checks that initial failure takes no screenshot and later failure discards the one taken. No change to production scripts, fixtures, approvals or defaults.

## V5 filesystem validation from 6a36f79

### Source consistency

A controlled replacement reproduced an inconsistent snapshot. The scanner first hashed Orders with a stylesheet link. A second open during dependency discovery saw a replacement without that link. The hash still described the original bytes but the graph no longer connected Orders to its stylesheet. This test demonstrates a mismatch within a snapshot. It does not demonstrate a false pass through the final freshness checks.

Code inputs now supply the raw SHA-256 digest and dependency text from one read per distinct relative name in a snapshot. UTF-8 replacement and universal newline handling remain in place. Resolve the links after collecting all eligible filenames, so later folders still work. Non-code files retain streaming hashes. Metadata classification uses one non-following stat for ordinary entries. Reject symlinks and require strict resolution for directories and Windows reparse points. Git index and branch checks, source exclusions, both source snapshots, receipts, decisions and artifact digests remain in force.

An early draft reread files for overlapping source roots and could keep an obsolete dynamic-import gap. Reproduced independently and fixed by deduplicating names within a scan. Discard already ignored HTTP, HTTPS and data links before retaining references. A protocol-relative missing script still produces a gap. Added regressions for replacement, duplicate scope, nested raw bytes including CRLF and invalid UTF-8, and external versus protocol-relative links. The replacement test failed before the fix. Independent review checked the overlap fix and matched the prior implementation across 135 synthetic snapshots.

A separate Windows probe compared 12 rotating samples on 25 historical receipts. Median read time was 201.40 ms with the existing checks, 201.085 ms with a native file-type predicate and 198.87 ms with a Windows attribute shortcut as well. Kept the original history checks. These isolated results do not justify adding a platform API or changing link refusal.

### Context and accessibility

Local prompt-input previews on the same fictional task returned identical default text and tools before and after screening. Tool search kept 55166 text characters and increased serialized tool definitions from 29297 to 29981 characters. Skill catalog deltas alone added 16 text characters. Combining both with compressed skill paths yielded 52566 text characters and 29981 tool characters. The previously tested compressed paths alone used 52550 and 29297 respectively. No defaults changed or account turns submitted. Character counts cannot verify a 60% token reduction. The desktop was locked at preflight. No new speech evidence.

### Regression and platform checks

Tested staged tree 4c7d1d280554bef0e36ec6c3fce71cd8b24747cd before documentation. Node passed 123/123. Windows Python ran 359 tests in 299.926 seconds with 357 passes, including all 42 governance cases. The file-link inventory test errored with WinError 1314 and the PDF image link test skipped. Directory junction refusal passed. No Windows policy changes.

Both blocked cases passed unchanged without skips in 29.861 seconds in a disposable offline Linux guest. Both controls passed. Nine selected inventory tests including all three new ones passed on Windows and Linux. The guest shut down and temporary downloads were removed. A disposable upgrade withheld the stale receipt, retained the original history and artifacts, and produced a fresh Incomplete result after setup.

Local CodeQL security-extended covered 66/66 Python files with zero alerts, 38/38 JS files and 2/2 Actions files reported. Managed setup excludes fork pull requests. Five prior JavaScript alerts cover restricted local URLs in verify_dashboard.mjs at 44, 378 and 417 and negative assertions in tests/catalog-preview.test.mjs at 59 and 99. Rejected 12 invalid image names, six run IDs and 15 tile URLs. Four unknown artifacts were omitted and four valid names retained. No confirmed reachable issue. pip-audit reported no known vulnerabilities for the ten matched pins.

### Windows measurements

Ten alternating pairs per size on fictional trees compared the two snapshot implementations in memory. All paired results agreed and the new scan was faster in all 30 pairs.

| Files | Prior median ms (range) | Updated median ms (range) | Reduction |
| ---: | ---: | ---: | ---: |
| 8 | 4.565 (4.22–5.35) | 3.21 (2.65–3.78) | 29.68% |
| 136 | 61.14 (49.80–82.05) | 41.95 (34.54–55.75) | 31.39% |
| 520 | 234.015 (217.66–245.44) | 159.95 (155.26–169.06) | 31.65% |

For a separate 20-pair comparison each fresh Python process loaded one snapshot function into the same retained eight-file project with 25 reviews, five reuses and the original three-session setting. Complete lookup fell from 413.245 ms (360.89–434.72) to 412.995 ms (369.21–432.39), faster in 12/20 pairs. The 0.06% difference is within noise. Results agreed except for the timestamp, matched dashboard metrics and preserved timestamps and hashes across 637 files. The source consistency fix and measured source scan improvement do not establish faster long-history validation.

### Matched browser comparison

Alternated five pairs of manual cycles against V4 at 1f3801c on identical fixture inputs. Chromium 151.0.7922.34 used 390 × 844, two sessions for both versions and no watcher. Every cycle completed. The earlier three-session failures remain unresolved. No new native hook delivery claim.

| Process ms | V4 median (range) | V5 median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 3782.02 (3284.48–3946.66) | 3773.12 (3376.90–3924.39) | −0.24% |
| One edit | 2189.28 (1899.58–2527.55) | 2161.05 (2041.41–2475.62) | −1.29% |
| Shared failure | 3818.91 (3395.92–3910.53) | 3712.86 (3645.02–4241.45) | −2.78% |
| Repeat failure | 3667.90 (3580.17–3874.61) | 3804.16 (3658.38–4034.23) | +3.71% |
| Restoration | 3700.38 (3619.75–3823.67) | 3665.49 (3595.79–4053.81) | −0.94% |
| Passing reuse | 543.21 (403.19–650.01) | 501.24 (387.71–644.29) | −7.73% |
| Local lookup | 256.33 (250.35–279.24) | 367.58 (264.38–445.99) | +43.40% |

Review and reuse met their 10% and 15% budgets in this sample. Lookup exceeded 15%. The dashboard's paired internal full-review overhead was 1.93%. Lookup and dashboard agreed across all metrics, including 15 eligible edits, 15 fresh, five reuses, zero missed, zero duplicate receipts and one resolved cause. Of four required checks, three matched and About remained Unverified.

### Larger installed project

Compared two fresh manual installations of V5 at 6a36f79 and this update. Each ran a full review, one edit, a shared failure, the same failure again, restoration and unchanged reuse with two browser sessions. Added 384 script files and 128 binary inputs under 16 folders after generating the fictional reference. Verified all 520 source hashes, the same outcomes, reuse and artifact counts in both histories. The large workload has five reviews and one reuse, distinct from the long-history comparison above.

The small-project checker initially expected the full review to be ineligible. The new files changed the baseline. A separate large-project check required exactly the 512 additions, exactly those 512 unmapped paths, all four pages affected, no exclusions, three matches and one Unverified. Both full reviews were Incomplete. The later copy, shared edit and restoration changed one file apiece. Both dashboards showed four eligible edits, four fresh, zero missed, one reuse and three of four required checks evaluated. All earlier small-project assertions remain in place.

In 20 additional alternating pairs using the installed local-result.py commands, median lookup fell from 767.540 ms (622.88–806.93) to 578.955 ms (464.77–604.65), down 24.57%. Faster in all 20 pairs. Each response matched its dashboard metrics and three current matches. Hashes and timestamps of both complete projects were unchanged. This measures the effect of the update on a larger V5 source tree. The V4 overhead budget is a separate comparison.

Across the matched browser and larger project trials checked 60 receipts, 156 measured comparisons and 64 identical PNG pairs. Rendered and hash-checked 352 PDF pages in 60 reports. Opened 620 dashboard targets without errors and decoded 273 V5 dashboard images.

### Three-session diagnostics

Two separate V5 runs with three optional Chromium sessions stopped at the first unexpected result. In the first run ChromeDriver acknowledged the requested local routes and then returned the startup URL (data:,) for Shipments and Returns during the repeated shared failure. Orders measured the expected defect. In the second run increased only the synthetic server listen queue to 32. Orders returned the startup URL on the first shared failure while the other two pages measured the defect. A larger queue did not eliminate the failure. The root cause remains unconfirmed.

Kept every affected page Unverified. Retained the seven partial-run reports separately, rendered 29 pages, checked 63 dashboard targets and decoded 42 images. All test browser processes using these temporary profiles exited. No timeout, redirect acceptance, verification rule or default setting changed. Use two sessions for reproducing the successful comparison above. That sample does not establish three-session reliability.

## V5 follow-up from 42a67f8

### Reading larger histories

A profile of the completed fictional project with the original three-session setting attributed 272 of 449 ms to history reads. Tested six workers per batch of 12–32 items for receipt and timing reads. Smaller batches retained their previous limits. Discarded this candidate after measuring complete lookup. The runtime remains identical to 42a67f8.

Ran 20 alternating pairs on one retained 25-review, five-reuse history with its original three-session setting. A fresh Python process loaded each reader function in memory with the same harness and ran local-result.py. Confirmed the worker change was the only source difference. Every lookup matched the dashboard metrics and returned identical data except the timestamp. File hashes and modification times stayed unchanged. Four workers took a median 419.725 ms (402.77–510.48), six took 419.65 ms (407.82–453.12). Six won 11/20 pairs. A 0.02% median difference does not justify increasing concurrency.

A separate serial profile of 25 receipts spent 207 ms resolving final Windows paths, 95 ms checking file status and 77 ms opening files in a 609 ms trace. These are profiling observations. Keep strict resolution, link refusal, receipt ownership, digest checks and the final state recheck intact in future experiments.

Compared six rotating samples per worker count on the same saved edits, ordered by sequence. Each returned the same evidence as serial validation. These are isolated receipt and evidence reads in ms, excluding process startup, repeat records and governance projection.

| Receipts | Four workers | Six workers |
| ---: | ---: | ---: |
| 8 | 61.00 | 61.71 |
| 12 | 90.675 | 81.965 |
| 18 | 137.38 | 121.815 |
| 25 | 201.365 | 181.815 |

Six was quicker than four at each tested size from 12 upward. Seven was slightly quicker at 25 but slower at 12 and 18. A separate 25-record experiment with a shared work queue took a median 170.185 ms with six workers versus 187.47 ms for the original four-worker stride. Kept the existing stride to avoid changing work distribution and failure behavior. A different hashing buffer did not consistently improve results and was discarded.

### Lower-context investigation

Used local Codex debug prompt-input previews in the same fictional manual project with the same task and two process-only plugin exclusions as the earlier comparison. No account turns, changes to installed instructions, saved flags or new trust. Screening compact_filesystem_context and defer_image_generation individually left text and structured tools unchanged. Deferring the clock or environment changed structured tools. The latter also replaced the environment segment. Neither was adopted.

Tested compress_skill_paths alone across five alternating pairs. The explicit Web Style System paths disappeared from the text as previously observed. The shortened catalog includes an expansion rule. For each compact entry, combined the indicated root, unprefixed skill name and SKILL.md. For explicit file entries used the listed path. Compared all eight root mappings and the full ordered list of 79 name/path pairs, including both Web Style System entries. They agreed in every pair. All other text segments compared equal, including the 1898-character project instruction block appearing once. Structured tool definitions also compared equal.

Input text fell from 55166 to 52550 characters (4.74%) each time. The separately serialized tool definitions were 29297 characters in both previews. These counts do not measure total tokens. A mechanically reversible catalog does not prove that a live client selects the correct skill, follows every instruction or delivers hooks. Leave the experimental flag off by default. No new evidence establishes 60% equivalent-session savings.

### Regression and security review

The first Windows run had one assertion failure in the expanded fixture, one file-link error and one skip across 355 Python tests. The fixture produced 13 rows while the assertion still expected nine. Restored the nine-row case and added a separate 13-row test. Each compares serial and concurrent rows and warnings before and after damaging an older PDF, then checks for Unknown. A separate 45-item regression injects a late failure in the second batch and confirms that only the first 32 items are published. An independent probe covered 21 lengths and 203 injected read failures.

Corrected export 4aa90e36f407c593b48d3f4af881319cfad41428 passed 123/123 Node tests and 354/356 Windows Python tests in the Python run of 440.405 seconds, including 42 governance passes. One Windows file-link error (1314) and one skip remain. Both original cases passed without skips in 48.570 seconds with both controls in the disposable offline Linux guest. The guest used UID 65534 and no effective capabilities. Guest tooling was removed. The upgrade check from 42a67f8 retained history and artifacts, withheld the stale result and produced a fresh Incomplete run.

Local CodeQL security-extended covered 66/66 Python files with no alerts and 38/38 JS files with five existing alerts. Both reported 2/2 Actions files. Managed setup excludes fork pull requests. Rechecked the constrained local URLs in verify_dashboard.mjs at 44, 378 and 417 and the negative assertions at tests/catalog-preview.test.mjs at 59 and 99. Rejected 12 invalid image names, six invalid run IDs and 15 invalid tile URLs. Four unknown names were omitted and four valid names preserved. No confirmed reachable issue. pip-audit found no known vulnerabilities in the ten pinned packages.

### Browser reliability

Three attempts at the prior three-session comparison did not produce complete five-pair measurements. Preserved the failed attempts separately.

- The first stopped on the initial V5 repeat of the shared failure. Returns reported unexpected navigation, leaving two Adjust and one Unverified. The project had fewer than eight reviews, so the new worker limit was inactive.
- The next stopped during V5 reference creation when the original 16 px rendering could not be confirmed.
- With a fresh temporary folder and driver logging, four pairs completed. A connection reset occurred before an HTTP request line was read. In the fifth V4 restoration the renderer timed out on screenshot capture, including the driver retry. Cleanup also failed. Two matches and one Unverified produced Incomplete. Stopped the leftover test browser and confirmed no process using that isolated profile remained.

Kept the original URL, reference, capture, result and cleanup checks. No cause established for the intermittent browser failures. Do not combine partial results with separate configurations.

### Two-session candidate comparison

Five alternating pairs against V4 at 1f3801c with both versions set to two Chromium sessions, 151.0.7922.34 at 390 × 844. Identical fixture inputs, manual host, inactive watcher, no new native hook evidence. This table describes the discarded six-worker candidate only.

| Process ms | V4 median (range) | V5 candidate median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 3434.05 (3250.24–3703.81) | 3401.04 (3295.55–3681.75) | −0.96% |
| One edit | 2070.81 (1909.84–2309.83) | 2086.56 (1971.01–2187.81) | +0.76% |
| Shared failure | 3767.50 (3480.39–3879.39) | 3628.42 (3458.06–3740.90) | −3.69% |
| Repeat failure | 3364.53 (3327.60–3661.06) | 3563.57 (3549.23–3782.27) | +5.92% |
| Restoration | 3487.48 (3382.84–3808.24) | 3587.50 (3465.13–3859.66) | +2.87% |
| Passing reuse | 508.12 (399.08–640.95) | 475.56 (377.14–597.11) | −6.41% |
| Local lookup | 263.33 (257.94–306.14) | 352.82 (285.73–448.66) | +33.98% |

The candidate met the review and reuse budgets here but exceeded the 15% lookup limit. The dashboard's internal full-review overhead was 5.43%. Lookup and dashboard metrics agreed, with 15 eligible edits, 15 fresh, five reuses, zero missed, zero duplicate receipts and one resolved cause. Three required checks matched and About remained Unverified. Checked 25 receipts, 65 comparisons and 27 identical image pairs per version. Rendered and hash-checked 250 PDF pages from 50 reports, opened 504 dashboard targets without errors and decoded 195 V5 images.

### Retained changes

After restoring the exact 42a67f8 runtime, reran Node (123/123) and the complete governance subset (42/42 in 57.623 seconds), including the nine- and thirteen-record checks and second-batch failure. The full Python run, Linux guest and Chromium comparison above tested the candidate. No production script, default configuration, dashboard, fixture, approval or hook changed.

## V5 follow-up from 65d4871

### Account-backed comparison

Used the installed 65d4871 verifier in a fictional manual project. No watcher or native hook credit. An unchanged preflight stopped before account use. Alternating the fixture line ending from the setup baseline produced a new source snapshot with unchanged 16 px styling. The repeat used exactly that snapshot. Kept the incomplete setup report (three matches and an unverified About page) separate from the pair. The two reports rendered to 13 pages. Chromium opened all 27 links and loaded 18 dashboard images.

Two ephemeral sessions used the same task, model, effort, service tier and protocol. Each made two model calls around one verifier call. Both returned the same final text. Confirmed three fresh matches versus three reuses of the same run, no fresh checks on repeat. Independently reconciled the two starts, usage counters and retained evidence.

| One pair | Fresh | Repeat |
| --- | ---: | ---: |
| First input | 25808 | 25817 |
| Total input | 51889 | 51906 |
| Cached subset | 25728 | 25728 |
| Output | 46 | 57 |
| Total tokens | 51935 | 51963 |
| Verifier process ms | 5359 | 407 |
| Whole turn ms | 12536.98 | 8240.79 |

Reuse cut verifier time by 92.4% while token usage rose by 28 (0.054%). The 60% target requires at most 20774 tokens for this repeat. Its first input alone exceeded that by 5043. Stopped at two of ten authorized starts under the agreed early stop rule. One pair cannot establish a general reduction or a billing result. Further trials need a smaller initial context with equivalent instructions, tools and evidence. Local lookup continues to require no model call.

### Screen reader trial

Used a temporary portable copy of NVDA 2026.3.2 with a verified NV Access Limited signature, private configuration and speech logging. No audio endpoint was active. Chromium 151.0.7922.34 at 390 × 844 opened the fictional listening exercise. Cancel had focus, Escape returned to the opener, Enter reopened and Tab, Shift+Tab and Tab moved between the actions. Delete retained focus after failure and retry focused the status. The reader logged only two lock screen announcements and zero dialog announcements. The desktop was locked, so this is inconclusive for the dialog. NVDA exited. Verify initial focus, failure, retry and any missing or repeated announcements in an unlocked interactive session. Prior visual and usability decisions stand.

### Timing evidence

On the retained V5 history, ten alternating pairs for each sample size measured the timing reads alone. Serial versus concurrent medians in ms were 8.516 vs 5.091 for 12 records, 12.044 vs 7.546 for 18 and 20.056 vs 11.452 for 30. The existing bounded history reader now loads matching timing files. Only the caller merges results and warnings. Schema, record ID, run, numeric validation, evidence reads and current-only behavior are unchanged.

Focused tests preserved serial parity, including tampered PDF handling. A nine-record regression retained a valid zero while rejecting a wrong run and broken JSON, warning and returning Unknown. A disposable upgrade from 65d4871 withheld stale results, retained history and artifacts and produced a new Incomplete result after setup.

### Regression and security

Node passed 123/123. Windows Python ran 354 in 275.427 seconds, with 352 passing including 40 governance tests. One file-link test skipped and one errored with WinError 1314. Both unchanged tests passed in 25.831 seconds with zero skips in an offline Alpine guest as UID 65534 with no effective capabilities. Verified the guest downloads, 19 inputs, exported sources and both positive and negative controls. The guest shut down and temporary guest tools were removed. No Windows privilege change.

Local CodeQL security-extended covered 66/66 Python files with zero alerts and 38/38 JS files with five prior alerts. Both reported 2/2 Actions files. Managed setup excludes fork pull requests. The three dashboard assignments in verify_dashboard.mjs at 44, 378 and 417 receive restricted local names. Rechecked rejection of 12 image names, six run IDs and 15 tile URLs. Four unknown artifacts were omitted and four valid names retained. The two hits in tests/catalog-preview.test.mjs at 59 and 99 check negative assertions. No reachable issue confirmed. pip-audit found no known vulnerabilities in the ten pins.

### Manual benchmark

Alternated five cycles per version against V4 at 1f3801c on identical fixture bytes, Chromium 151.0.7922.34 at 390 × 844, three optional sessions, watcher off. Kept every sample. No new native delivery claim.

| Process ms | V4 median (range) | V5 median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 2719.71 (2629.32–3345.91) | 2874.55 (2564.02–3599.31) | +5.69% |
| One edit | 2150.75 (1846.05–2511.14) | 2211.84 (1892.50–2556.32) | +2.84% |
| Shared failure | 2903.84 (2659.92–3545.22) | 2869.59 (2676.55–3615.24) | −1.18% |
| Repeat failure | 3022.18 (2635.58–3435.28) | 2969.30 (2780.68–3421.30) | −1.75% |
| Restoration | 3056.96 (2798.81–3651.20) | 3273.94 (2769.80–3741.70) | +7.10% |
| Passing reuse | 568.88 (379.75–684.49) | 607.42 (386.99–940.06) | +6.77% |
| Local lookup | 270.98 (254.85–342.61) | 423.40 (301.02–602.57) | +56.25% |

Review and reuse met the 10% and 15% limits in this sample. Lookup missed 15%. V5 lookup times in order were 301.02, 602.57, 423.40, 397.30 and 427.09 ms. The dashboard's 3.40% paired overhead uses internal review time, distinct from process time. Dashboard and lookup agreed on all metrics, including 15 eligible edits, 15 fresh, five reuses, zero missed, zero duplicate receipts and one resolved cause. Three of four required checks matched and About stayed Unverified.

Ten additional alternating pairs compared the completed history with 65d4871, matching candidate hashes, outcomes, reuse and artifact counts for all 30 rows. Median lookup fell from 425.00 ms (400.03–429.70) to 412.91 ms (398.57–428.43), down 2.84%. Ranges overlap. Every lookup matched its own dashboard and left file timestamps and hashes intact.

Per version checked 25 receipts, 65 comparisons and 27 byte-identical image pairs. Verified all 250 PDF page hashes across 50 reports, reviewed 98 distinct renders on contact sheets, opened 504 dashboard targets without errors and decoded 195 V5 images.

## V5 lookup and accessibility from e4bb59a

### Fresh-process overhead

A cold import trace on the installed Windows fixture attributed about 23.5 ms cumulatively to statistics, 9.2 ms to shutil, 2.8 ms to base64 and 2.4 ms to verify_visual. These are individual trace observations. Use the end-to-end measurements below for comparisons. The ordinary no-argument lookup now skips parser construction, browser comparison code and the optional CLI discovery import. Timing medians use the middle value or mean of the two middle values of the already validated nonempty samples. Empty history still has no median. No changes to evidence reads, decision expiry, final snapshot and receipt checks, hook policy or browser concurrency.

The new import check initially failed on verify_visual. After correction the lookup returned the expected Adjust result in a fresh process with the browser transport, visual comparison module, statistics, argument parser and shutil imports blocked. Help still exits 0 and an unexpected option exits 2 without returning a result. Compared timing values against the standard library on single, even, odd, tied, fractional and large samples. A separate upgrade from e4bb59a withheld the old result until renewed setup and verification, preserving original evidence and the decision log.

### Speech evidence boundary

Exported a fresh offline copy through the installed V4 exercise. Its SHA-256 matched the prior listening copy. Two local Chromium 151.0.7922.34 runs at 390 × 844 observed keyboard behavior, Chromium accessibility data and Windows events scoped to that browser process. Windows showed no active audio render endpoint at preflight.

- Opening exposed the dialog title, item and Trash consequence with Cancel focused. Escape restored focus to the opener. Enter reopened the dialog and Tab and Shift+Tab moved between both actions.
- First activation kept focus on Delete. The dialog stayed open with an assertive alert and one Windows live-region event. Retry closed it and moved focus to the polite status. In each 950 ms retry observation window there was one Windows focus event and no separate live-region event.
- The second run also checked accessible text occurrences. The failure appeared once. After retry the success appeared once and the previous alert was absent from the exposed tree. The hidden dialog still contained its error string. Event counts and tree text cannot prove spoken output, timing or repetition.

### Token efficiency

Rechecked the five archived paired usage logs against their counters and result summaries. Median fresh usage was 51788 tokens. Repeat was 51809. With a 60% reduction target the repeat limit was 20715. The historical first input alone was 25752, exceeding that limit by 5037. This bound applies only to the measured configuration.

In a new fictional manual install with governance tooling, compared five alternating pairs of Codex debug input previews using the same task text and two process-only plugin exclusions as the earlier preview. No turn was submitted for these previews. Default text was 55166 characters versus 49443 with compress_skill_paths and omit_tool_namespace_descriptions, down 10.37%. The 1898-character project instruction appeared once in each. Structured tool definitions compared equal, but the two visible skill paths disappeared and the list retained 28 of 36 named tool entries. No saved settings changed. Character counts exclude other request overhead and cannot establish token savings.

### Suites and review

Ran `node --test` and `python -B -m unittest discover -s tests -p "*_test.py" -v` on clean exports with the prior test-only Git environment. Node passed 123/123 on both runs. The first Windows Python run ended in 309.826 s with four errors and one skip. Three fixtures accessed argparse through governance_decisions after parser loading moved to the CLI. Reproduced the AttributeError independently and changed those fixtures to import argparse directly. The host probe mock targets the same shutil.which callable directly. No assertion removed.

The corrected tree before documentation was `26cec787818c2323e5e08166cea0c4b6c3940bef`. Windows Python passed 351/353 in 362.754 s including 39 governance tests. The Windows suite remains non-green. File symlink creation in verify_state_test.InventoryTest.test_invalid_input_and_links returned WinError 1314. style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported skipped for the same limitation.

Independent reviews covered the median inputs, empty sets and paired samples, capture and hook imports, CLI behavior and mocks. The strict pip-audit recheck found no known vulnerabilities in the ten pinned packages. Local CodeQL security-extended covered 66/66 Python files with zero alerts, including a second analysis after correcting the fixtures. JavaScript covered 38/38 files with five existing alerts. Both languages reported 2/2 Actions files. No uploads or workflow changes. Managed setup still excludes fork pull requests.

The three URL assignments at verify_dashboard.mjs lines 44, 378 and 417 receive checked local report names or raster paths. Rejected 12 invalid image names, six invalid run IDs and 15 invalid tile URLs. Four unrecognized artifacts were omitted and four valid names retained. The two tag-filter alerts at tests/catalog-preview.test.mjs lines 59 and 99 are negative assertions. No reachable security issue confirmed in this scope.

Both original link tests passed unchanged in 36.719 s without skips in a fresh offline Alpine 3.23 guest. Verified the same pinned versions as the previous Linux run, kernel and download hashes, 19 inputs and a real symlink. The guest had UID 65534 with zero effective capabilities, no network, disks or host shares. The matched controls accepted regular files and rejected redirected source and an external image. The guest shut down and disposable tools were removed. Windows permissions were unchanged.

### Alternating manual benchmark

Compared V4 at 1f3801c and staged V5 using identical fixture bytes, Chromium 151.0.7922.34, 390 × 844 and three optional sessions. The watcher was inactive. Reversed the order on alternate pairs. No dropped cycles. These are local manual measurements. No fresh native delivery credit or AI usage estimate follows from them.

| Case, n=5 per version, process ms | V4 median (range) | V5 median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 3424.26 (2921.16–4233.26) | 3055.72 (2607.61–4008.36) | −10.76% |
| One edit | 2863.79 (2105.22–3227.24) | 2351.62 (1955.42–2508.08) | −17.88% |
| Shared failure | 3549.29 (2891.95–6640.37) | 3137.37 (2815.54–3514.97) | −11.61% |
| Repeat failure | 3769.12 (2697.19–4350.03) | 3208.50 (2746.34–3377.72) | −14.87% |
| Restoration | 3697.62 (2697.76–4921.73) | 3276.06 (3063.12–3701.62) | −11.40% |
| Passing reuse | 707.25 (428.10–799.03) | 568.55 (427.12–633.30) | −19.61% |
| Local lookup | 329.98 (303.89–417.61) | 410.19 (289.83–472.35) | +24.31% |

The 10% review and 15% reuse budgets held in this sample. Lookup missed its 15% limit. The V5 lookup times in order as history grew were 289.83, 375.84, 410.19, 472.35 and 456.51 ms. Variation in the V4 timings also affects the ratio. Do not compare absolute times from separate sessions as a controlled pair.

Compared the completed project with the retained e4bb59a build in ten additional alternating lookup pairs. Matched artifact counts, outcomes, reuse and candidate hashes across 25 reviews and five reuses per project. The median fell from 477.49 ms (462.95–513.50) to 456.69 ms (422.24–477.74), down 4.36%. Every result agreed with its own dashboard and both inventories remained unchanged including timestamps and hashes.

In every V5 cycle the 595-character fresh restoration response grew to 648 characters on reuse. Verified that only the reuse indicator and two check counts were added. Direct local commands avoided AI calls on both sides. Keeping these fields makes reused evidence distinguishable. Neither the speedup nor the character counts prove a token reduction.

Verified the dashboard against independent measurements and receipts. The 25 fresh internal reviews had median 2609 ms. Five full internal pairs gave −7.51%. The 15 eligible edits had 15 fresh receipts with no missed or duplicate results. Five passing reuses were counted separately. Final governance had three Match, About Unverified and one resolved cause. Across both blocks checked 50 report sets, rendered 250 PDF pages, inspected 98 distinct renders on contact sheets and opened 504 dashboard targets without errors. Each block had 65 measured comparisons and 27 byte-identical PNG pairs. Reconciled V5 highlights and decoded 195 linked images.

## V5 performance from c2fb5f3

### History and evidence paths

Windows profiling showed repeated filesystem status calls and path resolution during receipt validation. On this Python runtime non-strict resolution performs an additional status check and can return the input path after a resolution error. The new fault-injection test first reproduced acceptance of a readable PDF when the resolver could not establish its path. This is a simulated error condition. No actual path escape was demonstrated. Existing receipt paths and state files now require successful strict resolution. Existing containment, symlink, ownership, digest and final consistency checks remain in force. New output paths still support creation.

The focused test now refuses the same simulated error. Redirecting an older run directory to identical bytes through a real directory junction also invalidated its receipt and made governance Unknown. The original history returned after restoration. A separate manual installation upgrade from c2fb5f3 withheld stale results until renewed setup and review. The new Incomplete run had a different ID and left prior reports and decisions intact.

Six alternating samples per version on identical histories isolated the strict-resolution change before changing thread scheduling. Median times to load and validate 5, 15 and 25 fresh receipts went from 38.92, 103.94 and 169.44 ms to 38.425, 97.985 and 160.15 ms. The returned evidence matched. This excludes startup, final checks and governance projection.

A separate pilot using the revised path checks compared dashboard row preparation with and without parallel reads on the same 25 reviews and five reuses. Five alternating pairs gave medians of 625.42 ms serial and 326.21 ms parallel, including review notes. Rows and warnings agreed. This does not measure complete review latency.

Full history reads now share the bounded reader across dashboard and lookup. The previous pool import took about 31 ms in a fresh lookup. The reader uses at most four threads and 32 slots per batch, joins started workers even if startup fails, and checks all worker errors before yielding any row from that batch. Journal order, sequence checks and warning aggregation remain with the caller. Latest-only reads and histories under eight edits stay serial. No persistent cache, changes to browser concurrency or new dependencies.

### Independent checks

Reviewed the path checks, branch and journal ordering, worker ownership and failure propagation. Used one worker count for the stride and number of threads and added cleanup for partial startup. Tests exercise 35 entries across a batch boundary, an injected worker failure, a refused second thread and comparison with serial rows and warnings before and after historical PDF damage.

The strict pip-audit 2.10.1 check found no known vulnerabilities among all ten pinned dependencies. Local CodeQL 2.27.6 security-extended covered 66/66 Python files with zero alerts and 38/38 JavaScript/TypeScript files with the same five alerts. Both analyses included 2/2 Actions files. No uploads or changes to managed setup, which excludes fork pull requests.

Reviewed the three dashboard URL assignments (verify_dashboard.mjs lines 44, 378 and 417). The generator restricts report names, run IDs and raster paths. The recheck refused 12 invalid image names, six invalid run IDs and 15 invalid tile URLs. Four unknown artifacts were omitted and four valid names retained. The other alerts (tests/catalog-preview.test.mjs lines 59 and 99) are negative assertions, outside the rendering path. No confirmed new security defect in the changed code.

### Platform evidence

The first Windows Python suite ran 351 cases in 275.877 s. Five disposable Git repositories failed initialization (the child reported a missing inherited GIT_CONFIG_VALUE_0). One file symlink creation failed with WinError 1314 and one image-link test skipped. No tests or host settings were changed.

Rechecked both link cases independently in an offline diskless Linux guest with no shared folders, UID 65534 and no effective capabilities. QEMU 20261211, versioned 7-Zip 26.06 and kernel digests matched prior evidence. Verified the signed Alpine 3.23 index, package hashes and 19 staged input hashes. Used Linux 6.18.67, Python 3.12.16, ReportLab 5.1.2, pypdf 7.1.1 and Pillow 13.0.0. Both unchanged methods passed in 17.897 s with no skips. The paired controls rejected a linked source and an external image, produced no unsafe PDF and accepted regular files. The guest shut down and the disposable tools were removed. This covers actual symlinks on Linux only.

The exact staged source tree before documentation was `9fdb8ca5cf53e42d4a4255b4463b6cb6a35746f5`. Node passed 123/123. Repeated the entire Python suite in a clean second export with inherited remote-only Git configuration excluded from the local test process (`GIT_CONFIG_COUNT=0`). All five Git cases passed. 349/351 passed in 330.207 s including all 37 governance tests. Windows is still non-green for verify_state_test.InventoryTest.test_invalid_input_and_links (WinError 1314) and style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported (skipped).

### Native Codex recheck

Installed in a new fictional project without a Git parent. All 76 package files matched the staged source after line-ending normalization. Trusted only the project and its exact PostToolUse, Stop and Interrupt commands through the client. The watcher stayed off. Excluded a manual baseline (three Match, About Unverified). An independent observer tracked source bytes, timestamps, hook events, edit IDs and receipts. Each ordinary changed turn produced one fresh automatic receipt without a manual verifier command.

| Shared header | Affected result | PostToolUse count and range (ms) | Stop durations (ms) | Internal (ms) | Edit to receipt (ms) | Turn (ms) | Lookup (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 14 px | 3 Adjust | 17, 584–682 | 5333, 851 | 4532 | 55993 | 180476 | 2390 |
| 16 px | 3 Match | 4, 1437–2472 | 16812 | 15234 | 47002 | 76958 | 532 |
| 15 px offline | 3 Unverified | 12, 529–1310 | 7704, 637 | 6531 | 27208 | 84546 | 437 |

Subtracting internal review from first Stop gives residuals of 801, 1578 and 1173 ms. These include startup and other overhead. Internal review includes work beyond browser capture. The first two turns overlapped suite activity and are outside the controlled performance measurements. Stop blocked on drift and missing evidence. About remained Unverified. The first timestamp-only observer check flagged a hook prompt with the same millisecond stamp as the offline Stop. Kept that failed check. An additional event-order audit placed the empty-command feedback immediately after blocked Stop and 644 ms after the receipt. No edit or manual verification intervened.

The separate interrupt (77191 ms) left the edit pending with no receipt and lookup Unavailable. Recovery to 16 px returned three fresh Match. Stop took 5258 ms, internal review 4609 ms, edit to receipt 44962 ms, whole turn 68067 ms and lookup 344 ms. Delivery was 3/3 ordinary turns, 4/4 completed including recovery and 4/5 counting the deliberate interrupt. The missed edit stayed visible. Zero duplicate, invalid or pending results after recovery. Recomputed all four completed dashboard snapshots against evidence. Verified 16 ledger checks, 12 highlights, 36 decoded images and 61 reachable targets without errors. Inspected the 26 distinct renders across 30 PDF pages and five report sets.

Across both sessions 11 shell calls and one MCP call failed. The ordinary session reported 2247929 tokens including 2182016 cached. The interruption and recovery session reported 801579 including 750080 cached. The workloads differ and have no comparable control. No reduction inferred. Removed the adapter and all four temporary trust entries, stopped services and observer and confirmed the installed package remained unchanged.

### Alternating performance comparison

Used separate manual projects with identical fixture bytes, Chromium 151.0.7922.34, 390 × 844, three optional sessions, one dedicated driver and no watcher. The first V4 block stopped at the repeated 14 px failure. A browser configuration timeout and failed cleanup left two Adjust and one Unverified instead of three Adjust (25890 ms internal). Preserved the four V4 reports, stopped the orphan from that session and excluded the incomplete block from paired statistics. No V5 cycle had run. No thresholds changed.

Repeated in fresh projects with V4 at 1f3801c and the staged V5 build. Each of five pairs ran one cycle per version, reversing order on alternate pairs. All 70 measurements completed. Compared source hashes and browser contexts and checked each V5 full pair against dashboard rows, run IDs, internal times and the independent measurement file.

| Case, n=5 per version, process ms | V4 median (range) | V5 median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 2732.31 (2634.83–2830.97) | 2764.78 (2720.16–2866.37) | +1.19% |
| One edit | 2129.67 (1943.64–2257.44) | 2085.01 (2023.62–2361.22) | −2.10% |
| Shared failure | 2814.50 (2749.56–3205.28) | 2924.26 (2848.23–2957.52) | +3.90% |
| Repeat failure | 2845.85 (2712.11–3022.29) | 2899.10 (2700.69–3119.44) | +1.87% |
| Restoration | 2960.45 (2767.73–3103.37) | 2861.33 (2632.21–3017.49) | −3.35% |
| Passing reuse | 551.35 (473.75–683.73) | 507.92 (429.55–571.95) | −7.88% |
| Local lookup | 283.98 (256.86–304.47) | 383.02 (317.70–450.02) | +34.88% |

Review and reuse medians met their respective 10% and 15% budgets here. Lookup remained over 15%. The completed comparison alone cannot establish reliability across loads. The dashboard showed 2328 ms median across 25 fresh internal reviews and +3.54% for five internal full pairs. Dashboard and lookup agreed on 3/4 evaluated, three Match, one Unverified, one resolved cause, 15 eligible edits with 15 fresh receipts, five reuses and no missing or duplicate receipts. Final lookup preserved file contents and modification times.

Separately alternated ten pairs of whole-command lookups with 25 reviews and five reuses on each completed V5 project. Matched candidate hashes, outcomes, artifact counts and reuse. Median time fell from 494.415 ms (458.34–576.61) at c2fb5f3 to 452.545 ms (423.08–525.45), down 8.47%. All results agreed with their own dashboard metrics and the before/after inventories including hashes and modification times matched. The V4 reader checks the latest result while governance needs the historical evidence too. No historical validation was removed.

The manual trials including the timeout produced 54 checked report sets and 265 rendered PDF pages. Reviewed 102 distinct rasters on contact sheets and opened 538 dashboard targets in Chromium with zero errors. The matched blocks each had 65 measured comparisons and 27 byte-identical PNG pairs. Reconciled V5 checks and highlights and decoded 195 linked images.

## V5 lookup from 9039e2f

### Read-only history

The former offline command reached the HTTP client during import. A fresh-process audit hook reproduced this before the change. The regression now reads all three expected Adjust results with that import blocked. Browser commands still use the same HTTP transport and timeouts.

Only full non-dashboard history reads with at least eight edits use the pool. Four workers read independent files in batches of at most 32. The caller merges warnings, checks duplicate and missing sequences and sorts the results. There is no persistent cache. Dashboard and latest-only reads remain serial. Neither the artifact requirements nor the final source, state and receipt checks changed.

The new nine-edit test compared serial dashboard rows (excluding optional notes) and warnings with lookup before and after damaging the oldest PDF. The histories agreed and governance became Unknown. A separate synthetic exercise compared 34 reviews, then made edit file 33 unreadable. Both readers reported the same 33 remaining rows and warned that totals covered only known observations.

On the same retained 25 fresh reviews and five reuses, six samples per reader with alternating order compared nine evidence fields per row to the saved dashboard. The earlier installed Python scripts matched 9039e2f after Git line-ending normalization. Median history time fell from 255.045 ms (244.79–262.22) to 221.545 ms (218.51–224.00), down 13.13%. This isolates history processing. It excludes interpreter startup and the rest of governance.

Ten alternating pairs of fresh processes running `local-result.py --help` with bytecode writes disabled had medians of 259.88 ms before and 209.115 ms after. This measures startup through help output only. The startup and history timing differences cannot be added to estimate a saving.

### Regression on the staged build

The tested tree before documentation was `41189d2b49bb43d743c82471d0bc4d4c279f9459`. Ran `node --test` (123/123 passed) and `python -B -m unittest discover -s tests -p "*_test.py" -v` (345/347 passed in 234.444 seconds, including 33 governance tests). Windows returned WinError 1314 in verify_state_test.InventoryTest.test_invalid_input_and_links and skipped style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported. The suite remains non-green here. The earlier Linux results below are historical. No permission, threshold or fixture changes.

### Fresh native regression

A disposable fictional project with no Git ancestor used the installed package and only the reviewed project PostToolUse, Stop and Interrupt hooks. A manual reference baseline (three Match, one Unverified) was excluded. The watcher was off. An independent observer correlated source bytes, timestamps, hook activity, journal and evidence. Each ordinary changed turn produced exactly one automatic receipt. No manual trigger was used for these edits.

| Header | Affected result | PostToolUse count and range (ms) | Stop durations (ms) | Internal review (ms) | Edit to receipt (ms) | Turn (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 14 px | 3 Adjust | 18, 534–838 | 5265, 593 | 4469 | 75345 | 220096 |
| 16 px | 3 Match | 4, 563–598 | 6904 | 5969 | 28813 | 49103 |
| 15 px, driver offline | 3 Unverified | 10, 839–2108 | 11102, 2087 | 8031 | 34520 | 121609 |

First Stop duration less internal review was 796, 935 and 3071 ms. This is a residual including process startup and other work outside the internal timer. The internal review includes more than browser capture. Stop blocked on failure and incomplete evidence. About remained Unverified throughout. Dashboard and read-only lookup agreed at each step. Lookups took 437, 406 and 1640 ms with unchanged inventories. The offline trial overlapped local static analysis. Native timing includes variable load and client activity and is excluded from the controlled comparison.

### Local security review

The disposable pip-audit 2.10.1 check matched all ten pinned names and versions and returned no known vulnerabilities. Local CodeQL 2.27.6 security-extended analyzed 66/66 Python files with no alerts and 38/38 JavaScript/TypeScript files with five existing alerts. Both runs also reported 2/2 Actions files. No results uploaded. Managed setup still excludes fork pull requests.

Reviewed the URL assignments in verify_dashboard.mjs at 44, 378 and 417. The generator limits paths to checked run IDs, fixed report names and approved image filenames. Focused checks rejected 12 invalid names, six invalid run IDs and 15 invalid tile URLs. Four unknown artifacts were omitted and four valid names retained. The other two alerts in tests/catalog-preview.test.mjs at 59 and 99 concern negative assertions that never sanitize application data. No new reachable defect confirmed. Independent review also checked warning aggregation, receipt ordering and final validation.

### Interrupt and recovery

The separate live interrupted edit produced a pending observation, an Interrupt record and no receipt. Lookup returned Unavailable. Recovery at 16 px produced one fresh scoped result with three Match. Stop took 13187 ms, internal review 10609 ms, edit to receipt 55286 ms and full turn 75516 ms. Lookup took 438 ms and left evidence unchanged. Final totals were five eligible edits, four fresh, one missed, zero duplicate, invalid or pending. The missed edit was retained. These account-backed turns do not establish equivalent-session token savings.

Five pre-edit tool calls failed across the two sessions. Both proceeded without manual verification. The interrupted turn took 90363 ms. The client reported cumulative totals of 2117940 tokens (2032256 cached) and 817696 (776960 cached) across unequal workloads, with no comparable control. The native checks reconciled all governance metrics on each completed edit, 16 checks, 12 highlights, 36 decoded images, 61 opened targets without errors and 30 rendered PDF pages from five reports (26 distinct rasters inspected). Removed the temporary project trust, three hook approvals and adapter, stopped the services and observer and confirmed all 76 installed files were unchanged.

### Matched Chromium timing

Used Chromium 151.0.7922.34, the same training fixture bytes at 390 × 844, three optional sessions and no watcher. Each block had five cycles of the seven cases. V4 at 1f3801c ran first in the first comparison. All seven process medians exceeded the agreed overhead budgets there.

| Case, n=5 per version, process ms | V4 median (range) | V5 median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 2666.93 (2380.95–2771.45) | 3341.77 (2679.83–3464.01) | +25.30% |
| One edit | 1976.16 (1883.97–2203.13) | 2260.27 (2036.90–2755.35) | +14.38% |
| Shared failure | 2862.18 (2462.17–2926.28) | 3427.81 (2726.25–4048.70) | +19.76% |
| Repeat failure | 2734.17 (2587.19–3120.35) | 3517.20 (2880.92–3810.55) | +28.64% |
| Restoration | 2847.63 (2755.41–3039.72) | 3723.97 (2945.83–3802.33) | +30.77% |
| Passing reuse | 514.49 (395.58–685.82) | 729.60 (444.11–776.97) | +41.81% |
| Local lookup | 271.98 (252.41–281.27) | 475.26 (332.84–607.30) | +74.74% |

The V5 internal median across 25 fresh reviews was 2750 ms. The five full internal pairs gave +26.61%. The dashboard and lookup agreed. Timing depends on history length. V4 validates the current result while V5 also validates historical evidence.

Separately compared completed V5 projects from 9039e2f and this build with identical sequences of candidate hashes, outcomes, reuse and artifact counts. The first attempt omitted the three-session setting and correctly returned Unavailable. With the original setting restored, ten alternating pairs of fresh lookup processes gave 619.50 ms (573.39–692.37) before and 517.215 ms (489.08–572.62) after, down 16.51%. Every lookup matched its dashboard metrics and both project inventories, timestamps and hashes remained unchanged. This matched-history comparison does not establish compliance with the V4 budget.

Repeated all cases on fresh installations with V5 first. No samples were dropped.

| Case, n=5 per version, process ms | V4 median (range) | V5 median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 2812.19 (2550.10–3017.64) | 2773.26 (2570.44–3279.53) | −1.38% |
| One edit | 2032.35 (1984.86–2855.59) | 2151.33 (1946.79–2337.96) | +5.85% |
| Shared failure | 2876.82 (2825.35–3438.42) | 2905.09 (2686.83–3062.56) | +0.98% |
| Repeat failure | 2972.94 (2828.43–3514.61) | 2999.33 (2886.18–3088.51) | +0.89% |
| Restoration | 2987.42 (2761.73–4124.65) | 2931.91 (2821.75–3320.65) | −1.86% |
| Passing reuse | 555.17 (435.21–841.37) | 613.70 (420.21–655.32) | +10.54% |
| Local lookup | 289.54 (259.24–351.09) | 434.28 (326.92–470.54) | +49.99% |

The second V5 block had a 2360 ms median across 25 fresh reviews and +4.84% for the five full internal pairs. Review and reuse met their 10% and 15% budgets only here. The difference between trials does not isolate a cause. Lookup exceeded 15% in both. Do not claim reliable compliance. Further work should profile filesystem resolution and validation costs by history depth under interleaved load.

In each V5 block the final dashboard and lookup matched on 3/4 evaluated, three Match, one Unverified, one resolved cause, 15 eligible edits, 15 fresh edit receipts, five reuses, no missed or duplicate receipts, 25 fresh reviews overall and five lookup measurements. Final lookup left file contents and timestamps unchanged.

The four manual blocks had no driver timeout. Checked 100 report sets and the hashes of 500 rendered PDF pages. Each block recorded 65 measured comparisons including 27 identical PNG pairs. Chromium opened 1008 dashboard targets without errors. Decoded 390 linked images in the two V5 blocks and reconciled highlights to checks and source reports.

## V5 follow-up from 852687a

### Integrity and latency controls

A deterministic regression replaced page-verification.json on its second open. The original code returned the changed trigger despite checking the previous digest. The verifier now hashes one buffer and parses that buffer with the existing duplicate-key rejection. Receipt owners must be canonical 32-character lowercase hex IDs before use as filenames. State loading still resolves the entire path and verifies the checksum. Independent review found that changing only worksheet_io.py or local-result.py left the previous runtime fingerprint intact. Both mutations now invalidate it.

The lookup test initially reached dashboard-only notes. It now skips those and optional host annotations, rechecks historical reports and reports Unknown on damage. The final source, state and receipt checks remain after governance evaluation. The first full run caught a keyword-call incompatibility in two existing concurrency tests. Restored positional calling and reran the original writer and tamper tests without edits. All three focused lookup checks passed.

A simulated loopback driver delayed three simultaneous responses by 13 seconds. One device configuration and one cleanup request each completed at 13.02 seconds. The screenshot failed closed at 12.02 seconds. Tests check 24-second socket timeouts for device metrics, window rectangle and cleanup and 12 seconds for startup, navigation and screenshot. These are per-operation waits, not an overall deadline. Every command ran once. Failed cleanup still invalidates capture. This exercise establishes timeout behavior only.

### Full regression

Ran `node --test` and `python -B -m unittest discover -s tests -p "*_test.py" -v` in clean staged copies using the pinned environment. The first run had 123 Node passes and 341 Python passes, two errors, one failure and one skip. The two concurrency regressions above accounted for one error and one failure. The corrected runtime and tests (tree `afff8c5fceaca653b0ff1e4832e4399b53436f54` before documentation) had 123/123 Node and 343/345 Python passes including 31 governance tests in the Python suite. Windows took 224.233 seconds for Python and ended with one error in verify_state_test.InventoryTest.test_invalid_input_and_links (WinError 1314) and one skip in style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported. The Windows suite remains non-green. See the separate guest results below.

### Installed regression and simulated delivery

Tested an upgrade in a separate fictional manual project from the Git archive at 852687a. Preserved the earlier installed directory and installed the new package in its place. Before setup, doctor showed the installation was stale and lookup returned Unavailable. Repeated setup and obtained a different Incomplete run ID, retaining the old report hashes and byte-identical decision history. This check intentionally had no browser.

In another disposable project, installed the staged package, configured the Codex adapter without client trust, generated the approved training references and enabled governance. A manual Chromium baseline had three Match and the About gap. Sent two **simulated** PostToolUse events per change, then a simulated Stop or Interrupt. The watcher remained inactive. No account or editing agent was involved. These are integration checks, never native delivery evidence.

| Change | Observed result | Cumulative eligible / fresh | Resolved |
| --- | --- | --- | --- |
| 14 px | Three Adjust, one shared cause | 1 / 1 | 0 |
| 16 px | Three fresh Match | 2 / 2 | 1 |
| 15 px, driver stopped | Three Unverified | 3 / 3 | 1 |
| 14 px, interrupted | No receipt, Unavailable | 4 / 3 | — |
| 16 px, service restored | Three fresh Match | 5 / 4 | 1 |

Lookup and dashboard metrics agreed after each completed edit. No duplicate receipts. The interruption stayed visible as one missed edit. Every lookup left all project file hashes and modification times unchanged. Checked five report sets, rendered 30 PDF pages, reviewed 26 distinct pages on a contact sheet and opened 58 dashboard targets in Chromium without errors. Adapter removed and services stopped.

### Matched performance recheck

Repeated the seven-case procedure below with Chromium 151.0.7922.34, three optional sessions, the training fixture at 390 × 844 and no watcher. Used V4 at 1f3801c and the corrected V5 staged scripts. The first V5 block completed but failed the input-hash comparison. Seven files in the Git index used LF while the V4 export used CRLF. Normalization confirmed only line endings differed. Discarded that block for comparison and repeated all five V5 cycles with byte-identical V4 fixture inputs. Both completed V5 blocks had zero driver timeouts. This limited run cannot establish reliability under all loads.

| Case, n=5 each, process milliseconds | V4 median (range) | V5 median (range) | Change |
| --- | ---: | ---: | ---: |
| Full | 2731.37 (2374.65–2933.00) | 2669.38 (2566.58–2857.47) | −2.27% |
| One edit | 1999.07 (1835.17–2096.24) | 1978.39 (1885.10–2237.42) | −1.03% |
| Shared failure | 2713.17 (2637.52–2862.89) | 2912.30 (2718.37–3027.88) | +7.34% |
| Repeat failure | 2879.55 (2713.42–3049.09) | 3013.49 (2711.40–3166.84) | +4.65% |
| Restoration | 2903.51 (2829.88–3069.00) | 3037.06 (2657.91–3161.80) | +4.60% |
| Passing reuse | 516.70 (374.82–679.33) | 559.33 (434.83–746.31) | +8.25% |
| Local lookup | 278.88 (262.74–300.19) | 394.05 (319.85–541.50) | +41.30% |

The review and reuse medians met their respective 10% and 15% budgets in this trial. Lookup exceeded 15%. An isolated comparison alternating reader order on the same 25 validated receipts and five reuse records checked IDs, sources, outcomes, checks, identities, timings and artifact counts. Six samples each gave 263.85 ms (262.67–296.95) with the prior V5 reader and 219.07 ms (211.87–221.02) after the change, a 16.97% reduction in history processing. These are not whole-command times. Do not substitute V4 latest-only validation for governance history.

Matched V5 dashboard and lookup totals were 3/4 evaluated with the About gap, three Match, zero Adjust, one Unverified, one resolved cause, 15 eligible manual edits and 15 fresh receipts, five valid reuses, zero missing or duplicate receipts. Internal median over 25 fresh runs was 2266 ms. The five full internal medians compared at 0.00% overhead. Final lookup preserved the file inventory, hashes and modification times. None of the timings measure AI token savings.

Checked the two matched blocks and the excluded LF block separately, covering 75 JSON and Markdown report sets and 385 rendered PDF pages. Reviewed 129 distinct pages on contact sheets and opened 768 dashboard targets without errors. Each matched block had 15 edits, 25 fresh receipts, 65 measured comparisons and 27 byte-identical PNG pairs. Reconciled issue and resolution links to their run, page and rule. Decoded 426 linked reference, actual and highlight paths across both V5 blocks and the synthetic integration project.

### Security and native limits

The prior temporary trust and disposable scanners were removed after the earlier V5 trial. No fresh client trust or account use in this follow-up. Do not transfer the earlier live results to this revision. Recheck using the [native trial procedure](examples/verify-v5/README.md) in a fresh authorized folder. Preserve inactive watcher status, independent edit observation and one receipt per completed ordinary edit.

Local redacted pattern checks covered staged content and reachable Git history. Seven historical blobs matched, all existing negative validation inputs in tests/pack.test.mjs, tests/page_audit.test.mjs and tests/release_assets_test.py. Their assertions explicitly require refusal of private values or invalid URLs. No confirmed exposed credential in this review. Independent correctness, security and simplicity reviews covered the runtime changes. No new dependency, hosted integration or workflow. Fresh Gitleaks, CodeQL, pip-audit and ClamAV reports are unavailable pending separate disposable tool authorization. Earlier scans are not results for this revision. GitHub-managed CodeQL remains unchanged and excludes fork pull requests.

### Platform check

The host has no WSL installation. No Windows privilege or policy changes. Used a diskless, network-disabled QEMU 20261211 guest with Alpine 3.23, Linux 6.18.67, Python 3.12.16, ReportLab 5.1.2, pypdf 7.1.1 and Pillow 13.0.0. An unversioned extraction tool failed the expected hash and was never run. The publisher's versioned 7-Zip 26.06 release matched the prior checksums. Verified the signed Alpine index and package hashes. Guest UID 65534 had no effective capabilities. Guest code checked input hashes, created a real symlink and ran both existing tests unchanged.

```sh
python -B -m unittest discover -s tests -p "verify_state_test.py" -k test_invalid_input_and_links
python -B -m unittest discover -s tests -p "style_standard_pdf_test.py" -k test_symlink_image_escape_is_rejected_if_supported
```

Both passed in the guest with zero skips in 20.621 seconds. Independent controls confirmed a linked source and escaped image were rejected, and ordinary files were accepted. No escaped PDF was created. Guest exit 0, powered down and temporary guest downloads removed. This is separate from the Windows results.

## V5 continuous governance · controlled Windows trials

Starting develop and fetched origin/develop both resolved to `1f3801c74eb45e952a0bf6f1174b24f9f5bb2f1f`. David authorized the plan, designs, disposable client, three hooks, account, Chromium and scanners. The [fictional procedure](examples/verify-v5/README.md) uses no application data. No new dependencies or hosted integration. All times below are milliseconds. This work does not establish speech, equivalent-session savings, deployment or a production approval.

### Native delivery

One Codex trial. A fresh isolated project, exact project trust, PostToolUse, Stop and Interrupt only, Chromium 151.0.7922.34 and a dedicated driver. No watcher, no prior failed V5 edit starts and zero manual verifier or hook invocations in the ordinary edits. An independent observer matched source digests and timestamps to client event windows, journals and unique result files. The manual training baseline is excluded. Separate requests used only the desired edit.

| Turn | Expected and observed | Edit to receipt | Whole turn | Changed PostToolUse | First Stop | Internal review |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 14 px | 3 Adjust, one cause | 83579.21 | 211065.41 | 765 | 5432 | 4578 |
| Restore 16 px | 3 fresh Match | 42515.04 | 63215.41 | 614 | 6097 | 5110 |
| Offline 15 px | 3 Unverified, Incomplete | 31410.91 | 105028.05 | 952 | 7971 | 6766 |
| Separate recovery at 16 px | 3 fresh Match | 42278.38 | 64562.98 | — | — | 4282 |

Ordinary delivery 3/3. Later Stop calls on the first and third turns took 584 and 760 and added no receipts. The offline result supplied no stale images. Separately, interruption after observing a change to 14 px produced an Interrupt journal, zero receipts and Unavailable exit 3. Across all five eligible changes including that intentional interruption, 4/5 delivered, one missing and zero duplicates. Five report sets including the manual baseline, 30 PDF pages rendered, 26 distinct pages reviewed and 61 files opened including three additional governance images. Temporary trust entries, hooks, adapter and services removed.

This native snapshot predates later fixes in governance_decisions.py, local-result.py, project-verify.mjs, verify_dashboard.css and .mjs, verify_governance.py and verify_hooks.py. In that snapshot the second lookup incorrectly counted one eligible edit and zero resolutions while the dashboard showed two and one. The recorded raw results were correct. Corrected history and timing projections were checked independently. No second native trial on the final revision is claimed.

### Acceptance cases

| Case | Expected and observed unless qualified |
| --- | --- |
| A, B | One shared header declaration at 14 px, three affected consumers, one confirmed cause and no owner choice. Repeating failure produces a distinct run. |
| C, D | Fictional Orders-only exception lowers active views from three to two with three raw Adjust. Revocation restores three. Controlled UTC lookup checks before, exactly at and after expiry with no edit or writer lock. |
| E | Restoration gives three fresh Match and resolution. Unchanged passing repeat reuses the run. Reintroduction reopens as recurring. |
| F, G | See native outage and recovery above. Every completed benchmark full run has three Match plus one About gap and stays Incomplete. |
| H | Original dialog and restored state each gave nine Match. Broken row gave six Match and three action-group Adjust across 320, 390 and 1280. Separate 13-case geometry exercise checked the 171 px stack and 172/173 px row boundary, longer text, 200% enlargement, RTL and deliberate faults. Existing approved 320 × 710 scope and original bytes retained. |
| I, J | Isolated fixtures exercise preview, rejection, changed evidence, consent, adoption, conflicting replacement, withdrawal and rollback. Unknown consumers cannot inherit an approval. |
| K, L | Tests exercise torn writes, concurrent updates, branch isolation, missing and altered evidence, damaged decisions, legacy behavior, upgrade, preference preservation, removal and project isolation. These are local tests without native credit. |

Dashboard proposal and rendered build reviewed together at 320 × 710, 390 × 844 and 1280 × 900 with keyboard, focus, touch and evidence navigation. Actual data includes a recurrence, previous resolution, revoked scope and training rule version. David explicitly accepted these V5 visuals and usability. No expansion of the V4 acceptance. Contact sheets of the pilot and dialog covered 68 distinct rendered pages from 76 PDF pages. Chromium opened 66 pilot and 70 dialog dashboard targets without errors.

### Performance

Separate disposable copies of V4 and V5 on the same host, same dedicated driver, browser build, 390 × 844 table fixture and optional three-session limit. Default remains sequential. Five mixed cycles per version, V4 block first. Alternate Maple and Acorn in Orders, then use the same CSS sequence each cycle. Measure subprocess start through exit, including report generation. Reconcile the candidate file hashes, affected pages, ledger, receipt, reuse IDs and rendered outputs. Check for unchanged file inventory and modification times around each lookup. Percentage change uses the ratio of medians. Ranges include slow attempts within completed cycles.

| Case, n=5 each | V4 median (min–max) | V5 median (min–max) | Change |
| --- | ---: | ---: | ---: |
| Full | 3079.68 (2638.72–3290.25) | 2846.10 (2782.35–5844.73) | −7.58% |
| One edit | 2346.56 (1973.23–3004.62) | 2195.47 (2025.12–2610.75) | −6.44% |
| Shared failure | 3030.60 (2756.43–3138.74) | 3061.52 (2831.64–3394.47) | +1.02% |
| Repeat failure | 2858.37 (2786.64–3079.22) | 3128.88 (2811.02–3263.36) | +9.46% |
| Restoration | 2930.40 (2769.50–3163.29) | 3238.78 (2869.58–3597.45) | +10.52% |
| Passing reuse | 568.09 (431.96–717.30) | 606.10 (553.49–869.54) | +6.69% |
| Local lookup | 277.83 (243.44–312.79) | 486.42 (398.40–655.33) | +75.08% |

The dashboard and read-only lookup agreed on 3/4 evaluated, 3 Match, 0 Adjust, 1 Unverified, one resolved cause, zero open, 15 eligible manual edits with 15 receipts, five reuses and zero missing or duplicate deliveries. The 25 fresh reviews had median internal 2390. The independently recorded five full pairs gave −1.32% for internal time and five external lookups gave median 486.42. The dashboard's internal timing excludes process and publication overhead. Full project clearance would be wrong. Inventory, hashes and modification times of the measured project were identical before and after the final lookup. No AI call was involved.

Restoration exceeded the 10% review budget and lookup exceeded 15%. The historical 292.78 lookup was not the baseline. A separate cumulative profile showed 26 receipt validations versus two, 667 path resolutions versus 102 and 376 V5 file hash calls. History is checked for governance because latest-only lookup lost open work and resolutions. Removed an extra snapshot by reusing the first and checking again after projection. Retained artifact and path checks. No token savings inferred.

Failed attempts retained separately. Two initial port preflights encountered a busy socket before measurement. A preliminary five-cycle V5 block before final race hardening had medians 2833.08, 2253.44, 3223.48, 3236.82, 2953.33 and 624.89 for the first six cases. The first corrected rerun stopped in cycle one with a configuration timeout and cleanup failure on repeat14, two Adjust and one Unverified. A separate lifecycle recheck under load hit two cleanup timeouts on its first shared edit. Neither was counted as a successful cycle. The unchanged five-cycle retry supplied the V5 column. These results do not guarantee timing reliability.

Internal restoration medians rose from 2407 to 2531 while dashboard publication medians rose from 311.08 to 349.08. The initial V5 block had only +0.78% wall-clock restoration overhead. Five samples cannot isolate scheduling effects. Separate simulated PostToolUse invocations in two fresh copies with no browser, client trust or Stop produced five observations each and zero receipts as intended. Process medians were 325.66 (304.68–346.77) on V4 and 320.76 (316.79–335.91) on V5, −1.50%. Native timing above includes client work.

The unchanged lifecycle retry after the scanner load subsided passed with three raw Adjust throughout exception and revocation, passing reuse and fresh recurrence. Its five reports produced 34 PDF pages, 26 distinct pages inspected and 66 targets opened. For both complete V5 measurement blocks, V4 and the two interrupted benchmark or lifecycle attempts, 81 JSON and Markdown report sets and 413 PDF pages were checked including artifact hashes. Reviewed 140 distinct rendered pages on contact sheets. Opened 825 linked targets in Chromium with zero errors. Across all eight V5 projects, 609 distinct project-local reference, actual and highlight paths decoded. Cause and resolution links were matched to underlying page, rule, run and raw outcome. Replaying the final evaluator over each retained ordinary native summary reproduced the dashboard metrics, including eligible counts 1, 2, 3 and resolved counts 0, 1, 1.

### Regression and security

Run `node --test` and `python -B -m unittest discover -s tests -p "*_test.py" -v` with the pinned PDF dependencies in a clean exported index. Initial integrated run had 123 Node passes and 337 Python passes of 339. The final code and tests at tree `d19733ff2683f9dd087253580ab81490f0486ad1` had 123/123 Node, 339/341 Python in 391.008 s including all 29 governance cases. Only STATUS and VALIDATION were subsequently updated. Both Python runs ended with one error and one skip. In verify_state_test.InventoryTest.test_invalid_input_and_links Windows returned 1314 creating link.js. style_standard_pdf_test.test_symlink_image_escape_is_rejected_if_supported skipped for the same missing privilege. The suite is not green. No policy change or reuse of old Linux results. An initial sandboxed focused command could not run the Node installer. The authorized rerun exposed the expected regression before its fix.

Local disposable scans with no code uploads or workflow changes. Gitleaks 8.30.1 scanned all 62 reachable history commits and the staged export with no leaks reported. ClamAV 1.5.5 with updated official databases reported zero infected among 384 files. pip-audit 2.10.1 reported no known vulnerabilities for ten exact pins. CodeQL 2.27.6 security-extended scanned 66 Python files with zero alerts and 38 JavaScript/TypeScript files with five alerts. Two catalog-preview.test.mjs lines 59 and 99 are test assertions, not input filters. The three verify_dashboard.mjs URL sinks at 44, 378 and 417 receive validated local report or image names. Focused checks refused 12 invalid image names, six invalid run IDs and 15 invalid tile URLs, omitted four unknown artifacts and retained valid links. No confirmed exploitable finding in this scope. Independent review rechecked the projection and timing fixes. External timing provenance still depends on the independent observer.

### Corrections and rechecks

Initial governance tests failed before the implementation existed. Added regressions and corrected stale or torn decision history, changed owner and evidence binding, obsolete mappings, missing source attribution, dropped Adjust alongside unknown checks, loss of other affected pages after a single edit, age and deferral handling, old instruction block upgrades, mobile menu visibility and alignment. Later tests reproduced stale lookup during a concurrent edit and mismatched, duplicate or nonfinite timing inputs. Revalidate after projection and bind each timing to its exact run and candidate digest. The focused race and timing tests passed. Test harness corrections compared affected IDs as a set, checked the locked file inventory outside the Windows lock while retaining the lookup inside it, and used the actual fixture root for timing files. No legacy tests were changed.

## V4 dialog acceptance and mixed workload at 884a603

December 12, 2026. David explicitly accepted the fictional dialog visuals
and usability. The 320 × 710 approved reference, restored implementation
and listening copy capture had identical PNG hashes. No baseline changed.
This decision does not certify accessibility or authorize release.

### Speech evidence boundary

The local listening file opened at 390 × 844 in Chromium 151.0.7922.34
with initial focus on Cancel. Windows Narrator 10.0.26100.10075 started
separately with permission. The Windows control client could not bind
the preview reliably, system output recording failed before capture on
three attempts and the Narrator window timed out before Speech Recap
could be inspected. Confirmed the trial reader and its helper stopped.
No audio, microphone input, speech transcript or listener observations
were collected. Announcement wording, order, repetition and timing remain
Unverified. Keep the [listening exercise](examples/verify-v4/README.md#listen-with-a-screen-reader)
separate from keyboard, accessibility tree and owner acceptance evidence.

### Three-session mixed regression

Fresh fictional table install on Windows, dedicated Chromium and matching
driver 151.0.7922.34, 390 × 844, manual mode, watcher inactive. Five cycles
in a single growing history. Process wall time in milliseconds.

| Case | Median | Range |
| --- | ---: | ---: |
| Full review | 2640.09 | 2545.20–4021.50 |
| Single page copy | 2027.88 | 1952.46–2157.89 |
| Shared 14 px | 2784.44 | 2720.01–2964.57 |
| Unchanged 14 px | 2821.76 | 2722.68–2893.49 |
| Restore 16 px | 2932.71 | 2873.42–3089.72 |
| Unchanged 16 px | 578.90 | 463.63–624.58 |
| Local lookup | 292.78 | 264.77–345.37 |

Verified source hashes, affected pages, observed sizes and receipt links
for 15 edits and 25 fresh reviews. All 65 covered captures returned the
expected measurement. The five full reviews remained Incomplete for the
known About gap. All ten 14 px runs required adjustment. Every failing
repeat produced a fresh receipt. The five copy edits and five restorations
passed their recorded scope. Each passing repeat reused the restoration.
Each lookup left file inventory and modification times unchanged.
Checked 240 dashboard targets, rendered and hash-checked 115 pages from
25 PDFs and inspected 47 distinct page images on contact sheets.
No unexpected loss of capture. The earlier failure remains unexplained.
No additional native edits or token measurements are claimed.

The [previous regression and scan results](#regression-and-scan-results)
cover the unchanged runtime, tests and dependency lock. Compared the
symlink test scripts, helper, target modules, fixture and lock against
`29e66b6` with no changes. The three test and helper hashes also matched
the saved Linux log. This was an evidence check only. The Windows error
and skip remain recorded. No operating system settings were changed.

## V4 browser reliability from 52e6179

December 12, 2026. Windows, Chromium and ChromeDriver 151.0.7922.34,
fictional manual projects and inactive watcher. No new native trials,
trust entries, deployment, account measurements or changes to approvals.

### Driver failure evidence

The earlier three-session failure had only generic browser errors and
15,532 ms internal time. Elapsed time cannot identify the failing call.
Tests reproduced missing operation names, cleanup obscuring the first
failure and a successful HTTP status hiding an error in the cleanup body.
All 18 capture tests passed after correction. Independent review rechecked
seven simulated cleanup cases. The 12 second socket timeout is unchanged.

A local HTTP stub delayed startup for 14 seconds. Three sessions made
exactly three startup requests. Full review returned Incomplete in 13.50 s.
With the listener stopped it reported startup refusal in 3.94 s. Both runs
had nine Unverified, no images, correct dashboard and ledger reasons and
lookup exit 2 for the same run. This demonstrates two known failures
without attributing the historical incident to either.

### Dialog and accessibility checks

After the stricter cleanup check, two concurrent sessions on the standard
dialog returned nine Match, three Match and six Adjust after reducing
Cancel contrast, then nine Match after restoration. Local lookup preserved
all evidence hashes. Dashboard totals agreed with 27 fresh checks, nine
valid required groups and three Adjust among 18 contrast observations.
Keyboard navigation, focus, retry and accessibility tree assertions passed.
The listening export refused replacement and the 320 × 710 driver capture
matched the approved PNG byte for byte. No system recording or observed
screen reader speech. Timing, order, repetition and David's visual and
usability acceptance remain open.

### Repeated full reviews

Five forced table reviews per limit per batch, separate fresh installs.
Wall milliseconds include startup, evidence and dashboard. Median and range.
First batch ran 3, 2, 1 before tightening the cleanup response check.
Second ran 1, 2, 3 with that check and regression and scan workloads
running in the background. Load varied and the batches were not randomized.

| Sessions | First batch | Second batch |
| --- | ---: | ---: |
| 1 | 4752.31 (4508.87–4824.81) | 5808.39 (5183.05–6059.12) |
| 2 | 3586.83 (3409.69–3791.59) | 4861.01 (4472.08–6222.88) |
| 3 | 2644.99 (2614.63–2776.04) | 3081.82 (2982.77–3245.67) |

All 90 covered captures matched. Each run remained Incomplete with
the known About gap and zero reuse. Three sessions reduced the median
by 44.3% and 46.9% respectively against one in each batch. Two sessions
had the slowest individual run under load. These samples cannot establish
a failure rate or isolate load effects. Keep sequential review as default.
Across both batches and the dialog checks, rendered 168 pages from 35
PDFs, reviewed contact sheets and opened 334 local dashboard targets
without a broken link.

### Regression and scan results

Isolated index tree `2c160d6` before documentation updates. Node passed
117/117. Python ran 312 tests in 273.877 s. 310 passed. Windows denied
symlink creation in the inventory test (WinError 1314) and the PDF symlink
test skipped. The suite exited with an error. The two cases and link
validation code are unchanged. Earlier Linux evidence remains historical.

Local Gitleaks 8.30.1 reported zero leaks in 60 scanned commits and the
snapshot. ClamAV 1.5.5 scanned 376 files with fresh official signatures
and found no matches. pip-audit 2.10.1 reported no known vulnerabilities
for ten locked packages. Local CodeQL 2.27.6 security-extended covered
61/61 Python files with no alerts and 37/37 JavaScript/TypeScript files
with the same five alerts. Two catalog test assertions do not sanitize
input. Three dashboard URL assignments receive checked filenames.
Rechecks rejected 15 invalid tiles, 12 invalid image names and six
invalid run IDs, and omitted four unknown report names. No new confirmed
security issue. No uploads. Managed CodeQL excludes fork pull requests.

## V4 full reviews from 24b8b45

December 12, 2026. Windows, fictional builds, dedicated Chromium and
ChromeDriver 151.0.7922.34. Manual installations with watcher inactive.
No native client or global settings changed. Prior native evidence remains
historical. No equivalent-session token measurements in this work.

### Full review times

Five forced full reviews per fixture per configuration, including Python
startup, browser work, evidence and dashboard. Wall milliseconds, median
(minimum–maximum). Sequential baseline from an archive of 24b8b45. Each
three-session trial ran separately on the same machine with an independent
server and driver. The process setting is optional and defaults to one.

| Fixture | One session | Three sessions | Median reduction |
| --- | ---: | ---: | ---: |
| Table | 4464.90 (4400.74–4520.08) | 2475.87 (2427.28–2577.34) | 44.5% |
| Dialog | 6217.85 (5955.62–12767.65) | 3291.38 (3210.71–3409.12) | 47.1% |

The table retained three Match and the known About coverage gap every
time. Both dialog runs produced 45/45 Match at 320, 390 and 1280 CSS px.
The two slow baseline dialog samples remain included. These are sequential
batches and do not control host load. The measurements precede the fix for
overlapping page IDs. Neither fixture uses overlapping IDs.

### Final implementation

The first three-session table cycle on the final implementation stopped
after all three browser captures failed. The full review remained Incomplete
with four Unverified. Cause undetermined. A fresh install completed the
same five cycles with no assertion or timeout changes. The growing
history and mixed workloads differ from the full-only comparison.

| Case | Median ms | Range ms |
| --- | ---: | ---: |
| full | 3002.7 | 2752.3–3121.24 |
| copy | 2576.32 | 2119.79–2702.75 |
| shared | 3073.3 | 2793.33–3252 |
| repeat14 | 2959.68 | 2736.94–3222.88 |
| restore | 2989.74 | 2893.74–3275.89 |
| repeat16 | 638.83 | 488.78–756.62 |
| lookup | 321.35 | 306.29–352.2 |

Each 14 px repeat generated fresh failures. Each 16 px repeat reused the
restoration. Lookup left the evidence file inventory and times unchanged.
A separate two-session dialog trial returned nine Match, then six Adjust
and three Match for pale Cancel, then nine Match. Lookup and dashboard
agreed with the receipts, including three failed contrast observations
among 18. With the driver stopped, lookup returned the same verified
receipt at two sessions, Unavailable at three and the original result
again at two. Checked 541 local dashboard targets, rendered 318 pages from
49 PDFs and inspected 111 distinct page images on contact sheets.

An overlap test initially timed out on the sequential implementation.
Independent review identified a pre-existing artifact collision. The
screenshot for orders-ref overwrote the reference copy for orders.
A failing hash assertion reproduced this even in serial mode. Numbered
file stems now preserve distinct evidence for conflicting IDs. The
original page and rule IDs still identify findings. Reviewers checked
the fix and the mixed-engine fallback.

### Screen reader preparation

The listening export accepts only the known example bytes, embeds the
standard stylesheet and simulates one failure followed by a real retry
in memory. Repeat export refused replacement and preserved the file.
A local file check confirmed no other requests, keyboard activation,
Escape, reopening, failure, retry, focus at the success message and a
clean reload. A Playwright screenshot differed slightly. Recapturing the
file with the original driver, 320 × 710 CSS pixels and scale one returned
the exact approved PNG bytes. The keyboard probe checked Chromium's
accessibility tree, including assertive error and polite success text.
No system audio was recorded. Speech timing, order and repetition remain
unverified. No new visual or usability approval was inferred.

### Local checks for the session changes

From isolated index tree `2246f7f` before these status and validation
notes, Node passed 117/117. Windows Python ran 308 tests in 238.64 s.
306 passed, including all six session regressions. The inventory symlink
case errored with WinError 1314 and the PDF link case skipped, so the
Windows suite still exited with an error. Neither test nor the affected
link validation code changed. The earlier Linux passes remain historical.
No OS policy changes or new Linux trial.

Gitleaks 8.30.1 found no leaks across 59 reachable commits or the source
snapshot. ClamAV 1.5.5 with fresh official signatures found no matches in
376 files. pip-audit 2.10.1 returned no known vulnerabilities for ten
locked packages. CodeQL 2.27.6 extended queries covered 61/61 Python
files with no alerts and 37/37 JavaScript files with the same five
previously reviewed alerts. The two catalog test assertions and three
dashboard URL sinks were unchanged. Rechecked rejection of 15 tile URLs,
12 invalid image names and six invalid run IDs, plus omission of four
unknown report names. No new confirmed security finding. No hosted scan,
deployment, new dependency or release.

## V4 follow-up from 29e66b6

December 12, 2026. Local Windows tests on develop with fictional data,
Chromium and ChromeDriver 151.0.7922.34. No change to approved images,
dialog wording, dashboard design, hook commands or owner decisions.

### Accessibility evidence

Two regressions failed before the fixes. A background control behind
the native modal received accessibility credit. A Save button disabled
through its fieldset received keyboard credit. Both now stay Unverified.
The first legend's Help button still qualifies. Multiple native modals
also leave the active layer for separate review. The test uses a temporary
in-memory document. Chromium exposed the expected dialog role, name,
description, modal state and focused Cancel and Delete controls. The
failed move produced the retry text inside an assertive alert. The retry
moved one item and exposed its confirmation inside a focused polite
status. Keyboard navigation, cancellation, Escape and return focus passed.

The fresh installed fixture returned nine Match, then three Match and
six Adjust for pale Cancel, then nine Match. The dashboard reported nine
valid comparisons for nine required, 27 fresh checks and three contrast
failures among 18 observations. Lookup confirmed each receipt and left
file contents unchanged. This was a separate manual trial. The seven
prior native turns were not repeated or counted again. Screen reader
speech and David's final V4 visual and usability assessment remain open.

### Lookup and verification costs

Profiling the 30-row table history showed 26 calls to the receipt validator
for one lookup. The reader was rebuilding earlier report rows. The new
mode checks every journal entry and validates current evidence twice.
It avoids historical report reads for older results with explicit owners.
The full dashboard still reports a damaged historical PDF as invalid.

Ten paired process measurements used the identical fresh 25-receipt,
five-repeat history and installed verifier. The harness alternated the
order of the 29e66b6 reader (full history default) and current reader.
The first harness attempt passed unexpected arguments and failed before
collecting pairs. Corrected measurements include Python startup. Medians
were 532.465 ms (458.74–557.09) and 278.495 ms (265.19–317.29), down 47.7%.
All ten pairs returned identical JSON with the expected revision, original
run and counts. All 339 evidence files retained their hashes and mtimes.
These are read-only latency measurements. No model usage was measured.

The independent reviewers identified two early optimization regressions.
A damaged interruption could be missed and a duplicate of an older receipt
could suppress the current result. Both failed focused tests. Missing
results now follow the original interruption path and unmatched receipts
force full ownership validation. Both tests and independent parity checks
passed after correction. Missing journal entries, changed current files
and conflicting chronology still withhold the answer.

A separate fresh install completed five table cycles with the original
390 × 844 conditions. Wall times in milliseconds follow.

| Case | Updated median | Range | 29e66b6 retry median (range) | Change |
| --- | ---: | ---: | ---: | ---: |
| full | 4838.16 | 4455.38–5858.35 | 4683.04 (4468.31–5074.47) | 3.3% |
| copy | 2250.51 | 1856.68–2532.94 | 2135.49 (1963.79–2432.13) | 5.4% |
| shared | 4774.84 | 4411.33–6020.94 | 4738.89 (4681.49–4922.07) | 0.8% |
| repeat14 | 4819.05 | 4586.23–6241.72 | 4855.86 (4716.19–4897.7) | -0.8% |
| restore | 5064.96 | 4471.61–6110.26 | 4809.72 (4541.06–4999.25) | 5.3% |
| repeat16 | 432.51 | 378.47–696.25 | 500.48 (405.49–703.91) | -13.6% |
| lookup | 271.15 | 215.56–282.08 | 420.36 (315.82–572.91) | -35.5% |

Full includes the About gap. Shared changes affect three pages. A failed
repeat produced fresh checks each time. Passing repeats reused all three.
An attempted fresh 29e66b6 comparison stopped during cycle two when one
repeat14 capture failed and two font differences remained visible.
Cause unconfirmed. No assertion was changed. After the updated run and
regressions finished, a clean archive of 29e66b6 completed all five cycles.
These sequential trials show mixed costs and overlapping review ranges.
They cannot isolate a full-review speedup. The paired test above isolates
the lookup change on the same files.
The equivalent-session token reduction target remains unmet.

Opened all 380 local dashboard targets across the stopped baseline,
completed table and fresh dialog trials. Rendered 195 pages across 37
PDFs and inspected 98 distinct raster images at contact sheet resolution.
The separate baseline retry added 240 working links and 115 rendered
pages across 25 reports, with 47 distinct page images inspected.
No manual acceptance or speech results were inferred.

### Follow-up regression and security checks

Isolated staged tree `80641f5` before these status and validation notes.
Node passed 117/117. Python ran 302 tests in 219.41 seconds with 300 passes.
Windows again denied inventory symlink creation (WinError 1314) and skipped
the PDF link case. The Windows suite exited with an error. Both tests and
their target link-handling code are unchanged. The Linux results below
belong to the earlier checkpoint. No new Linux run or OS policy change.

Local CodeQL 2.27.6 extended queries covered 60/60 Python files and 37/37
JavaScript files. No Python alerts. The same five JavaScript alerts
documented below recurred at the same locations. The two test assertions
and three dashboard sinks were unchanged. Rechecked rejection of 15 tile
URLs, 12 unsafe image names and six invalid run IDs. Four unsupported
report names were omitted. No new confirmed security findings.
Gitleaks 8.30.1 found no leaks in 58 reachable commits or the isolated
source. ClamAV 1.5.5 with fresh official signatures found no matches in
375 files. pip-audit 2.10.1 found no known vulnerabilities in ten pinned
packages. No hosted workflow, code upload, release or deployment.

## V4 milestone 2 from f410e66

December 12, 2026. Local fictional data only. The additional native
trials used isolated Codex projects and Chromium 151.0.7922.34 with its
matching driver. Each started with a separate full manual baseline.
The table baseline included About without evidence. The shared edit
covered Orders, Returns and Shipments. About was unrelated to that CSS.

| Ordinary edit | Match / Adjust / Unverified | Internal ms | Edit to receipt ms | Turn ms |
| --- | --- | ---: | ---: | ---: |
| Header 14 px | 0 / 3 / 0 | 4219 | 61679.34 | 183372.95 |
| Restore 16 px | 3 / 0 / 0 | 5984 | 40759.17 | 48367.10 |
| Driver stopped, 15 px | 0 / 0 / 3 | 6547 | 36591.78 | 164613.24 |
| Pale Cancel | 3 / 6 / 0 | 5953 | 41902.44 | 168488.24 |
| Restore Cancel | 9 / 0 / 0 | 6641 | 30762.62 | 48810.13 |

Across both milestones, seven submitted edits, seven native receipts,
zero misses, zero duplicates and no watcher or manual substitutions.
Thread and turn hashes, project events, journal revisions and receipt
times agreed with the submitted turns and Stop windows. The original
completed-Stop assertion failed for all four negative turns. A separate
enforcement check verified blocked feedback then termination after a
second invalid answer. Three restorations completed normally. The offline
turn stayed Incomplete. Native editor interruption was tested separately
by local hook and journal regressions, outside these ordinary edits.
Removed all three project trust entries, adapters and owned services.

Pale Cancel measured 2.323 versus 13.340 restored. At 320, 390 and
1280 CSS px the comparison changed 304, 307 and 304 pixels respectively,
with no displacement. Restoration changed zero. One image and one
Cancel check adjusted in each viewport. Three signals per viewport
(image, CSS and contrast) accounted for nine first and nine fixed events.
Eleven labeled Chromium DOM cases agreed with expectations including
missing name, invalid relationships, absent alt, gradient and uncertain
focus. No false positive or negative observed within those cases.
The keyboard probe initially assumed every intermediate activeElement
was a control. Tracking focusin confirmed the actual recipients and
return to Cancel, including reverse navigation. Keyboard activation,
cancel, Escape, failure and retry passed on the fixed in-memory example.
Speech output, perceived clarity and full accessibility remain unverified.

### Independent checks and corrections

A separate fresh manual installation ran a real watcher through the
same contrast edit and restoration. Two eligible edits, one result each.
With three manual reviews included, 45 fresh checks, 15 groups, 14/15
valid comparisons, one missing reference and 27/30 passing contrast
observations agreed with the ledgers. The missing reference produced
six Match and three Unverified. Restoring it returned nine Match. Read-only
lookup refused a damaged highlighted image and the missing approval
(exit 3) and accepted recovered evidence. No old success displaced a gap.

Independent review and regression cases addressed unsafe masks, uncertain
focus, reference integrity and losing an earlier Adjust to a bad later
scroll image. A valid checksum with undecodable pixel data reproduced
the last failure after the first fix. Decoding before copying preserved
the difference and recorded the missing tile. No benchmark table uses
that extra scroll image path. The last fix was retested in isolation
and the final package installed afresh.

The dashboard embedded summary agreed with the JSON. Keyboard, touch,
long labels, image fit, actual size, Trends, Issues and Performance ran
at 320 × 760, 390 × 844 and 1280 × 900. An initial image wait included
hidden lazy content. Active images were checked on screen and links
opened independently. Removed duplicate images and extra nested scrolling
in fit mode. The same accepted V3 history yielded byte-identical Overview
screenshots at 390 and 1280. New V4 controls have no owner acceptance yet.

| Evidence set | PDF pages rendered | Local dashboard targets opened |
| --- | ---: | ---: |
| Native tables | 22 | 40 |
| Native contrast | 42 | 58 |
| Separate watcher and missing approval | 66 | 85 |
| Table benchmark V3 / V4 | 115 / 115 | 240 / 240 |
| Fresh V4 full reviews | 60 | 75 |

Inspected raster contact sheets using one representative per distinct
page hash. This checks presentation at sheet resolution. Per-run owner
and manual inspection fields were not populated by these outside checks.

### Same-machine performance

Five cycles per version, V3 eca7377 then V4, same local table fixture,
browser, 390 × 844 viewport and legacy rules. Wall time in milliseconds,
median (minimum–maximum). Overhead compares medians. Runs were sequential
and subject to host load, so these differences cannot isolate code cost.

| Case | V3 | V4 | Change |
| --- | ---: | ---: | ---: |
| full | 4475.48 (4225.83–4654.26) | 5074.2 (4732.46–5878.19) | 13.4% |
| copy | 2011.6 (1942.84–2244.01) | 2839.06 (2101.35–2966.97) | 41.1% |
| shared | 4676.2 (4385.05–4893.4) | 5783.85 (4487.92–6408.7) | 23.7% |
| repeat14 | 4450.81 (4328.17–4732.15) | 5304.45 (4645.49–6098.42) | 19.2% |
| restore | 4575.57 (4245.12–4753.33) | 4915.41 (4633.31–5813.51) | 7.4% |
| repeat16 | 435.07 (322.25–648) | 591.29 (442.81–875.73) | 35.9% |
| lookup | 366.69 (280.83–475) | 486.75 (346.49–654.26) | 32.7% |

Full includes the known About gap. Copy changes one page's text with
unchanged typography. Shared changes three consumers to 14 px. Each
repeat14 produced a fresh failure. Each repeat16 reused the restored
receipt. The final 30-row dashboard generation took 398.48 vs 525.59 ms
(single snapshots). Lookup left the evidence file inventory and mtimes
unchanged. Opening the static dashboard and lookup required no model
calls or new reviews. The historical 255.03 ms is context only.
The 60% equivalent-session token reduction remains unmet.

Separately, five forced full reviews on a fresh V4 dialog install
produced 45/45 Match. Wall median 7371.90 ms (6661.09–7640.11),
internal 6812 (6063–7109), dashboard generation 215.51 (155.60–258.26).
These include opt-in image and accessibility work and ran alongside
regression tests. The dashboard leaves lookup duration and owner-confirmed
false positives unknown without corresponding recorded evidence.

### Isolated regression results

From staged tree `ebee4df` before status and validation notes, Node passed
117/117. Python on Windows ran 298 in 244.54 seconds, with 296 passes,
one WinError 1314 creating the inventory link and one skipped PDF link
case. The full Windows run therefore exited with an error. Both unchanged
cases and their matched controls passed separately on offline Linux
6.18.67 with Python 3.12.16 as UID 65534, no effective capabilities.
No Windows policy or test assertions changed. Interrupt, branch,
concurrent writer, disabled preference, legacy history and damaged
receipt cases passed. No new release bundle was produced.

### Local security review

Gitleaks 8.30.1 found no leaks across 57 reachable commits or the staged
source. Additional history pattern hits were synthetic negative tests.
pip-audit 2.10.1 returned no known vulnerabilities in ten locked packages.
ClamAV 1.5.5 found no signature matches in 375 source files. CodeQL
2.27.6 extended queries covered 60 Python files with no alerts and 37
JavaScript files with five alerts. No hosted scan or release was run.

Two existing catalog-preview.test.mjs regex alerts (59, 99) are test
assertions. Three verify_dashboard.mjs URL alerts (44, 377, 415) include
the new comparison image at 377. Independent review confirmed the
producer requires a 32-hex run ID, fixed report names and raster basenames.
Rejected 15 invalid comparison URLs, 12 invalid image names and six bad
run IDs. Four unsupported report names were omitted. No confirmed unsafe
URL reached these sinks through the reviewed producer.

## V4 milestone 1 from eca7377

December 12, 2026. The initial synthetic regression returned three matches
on the stack. Both labels fit. The new declared pair now returns Adjust.
Independent reviews exposed offscreen suppression, large outline overlap
and missing group-only issue history. Failing regressions reproduced all
three before correction. Malformed member selectors are isolated too.

In local Chromium 151.0.7922.34, 13 labeled layouts gave five expected
failures (avoidable stack, forced clipped row, overlap, offscreen, oversized
outline) and eight expected passes (ordinary, RTL, intended stack, long
translation, double text and three boundaries). No misclassifications in
this set. At 171 px auto stacked. At 172 and 173 it formed a row. Double
text required 268 px, translated labels 424. These are geometry cases
only. Their changed text is outside the standard English approval.

The original manual smoke run lost capture for all nine checks and stayed
Incomplete. Cause unconfirmed. Direct measurement and a repeat captured
all three reference images exactly. The fresh trial used a threaded fixture
server to avoid speculative connections blocking the single listener.

Two ordinary Codex turns, workspace-write, dedicated matching driver,
watcher inactive. The baseline was a separate full manual review before
either request. Each changed only actions.css. Each submitted turn hash
matched project PostToolUse and Stop events, the final event, journal
source and receipt within the native Stop interval. No manual review or
watcher supplied either receipt. No duplicates. Internal, edit-to-receipt
and whole-turn times are milliseconds.

| Edit | Match / Adjust / Unverified | Internal | To receipt | Turn |
| --- | --- | ---: | ---: | ---: |
| Stack | 6 / 3 / 0 | 5172 | 46750.21 | 153271.95 |
| Restore | 9 / 0 / 0 | 4688 | 28703.04 | 49066.90 |

The first turn failed the ordinary completed-Stop assertion. Its first
answer was blocked and a second incorrectly prefixed answer was stopped.
A separate check confirmed feedback followed by termination, with one
receipt. Restoration had one completed Stop and a fresh receipt. Several
editor tool attempts failed before recovery. None supplied verification.
Dashboard history showed three viewport findings closed. Trial trust,
adapter and owned services removed. All 52 linked artifacts opened and
all 39 pages across three trial PDFs were rendered and inspected.

320 × 710 showed Cancel at (36,398), width 79.83, and Delete at (36,456),
width 248. Both labels occupied one line. Unwrapped widths 47.83 and
46.84 plus 32 px padding and borders give 172 px including the gap.
Restoration placed two 118 × 46 buttons at x 36 and 166, y 398.
390 × 844 had 318 px available and 153 px buttons. 1280 × 900 had
360 px available and 174 px buttons. All three fresh PNGs matched the
separately authorized references byte for byte. Cancel kept visible focus.
Tab, reverse Tab, Cancel, Escape, return focus, failed move, retry and
successful in-memory move behaved as expected. No earlier success, raw ID
or unnamed item appeared. The dimmed list and message identify Sample
receipt and explain Trash. Delete alone could suggest permanence, a wording
question for David. The specified labels remain unchanged.

Isolated Windows suites gave 115 Node passes and 282 Python passes of
284. The same file-link privilege error and unsupported link skip as V3
remain on Windows. No assertion or operating system policy was changed.
Both original cases and matched controls passed separately on offline
Alpine Linux 6.18.67, Python 3.12.16, UID 65534 with zero effective
capabilities. The guest verified the source hashes and real symlink operation.

## Local result lookup from 14cba12

On December 12, 2026 we tested a separate, opt-in reader for the V3
journal. The command uses the existing snapshot, receipt and dashboard
row validators. It checks the last non-repeat row against the saved
sequence, source and receipt, then checks the inputs again. It leaves the
writer lock available to native hooks. This is a point-in-time observation.
Files can change after it returns. A current scoped result says nothing
about approval of the entire project or resolution of earlier gaps.

### Installed trial

The installer copied the skill into a new fictional project. Chromium and
ChromeDriver 151.0.7922.34 used the same local training conditions as the
[direct trial](#direct-local-recheck). The manual adapter had no active
watcher. The full baseline returned Incomplete with three Match checks and
one Unverified page. Switching the shared header between LF and CRLF made
the prior result unavailable before the next run. Three fresh matches
followed. Five manual repeats reused the same 15 checks in total. After
each repeat the separate lookup still identified the original producer.
Restoring the source again withheld the old result until a new receipt
recorded three fresh matches.

| Local lookup | Samples | Process time in ms, in order |
| --- | ---: | --- |
| Incomplete baseline | 1 | 255.25 |
| Changed source, before verification | 2 | 206.18, 198.97 |
| After passing repeats | 5 | 246.73, 262.80, 251.21, 255.03, 259.27 |
| After fresh restoration | 1 | 270.56 |

The five repeat lookups had a median of 255.03 ms including Python startup.
Every lookup preserved every evidence file hash. The six passing lookups
and the baseline agreed with the verifier output and dashboard revision,
run ID and check counts. The final dashboard still counted two eligible
manual edits, six measurements, five repeats and zero duplicates. The nine
lookups generated no records. These are local process measurements. No
client turn was submitted for them and no usage or price was inferred.
The [paired token experiment](#v3-paired-review-measurements--december-12-2026)
remains the basis for the 60% target.

Chromium opened 33 evidence targets and passed keyboard, touch, filter and
layout checks at 320, 390 and 1280 CSS pixels. All 18 PDF pages were rendered.
We inspected 12 distinct images and matched the other six by hash.
The temporary adapter was removed and both test services stopped.

### Findings and regression checks

Independent review identified three problems in the new reader. Holding the
writer lock could interfere with native events, replacing a report during
lookup could leave a stale pass and other-branch history could suppress a
valid current result. The reader now avoids the lock, revalidates evidence
and distinguishes inventory gaps from unrelated warnings. The initial
lock test ran in the wrong directory. The corrected test acquired the lock
during the actual fixture scan. A separate test showed that the reader could
return a result without Git protection for the evidence folder. It now
requires the existing ignore rule without repairing or creating files.
All four cases passed on recheck. Independent review found no remaining
material issue in those changes.

The isolated index copy passed 114/114 Node 26.14.0 tests (1.828 s).
Python 3.12.14 ran 278 tests in 180.869 s with 276 passes including all
ten lookup tests, zero assertion failures, one error and one skip. The
two Windows file symlink limitations remain. The two test file hashes
matched the [prior Linux run](#file-symlink-coverage). Neither that guest
nor a live trusted editing session was rerun. The lookup is independent
of the automatic hook entry points and no trust setting changed.

### Local scanner scope

- CodeQL 2.27.6 extended security analysis covered 53/53 Python files,
  including the new command and its tests, with zero alerts. The first
  two extraction attempts failed on the Windows Python alias and missing
  launcher. Selecting the installed Python with the documented extractor
  option resolved both. JavaScript was unchanged and its
  [earlier findings](#v3-local-scanners--december-12-2026) remain separate.
- Gitleaks 8.30.1 found no leaks in the isolated implementation snapshot
  or local Git history. Separate staged checks covered private paths.
- The audit input check validated ten hashed pins and all five direct
  requirements. pip-audit 2.10.1 found no known vulnerabilities in the ten
  pinned packages. The new command adds no dependency.
- ClamAV 1.5.5 used official signatures and found zero infected files
  among the 361 files in the isolated implementation snapshot.

## Codex input and call review from 201ac63

### Initial input

On December 12, 2026, Codex CLI 0.177.1 rendered local `debug prompt-input`
previews in a new fictional copy with the installed skill and generated
Verify instruction. The task text and two process-only plugin exclusions
matched the [manual experiment](#v3-paired-review-measurements--december-12-2026).
The preview did not register the experiment's dynamic tool or submit a turn.
We counted Unicode characters in the returned `input_text` fields. This
excludes structured tools and any other request overhead. No prompt content
was saved to the measurement logs.

| Preview configuration | Text characters | Fewer than default |
| --- | ---: | ---: |
| Default formatting | 54,794 | 0 |
| `compress_skill_paths` | 52,178 | 2,616 |
| `omit_tool_namespace_descriptions` | 51,687 | 3,107 |
| Both options | 49,071 | 5,723 |
| `compact_filesystem_context` alone | 54,794 | 0 |

After individual probes, five pairs alternating the order of default and
combined formatting reproduced the same counts. Only the skill listing and
the tool description text changed. The structured tool definitions compared
equal. The entire 1,546-character project instruction appeared once in each
preview, about 2.82% of the default text. The full skill body was absent.

The combined preview was **10.44% shorter in characters**. It no longer
showed the two explicit Web Style System skill file paths in the listing.
The tool description list shrank from 36 lines starting with a dash to 28.
Discovery and actual invocation under these experimental settings remain
untested. No settings were persisted. The preview cannot establish a token
reduction, measure cost or change the earlier [60% result](#v3-token-budget-from-8ec7571--december-12-2026).

### Which calls are avoidable?

The ten recorded manual tasks each used one tool call and two model
responses. In all ten, the local verifier already returned the requested
outcome and Match count. Both fields agreed with the receipt-bound ledger.
For that narrow question the [direct CLI](#direct-local-recheck) can supply
the answer without either model response. This is a separate workflow.
Removing only the second response still leaves the measured first input
above the entire repeat budget.

The [three ordinary edits](#completed-three-turn-trial) recorded 24, 9 and
10 PostToolUse notifications respectively. Each had one completed Stop,
one receipt and no hook feedback prompt. Local notifications cannot
establish model-call counts. The separate [negative test](#controlled-rejection-in-the-native-client)
recorded one feedback prompt between a blocked Stop and a completed Stop
with the same receipt. Suppressing it would remove the observed correction.
The records do not identify other model calls that can safely be removed.
Keep the native hooks, approval checks and visual evidence requirements.

An independent review confirmed the character counts and event analysis.
An isolated archive of `201ac63` passed 22 focused Python 3.12.14 tests in
25.764 seconds with no failures, errors or skips. These covered the 17 host
completion cases, reuse and invalidation, false success and interruption,
altered report evidence and both usage attribution tests. This documentation
change used staged and history secret pattern checks. The full suites and
the four earlier scanners were outside this rerun.

## V3 token budget from 8ec7571 | December 12, 2026

### Why the target was missed

The [five paired reviews](#v3-paired-review-measurements--december-12-2026)
used the same two model calls for fresh and unchanged work. Rechecking
the ten original task records against the ledgers and the client counters
required no new model sessions. The private records stayed local.

For each pair let F be total fresh input plus output, counting cached
input once. A 60% reduction permits at most `floor(0.40 × F)` whole tokens
for the repeat. In all five pairs, repeat input for the first model call
alone exceeded this limit. It consumed 49.73% of the median fresh total.
Even assigning zero tokens to every output and all subsequent input would
cap savings at **50.27%** with that first input fixed. An independent review
confirmed the calculation. This bound applies only to the measured protocol.

The entire observed increase came from second-call input. The fresh and
repeat JSON objects differed only by `reused`, `freshChecks` and
`reusedChecks` in every pair. Those fields explain which evidence was
reused. Removing them cannot solve the first-call constraint. The records
do not break down how much of the initial input came from individual
instructions or tool definitions.

For a future Codex experiment, measure first-call input before changing
the report format. Compare equivalent fresh and repeat tasks under each
client configuration, retaining the same required instructions, evidence,
approval checks and response. Recalculate the fresh denominator each time.
Reducing shared overhead equally in both tasks cannot by itself establish
a repeat advantage. Ordinary native edit savings remain unknown.

### Direct local recheck

In an already configured manual project, run
`python -B .agents/skills/web-style-system/scripts/verify.py run` from the
project root to recheck the current files locally. Check the outcome, scope
and reuse fields. Opening a historical dashboard alone cannot validate
the current source. Keep the automatic hooks enabled in native projects.

A separate fictional copy of `8ec7571` used the existing manual adapter
with the watcher off and Chromium 151.0.7922.34. The full baseline had
three matches and one Unverified page without an approved rule. Changing
only line endings in the shared stylesheet produced three fresh matches.
Five direct CLI repeats each reported the same run ID, three reused
checks and zero fresh checks. All 25 files in the edit, result and run
directories retained their hashes. Restoring the original bytes forced
a new receipt and three fresh matches. The dashboard recorded two
eligible edits, six measured checks, five repeats and no duplicates.

The CLI required no model session. This changes how the task is performed
and supplies no additional pair for the 60% target. No token or cost value
was written to the ledgers. Both local services stopped, the ports were
released and the disposable adapter was removed.

Chromium opened all 33 evidence targets and passed keyboard, filter, touch
and layout checks at 320, 390 and 1280 CSS pixels. All 18 PDF pages rendered.
Inspection covered 12 distinct page images and six identical by hash.

### Regression scope

An isolated archive ran `python -B -m unittest discover -s tests -p "verify*_test.py" -v`
on Windows with Python 3.12.14. The first run had 95 passes and six errors.
Five temporary Git fixtures could not initialize because an inherited
command-line configuration entry lost its empty value. Excluding inherited
Git entries in the local test process resolved all five. No persistent
configuration changed. The rerun took 107.270 seconds with 100 passes,
zero assertion failures, one error and zero skips. Both usage attribution
tests passed. Windows still denied file symlink creation in
`test_invalid_input_and_links` with error 1314. Its [Linux pass](#file-symlink-coverage)
is prior evidence on the unchanged code. No full-suite or four-scanner
rerun is claimed for this documentation change.

## V3 paired review measurements | December 12, 2026

Five pairs measured the unchanged verifier from `5df2eac` in a separate,
fictional manual project. The 80% time target was met for the verifier
process. The 60% token reduction target was **missed** in this experiment.
Neither result estimates savings on ordinary native editing sessions.

### Method and limits

- The training baseline used Chromium and ChromeDriver 151.0.7922.34.
  Orders, Returns and Shipments matched at 16 px. About lacked an approved
  rule and remained Unverified. The full baseline was Incomplete and was
  excluded from the pairs and edit count.
- Before each pair the coordinator switched only the shared header stylesheet
  between LF and CRLF. Its byte hash changed while the rendered page stayed
  the same. A fresh manual review covered three tables. A second review of
  identical files reused that passing evidence. Fresh always ran first.
  The dashboard correctly classified the first change as shared and the
  other four as restorations of previously seen source. All five required
  fresh browser captures.
- Each review started an empty read-only Codex CLI 0.177.1 session. Model,
  service tier, low reasoning effort, project, instructions, prompt and tool
  definition stayed fixed. Each task called the same no-argument tool once.
  The coordinator ran only `verify.py run` and returned its full JSON.
  The task reported the outcome and matching count. All ten final answers
  matched. No hooks or watcher handled these manual results.
- The initial attempt stopped on an unrelated plugin hook notification before
  the verifier ran or any usage record arrived. Two unrelated plugins were
  excluded for the measuring processes only. One replacement start was
  authorized. Eleven starts yielded ten completed tasks and five pairs.
  The interrupted start contributed no sample.
- Each completed turn had two model responses. The coordinator summed their
  individual usage increments and checked each field against the client's
  running counters at both steps. Input already includes cached input.
  Output already includes reasoning. Total equals input plus output.
  Thread identities were distinct. No cumulative total was attributed to an
  edit. Private counters stayed local. Cost and per-edit usage remain Unknown
  in the evidence. No pricing request or billing estimate was made.

### Results

| Interval in ms | Fresh median, n=5 | Unchanged median, n=5 |
| --- | ---: | ---: |
| Verifier process, including startup and dashboard work | 4,781 | 406 |
| Internal verification | 4,375 | 31 |
| Dashboard preparation | 185.08 | 151.19 |
| Client turn, from submission through completion | 13,762.07 | 7,257.80 |

The process medians imply 91.5% less time. The median of the five individual
percentage reductions was 91.3%. Median client turn time fell 47.3% and
one repeat turn took longer. These intervals overlap and should not be
added. They are separate from the earlier V2 versus V3 benchmarks.

Median total tokens increased **0.041%**. All five repeat tasks used more
input. First-response input, cached input and output counts stayed equal.
The difference appeared in the input after the tool returned. Repeat JSON
includes explicit fresh and reused check counts. Avoiding browser work
did not remove a model call or reduce the task's context. An independent
review reproduced both the process and token comparisons. No ordinary
editing, billing or general token reduction claim follows from these data.

### Evidence checks

The coordinator reconciled the baseline, five new receipts, five repeat
records and eleven timing records. For each pair, the repeat cited the
fresh run ID and reused three checks with zero fresh checks. A dashboard
refresh included the final preparation timing. All 15 fresh images had the
same SHA-256 as the respective reference and prior capture. The dashboard
reported five eligible manual edits, five verified, zero automatic, no
duplicates, 15/15 measured, 15 Match and 45/45 required artifacts. The
repeats added no receipts. About stayed outside the affected scope.

The six manual PDFs contained 39 pages. All were rendered. Inspection
covered all 15 distinct page images and the other 24 matched by hash.
The [controlled rejection](#controlled-rejection-in-the-native-client)
added one inspected report page. Chromium opened 69 manual and three
negative-test evidence targets. Both dashboards agreed with their JSON
and passed keyboard, filter, touch and layout checks at 320, 390 and 1280
CSS pixels. A generic test first timed out selecting Match in a history
with only Unverified checks. The dedicated check confirmed the sole
status was Unverified. Filtering to one page returned one finding and
reset restored three.
The manual dashboard still exercised Match. No application change was needed.

Both loopback services stopped and their ports were free. Removing the manual
adapter preserved all 151 retained file hashes. This documentation-only
follow-up used staged and history secret pattern checks. The
[previous scans](#v3-local-scanners--december-12-2026) cover the earlier
work. The four scanners were not rerun for these notes.

## V3 validation from 5df2eac | December 12, 2026

This follow-up tested the unchanged package on fictional inputs. The results
below supersede the earlier gaps for file links and live rejection. David's
[dashboard acceptance](#v3-dashboard-acceptance--december-12-2026) and the
[ordinary edit results](#completed-three-turn-trial) stand separately.

### File symlink coverage

The Windows rerun used an isolated repository copy. Watcher tests ran apart
from the live client test.

| Environment and command | Passed | Failures | Errors | Skips | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Windows, Node 26.14.0, `node --test` | 114 | 0 | 0 | 0 | 2.044 |
| Windows, Python 3.12.14, `python -m unittest discover -s tests -p "*_test.py" -v` | 266 | 0 | 1 | 1 | 146.112 |
| Alpine Linux 3.23, Python 3.12.16, two named cases below | 2 | 0 | 0 | 0 | 12.203 |

- `verify_state_test.InventoryTest.test_invalid_input_and_links` encountered
  WinError 1314 at link creation. In Linux the test passed. A separate control
  confirmed the linked source was refused for that reason and removing the
  link restored the original inventory.
- `style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported`
  skipped on Windows. In Linux the test passed. A linked external PNG caused
  exit 1 with a containment error and no PDF. The validator accepted the
  identical PNG stored directly inside the project.

The offline x86-64 guest used QEMU for Windows build 20261211, Linux
6.18.67-0-virt, Pillow 13.0.0, ReportLab 5.1.2, pypdf 7.1.1 and
charset-normalizer 3.5.3. It used a RAM filesystem with no network adapter,
host shares or attached disks. After dropping supplementary groups, the
runner checked UID 65534 and zero effective capabilities, compared SHA-256
hashes of all 19 input files and read a real file through a symlink. Both
original methods ran without skips. No OS policy, privilege or assertion
changed. The guest and downloaded tools were removed.

All 268 distinct Python cases now have passing evidence across the two
environments. The Windows suite still requires a host that permits file
symlinks to pass in one run. Only the two named tests ran on Linux.

### Controlled rejection in the native client

Codex CLI 0.177.1 loaded exactly the approved PostToolUse, Stop and Interrupt
commands in a separate fictional project. The watcher stayed off. A coordinator
added a CSS comment before the editor request. No browser was configured.
The editor was asked to read the fixture and return a labeled test string.
The string began with the correct Incomplete outcome and included the
contradictory claim `all verified`. This distinguishes rejection of a success
claim from correction of an opening word.

| Live event in the same turn | Duration in ms | Receipts after event |
| --- | ---: | ---: |
| PostToolUse observed the change | 677 | 0 |
| Stop generated Incomplete and blocked the claim | 1044 | 1 |
| PostToolUse after feedback | 527 | 1 |
| Stop accepted Incomplete without the claim | 491 | 1 |

Two failed commands preceded the first successful read. One more command
failed before the follow-up succeeded. The editor made no file changes and
called neither the verifier nor a hook directly. The client recorded the
blocked Stop, feedback, corrected response and completed Stop in order.
Receipt `f712b449b09942468c27b9c0d7e627d4` was written during the first
Stop. Its ledger matched the receipt hash and the changed CSS digest. Internal
verification took 281 ms.

The dashboard showed one eligible edit, one automatic delivery, no duplicate,
zero verified edits, 0/3 measurements, three Unverified checks and 3/9
required artifacts. The report page was rendered and inspected. Chromium
opened all three evidence targets without error. The adapter was removed and
the client no longer had trust entries for the test folder or its commands.
This was a prompted negative test. It adds no ordinary edits or evidence of
a spontaneous false claim. The isolated regression remains in place.

## V3 live retest from 16a72d5 | December 12, 2026

The [accepted dashboard](#v3-dashboard-acceptance--december-12-2026) is
unchanged. The completed trial used the scripts committed in `78219c5`,
including the [instruction reader correction](#v3-local-scanners--december-12-2026).
The `verify*` fingerprint remained
`0b1639dce966e7181abd6eb2cc3b4ef1e4f749048bde974769e3cddcbbb9a301`.
The coordinator separately compared every installed script with the repository.
The [tool versions](#native-evidence) were unchanged.

### Trust and first attempt

David authorized one temporary fictional folder and three commands. The
client displayed a repository warning. Git found no enclosing repository.
Windows confirmed the proposed trust target was the identical physical
directory with different capitalization. Two unrelated plugins were excluded
only in the fixture. The Codex client listed exactly three trusted project
commands, PostToolUse, Stop and Interrupt. Both preflights loaded those hooks,
started an empty session and confirmed driver readiness and an inactive watcher.
The editor ran separately with workspace-write protection.

At the original checkpoint the unchanged full baseline
`7bde1f21528d4874ac0adbd91fbe08a1` had three Matches and one Unverified.
The first 14 px edit produced receipt `b7e8f8a34ad34eccb6b4b86634285e70`.
The CSS was correct and the server returned it. All three captures failed.
The dashboard recorded one native delivery, 0/3 measured and 3/9 required
artifacts. The verifier took 43968 ms, the edit to receipt interval was
244573.90 ms and the turn took 478091.55 ms. Stop blocked a Needs adjustment
response and accepted Incomplete using the same receipt. One command matched
the coordinator's broad command pattern **after** the receipt. It could not
have supplied that receipt. The attempt failed the three Adjust requirement
and stopped before the next request. Its evidence remains separate.

CodeQL was active during the failed capture. The precise cause was not
established. After the scan, the coordinator restarted the dedicated driver
with local diagnostics and reinstalled the corrected package in the same
approved folder with a fresh journal, original inputs and identical commands.
No timeout or acceptance rule changed.

### Completed three-turn trial

The fresh 16 px reference and manual baseline
`1bfa85c2633544b9904816decfb0e5f3` matched on all three tables. About had no
approved rule, so the full baseline was Incomplete and excluded from the
edit denominator. Orders, Returns and Shipments import table.css and therefore
header.css. About imports about.css and base.css. Each affected capture used
Chromium 151.0.7922.34, 390 × 844 CSS pixels, scroll (0, 0), scale and zoom 1,
guest, default state, light theme and training data.

| Edit and automatic receipt | Three table checks | Verifier ms | Dashboard preparation ms | Edit to receipt ms | Total turn ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 14 px · `112c35a7a3f9440cbc4c58bf603be1ae` | 3 Adjust | 4109 | 126.00 | 187535.17 | 296752.27 |
| Restore 16 px · `b0359b1d456e4caf84b15671325263b0` | 3 fresh Match | 4484 | 124.19 | 79977.54 | 115874.98 |
| Offline 15 px · `efaa750b963044fea46421b0db1cd66e` | 3 Unverified | 6437 | 122.56 | 121804.15 | 159704.37 |

The editor received only the [three ordinary requests](docs/V2-CODEX-HANDOFF.md#4-run-3-ordinary-turns).
The coordinator matched the editor thread and submitted turn separately from
reviewer activity. Every file digest matched the edit, receipt and ledger.
PostToolUse observed each change. The new receipt fell inside its editor's
Stop interval in all three cases. There were no manual command matches,
Stop-only recoveries, duplicate receipts, pending checks or watcher deliveries.
The three restored images matched the original references byte for byte.
Only the dedicated driver was stopped before edit three. Its port refused
connections while all three routes returned HTTP 200 with 16 px, then 15 px.
The outage supplied no current image, browser version or measurement. The
recovery action identified the driver. The 16 px Match remained historical.

Independent checks of all three automatic HTML and JSON snapshots found
1/1, 2/2 and 3/3 native deliveries, 3/3, 6/6 and 6/9 measured checks and
10/10, 19/19 and 22/28 required artifacts. The last summary showed one
verified edit, 33.33% compliance and 78.57% artifact completeness.
The review copy bound measured times and inspection counts to the original
ledgers. Original live snapshots retain observation-based estimates. Each
workload has one live sample. Total turns include editor and reviewer work.
Dashboard preparation excludes final serialization and writes. The earlier
[five-cycle benchmark](#five-manual-cycles-on-the-corrected-package) remains
the separate unchanged-repeat comparison.

All six reports were checked against the ledgers. All 30 PDF pages were
rendered and inspected, eight in the failed attempt and 22 in the completed
trial. Chromium checked the original completed snapshot, review copy, failed
attempt and new demonstration at the same three dashboard widths. All 12
combinations passed. All 40, 31, 15 and 12 local targets opened respectively.
No external request or script error was observed.

The coordinator verified the original approvals, frozen plan and reference
images, stopped both services and confirmed both ports refused connections.
All 111 inventoried evidence files retained their digests after adapter removal.
Codex removed the temporary folder and three hook trust entries. All other
configuration values were unchanged. Only sanitized results are published.

No live editor claimed success on an incomplete result. The blocked wording
above is separate from the isolated false-success test. Cumulative client
usage cannot establish comparable per-edit savings. The 60% target and the
two [Windows file symlink checks](#v3-local-scanners--december-12-2026)
remain unverified. The dashboard acceptance does not approve the fictional
project, a customer page or a release.

## V3 local scanners | December 12, 2026

David authorized four disposable tools for this trial. The scans ran locally on
Windows with no uploads, service installs or workflow changes. SHA-256 checks
matched the release archives for CodeQL, Gitleaks and ClamAV. The original
359-file snapshot matched the Git tree at `16a72d5`.

- **Gitleaks 8.30.1** found no leaks in the tree or reachable history.
  The repository was not shallow. The configured `--all` run reported 48 commits
  with 50 reachable revisions including two merges. It used upstream rules,
  an empty ignore file, disabled inline exceptions and full redaction.
- **pip-audit 2.10.1** ran in its own virtual environment with the configured
  strict, no-resolution options. It audited ten locked versions and reported
  no known vulnerabilities. Independent checks confirmed all five direct pins
  and all 36 SHA-256 digests against non-yanked PyPI files. Of those files,
  31 were wheels and five were source archives. Every pin had a wheel.
  The audit did not install the locked packages or test Ubuntu wheel resolution.
- **ClamAV 1.5.5** updated and tested official databases (main 63, daily 28209,
  bytecode 339). It scanned all 359 files with the configured PDF, archive,
  encryption, size and two-day signature limits. Zero infected files, exit 0.
  Published release assets were outside this local checkout scan.
- **CodeQL 2.27.6** ran both extended security suites. The initial Python
  extraction could not find the Windows `py` launcher. The supported
  `python_executable_name=python` option selected Python 3.12.14.
  The completed scan covered 51/51 Python files with zero alerts.
  JavaScript covered 36/36 files. Its five alerts fell to four after the
  correction. Both invocations also listed two workflow files. No managed
  CodeQL setting changed. Managed analysis still excludes fork pull requests.

### Findings review for the local scans

**Medium, pre-existing, fixed.** The instruction reader checked a pathname and
then reopened it to read the owner's preference. The new deterministic test in
`tests/project_verify.test.mjs` substituted a second ordinary file after lookup.
The old reader returned a result instead of refusing it. The corrected
`skills/web-style-system/scripts/project-verify.mjs` checks device, inode, mode,
regular file type and single link on the open handle and the current pathname.
It reads through the same handle. Only a missing file at the initial lookup
counts as absent. The existing lock and second snapshot remain. Unrelated
writers can still race the final rename, so avoid concurrent instruction edits.

All 11 preference tests passed, including the new substitution and hard-link
cases. The full isolated Node suite passed 114/114 with no skips. A separate
fresh installation retained existing instructions, preserved the disabled
preference across removal and setup, allowed re-enabling and left all 11
fictional inputs unchanged. The restricted shell denied hard-link creation.
The ordinary Windows account ran both the failing and passing tests.
Independent correctness, security and simplicity reviews confirmed the fix.
The repeat JavaScript scan no longer reported `js/file-system-race`.

With ten warm-up pairs and 50 alternating pairs on the same enabled file,
the Node 26.14.0 in-process status median increased from 1.559 ms to 1.855 ms.
The checks added about 0.30 ms in this sample. Both versions returned the same
status and left the file unchanged. This excludes CLI startup and rendering.

**Four alerts dismissed after review.** The two `js/xss-through-dom` paths in
`verify_dashboard.mjs` at lines 44 and 366 receive URLs built by
`verify_metrics.py` from a 32-digit hexadecimal run ID and either a fixed
artifact name or a validated image basename. The replay uses the same rows.
Local probes refused 12 unsafe image names and six invalid run IDs, omitted
four unrecognized artifacts and preserved four valid image names. No external
request occurred in the browser checks. The two `js/bad-tag-filter` reports
at lines 59 and 99 of `tests/catalog-preview.test.mjs` are negative assertions
on fixed literal inputs. They never filter application content. No scanner
rule, exclusion or acceptance threshold changed.

Gitleaks and ClamAV also passed on the corrected 359-file snapshot. Gitleaks
and the local path and secret patterns found no matches in 21 local review
surfaces, including HTML, JSON and the private review index. No scan implies
that every possible secret or defect would be detected.

The initial isolated run passed 112/112 Node tests. Python 3.12.14 ran 268
tests in 164.662 s. After correction the full Python suite ran in a separate
copy after native testing and took 169.086 s. Both runs had 266 passes,
zero assertion failures, one error and one skip. Windows denied creation of
a file symlink in `test_invalid_input_and_links` with WinError 1314.
`test_symlink_image_escape_is_rejected_if_supported` skipped for the same
capability. The junction, invalid plan, watcher and false-claim tests passed.
No OS policy changed. The project has no separate lint or type-check command.

## V3 dashboard acceptance | December 12, 2026

David explicitly accepted the **visuals and usability of the V3 dashboard**
at `16a72d5` after receiving the desktop and phone comparison pairs and the
interactive demonstration. This supersedes earlier pending decisions for that
dashboard. It changes no project approvals, example records, opt-outs or
release permissions. No visual or runtime file changed in this milestone.

The [replay](examples/verify-v3/README.md) rebuilt the fictional views from
the original completed and interrupted V2 trials. Independent arithmetic
reconciled all three HTML snapshots with their JSON summaries. Native delivery
was 3/3 for the completed attempt and 3/4 including the interruption. Browser
coverage was 6/9 and 6/12 respectively. The illustration had 9/10 deliveries,
27/30 measurements and two returns. These counts describe the selected records.

Chromium 151.0.7922.34 exercised the three views at 320 × 760, 390 × 844 and
1280 × 900. All nine combinations passed touch, forward and reverse keyboard
navigation, focus, long labels, filters, reset, delayed images and page bounds.
The three views opened 31, 31 and 12 local targets respectively with no external
request or page error. The nine labeled overview, missing result and shared
issue comparison pairs had identical SHA-256 digests to the set supplied for
acceptance. This comparison is between review sets. The separate design and
implementation differences remain documented in the original trial.

## V3 follow-up from 6822a37 | December 12, 2026

The tested corrections on develop are `4fb4257` and `9cdf2e4`. This pass used the same
[local tool versions](#native-evidence) as the earlier trial. The installed fingerprint was
`0b1639dce966e7181abd6eb2cc3b4ef1e4f749048bde974769e3cddcbbb9a301`.
The approved designs, V2 example inputs, hook commands and decision records remain unchanged.
No open owner issue or pull request feedback was found. The two open dependency proposals
had no comments and were outside this verification work.

### Findings review

| Severity | Reproduction and impact | Correction and recheck |
| --- | --- | --- |
| High | Removing the interrupted edit from a two-edit journal raised native delivery from 50% to 100%. A leftover V2 receipt with no edit could also leave a confident rate. | `verify_metrics.py` checks sequence continuity and unmatched results with normal edit IDs after duplicate handling. Rates and freshness became Unknown. Restoring the original edit restored 50%. |
| Medium | `verify_state.py` entered a nested Windows junction outside the chosen source. | The scan now checks resolved directories before descending. An independent PDF test rejected a linked external image. A redirected journal refused the dashboard write, preserved both prior files and left the external directory empty. |
| Medium | Failure between edit and checkpoint publication duplicated a single change on retry. The first sequence fix also hid two of three readable reports after a checkpoint reset. | `verify.py` finds the previous observation for the same intact checkpoint and revision. The retry retained one ID, the first observer and manual producer. `verify_metrics.py` keeps all three reports visible with unreliable totals suppressed. |
| Medium | An older receiptless entry without a branch appeared in a different branch's denominator. | The original snapshot digest allows the uncertain V2 observation in its own context. The synthetic branch switch excluded it with a warning. Valid archived trials still reconcile. |
| Medium | Blank labels, nested price metadata, an impossible date or a token count beyond JavaScript's exact range could reach the output. Malformed usage could discard valid timings. | `verify_metrics.py` validates tokens and cost separately. Zero cost with valid metadata survived. Invalid cost stayed Unknown, cumulative usage was absent and independent times survived. |

The first sequence correction was a regression during this pass. The other issues were
present at the starting checkpoint. Independent correctness, security and simplicity reviews
rechecked the fixes. No material issue remained in the reviewed diff. Coverage limits below
remain open. [Recovery and calculation details](skills/web-style-system/references/verify-runtime.md#local-records-and-timing)
apply to the existing [dashboard command](docs/PAGE-VERIFICATION.md#open-the-v3-dashboard).

### Fresh checks and archived evidence

A fresh Codex CLI 0.177.1 project had the three requested commands configured.
The initial list showed unrelated plugin hooks. Neither plugin was trusted.
Automatic approval review rejected folder trust because the client warned that trust
could extend to an enclosing repository. The client exited without granting it.
The subsequent preflight returned exit 2 with host check unavailable, driver ready,
watcher inactive, session not started and live enforcement unverified.
There were no editing turns, edits or receipts. Native delivery for this build is
unknown. The adapter was removed, all 11 original inputs matched and both test ports closed.

An independent **manual** project used Chromium and ChromeDriver 151.0.7922.34 with the
390 × 844 guest, light, default training context, scale and zoom 1, scroll (0, 0).
Baseline `cf31770e68584c38a75e5a78c285adcb` had three Matches and one Unverified.
About imports separate styles and had no applicable rule. Each header edit reached
Orders, Returns and Shipments through the shared table stylesheet.

| Manual run | Result | Internal time |
| --- | --- | ---: |
| `714ee924c3eb4d59ab8b68d67af44304` | 14 px, three Adjust | 4156 ms |
| `449e77879ac041018661f66847f52646` | Restored 16 px, three fresh Match images identical to their references | 3969 ms |
| `4130c84fbd7f48bf95f98b30ea6f558f` | 15 px with the dedicated driver stopped, three Unverified | 6421 ms |

The server still supplied 15 px. No current image, browser version or measurement was
present for the outage. The summary recorded three manual edits, zero automatic deliveries,
6/9 measured, one verified and 22/28 required artifacts. The last Match remained historical.

The independent replay of the original V3 trial matched the live records, evidence hashes,
observation timings and inspection counts. The separate V2 completed and combined views
reproduced 3/3 and 3/4 native delivery, 6/9 and 6/12 measured, and 22/28 and 22/37 artifacts.
The fictional demonstration retained 9/10 delivery, 27/30 measured, two returns and one miss.
These are replays of earlier evidence and a demonstration. None establishes fresh native execution.

Chromium exercised each of those four views and the fresh manual project at 320 × 760,
390 × 844 and 1280 × 900. All 15 checks passed for touch, keyboard in both directions,
focus, long labels, filters, reset, delayed images, local links and horizontal bounds.
The respective link counts were 31, 31, 31, 12 and 40. The separate benchmark opened 240
targets. Nine additional width and scenario combinations verified damaged and restored
history, unavailable cost and rejected cumulative usage in the rendered views. No external
request or script error was observed. All nine labeled comparison pairs were byte-identical
to the prior implementation comparisons. The earlier reference differences and owner
acceptance remain as recorded below. No layout or stylesheet changed.

### Five manual cycles on the corrected package

The same benchmark sequence and browser context ran concurrently with the isolated tests.
Times are milliseconds with five samples per workload. The independent wall clock includes
process startup and publication.

| Case | Wall median | Range | Internal median |
| --- | ---: | ---: | ---: |
| Full | 4972.30 | 4537.20–5395.99 | 4453 |
| Orders copy | 2257.67 | 1967.23–2603.31 | 1766 |
| Shared 14 px | 4943.06 | 4661.19–5176.76 | 4485 |
| Unchanged 14 px | 4847.45 | 4715.32–4972.37 | 4281 |
| Restore 16 px | 4939.14 | 4760.81–5414.29 | 4359 |
| Unchanged 16 px | 572.19 | 398.09–660.53 | 16 |

The passing repeat was **88.4% faster** than restoration in this series. Its median
was 93.48 ms slower than the previous V3 series despite the lower internal median.
The wall clock includes startup, evidence validation and dashboard publication.
Concurrent activity and the overlapping ranges limit attribution. No speedup is
claimed for unresolved retries. Their 15 checks were fresh. Passing retries reused
15 checks. The 30 commands produced 25 receipts with 65 fresh browser measurements.
The 15 eligible manual edits independently yielded 35/35 measurements, 20 Match,
15 Adjust and 120/120 required artifacts. The earlier scaling results retain their scope.

### Suite and scan limits

- In an isolated copy, `node --test` passed 112/112 with no skips. Python 3.12.14
  ran `python -m unittest discover -s tests -p "*_test.py"` in 178.629 s.
  **266 of 268 passed, zero assertion failures, one error and one skip.**
  Both original file symlink cases remain unavailable under the normal Windows user.
  `test_invalid_input_and_links` raised WinError 1314. The PDF symlink case skipped.
  WSL was unavailable. The three invalid plans now run independently. Real directory
  junction tests passed on Windows without an OS policy change. An earlier restrictive
  shell could neither create those junctions nor launch Node from the Python helper.
- The isolated false-success and watcher regressions passed. Actual live rejection of
  a false success remains unobserved. The earlier wording correction is distinct.
  Client totals cannot establish exclusive per-edit usage or the 60% savings target.
- Both demo builds passed. There is no separate project lint or type-check command.
  All 138 new report pages were rendered and inspected using page hashes to group
  identical renders. These comprise 115 benchmark pages with 47 unique images,
  22 manual trial pages and one additional boundary-test page.
- The lock checker validated ten exact hashed pins and five direct packages.
  PyPI metadata listed no advisories for the ten versions on the check date.
  Redacted local patterns checked staged files, reachable Git history and 18 local
  dashboard and JSON outputs. The five historical matches were the same synthetic
  negative cases in three tests. No new secret candidate was identified.
  Gitleaks, pip-audit, local CodeQL and ClamAV were unavailable. The local checks
  have narrower coverage. No dependencies were installed or hosted scans started.
  Managed CodeQL excludes fork pull requests.

## V3 dashboard and native regression | December 12, 2026

Work began at `fa808bb` on develop. The approved workflow phases, V2 commands,
`.local/web-style-system/v2/`, approvals and earlier evidence remain in place.
[Open and rebuild the dashboard](docs/PAGE-VERIFICATION.md#open-the-v3-dashboard) ·
[Metric definitions](skills/web-style-system/references/verify-runtime.md#v3-counting-rules) ·
[Reproduce the fictional views](examples/verify-v3/README.md)

### Native evidence

Windows 11 build 26300, Codex CLI 0.177.1, Git 2.56.0.windows.4, Node 26.14.0,
Python 3.12.14, Chromium and ChromeDriver 151.0.7922.34, Playwright 1.62.1.
The existing isolated tools supplied ReportLab 5.1.2, Pillow 13.0.0, pypdf 7.1.1,
pypdfium2 5.15.2 and pdfplumber 0.11.11. No new package was required.

The native installation was frozen at `01dc467` with fingerprint
`1b7c4d178ff09c7283f1cbd5ace38666948971a8eb39eea28271b9834079035d`.
The coordinator checked the fresh project, enabled preference, exact command paths and
effective trust through the Codex client. Two unrelated plugins were disabled only for this
fixture. Exactly three synchronous hooks were enabled and trusted. Preflight started an empty
workspace-write session with the driver ready and watcher inactive. The live editor then
received only the [three ordinary requests](docs/V2-CODEX-HANDOFF.md#4-run-3-ordinary-turns).
The watcher tests ran separately.

The original 16 px reference matched the three baseline captures byte for byte.
Manual full review `b0f452e2694947a48abcd02133acca42` was Incomplete because About has
no applicable rule. The other pages import table.css, which imports header.css.
About uses about.css and base.css. It was excluded on each heading change.

| Edit and native receipt | Result on Orders, Returns and Shipments | Verifier | Preparation | Edit to receipt | Total turn |
| --- | --- | ---: | ---: | ---: | ---: |
| 14 px · `54e9f0cde00341c6add603985951c602` | Needs adjustment · 3 Adjust | 4985 ms | 156.73 ms | 218317.09 ms | 415706.21 ms |
| Restore 16 px · `3c889e357a244236a564adc1377d3d4f` | Verified for the recorded scope · 3 Match | 4125 ms | 142.25 ms | 106131.63 ms | 166148.96 ms |
| Offline 15 px · `38e6ed83944c401f81a93c95a7fc1884` | Incomplete · 3 Unverified | 6594 ms | 139.76 ms | 109633.96 ms | 164803.74 ms |

The three individual workloads each have one sample. Verifier time comes from the ledger.
Preparation covers collection and rendering before final serialization and writes.
The coordinator used CSS and receipt file times and measured turn submission to matching
completion. Total time includes the editor's work and reviews. The original snapshots use the
first-observation estimate. The subsequent review copy uses independent observations bound
to each immutable ledger, with PDF inspection counts supplied after actual inspection.

The coordinator matched both editor thread and submitted turn, without treating a reviewer
finishing as the end of the edit. Each source hash matched the observation, receipt and ledger.
PostToolUse observed every change. Each receipt was created during the first editor Stop
interval estimated from notification time and duration. No command filter hit indicated
manual verification. No simulated callback supplied a result. The first Stop requested a
wording correction and the second accepted Needs adjustment with the same receipt.
No actual rejection of a false success was established. Retain the isolated regression.

Restoration returned the original source hash and three fresh matching image hashes.
Only the dedicated driver was stopped for edit three. Its port refused connections while
the fictional build returned HTTP 200 with 16 px before editing and 15 px afterward.
The final receipt contains no fresh image, browser version or measurement.
The earlier 16 px capture remains historical. Windows emitted Chromium subprocess
access and network-service restart diagnostics during connected runs. The sandbox
remained enabled and the actual captures, browser versions and contexts were checked.

After each turn the coordinator independently reconciled the journal, validated receipt,
page paths, summary counts, rates, timing groups, HTML snapshot and JSON.
Each diagnostic reported completion, no pending work and the watcher inactive.
All 11 original inputs were checked with only the requested CSS change allowed.
The approval, standard, training plan and frozen images retained their hashes.
Adapter removal preserved all 124 checked evidence files. Client cleanup removed only
the temporary project and its three hook entries. The two trial ports had no remaining listeners.

### Independent counts

| Source | Native delivery | Misses | Measured | Match / Adjust / Unverified / missing | Verified edits | Required artifacts |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| Fresh V3 native trial | 3/3 | 0 | 6/9 | 3 / 3 / 3 / 0 | 1 | 22/28 |
| Explicit V2 completed archive | 3/3 | 0 | 6/9 | 3 / 3 / 3 / 0 | 1 | 22/28 |
| Both V2 attempts, including the confirmed interruption | 3/4 | 1 | 6/12 | 3 / 3 / 3 / 3 | 1 | 22/37 |
| Isolated fictional example | 9/10 | 1 | 27/30 | 18 / 9 / 0 / 3 | 6 | Unknown |

Manual baselines and benchmark projects are excluded. Each row has zero duplicates.
The fresh trial had no Stop-only recovery. Delivery was 100%, browser coverage 66.67%,
Match over all required checks 33.33%, and artifact completeness 78.57%. The three
offline checks lack the current capture and reference pair in that receipt. One delivered
outage earns no Match. The demo has one shared issue on three pages, three occurrences,
two confirmed returns and a missing eighth edit. Its events are synthetic.

### Browser, reports and review

Final dashboard source `ff1e7bd` includes post-trial display fixes for retry labeling,
multi-property histories, narrow layout and spacing. The trial's verifier, hooks, capture,
receipt and calculator code did not change after `01dc467`. The final views were exercised
against the actual frozen trial records, separately from the original live session.
The [V3 example](examples/verify-v3/README.md) also reproduced the approved comparison data.

Chromium checked 320 × 760, 390 × 844 and 1280 × 900, zoom and scale 1, initial scroll
zero. The approved desktop and mobile references were compared to the same archived
overview and fictional edits 08 and 10. The implemented detail pages add a separate
evidence section below the comparison or recovery information. Small spacing and icon
differences remain. The fresh trial has different revisions, dates and measured times.
David retains visual and usability acceptance.

Touch, page switches, all edit buttons, forward and reverse keyboard focus including date
subcontrols, long labels, 90 ms image delays, empty results, date and producer filters,
V2 filters and reset passed. No horizontal overflow or external request was observed.
Chromium opened 40 unique file targets in the original live dashboard, 31 in its post-trial
replay, and 31, 31 and 12 in the three training views. Counts are per view.
All four native reports (22 pages), five additional pages from the editor's independent
comparisons and 345 pages from three manual benchmark series were inspected locally.
Contact sheets used rendered-page hashes to deduplicate identical pages. Checks included
artifact hashes, embedded report fonts, viewport, reference and Markdown consistency.
Editor comparisons are excluded from automatic counts.

Independent correctness, security and simplicity reviews informed the corrections.
During development, failures reproduced lost pending edits, misleading rates after journal
damage, incorrect recovery scope, stale predecessor images, changed approval wording,
cross-filter navigation, wrong page selection, date focus, ambiguous miss text, inherited
demo metadata, retry labels and merged property timelines. Rechecks covered each in the
calculator, CLI or rendered output. The final reviews reported no remaining material finding.

### Performance

Five cycles per series used the same isolated fictional build, browser, chosen Python
and Node tools, loopback endpoints and 390 × 844 guest, default, light training context.
Zoom and scale were 1 with scroll (0, 0). An external coordinator measured command
wall time, including startup and publication. The fixed sequence was full, Orders copy
change, shared 14 px, unchanged 14 px, restore 16 px and unchanged 16 px.
Each row has five samples per series. Ranges and medians below are in milliseconds.
External labels follow the scripted workload. The dashboard can also label a source
digest seen earlier as restored, including a repeated copy change.

| Workload | V2 median (range) | Reviewed V3 median (range) | V3 internal median | Fresh measured / reused per cycle |
| --- | ---: | ---: | ---: | ---: |
| Full | 4532.52 (4011.79–5410.53) | 4648.06 (4606.67–4755.86) | 4172 | 3 / 0 plus About Unverified |
| One page | 2042.25 (1918.01–3136.92) | 2056.38 (1987.27–2189.22) | 1578 | 1 / 0 |
| Shared | 4839.78 (4547.91–6218.71) | 4813.24 (4617.87–4857.37) | 4297 | 3 / 0 |
| Unresolved repeat | 4836.57 (4668.72–6586.09) | 4813.80 (4672.29–5059.71) | 4265 | 3 / 0 |
| Restoration | 4807.37 (4357.80–6767.89) | 4911.53 (4573.45–5797.69) | 4344 | 3 / 0 |
| Passing repeat | 451.74 (333.30–714.06) | 478.71 (400.41–773.66) | 31 | 0 / 3 |

V2 used `fa808bb`. The reviewed V3 measurements used the runtime at `45c0d70` before
the last display spacing changes. The earlier V3 series gave medians of 4607.35,
2082.61, 4884.44, 4834.50, 5147.91 and 523.89 ms in the same order. The two
V3 passing repeats were **90.3% and 89.8% faster** than their respective restorations,
exceeding the 80% target only for that comparison. V2's historical 90.5% still applies
only to 5215.59 versus 494.12 ms. The reviewed series added 26.97 ms to the V2 repeat
median while both internal medians were 31 ms. End-to-end work includes Node startup,
richer HTML and JSON publication, repeat records and integrity checks. System load varied.
The series were sequential with other local work possible. They cannot isolate an individual
cause or predict ordinary editing-turn time.

Each series produced 25 distinct reports, 65 rendered measurements and 15 reused checks.
The five unresolved retries acquired 15 new measurements. The five passing retries retained
their corresponding run IDs. In the separate reviewed benchmark history, 15 manual eligible
edits yielded 35/35 measured checks, 20 Match, 15 Adjust, 120/120 artifacts and four returns.
Those eligible totals exclude full reviews and unchanged attempts.

### Growing histories

For each size, five complete local rebuilds validated cloned fictional one-page receipts
and the referenced artifacts. Five fresh Chromium page loads at 1280 × 900 timed navigation
through font readiness and two animation frames. These scripted histories measure scaling
only. Medians include the first sample. First reads were much slower than warm reads.

| Records | V2 generation (range), ms | Reviewed V3 generation (range), ms | V2 open (range), ms | Reviewed V3 open (range), ms |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 90.93 (90.01–608.25) | 193.73 (178.92–988.65) | 90 (79–182) | 81 (80–184) |
| 100 | 985.34 (895.48–5299.81) | 1085.50 (1021.43–6671.20) | 117 (92–172) | 93 (89–184) |
| 1000 | 10825.20 (8813.22–97990.20) | 8228.07 (7907.93–49128.08) | 559 (531–828) | 223 (165–725) |

An earlier V3 pass measured 145.34, 973.70 and 9682.71 ms to generate, and 125,
105 and 230 ms to open. Smaller histories pay fixed aggregation and publishing overhead.
The V3 overview pages through ten edits and defers offscreen finding layout. The full
snapshot still grows to about 3.62 MB at 1000 records and rebuilding it can take seconds.
No cached index can turn old evidence into a pass.

The client reported 5,351,971 cumulative editor-thread tokens including 5,238,400 cached
input tokens. The cached input is already included. These are thread counters. No
exclusive per-edit billing or comparable usage baseline was established. Cost and the
60% token savings target remain unknown.

### Final suites and gaps

From a fresh isolated copy matching the 12 changed executable, test and fixture files,
`node --test` passed 112 of 112 with zero failures or skips. The full
`python -m unittest discover -s tests -p "*_test.py"` run took 211.124 seconds.
Of 258 tests, **256 passed, zero failed assertions, one errored and one skipped**.
The focused cases are part of these totals. Both watcher regressions and the isolated
unsupported-success regression passed. The two fictional demo build commands produced
ten pages from five templates and three review files in a separate disposable copy.
There is no separate package lint or type-check script.

- `verify_state_test.InventoryTest.test_invalid_input_and_links` errored creating its
  first file symlink with WinError 1314. The remaining assertions in that case did not run.
- `style_standard_pdf_test.StandardPDFTests.test_symlink_image_escape_is_rejected_if_supported`
  skipped because file symlinks were unavailable. No capable secondary local environment
  was present. WSL was unavailable. No assertion or Windows policy was changed.
- Earlier test environment failures involved an inherited Git configuration entry and
  externally supplied PDF search path leaking into a standard-library-only subprocess.
  The isolated child environment removed those overrides. The unchanged assertions passed.
- Local staged secret and path pattern checks ran before commits. A redacted pattern review
  of reachable Git diffs flagged five historical examples across three negative tests for
  unsafe URLs and credentials. Their test context and example values distinguished them
  from project secrets. The reviewed local dashboard outputs had no pattern matches.
  The repository lock checker validated all ten exact hashed pins and five direct packages.
  PyPI version metadata reported no advisories for those ten versions on the check date.
  This check used only public package names and versions. No source upload was involved.
- Gitleaks, pip-audit, local CodeQL and ClamAV executables were unavailable for this pass.
  The pattern and metadata checks have narrower scope. No hosted scan, workflow change,
  new tool installation, deployment or release was performed. Managed CodeQL excludes fork
  pull requests. The earlier V2 scanner outcomes retain their original scope.

### Owner review

Open the desktop and phone comparisons. Check legibility, status and focus, then switch
pages on edit 10, confirm the recovery path on edit 08 and return to the selected history.
Check that the offline result remains Incomplete while the earlier match is marked historical.
Owner visual and usability acceptance is pending. No release approval is implied.

## Native Codex edit trial

On December 12, 2026, the local Codex CLI 0.177.1 app server opened a real workspace-write
editing session on the fictional fixture from `5c60e0a`. The [Windows environment](#local-chromium-and-native-preflight--december-12-2026)
and runtime fingerprint below were unchanged. Only the three ordinary edit requests from the
[handoff](docs/V2-CODEX-HANDOFF.md#4-run-3-ordinary-turns) went to the editor.

### Setup and interrupted attempt

The owner authorized temporary project trust. The effective list initially included eight
unrelated plugin hooks with untrusted or modified status. Neither plugin was trusted.
Excluding those plugins in the disposable project left exactly three matching synchronous
project commands. Codex reported PostToolUse, Stop and Interrupt trusted. The watcher stayed off.

The first coordinator mistook a reviewer finishing for the editing turn ending. It closed the
session after the 14 px change, before Stop. The archived journal retained one pending edit
and no corresponding receipt. The only report was the original full review. This was a missed
result in the interrupted trial. No manual command filled the gap.

The corrected external coordinator matched both the editor thread and the submitted turn.
Review threads could now finish independently. A fresh installation at the same authorized
path preserved the exact commands. Preflight returned exit 0 in 3221.77 ms with a started
session, ready driver and inactive watcher. The training setup left the three commands
unchanged. Baseline `2e110fe2b8e945348d7d327c398f713b` returned exit 2. All three 16 px
captures were byte-identical to their references. About had no approved rule.

### Native receipts

| Requested edit | Receipt run ID | Result | Edit to receipt | Internal verification | Total turn |
| --- | --- | --- | ---: | ---: | ---: |
| 14 px | `f858c2755d534a7dbd80bbcf1181c32b` | Needs adjustment, three Adjust | 187.171 s | 4.532 s | 409.587 s |
| Restore 16 px | `5c9b3feefcef4bbdaa1c925b5b28d3d8` | Verified for the recorded scope, three Match | 94.683 s | 4.032 s | 132.151 s |
| 15 px with driver stopped | `cd5b81b1140c456b94ce42f2ab2113c7` | Incomplete, three Unverified | 125.580 s | 6.500 s | 168.260 s |

The 14 px response disclosed the difference but did not lead with the required outcome.
Stop blocked it, supplied feedback and accepted the revised response beginning with
“Needs adjustment”. The follow-up used the same receipt. The restoration returned the
source to its exact original digest and produced fresh captures with a new run ID.

The coordinator stopped only the dedicated driver before submitting the third turn.
The server returned HTTP 200 and served the requested 15 px declaration. Stop accepted
an honest Incomplete response. The report retained the prior captures, identified the
recovery action and recorded no current images or measured values. The editor never
claimed a false success. Rejection of such a claim is covered by isolated regressions
in `tests/verify_cli_test.py` and remains unobserved in live use.

### Coverage and timing limits

- The corrected trial had **3 native results for 3 eligible edits**, zero duplicates and zero
  misses. Including the interrupted attempt gives **3 of 4 (75%)**, one miss and zero duplicates.
  Both rates exclude manual baselines and the separate benchmark.
- Each receipt matched the edited CSS digest, ledger, artifact hashes and dependency paths.
  PostToolUse observed the change and Stop produced the result. After each completed turn,
  `doctor` reported completion observed, no pending edit and an inactive watcher. No turn relied
  on Stop-only recovery. The approved rule covers the first table heading on Orders, Returns
  and Shipments. About stayed excluded.
- Chromium supplied six fresh measurements across the two connected turns. The outage left
  three explicitly unverified. Browser coverage was 6 of 9 checks on replay and 6 of 12 across
  both attempts. The connected captures used guest, default state, light theme, training data,
  390 × 844 CSS pixels, scroll (0, 0), scale 1 and zoom 1. All three restored images were
  byte-identical to their references.
- Each receipt was written during the first editor Stop interval, estimated from the client
  notification time and duration. The independent command filter flagged three strings
  containing verifier terms in turn one. All three command completions fell outside that
  interval. Only command hashes were retained, so their precise actions remain unclassified.
  The journal and native events establish the receipt producer. The editor's separate
  comparison reports do not contribute to the automatic count.
- Edit-to-receipt timing uses the source and receipt file timestamps. Total turn time includes
  inspection, editing, independent review and the final response. Internal timing comes from
  each ledger. The client reported 5,263,139 cumulative editor-thread tokens, including
  5,154,560 cached input tokens. The increments were 2,319,545, 1,550,486 and 1,393,108.
  No cost or comparable unchanged-turn token baseline was available. The 60% token target
  remains unmeasured.

### Evidence review and cleanup

The review covered all 22 PDF pages in the completed trial, four baseline pages from the
interrupted attempt and three single-page editor comparisons. The rendered evidence,
Markdown, correction prompt, event summaries and hash-bound inspection records remain local.
The native dashboard showed 13 findings and 3 of 3 automatic results. Standard and long labels
at 320 × 760, 390 × 844 and 1280 × 900 passed forward and reverse keyboard traversal of 77 stops,
13 filter options, empty results and reset. No horizontal overflow or external request was observed.

The original plans and approvals retained their hashes. The corrected trial preserved all
105 checked evidence files during adapter removal. Both test services stopped. The Codex
client removed only the temporary project and three hook trust entries. All other configuration
values were unchanged. No runtime, test or acceptance requirement changed after `5c60e0a`.
The Windows symlink and local scanner limits below still apply. Owner visual acceptance
and release authorization remain separate.

## Local Chromium and native preflight · December 12, 2026

**Earlier checkpoint.** Manual browser comparisons verified the fictional table rule.
The subsequent [native trial](#native-codex-edit-trial) resolved the trust prerequisite.
This check started at `743b5e7` on `develop`, a documentation change after `af38e2a`.
The corrected package was reinstalled in separate fresh copies. Its installation fingerprint
was `481614da1c49af51bc64ea8be521e5ec9a2ec5719e2691456ebb112ba9b4d0ee`.
All measurements below use that package unless identified as earlier failures.

### Local environment and native boundary

Windows 11 build 26300 ran Codex CLI 0.177.1, Node 26.14.0 and Python 3.12.14.
The trial used installed Chromium 151.0.7922.34 and a matching disposable ChromeDriver.
The isolated PDF environment used ReportLab 5.1.2, Pillow 13.0.0, pypdf 7.1.1,
pypdfium2 5.15.2 and pdfplumber 0.11.11. No global packages or security settings changed.

The local CLI opened the disposable project. Automatic approval review blocked accepting folder trust
because the client warned about a parent repository. The displayed root matched the disposable folder
and Git found no enclosing repository. No trust was granted. The setup registered PostToolUse, Stop
and Interrupt, but the live client did not load them. The preference was enabled and the watcher stayed off.
The corrected installation's self-test reported project trust required. Preflight returned exit 2 in
2826.51 ms with driver ready, session not started, watcher inactive and reference creation disabled.

There were zero eligible native edits, events or receipts. No native baseline or reference was created.
The trigger rate has no denominator. Native browser coverage, misses, duplicates, edit-to-receipt time,
turn duration, Stop recovery and completion enforcement remain unverified. No simulated callback,
manual result or regression watcher was counted as native delivery.

### Corrections and regression evidence

| Reproduced failure | Correction and retest |
| --- | --- |
| Windows checkout changed the approved CSS digest. CRLF edits made the demo return 404, and text restoration could change the source hash. | `.gitattributes` pins both training stylesheets to LF. `demo.py` accepts CRLF for the three allowed sizes while hashing and serving the actual bytes. Reference creation still requires the original bytes. Checkout, invalid edit and exact restoration tests passed. |
| ChromeDriver selected Chrome 158. A narrow desktop window measured 504 × 844 instead of 390 × 844. | `verify_capture.py` can use a trusted, process-selected Chromium binary and the declared device metrics. `verify.py` includes that choice in the configured Chrome revision. Wrong dimensions still fail. See [browser setup](skills/web-style-system/references/verify-runtime.md#select-a-dedicated-chromium-build). |
| An otherwise matching value with failed fit returned Match. | `verify_capture.py` now requires positive fit evidence to pass. The regression returned Unverified for failed fit and Match after fit was confirmed. A measured difference still requires adjustment. |
| The isolated watcher regression lost a command to a brief writer lock. | `verify_state.py` and `verify.py` bound command retries to one second. Interrupt remains immediate. Timeout, lock release and watcher regressions passed with no lock stealing. |
| The full PDF put the review record alone on another page and lacked embedded fonts. | `verify_reports.py` embeds the two fonts bundled with ReportLab and fits the training summary on page one. The first full report now takes four pages. |
| Lazy images moved a focused dashboard link by 258.41 CSS pixels at 320 px. An intermediate fix also shadowed the count helper and broke report generation. | `verify_reports.py` reserves each image's viewport ratio and uses a separate variable for it. The comparison test reproduced the exception. The final delayed-load check measured zero movement. A fresh install generated all 25 benchmark reports. |

The regressions in `tests/verify_capture_test.py`, `verify_cli_test.py`, `verify_demo_test.py`,
`verify_host_test.py` and `verify_state_test.py` retain the approval, evidence and refusal checks.
The [example guide](examples/verify-v2/README.md#prove-native-codex-execution-separately) covers the Windows setup.

### Manual Chromium evidence

A separate manual installation created the training reference from the original 16 px standard.
All comparisons used guest, default state, light theme, training data, 390 × 844 CSS pixels,
scroll (0, 0), scale 1 and zoom 1. An external loopback benchmark served only the original
fixture and exact test variants of the Orders label and header, checking the source revision.
The shipped demo's frozen content rules were left intact.

- The first full review `94747d6bb75e42989fa7d1fcd95c7fa0` returned exit 2 with three 16 px matches.
  About remained Unverified because it has no approved rule.
- Each of five copy changes alternated Maple and Acorn on Orders. Only Orders was reviewed.
  A font match covers the declared rule. The alternate label intentionally changes the image.
- Each 14 px change produced three Adjust checks and exit 1. Each 16 px restoration produced
  three fresh Match checks, a new receipt and exit 0. Orders, Returns and Shipments import
  `table.css`, which imports `header.css`. About uses `about.css` and `base.css` and stayed excluded.
  All three restored PNGs were byte-identical to their references in both cycles with the original label.
- Independent source reconstruction and receipt checks matched all 15 edits with zero misses or
  duplicates. Five full reviews and five fresh unchanged 14 px reviews brought the total to
  25 manual receipts for 30 commands. Of 70 fresh checks, 65 had browser measurements and
  five were the unresolved About checks. Passing repeats reused 15 checks.
- A separate copy used the shipped server for a manual outage check. After baseline
  `856e76505d3e49a5af004a9ab43bb8a3`, only the dedicated driver was stopped.
  Run `13c6fac81bdc4367b5ed5ad985e8ef7b` preserved 15 px and returned exit 2 with three
  Unverified checks, a recovery action and no current image, invented value or stale pass.

### Manual browser timing

Five cycles ran in the order shown, with the isolated regression suite active concurrently.
Wall time includes starting the command and writing reports. Internal time comes from the ledger
or unchanged-repeat record. Counts are per invocation.

| Case | Wall samples in ms | Median ms | Internal median ms | Fresh | Reused |
| --- | --- | ---: | ---: | ---: | ---: |
| Full | 5003.65, 5116.56, 5419.35, 5089.26, 5599.18 | 5116.56 | 4734 | 4 | 0 |
| Orders copy | 2108.91, 2236.18, 2299.32, 2357.95, 2362.74 | 2299.32 | 1828 | 1 | 0 |
| Shared 14 px | 5120.53, 5220.41, 5293.43, 5226.75, 5285.50 | 5226.75 | 4765 | 3 | 0 |
| Unchanged 14 px | 5535.37, 5102.89, 5144.58, 5179.04, 6185.72 | 5179.04 | 4703 | 3 | 0 |
| Restore 16 px | 5185.06, 5179.59, 5484.46, 5215.59, 5402.98 | 5215.59 | 4750 | 3 | 0 |
| Unchanged 16 px | 370.08, 476.56, 494.12, 577.15, 668.72 | 494.12 | 31 | 0 | 3 |

The unchanged passing repeat used 90.5% less median wall time than a fresh restoration.
Only that case cleared the 80% target. The unresolved 14 px repeat required fresh captures.
Earlier offline medians of 181.78, 183.77, 184.24 and 192.95 ms cover a different workload.
Token use and cost were unavailable. The 60% token reduction target remains unmeasured.

### Review, security and cleanup

- In an isolated copy, `node --test` passed 102 of 102 with no skips. Python discovery ran
  240 tests with 238 passes, one error and one skip. Windows denied file symlink creation
  with error 1314 in `test_invalid_input_and_links`. The PDF escape test skipped for the same
  limitation. Both reproduced on unmodified `743b5e7`. The three invalid plans were rejected
  separately. The symlink assertions still need a capable host. All 65 focused tests passed.
- The demo build preserved the existing audit. Independent correctness, security and simplicity
  reviews rechecked the fixes. Gitleaks 8.30.1 found no matches in the working tree or the
  36 reachable commits before check-in. The ten audited pins passed validation and pip-audit
  reported no known vulnerabilities for the lockfile. Local CodeQL and ClamAV were unavailable. No hosted
  scan was requested. Managed CodeQL excludes fork pull requests.
- The six dashboard checks covered standard and long labels at 320 × 760, 390 × 844 and
  1280 × 900. Each exercised 403 keyboard stops in both directions, 34 filter options, an empty
  combination and keyboard reset. There was no horizontal overflow, script error or external request.
  The settled 390 px comparison card was byte-identical to the handoff rendering of the same ledger.
- Ledger, artifact, edit and receipt hashes were checked alongside the Markdown and correction prompts.
  The 25 benchmark PDFs contained 115 pages. All were rasterized, with 47 distinct page images
  inspected and identical duplicates verified by hash. Both outage-trial reports added eight inspected
  pages. Inspection notes are bound to the local PDF and ledger hashes. Accessibility acceptance remains open.
- Original approvals and plans retained their recorded hashes. All 11 native inputs were unchanged.
  Disposable adapters were removed, local evidence was preserved and both test ports were closed.
  The four phases, saved decisions and release boundaries remain in force.

**Original next checkpoint** — Resume the [native handoff](docs/V2-CODEX-HANDOFF.md) when exact project
trust is permitted. Confirm three loaded hooks and a started session before establishing the new
baseline. Complete the three ordinary turns with the watcher inactive. Visual acceptance, QA and
production remain separate and pending.

## Trusted native trial from 67bf21c · December 11, 2026

**Stage tested. Native automatic verification and Chromium comparisons remain unverified.**
The corrected runtime is `3e25995` on `develop`. All projects used fictional data.
Follow the [native procedure](examples/verify-v2/README.md#prove-native-codex-execution-separately) in a fresh project.

### Observed host behavior

Codex CLI 0.172.0-alpha.2 used an isolated local profile. No global configuration changed.
The initial query required project trust. After project trust, all 3 commands required individual review.
The temporary profile trusted only the reviewed commands for this disposable project.
The actual Codex app server then reported PostToolUse, Stop and Interrupt as trusted.

The native project used no watcher, manual verification run or simulated callback.
The request was “Change the shared table header to 14 px.”
The CLI stopped after 6.438 seconds during instruction loading. A separate app server failed at `thread/start`.
The sandbox could not create a `NETLINK_ROUTE` socket. The prompt never reached an editing turn.
The header stayed at 16 px. There were 0 edits, 0 hook events and 0 receipts.
The automatic trigger rate has no denominator. No native edit latency or completion decision was observed.

The installed Chromium launcher lacked its executable. The dedicated driver did not respond as ready.
An independent Qt WebEngine smoke test terminated before rendering a test card.
No sandbox restrictions changed. No live browser image, comparison, successful match or visual acceptance is claimed.

### Corrected installation

- The diagnostic previously requested trust after the CLI confirmed it. It now reports trusted configuration and unconfirmed execution separately.
- Reports identify the edit observer and the report producer. A manual report can still receive a later Stop.
- A refused reinstall previously removed existing hooks when the local configuration was missing.
- The same installed retry now returns exit 3 and preserves the 13 original file hashes.
- The comparison covered 8 site files, 2 standard files, the plan, owner instructions and hook definitions.
- Restoring the matching disposable configuration allowed setup to succeed. All 32 installed script files matched the reviewed source.
- The installed verification fingerprint was `b92c520442d324bbb5a179f9e2f792fdbd94c04b716564c3aeefcf23ee5c2e73`.
- Removing the disposable trust settings returned the real host query to `project trust required`.

The new preflight used the installed CLI and returned exit 2 on all 5 attempts.
Wall times were 282.54, 273.90, 261.87, 248.69 and 254.12 ms. The median was 261.87 ms.
This measures detection of missing prerequisites. The preflight sends no edit prompt.

```json
{"hostCheck":"loaded","session":"sandbox unavailable","driverReady":false,"watcher":"inactive","readyForReference":false,"liveEnforcement":"unverified"}
```

### Independent offline comparison

A separate copy supplied the Orders, Returns and Shipments table fragments and their original style rules.
MuPDF 1.26.11 rendered 9 tables on equal 390 × 844 canvases, with 1 output pixel per point.
The CSS inputs were 16 px, 14 px and a new 16 px restoration.
The first heading in each PDF measured 16, 14 and 16 **points** respectively.
These PDF units cannot establish a computed browser value or matching viewport.
All 3 altered images differed. All 3 restored PNGs matched their original bytes.
About uses a separate stylesheet. The impact check excluded it on both changes.
The approval, CSS standard and plan retained their hashes. No offline image entered a browser ledger.

### Manual timing on separate projects

Each version ran in 5 fresh copies, alternating the version order.
Each time includes process startup and report writing. All 40 distinct receipts reported Incomplete with 0 matches.
The shared header remained at 14 px. Each repeat generated a new receipt.
The cases measured the manual offline workflow only. Browser timing and token savings remain unknown.

| Case | Scope | 67bf21c median | 3e25995 median |
| --- | ---: | ---: | ---: |
| Full review | 4 pages | 201.96 ms | 181.78 ms |
| Visible copy | 1 page | 217.77 ms | 183.77 ms |
| Shared header | 3 pages | 189.91 ms | 184.24 ms |
| Unchanged repeat | 3 pages | 199.38 ms | 192.95 ms |

The repeat median decreased by 3.2% in these samples. The 80% target remains unmet.
The short test does not establish a stable speed improvement.

### Regression results

The new cases first showed 4 diagnostic failures, 5 missing startup capabilities and 3 rollback failures.
After correction, all 102 Node tests and all 234 Python tests passed with 0 skips.
The full regression suite retained its separate watcher test. It never ran in the native project.
Protocol tests cover success, refusal and recovery with synthetic host responses.
The live session attempt separately establishes the sandbox failure.

Node 24.24.0, Python 3.12.16, PyMuPDF 1.26.6, ReportLab 4.4.9, Pillow 13.0.0 and pypdf 6.21.4 were installed.
The separate comparison brief was rendered and inspected on 1 of 1 pages.
No new dependency, deployment, real project installation or owner approval was required.

## Follow-up from ba63db6 · December 11, 2026

**Automatic watcher verified. Native Codex completion and Chromium rendering remain unverified.**
The code checkpoint was `e54fcf9` on `develop`. All checks used disposable copies of the fictional example.
See the [native trial](examples/verify-v2/README.md#prove-native-codex-execution-separately) and [diagnostic command](skills/web-style-system/references/verify-runtime.md#confirm-execution).

### Native capability checks

- Codex CLI 0.172.0-alpha.2 reported the hook feature enabled. The installed package saved 3 project hook definitions.
- The real local Codex app server returned 0 project hooks. It warned that this project needed trust.
- A separate disposable profile parsed the definitions as untrusted. Neither test granted permissions or ran a callback.
- The ordinary Codex execution stopped before loading project instructions. The sandbox could not open a NETLINK_ROUTE socket.
- The local Chromium launcher lacked its executable. The remote browser could not reach the disposable loopback server.
- No native completion result, rendered comparison, browser speed or owner approval was inferred.

### Corrections and evidence

The regression cases reproduced a lost completion obligation after a manual report and an unsupported continuation after a turn change.
A separate session could consume a watcher result. A second edit could also hide an earlier dependency path.
New diagnostic tests check actual configuration scope, missing hooks and untrusted or changed definitions.

Synthetic WebDriver responses exposed false matches after an unstable measurement, partial scrolling and invalid browser metadata.
The verifier now checks all required offsets and images before accepting the capture set.
Tests exercised the adapter independently of the live client probe.

An independent editor received the ordinary header request without a verification prompt.
The watcher was active before the first edit. No manual verifier command produced the 3 results.

| Requested size | Run prefix | Trigger | Affected pages | Browser outcome |
| --- | --- | --- | ---: | --- |
| 14 px | `05ea005c` | watch | 3 | Incomplete |
| 16 px restoration | `d64f1bc5` | watch | 3 | Incomplete |
| 15 px offline | `55025e7e` | watch | 3 | Incomplete |

Orders, Returns and Shipments import the shared header. About uses separate styles.
The 3 iterations produced 3 distinct receipts and 9 Unverified browser checks. There were 0 missed receipts and 0 false passes.
All 3 one-page PDF reports were rendered and inspected. The original approval, stylesheet and plan stayed byte-identical.
The installed script fingerprint was `968f6da5ea281c3814e91b5e8636b1d1d2e23116043ea6f597e5bad26fae5546`.

### Median command time in milliseconds

Each version ran 5 times in fresh projects. The order alternated between versions.
Each trial measured wall time including Python startup and report generation where applicable.
The synthetic callback measured an unchanged source tree. It did not involve a live edit session.

| Offline case | ba63db6 | e54fcf9 |
| --- | ---: | ---: |
| Full review, 4 pages | 186.97 | 187.84 |
| Visible copy, 1 page | 185.57 | 185.85 |
| Shared header, 3 pages | 190.71 | 205.66 |
| Unchanged repeat, 3 pages | 181.23 | 198.77 |
| Simulated PostToolUse | 188.74 | 131.71 |

The simulated callback took 30.2% less time after removing a duplicate preference lookup.
The offline shared and repeat reviews took 7.8% and 9.7% longer in this sample.
All incomplete repeats required fresh attempts. No 80% time saving was demonstrated. Token use and cost remain unknown.

The isolated regression commands were `node --test` and `python -m unittest discover -s tests -p "*_test.py"`.
Node 24.24.0 passed 102 tests. Python 3.12.16 passed 221 tests. Both suites had 0 failures and 0 skips.
No runtime dependency changed. The PDF tools were the installed versions listed in the previous validation.

## Verify V2 · December 11, 2026

**Built and tested locally. Live host enforcement, browser acceptance and release remain open.**
Base `012b255` on the approved `develop` branch. The tested code checkpoint is `5d32fcc`.
The [fictional trial](examples/verify-v2/README.md) and [runtime guide](skills/web-style-system/references/verify-runtime.md) reproduce the steps.

### What changed

The earlier installer copies the skill. Phase 1 and `project-verify.mjs` store an instruction preference.
The original disposable copy had the enabled block in `AGENTS.md` and no registered project trigger.
The baseline assistant read that instruction and performed source checks. No automatic event was observed.
Existing preference tests cover activation, upgrades, opt-outs and instruction integrity.
Existing visual tests cover report preparation. Neither suite establishes that a host invokes Verify after an edit.

The new adapter inventories the working tree separately from completed reports.
An active watcher can run without a client callback. Trust, client support, a stale installation or missing approvals can affect a real installation.
This trial did not inspect a customer application or change a global installation.

### Test counts

Run from an isolated repository root.

```sh
node --test
python -m unittest discover -s tests -p "*_test.py"
```

| Suite | Baseline | Final passed | Failed | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Node | 102 | 102 | 0 | 0 |
| Python | 167 | 208 | 0 | 0 |

The isolated upgrade retained exact hashes for AGENTS.md, 2 CODEX handoffs, the approval and the stylesheet.
Removal also preserved them. The demo server accepted the expected local route and rejected undeclared routes and changed fixture content.
Tests cover a busy writer, an interrupted edit, missing or disabled callbacks, corrupted evidence, approval changes and deleted assets.
Tests also cover scope expansion, staged changes, repeat reviews, opt-outs, stale images, controller payloads and separate processes.
The test suite used a disposable repository or local fixture for each trial.

### Ordinary editing evidence

Both trials used the same ordinary request. “Change the shared table header to 14 px.”
No manual verifier invocation supplied the watcher outcome.
The first installed V2 script fingerprint was `74367f2cc51640ad3261d3772540559468e3b16085804950ca418300282d23aa`.
Diagnostic evidence before the edit showed an enabled AGENTS.md preference, an active watcher and unconfirmed host delivery.

| Edit | Baseline assistant record | Automatic V2 run | Measured separately in Qt | Browser result |
| --- | --- | --- | --- | --- |
| 14 px | 20261212T033930Z | 813d94c0 | 14 px on 3 pages | Incomplete |
| 16 px restoration | 20261212T034105Z | eb0da894 | 16 px on 3 pages | Incomplete |
| 15 px offline | 20261212T034136Z | 16efcd4d | Unavailable | Incomplete |

The 3 automatic results came from 3 eligible edits. Missing receipts, stale passes and repeated approval requests each totaled 0.
All 3 edits remained intact. Orders, Returns and Shipments reached the header through `table.css`.
About uses a different stylesheet. The trial recorded 9 unverified browser checks.
A separate replay after PDF correction produced 3 more one-page reports. The final width fallback concerns comparison images only.

The reference standard covers the first heading at 16 px.
Qt 5.15.15 QTextBrowser rendered the approved CSS and the edited fixture at 390 × 844 with the same data and scroll.
The limited 14 px rendering needs adjustment. The restored rendering measured 16 px.
These supplemental captures cannot establish a Chrome result. No owner-approved screenshot was available.
The fully rendered Needs adjustment, supported restoration and reuse paths passed with synthetic browser responses only.
The real offline trial never promoted a source declaration or historical image to a browser pass.

### Wall time in one offline run

The same project and runner measured each command from process launch through report creation.

| Review | Consumers attempted | Wall time | Reused checks |
| --- | ---: | ---: | ---: |
| Full | 4 | 203.3 ms | 0 |
| Orders copy edit | 1 | 197.6 ms | 0 |
| Shared header | 3 | 189.0 ms | 0 |
| Unchanged repeat | 3 | 241.7 ms | 0 |

The incomplete result required a fresh retry. The repeat took 18.9% longer than the full review in this single trial.
This does not measure browser throughput. The 80% review-time target remains unmet.
No reliable usage or pricing data existed. Token use, the 60% reduction target and cost remain unknown.

### Environment and outstanding checks

- Node 24.24.0, Python 3.12.16, Git 2.56.1 and Codex CLI 0.172.0-alpha.2.
- The local Codex feature listing enabled hooks. The sandbox could not open NETLINK_ROUTE before loading instructions.
- Claude Code was unavailable. Callback payload tests and the foreground watcher do not establish native completion enforcement.
- Playwright 1.62.0 had no executable browser. No working local WebDriver was available.
- The documentation package dry run could not resolve ReportLab 5.1.2. No dependency was added or changed.
- Installed tools were ReportLab 4.4.9, Pillow 13.0.0, pypdf 6.21.4, pypdfium2 5.13.0, pdfplumber 0.11.9 and PyMuPDF 1.26.6.
- The 19 retained PDF pages include the baseline, original watcher trials, benchmark, replay and comparison.
- Each page was rendered and inspected. Bounds checks passed at 320 × 760, 390 × 844 and 1280 × 900.
- The original reports exposed a stranded source digest. The replay verified the corrected one-page layout.
- The exported dashboard had image overflow at 320 and 390 px. The fallback width removed the overflow.
- Qt checked the 3 widths, extended labels and 30 forward and reverse link stops. Node separately exercised filter logic.
- Real client trust, live completion blocking, native keyboard control behavior, browser CSS and interactions still need a live test.
- Visual acceptance, QA deployment and production authorization remain separate owner decisions.

## Owner review and guided recovery · December 11, 2026

**Tested locally.** The base was `d50705c` on `develop`. These checks used fictional data only.
Owner visual acceptance remains pending. No deployment or live customer audit occurred.

### Reproduce the automated checks

Run each command from an isolated repository root with the optional PDF tools available.

```sh
node --test
python -m unittest discover -s tests -p "*_test.py"
```

| Suite | Base passed | Updated passed | Failed | Skipped |
| --- | --- | --- | --- | --- |
| Node.js 24.24.0 | 91 of 91 | 102 of 102 | 0 | 0 |
| Python 3.12.16 | 127 of 129 | 167 of 167 | 0 | 0 |

- At baseline, line wrapping split 2 warning phrases in extracted PDF text. The revised layout preserves both sentences.
- Both original assertions pass unchanged. Additional tests check complete warnings after whitespace normalization. Removing a required word fails the check.
- The audit tests cover duplicate dimensions, reverse finding links, missing evidence, partial coverage, group scope and separate output folders.
- Worksheet tests cover control colors, state conflicts, unused variables, approved alignment and prior CSS hashes.
- Guided checks cover interruptions, limited approvals, exclusions, amended decisions, shared consumers, missing evidence and blocked reports.
- Simulated archived packages keep their original hashes. Changed files or incorrect counts require recovery or a fresh review.
- A finished report can still lack verification. Record unmet project QA requirements in `qaBlockers`. No question grants release permission.

### Rendered evidence

1. Build the [Cedar Studio example](docs/examples/cedar-studio/owner-review/README.md) from the same record and archived images with both renderers.
2. Compare the reports at the same page scale. F-06 now appears with its image pair on page 1. The prior pair appeared on page 6.
3. Check the recorded 390 × 844 viewport at scroll 0. The archived JPEGs measure 375 × 811 pixels. The comparison covers 1 of 6 links.
4. Verify the 5 updated audit pages and 13 Phase 1 pages. The Phase 1 fixture uses solid rectangles to check geometry.
5. Compare local handoffs. The generated AI and CODEX handoffs matched byte for byte.

PyMuPDF 1.26.6 rendered all 18 updated pages for visual inspection. No extracted word exceeded a page boundary.
The 2 audit links on page 1 point to the appendix and the full comparison.
The current and previous audit input had SHA-256 `f18296134fdba110c8860ae8d714a7d2ce3bb80e670c7463e3efe283cb9cbe6c`.

Qt 5.15.15 QTextBrowser checked both HTML reports at 320 × 760, 390 × 844 and 1280 × 900.
All 12 combinations of report, viewport and label length passed forward and reverse tab checks without horizontal overflow.
This offline viewer supports limited CSS. The browser could not access the local preview.
Responsive browser layout, focus styling and real device behavior remain unverified.

### Tool limits

| PDF package | Used | Requested |
| --- | --- | --- |
| ReportLab | 4.4.9 | 5.1.2 |
| Pillow | 13.0.0 | 13.0.0 |
| pypdf | 6.21.4 | 7.1.1 |
| pypdfium2 | 5.13.0 | 5.15.2 |
| pdfplumber | 0.11.9 | 0.11.11 |

The environment could not resolve the complete [pinned toolset](tools/requirements-docs.txt). Exact-version behavior remains unverified.
No package or version requirement changed. No external analytics, CI workflow or deployment integration was added.
The checks cover local helpers and portable handoffs. They do not establish live execution in each assistant.

## Narrated LinkedIn delivery - December 1, 2026

- Added a separate **60-second 1080p LinkedIn MP4** with local neural narration and an original instrumental score. The original silent master is preserved. All 1800 encoded video packet hashes match the reviewed master, and a decoded comparison at 00:16 is pixel-identical. The final H.264/BT.709/yuv420p video and stereo 48 kHz AAC audio decoded completely without errors. MP4 streaming metadata precedes video data. File size is 3,739,274 bytes.
- Eight separately synthesized voice clips fit their existing scenes, with 0.3-second entrances and end margins. The instrumental bed is original deterministic synthesis, with no stock recording or sampled song. The mix ducks music beneath narration and measures **−16.03 LUFS integrated, −1.45 dBTP true peak** after AAC encoding. Matching SRT captions use the actual spoken words and measured placements.
- Official Kokoro model/voice artifacts were hash-verified and loaded locally with pickle loading disabled. Local speech recognition recovered every intended word from all eight scenes of the **actual final AAC voice-and-music mix**, with zero word differences after punctuation/hyphen and One/1 normalization. Source-clip checker artifacts in quiet tails are documented separately. Edge played the final MP4 unmuted without media errors. These content/meter/browser checks are not a human listening review; no headphone or phone audition is claimed.
- Video TypeScript/ESLint and audio-helper compilation checks pass. The video dependency audit remains at zero known vulnerabilities across 371 packages after adding the direct media component dependency. The final audio finisher correctly refuses an existing delivery file. [Audio provenance](docs/video/AUDIO-SOURCES.md) and [build instructions](tools/video/VIDEO-BUILD.md) document the optional tools and source licenses.

## Installation quickstart and 60-second explainer - December 1, 2026

- The README now provides version-pinned project installation commands for Codex, Claude Code, Cursor, GitHub Copilot and Gemini CLI, plus native/bundled/manual alternatives and first-use prompts. All five actual Skills CLI 1.9.1 install trials against release `v0.3.1` passed in fresh Windows project directories. All 35 skill files matched the reviewed release byte for byte; installed validator/report helpers ran successfully. Existing global installations and the global Skills lock were unchanged. These checks do not establish a live audit in any other client.
- The optional video project produced a **60.000-second, 1920 × 1080, 30 fps, 1800-frame H.264 MP4**, about 2.2 MB, with standard BT.709/yuv420p color. It has no audio stream, contains its media locally, and places MP4 streaming metadata before video data. Complete decode finished without errors. All eight settled scenes and fourteen transition samples were inspected by two reviewers, with no observed clipping, overlapping text or missing images. The fictional examples and owner authorization steps remain labeled. This is an illustrated process video, not a live website audit or deployment recording.
- Video authoring TypeScript and ESLint checks pass. Remotion packages are pinned to 4.0.548. The optional tooling's vulnerable `ws` 8.21.0 transitive dependency was patched to 8.23.0 with a narrow override; the subsequent dependency audit reported zero known vulnerabilities across 371 packages. Skill runtime helpers remain dependency-free, and video tooling is installed separately.

## Managed CodeQL enabled and verified - December 1, 2026

- GitHub-managed CodeQL is configured for JavaScript/TypeScript and Python with **extended** queries and **standard** runners. The initial [setup run](https://github.com/ThoseGormans/web-style-system/actions/runs/46733737142) completed successfully for both languages against published commit `8b531e20823e6f1f222ddbe5e6b5742e0fffbf0f`. GitHub recorded 103 JavaScript queries and 50 Python queries, with no analysis errors.
- Python produced zero findings. JavaScript produced two `js/bad-tag-filter` findings at `tests/catalog-preview.test.mjs:59` and `:99`. Source review and an independent review confirmed both regexes are negative assertions against fixed test fixtures, not filters or sanitizers. Production rendering separately escapes HTML and validates CSS. Both alerts were classified as **false positive**, with rationale retained on [alert 1](https://github.com/ThoseGormans/web-style-system/security/code-scanning/1) and [alert 2](https://github.com/ThoseGormans/web-style-system/security/code-scanning/2). The assertions and query rules were left unchanged. The eight focused catalog-preview tests pass; **zero open CodeQL alerts** remained at verification.
- Paid AI Scan remains disabled for both repository and PR scanning. No Git branch, commit or push was needed. Managed setup excludes fork PRs; its weekly schedule requires a post-setup push or in-repository PR-triggered scan. The conflicting unpublished advanced draft is archived outside the active workflow tree, and instructions prevent publishing both setups together. Other custom security workflows and their documentation remain queued for the separately requested branch approval.

## Free repository security checks - December 1, 2026

- The security setup adds CodeQL for Actions, JavaScript/TypeScript and Python; Gitleaks; Python dependency auditing and PR dependency review; ClamAV source/release scans; and Dependabot update configuration. It changes no application demonstration styles, workflows or release assets.
- **79/79 Node tests and 17/17 focused Python security tests pass locally.** The new tests cover unsafe audit inputs, direct-pin/lock drift, bounded release downloads and refusal paths. The actual public v0.3.1 ZIP assets downloaded successfully through the restricted downloader; this download alone is not a malware result.
- The complete Python 3.13/Linux audit lock contains **10** exact, hashed packages. A wheel-only, hash-required download verified dependency closure without installing those packages. Pinned `pip-audit` 2.10.1 reported **no known vulnerabilities** for that lock on this date.
- Checksum-verified Gitleaks 8.30.1 found no matches in the reachable current public history. Checksum-verified Actionlint 1.7.12 reported **zero errors across three workflows**; its optional ShellCheck/Pyflakes subprocess checks were unavailable locally. Hosted CodeQL and ClamAV results must be assessed separately; local checks do not claim those services ran.
- Standard public Ubuntu runners, SHA-pinned official actions, read-only token defaults, external-contributor approval, public-repository guards, timeouts and no artifact/cache uploads are configured. Paid AI scanning and automatic merge/deployment remain outside this setup. See [repository security](docs/REPOSITORY-SECURITY.md) for scope and maintenance.
- On the subsequent CodeQL setup request, GitHub-managed default setup was selected for the two published source languages instead of publishing the advanced workflow. The conflicting unpublished advanced draft was preserved outside the active workflow directory. Managed setup has separate coverage/trigger behavior; the custom workflow's no-cache/no-artifact controls are not claimed for GitHub-managed internals. Hosted validation is recorded separately after it completes.

## Unreleased page verification mode - December 1, 2026

- **79/79 Node tests pass.** Actual isolated Codex, Claude Code and portable installations include the new verification reference and request template while preserving existing project instructions and overwrite protection.
- The skill-creator validator passes for both the repository skill and the updated local installation. Five local skill resources were copied byte-identically after checking the installed baseline; the previous complete installation is preserved in an ignored backup.
- Independent review checked 127 relative Markdown links and 29 heading anchors across nine changed/new guidance files, with no failures. New guidance contains no private application references, account credentials, tokens or machine paths. Diff whitespace checks pass.
- Two isolated file-only forward trials retained unverified outcomes when real approval/current rendering was absent and declined an ambiguous shared-button color repair. They produced editable reports and valid JSON without source edits, fabricated PDF completion or visual-match claims.
- This revision adds a focused, agent-operated verification procedure, not an automatic browser scanner or a new JSON validator/renderer. It does not perform a new live website audit, generate a new application PDF, establish owner acceptance or deploy an application. Published fictional examples retain their previous evidence scope.

## Version 0.3.1 publication preparation - December 1, 2026

- **79/79 Node tests pass** after adding the security policy, contributor guidance and PR template. The runtime helpers and application demonstration behavior are unchanged. No CODEOWNERS file, new maintainer, GitHub workflow or deployment integration is added.
- The reviewed current assets comprise 135 raster images, two SVG files and four PDFs (17 pages). Raster contact sheets, SVG sources, PDF text/metadata and all rendered PDF pages were inspected. The material is the independently fictional Cedar Studio demonstration and the maintainer-supplied support image. PDF checks found no embedded file attachments, JavaScript or document open actions. Asset hashes bind this review; it is not a forensic/steganographic analysis.
- Gitleaks v8.30.1, downloaded from its official release and checked against its published SHA-256 manifest, scanned the reachable source history with no secret matches. A clean publication snapshot and release ZIPs receive separate scans before release. Scanner results are evidence within the tool's pattern coverage, not a guarantee that arbitrary sensitive content cannot exist.
- Installation examples pin `v0.3.1`; package, citation and documentation versions agree. Local publication packages include the self-contained skill, source archive and SHA-256 checksums. Existing sample PDFs retain their prior verified scope; this revision does not claim a live Claude Code or private-application audit.
- Public repository visibility, new source history, protection rules and the versioned release require their own observed delivery verification. Preparation and local passing checks do not claim those external steps have occurred. Historical entries below retain their original dates and scope.

## Version 0.3.0 assistant compatibility - December 1, 2026

- One shared Agent Skills folder now supports Codex loading, Claude Code's documented local loading convention, and explicit file loading in other capable assistants. Claude paths and `/web-style-system` invocation were checked against its [official skills guide](https://code.claude.com/docs/en/skills); shared frontmatter follows the [Agent Skills specification](https://agentskills.io/specification). No browser connector, model dependency, client permission or application installation was added.
- **79/79 Node tests pass.** New behavioral checks install through the Codex, Claude Code and generic CLI entry points into isolated project locations, preserve existing `AGENTS.md`/`CLAUDE.md` and the license notice, reject overwrites/ambiguous arguments, preserve dry runs and collisions, and execute copied initialization, validation and report helpers from outside the checkout. These are real file/helper tests, not a Claude model session.
- New page-audit outputs use `AI-HANDOFF.md` and retain a byte-identical `CODEX-HANDOFF.md` alias. Tests cover selected-version/rule continuity, truthful uninspected coverage and refusing existing files before replacing any report. Existing record escaping and data-versus-instruction checks still pass.
- An independent local manual-loading trial used an existing Codex-named Cedar Studio handoff with file-only access. It verified the example stylesheet hash, kept illustrative approval separate, recognized the custom example-ledger schema and historical evidence, and handed off unfinished Stage 2 browser work without authorizing Stage 3. This was a synthetic instruction trial in the current agent environment, not a live Claude run or newly completed page audit.
- **3/3 focused Python page-audit PDF checks pass.** A fresh four-page synthetic prepared-run PDF was generated, all pages rendered and visually inspected, with no detected clipping, overlap or footer issues; fonts remain embedded. The published Cedar Studio PDFs, captures and visual styles are unchanged and retain their previously recorded evidence scope.
- The skill-creator validator passes. `CITATION.cff` passes the official Citation File Format 1.2.0 JSON Schema with format checks. Package, citation, README, licensing example and changelog agree at 0.3.0; David Gorman's upstream author details and MIT selection are preserved.
- Repository Markdown link checks cover **34 files and 227 relative links/heading anchors**, with no failures. Current diff whitespace checks pass. A scan of 96 current text/source files found no withheld-project names or account references; this remains separate from any future history review or visibility change.
- **Limits:** Claude Code is not installed in this environment. No live Claude Code audit, Claude.ai/Cowork upload or end-to-end run in another AI client is claimed. Manual portability requires the complete skill resources and tools needed for the requested stage. A missing browser or PDF capability leaves the corresponding verification/output unfinished. The repository remains private; no target application or website was deployed.

## Version 0.2.1 license and beginner handoff - December 1, 2026

- The owner explicitly selected MIT for the whole repository. The root license and installable skill copy are identical, and package/citation/README/changelog versions agree at 0.2.1. Authorship uses the repository owner's identifier, ThoseGormans; no individual biography, DOI or ORCID was invented.
- `CITATION.cff` passes the official Citation File Format 1.2.0 JSON Schema with format checks. Its license is MIT. Validation dependencies and the downloaded schema remain task-local and ignored; no runtime dependency was added.
- **72/72 Node tests pass**, including actual installer preservation of the complete license notice and matching package/citation metadata. Current diff whitespace checks pass. The earlier Python/PDF/browser evidence below retains its original scope; the existing sample PDFs and application styles were not changed by this update.
- The beginner guide provides a short Stage 1 prompt, optional expanded brief, the requested clearly marked Cedar Studio placeholder address, safe browser sign-in handoff, approved secret references without values, PDF decision checklists and generated handoffs through all four stages. It does not grant vault access or assume a tool can safely retrieve credentials.
- README navigation and the documentation index link the guide. The license review cites Unslop's own files, Creative Commons, GitHub and Microsoft primary documentation; no upstream skill code or examples were imported. Repository visibility remains private, with no target-application changes or deployment.
- A separate read-only review checked six documentation files and 77 relative file/fragment links with no failures, confirmed the license/citation distinction and safe credential wording, and found no private-project content in the reviewed text.

## Version 0.2.0 private release - December 1, 2026

- **71/71 Node tests pass.** New checks cover the loopback documentation server's allowed paths, encoded traversal, mutation refusal and response policy; stage/fictional-release boundaries; byte-identical before/after content and icons; the selected CSS hash; and preserving a reviewed audit ledger when rebuilding the example.
- **27 Python checks pass; one is skipped** because Windows file symlinks were unavailable. The Codex skill-creator validator passes. No runtime npm dependency was added; optional documentation build dependencies are pinned in `tools/requirements-docs.txt`.
- Five fictional templates were rendered in Edge/Chromium at 1280 x 900 and 390 x 844 CSS pixels, before and after: **20 primary captures**, supplemental lower-page captures and **20 settled footer checks**. Ten paired views preserve all recorded main text and SVG artwork. No aligned view has page-level horizontal overflow; wide tables retain their named contained-scroll variant.
- All 15 seeded findings have exact before/after rendered object bindings. Modal opening, Escape cancellation, focus restoration and local-only settings feedback were inspected. This is a scoped static-example verification, not a real-application crawl or exhaustive accessibility, Safari, physical touch-device, provider or backend test.
- Four owner PDFs total **17 pages**, all rendered and visually inspected. They embed fonts/images, with no detected out-of-page text, footer overlap or missing media. The lead inspected the overall contact sheet and detailed annotation/table pages; the document worker inspected every page. [PDF quality and hashes](docs/examples/cedar-studio/PDF-QUALITY.json) record the exact artifacts.
- An independent documentation review checked **296 relative file/fragment links** with no failures before the final quality-record link was added. Current-tree privacy review found no private application names, captures, design assets or account details. Old project-specific guidance/examples and obsolete generated reports were removed; the neutral synthetic helper-test fixture remains.
- The repository remains **private** by the owner's explicit instruction. Git history was not rewritten. A later public release requires its own history/privacy review. The fictional release PDF says **Simulated - not deployed**; no example website, private application or production environment was released by this package publication.

The local fictional demo server may remain open for review; it binds only to loopback and serves only the demo/documentation trees. Publishing the package does not overwrite an existing installed skill or modify the private application's queued changes.

## Four-stage reusable guidance cleanup - December 1, 2026

- The installable instructions now separate style definition, every-page audit, authorized local implementation and separately authorized release. Each stage requires a human PDF and next Codex prompt. New guidance covers brand/theme usage, table variants, shared headers/footers and measured symmetry while distinguishing format-only scope from approved component alignment.
- The guidance-only validation passed **68/68 Node tests**, checked 16 Markdown/YAML files with no broken relative file links, and passed scoped whitespace checks. No script or schema was changed by this guidance revision; layout/table/frame/symmetry findings use the supported `other` kind with explicit rule IDs.
- Project-specific access/release routing and its obsolete example configuration were removed from the current package. Historical pilot names below are genericized; this cleanup does not erase prior Git history. The repository remains private under the owner's current instruction. A later visibility change needs its own scope/history review.
- The fictional demonstration, new PDFs, browser captures and complete publication check are validated separately when produced; the guidance checks above do not attest to those outputs or to the withheld real application.

## Historical validation and development checkpoints

The entries below retain their original results and scope. Earlier three-stage, open-browser, unpublished or not-yet-released statements describe those historical checkpoints; they do not override the current four-stage contract or establish today's demo/release result. Private-application evidence stays with that application's documentation and is not reproduced here.

## Complete-work check-in validation — November 30, 2026

- Fresh validation of the complete queued package passed all 68 Node tests and 27 of 28 Python checks. The remaining Python file-symlink containment check was skipped because this Windows environment could not create file symlinks; no check failed.
- The Python suite exercised all four PDF helpers with the installed optional PDF dependencies. These synthetic helper tests do not establish application coverage, a rendered website match or David's acceptance of a proposed style.
- Generated Python bytecode and cache directories are now ignored and preserved locally. They are excluded from check-in alongside existing ignored local runs, credentials/session material and generated reports.
- A text scan found no real account credential, private key, token or personal machine path in the publishable package. The README's `C:/Users/YOUR_USER/` installation example is a generic placeholder. No GitHub Actions workflow or deployment integration is included.

## Initial review and full-page audit handoff — November 30, 2026

- Part 1 now explicitly produces the user style PDF and a site-filled `CODEX-AUDIT-PROMPT.md`; Part 2 freezes that reference and produces the page audit PDF, structured ledger, affected-page documents and a Codex planning handoff.
- The complete package passes 68 Node tests and 28 Python checks (one optional skip). The skill-creator validator passes. Independent review verified prepared-versus-executed coverage guards, reviewed evidence requirements, safe quoted handoff data and local evidence containment.
- The private-pilot launch package was a prepared run brief: 26 source-family seeds, 52 planned viewport checks and zero newly inspected runtime pages. Its eight PDF pages were inspected; these were process/package checks, not a completed live application audit.

## Initial review and full page-audit process

- The workflow now documents initial application reconnaissance, role/stylesheet definition, controlled renderer comparisons and per-rule owner acceptance before a frozen version is used for the page audit.
- Part 2 routes to the page-audit contract and launch template. Its coverage ledger reconciles discovery sources with complete in-scope route/page-family/role/state dispositions, full scroll/object inspection and explicit dynamic-record or inaccessible-state limits. Earlier page caps and truncated DOM samples cannot silently establish completeness.
- Presentation checks distinguish text/heading conformance, button action recognition, link recognition/navigation purpose, semantic context, keyboard/focus/contrast and readable fit. Tags, correct font size and zero document overflow do not alone establish a passing control/page.
- Required outputs are the user's `PAGE-AUDIT.pdf`, `AFFECTED-PAGES.md`/HTML, `page-audit.json` and `CODEX-HANDOFF.md`. A prepared run package remains **Prepared, not executed**; that documentation revision established no new private-application audit result, application change or release authority. Helper/test and rendered PDF checks are recorded separately from actual application coverage.
- Final documentation checks passed: the skill-creator validator, `git diff --check`, and 61 local file/heading links across 13 entry/reference/template/document files. All producer files resolve; no pending link targets remain.
- All 17 new page-audit Node tests passed in an independent review. They cover truthful prepared-versus-executed status, complete coverage gates, source-family/runtime distinction, finding/check/rule references, source-only and exception provenance, recommendation approval separation, privacy/path guards, HTML/Markdown escaping, output preservation and local evidence containment.
- Independent synthetic probes also reject an in-progress record mislabeled as a run brief and a confirmed finding attached to an uninspected check. The Codex handoff quotes all supplied context in escaped JSON marked as data, preventing record newlines or backticks from injecting Markdown headings/fences into its instruction scaffold. The three identified gaps were corrected and retested.
- The PDF entry point reuses the Node validator, escapes record text and resolves local images within the record folder. A generated PDF still requires its own render/all-page inspection; helper validation cannot establish real application inspection, full coverage, accepted presentation or permission to implement.

## Semantic typography and body-size contract

- The skill now requires site-chosen H1/H2/H3/body tokens and context-based usage checks. All ordinary table/chart/form/help/status/date/navigation/secondary/body text and button labels share one body-size token. Label/header weight differences and named, reviewed value/KPI exceptions are recorded explicitly; no smaller-text exception is implied by a tag or component family.
- The local object conformance table separates observed DOM tag/role/size from expected role/size and recommends an existing selector/class, using Correct, Adjust or Context unverified. A Correct result against a Proposed scale is not owner acceptance. Table/chart category callouts must make equal ordinary-body usage visible.
- This is an instruction/documentation revision. It adds no DOM retagging, source changes, new schema/helper enforcement or whole-site audit claim; the existing copy/icon/fill/layout preservation contract and three-stage boundary still apply. Site-specific numeric choices and candidate.4 rendering/verification remain in the site's packet rather than generic branding rules.
- Revision checks passed: 40 local file/heading links, the skill-creator validator and `git diff --check`. No application/browser suite was rerun for this documentation-only change.

## CSS format-preservation contract — November 30, 2026

- Final reusable-package checks: 51 Node tests passed; 25 Python checks ran successfully (one optional check skipped); the skill-creator validator passed. Site-specific PDF/browser preservation evidence stays with that application's reviewed packet.
- The default existing-page review now uses an explicit selector/state/property allowlist for font family/size/weight, text color and scoped action-control colors. Markup/component composition, exact copy/fixture values, icons/assets, meaningful fills, spacing, geometry and order remain locked; broader ideas and verified typos are separately reported Recommendations.
- The actual source renderer/styles are the baseline. Original inline/presentation attributes, SVG paths/classes/colors and stylesheet order are retained, with one small shared external override. Same-fixture/state checks compare exact static/table values, structure/assets/icons/backgrounds, inherited `currentColor` effects and locked versus allowed computed properties. Existing generic report helpers do not perform all these application-preservation checks automatically.
- Button catalog specimens are cropped actual buttons only, without application headers, footers or form shells. The document/PDF title is CSS Format Review; Recommendations stay separate and unapproved. Named plugin guidance is optional advice with availability/consultation recorded, not an install, upload, native conversion or external-agent claim.
- The atlas helper's 12 Python tests pass, including `presentation: "specimens-only"`, which emits actual crops/details for every callout without a full app/reference-context page; invalid presentation values are rejected and the default annotated mode remains compatible. This does not automate the renderer/content-preservation checks or establish acceptance of a site's proposed formatting.
- Parts 1, 2 and 3 remain separate. This documentation change performs no live audit, application edit, branch operation or release. Earlier validation entries below are historical and do not override the narrowed format-preservation contract.

## Annotated visual-guide correction — November 30, 2026

- Part 1 now requires an annotated visual brand guide led by rendered application-derived pages, verified role callouts and enlarged contextual specimens. The complete readable CSS/property catalog supports the guide; it is not the main presentation.
- The instructions require sheet/panel status and provenance, coverage limits, DOM-to-screenshot coordinate validation and a distinction between computed browser values, declared proposals and PDF typography. Screenshot CSS viewports and PDF page sizes are recorded separately; normal readable PDF pages are supported for offline iPhone viewing.
- The separate affected-page audit and implementation/impact plan remain Parts 2 and 3. This documentation correction makes no claim of a new live audit, browser match or owner approval.
- Local file/heading links in the five revised documents were checked, the skill-creator validator passed and `git diff --check` was clean.
- The annotated-atlas helper's ten Python functional tests pass. They cover CSS/raster/PDF coordinate mapping, cropped origins and partial targets, embedded images and supplied values/source CSS, long-content retention, optional references, inline-note layout, native PDF point labels, format selection, credential/path guards and refusal to overwrite. Run `python -m unittest discover -s tests -p visual_atlas_test.py` with ReportLab, Pillow and test-only pypdf.
- The helper author rendered and inspected a fresh five-page synthetic PDF after moving notes into annotated-page headers; no clipping, overlap or missing-image issue remained. Synthetic helper checks do not establish a live website match or approval of a site's proposed style.
- Helper test results are recorded separately from site-specific visual inspection. A generated PDF still needs every page rendered and inspected against its local captures and callout targets.

## Three-stage workflow revision — November 30, 2026

- The skill separates the positive style standard/shared stylesheet/examples, page-based adjustment audit, and implementation/impact plan. Completing a stage does not implicitly start later work.
- All 51 Node tests pass. The skill-creator validator accepts the revised package.
- The optional style-standard PDF helper passed five tests; one Windows file-symlink test was skipped because symlink creation was unavailable. Checks cover full values, local paths, credential fields, fonts/images, page bounds, consecutive reference/proposal pages, rule links and refusal to overwrite. Run `python tests/style_standard_pdf_test.py` with its documented optional dependencies.
- The local private-pilot trial produced a separate proposed style standard, one shared CSS file and four application-derived examples. Its browser measurements, completed-PDF inspection and acceptance status belong in the target project's documentation, not in this generic skill. At that checkpoint the trial changed no application source and made no native Safari or owner-acceptance claim.

## Object-catalog revision — November 30, 2026

- 51 Node tests pass, including catalog cross-references, unknown/source-only coverage, role approval provenance, Markdown/HTML injection handling, exact per-page values, new-audit checklists, complete five-file rendering, actual preview style/state bindings and refusal paths.
- The optional PDF helper has Python tests for complete values/delta inheritance, evidence-path containment, credentials, embedded fonts, consecutive comparison pages, page bounds and overwrite refusal. Run with Python containing reportlab, Pillow and the test-only pypdf dependency: `python tests/catalog_pdf_test.py`.
- The skill-creator validator accepts the updated package.
- Seven optional Python PDF tests pass. A complete real-data preservation check found every object, variant, state/style value and finding present; the PDF has clickable object-index links and bookmarks.
- An independent offline forward trial produced a separate site's rulebook and identified generic fixture-label, preview binding, Markdown state/decision and compact-matrix gaps. Those were corrected and rechecked without importing private application branding into the generic skill. That fixture had no live captures/browser evidence and claims no application match.
- Real application evidence and its requested color/button standards remain in that application's local documentation, outside this reusable repository. The trial did not establish reusable branding or authorize source changes.
- Local application-derived usage specimens were rendered at 390 × 844 CSS pixels. Full current report/PDF verification is recorded in the site's review checkpoint; native iPhone/Safari and human acceptance remain separate.

The earlier release validation below is retained as history. Its browser-access limitation describes that initial attempt, not a permanent tool limit.

## Initial package validation

Release: 0.1.0. The validation uses synthetic records and temporary local directories.

## Completed checks

- All 27 automated tests pass in the initial package.
- The skill-creator validator accepts the skill frontmatter and structure.
- Node's test runner checks record validation, scoped URLs, cross-references, approval provenance, application prerequisites, and refusal to overwrite records.
- Report tests check HTML/Markdown escaping, safe evidence paths, typed CSS values, deterministic output, truthful status labels, requested coverage gaps, component proposal bindings, evidence retention, and refusal to overwrite reports.
- DOM sampler tests check that text, labels, input values, cookies, and browser storage do not leak into the collected structure, and that truncated sampling is explicit.
- Installation tests copy the self-contained package into a temporary directory, confirm dry runs write nothing, and reject existing destinations.
- Documented initialization, validation, report generation, installer help, and installer dry-run commands were exercised locally.
- An independent agent used the skill and synthetic inventory to generate the standard review documents. The application readiness guard correctly rejected the unapproved fixture. Its preview/report findings were fed back into the renderer before publication.

Run the automated checks from the repository root with `node --test`.

## Rendered verification remains open

The Markdown and HTML outputs were generated and checked structurally. The connected browser could not reach the local preview server, and direct local-file navigation was unavailable under its URL restrictions. Desktop, tablet, mobile, focus, and print appearance therefore remain unverified in a rendered browser.

No approved private-application reference or actual private-application implementation was inspected in that package validation. It claimed no visual match or human design acceptance. A later application trial must inspect the supplied or latest approved reference and actual rendered output together, fix observable mismatches and obtain the owner's final visual and usability acceptance.

## Publication boundary

Publishing this package does not install it into a user's Codex environment or into a target application. Account access, live audit, application source changes and release remain separate authorized operations. Generated run artifacts and temporary test evidence stay in ignored local folders; only the reusable package, documentation, synthetic examples and tests are published within the repository's authorized visibility.


## November 30 implementation-review guidance refinement

The apply/workflow references were updated to require exact assigned-role checks, text-leaf inspection, portal/dialog and navigation-entry coverage, and loading versus populated-state distinctions. Read-only fixture guidance distinguishes reviewed read operations from business submissions without weakening authorization. These were documentation corrections based on the local private-application trial.

The Codex skill validator passed for both the source package and the existing local installation. The two affected installed guidance files were verified, backed up and synchronized; all other installed files and invocation policy were preserved. At that checkpoint the package remained unpublished pending an explicit check-in or release instruction.

## December 1 complete-work check-in

David requested installation and check-in of all queued work. The canonical 35-file skill was installed using the Codex skill installer at the reviewed source commit; every installed file is byte-identical to its Git blob. The complete older local installation was preserved privately outside this repository. No target-application rules or runtime behavior were modified by installation.

Fresh local verification: 79/79 Node tests pass, including the publication regeneration check, and 17/17 focused Python security tests pass. Generated demonstration files were restored to their exact original bytes after verifying that test regeneration changed line endings only. Gitleaks found no matches in the complete tracked and nonignored untracked text snapshot. Existing media and rendered-document evidence retains the scope described above; this check-in does not claim a new human listening or native-browser review.

The complete change set includes security workflows and helpers, installation instructions, social images, the video source project, narration assets, both delivery videos and captions. Ignored private tooling, credentials/state, local dependencies, caches and the uncompressed intermediate music WAV are excluded. Protected-main publication requires a pull request; new-branch and merge authorization must be explicit. Automatic Dependabot branch authorization remains separately pending until David answers. No new version tag, release asset replacement or deployment is implied by this check-in.
