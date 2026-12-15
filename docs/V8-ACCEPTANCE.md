# V8 acceptance matrix and final regression summary

Decision scope after 24757cf. See [owner decision and registers](V8-CLOSURE-ASSESSMENT.md) and [validation history](../VALIDATION.md). The approved plan and designs authorize implementation. David granted scoped functional acceptance at f7321f0.

## What the percentages mean

The frozen [A–O expectations](../examples/verify-v8/EXPECTATIONS.md) define 15 local exercises. All 15 have supporting local evidence (100% of functional exercises). Counting those and the four performance/reliability checks equally gives 16/19 (84.2%) with the last complete lookup result. This reporting convention measures the selected independent checks only. There is no approved product-wide weighting. Current platform evidence covers 10/31 (32.26%). All three shared tasks remain incomplete. Neither the 21 missing checks nor the nine fixture findings are a count of confirmed software bugs.

## Requirements and evidence

| Specification | Local result and boundary |
| --- | --- |
| 01–02 scope, design and planning | ✅ Completed and verified for implementation authorization. David authorized functional closure. |
| 03 shared design | ✅ Completed and verified for nine mappings, shared rules, platform variations and stable task identities in the fictional fixture. |
| 04 impact and review | ✅ Completed and verified with guidance, scoped impact, invalidation, recovery, recurrence and unchanged review controls. No cross-platform edit authority inferred. |
| 05 evidence | ✅ Completed and verified for web collection, provenance checks, import, native handoffs and offline export checks. 🟠 Authorized deferral for native runtime proof. |
| 06 comparisons | ✅ Completed and verified for local comparison and withholding incomplete claims. 🟠 Authorized deferral for genuine matched mobile outcomes. |
| 07 decisions | ✅ Completed and verified for decision scope, history, expiry, withdrawal and rechecks. No new reference approved by automation. |
| 08 dashboard | ✅ Completed and verified for calculation and browser interaction below. David accepted desktop and mobile visuals and usability. |
| 09 exercises | ✅ Completed and verified in the local scopes below. 🟠 Authorized deferral of mobile execution. |
| 10 regression and handoff | ✅ Completed and verified for the scoped checks below. See [performance](V8-PERFORMANCE.md) for retained failures and separate timings. 🟠 Performance targets carried forward. |

| Local exercise | Evidence boundary |
| --- | --- |
| A, B, C | Required fields and retained draft, duplicate save and adverse outcomes, offline restart and synchronization with fictional service. Web only. |
| D, E | Nine IDs, five per page, boundary counts, ordering, filtering, refresh and Back. Native equivalence requires device evidence. |
| F, G | Metadata wrapping and preserving the record on cancel. Web rendering only. |
| H, I | Two affected consumers and isolation of approved variation in controlled comparisons. |
| J, K | Missing Android and wrong-build iOS controls withhold credit without rewriting valid history. Synthetic inputs only. |
| L, M | Malformed, altered or interrupted imports, expired and withdrawn decisions. Negative controls only. |
| N, O | Disabled compatibility, restoration and repeat review. Retain legacy checks and [storage guarantees](V8-REPORT-STORAGE.md). |

## Dashboard reconciliation

Five real Chromium 151 web profiles, 15 views, independent web check, keyboard and wrapping checks. A disposable project ran guidance, absolute-path import, review and both handoffs with watcher off. Relative input outside the allowed scope was refused. Initial restricted setup needed a normal user process. No new trust. Desktop 1280 × 900, phones 390 × 844 and 320 × 710 plus landscape passed browser checks. The reconstructed illustration uses sample counts. The implementation adds navigation, export, evidence status and task detail. The three web entries lack matched approved comparison references. No reference was silently created.

| Metric | Verified result |
| --- | --- |
| K01–03 | 9/9 mappings, 10/31 evidence, 0/3 complete. Save request, Find documents and Cancel removal remain unverified. |
| K04–06 | Controlled audit only. 12/12 seeds detected, 0/1 false variation reports, 2/2 impacts with no unrelated consumer. |
| K07–08 | Controlled audit only. Zero integrity incidents across five profiles and four decision probes respectively. Keep unavailable values unknown in ordinary reports. |
| K09–10 | 9/9 traceable findings. One local comparison took 455.152 ms. No lookup or editor timing inferred. |

Local evidence under evidence/ includes closureWeb7c, access7c.log, dashboard7c/dashboard-summary.v3.json and v8/dashboard/closure7c/browser-validation.json with labeled pairs. Keep reports and assets outside source control.

## Final regression summary

* Node 139/139 including six dashboard checks. Windows Python discovery ran 605 tests in 548.541 seconds with 597 passes, seven errors and one skip. The driver work was finalized during this run. This was not a clean single run of the final revision.
* Five temporary Git fixtures lacked a required inherited empty configuration value. Three passed with the state tests. The two others still failed in the first rerun. Explicit child environment transmission fixed Git startup. Restricted Node setup failed once, then both passed under the ordinary account. No persistent configuration change.
* Correction restart initially returned no lookup after recovery. The unchanged assertion passed in the focused rerun. Source changed during discovery, so the initial cause is unproven. Keep this observation visible and repeat on a stable checkout if it recurs.
* Focused logs target7c.log (45/47), targetExtra7c.log (48/48), git7c.log (1/2), gitUser7c.log (2/2) and python7c.log give 603 distinct Windows passes across attempts. File-link creation failed with Windows 1314 and the PDF link case skipped. Linux passed both as part of 36/36 with two controls in linuxCapture7cb. This does not grant Windows link privileges.
* See [driver tests](../VALIDATION.md) for independent protocol review and nine live captures. Existing hook tests cover observation, interruption and completion. No new live editor benchmark, native device run or complete sustained workload pass.

## Findings review

| Severity and component | Evidence, disposition and action |
| --- | --- |
| High potential, existing verify_capture.py | A contradictory or incomplete success response could allow work to proceed or cleanup to be credited without reliable confirmation. Fixed in 24757cf with bounded complete reads, strict parsing and command-specific checks. 27 capture tests, 36 independent wire probes and nine live captures passed. No evidence this caused the historical stalls. |
| Medium, existing Chromium lifecycle | Open. Navigation cancellation and incomplete shutdown can interrupt an ordinary review. Keep failed evidence and uncertain capacity isolated. See the [defects register](V8-CLOSURE-ASSESSMENT.md). |
| Needs validation, correction restart | One missing lookup, successful focused recheck. No false verified receipt observed. Reproduce before assigning cause. |

Fresh disposable checks in closureScan7c covered working content and 140 commits with Gitleaks, ClamAV snapshot and changed files, Python CodeQL 127/127 and Actions 2/2 with no new alerts. The two final Python files were reconciled to scanned bytes. The unchanged JS/TS baseline retains six previously reviewed constrained dashboard and test alerts. Prior pip-audit covered ten documentation and four direct audio pins with no known vulnerabilities reported. Unpinned transitives are outside this evidence. No new JS or dependency scan claimed. Local staged secret and path checks supplement the pre-documentation scans. No confirmed critical security or evidence integrity defect remains in the reviewed scope.

A further stable-code check on 24757cf repeated the original correction restart test three times. All three passed (restart7c.log). The first failure remains recorded.
