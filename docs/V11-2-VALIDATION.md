# V11.2 shared styles and CSS cleanup

**Built. Testing remains open for native Codex delivery.** The Windows and browser checks passed.
David retains visual and usability acceptance. No merge, QA deployment or production deployment occurred.

[12 Chrome comparisons](v11-2/chrome-158/README.md) · [Platform results](v11-2/verification.json) · [Owner workflow](../skills/web-style-system/references/central-styles.md) · [Style Health](V11-2-KPI.md)

## December 17, 2026 continuation on develop

Work resumed at [1271311](https://github.com/ThoseGormans/web-style-system/commit/1271311a544e34085c18c74a474bded89e0d0ed6).
[4c1675b](https://github.com/ThoseGormans/web-style-system/commit/4c1675b8069d30affb41426eeb022669d87151a6) corrected the CSS journal update.
[200c1b5](https://github.com/ThoseGormans/web-style-system/commit/200c1b5d7de1e0b4bbe09d8a38d06a3cdd73b60d) corrected the browser samples.
[bc753c0](https://github.com/ThoseGormans/web-style-system/commit/bc753c0d0725df69aa84f8d741f50565325073bc) removed the approved temporary workflow.
The workflow used standard runners with read-only repository access. It used no application credentials.
The tests used disposable data. All previous approvals remain unchanged.

| Regression suite | Passed | Failed | Skipped on that host |
| --- | ---: | ---: | ---: |
| Linux, Python 3.12.16, 94 modules | 930 | 0 | 5 |
| Linux, Node 24.24.0 | 162 | 0 | 0 |
| [Windows Server 2025, file replacement](https://github.com/ThoseGormans/web-style-system/actions/runs/50086524760/job/154420986217) | 4 | 0 | 0 |
| [Windows Server 2025, Chrome 151](https://github.com/ThoseGormans/web-style-system/actions/runs/50087876536/job/154425822013) | 1 | 0 | 0 |
| **Distinct regression tests across hosts** | **1,097** | **0** | **0 remaining** |

The 3 Python groups ran 339, 309 and 287 tests. Windows covered exactly the 5 Linux skips.
The total excludes extra live trials, native editor turns and human review.
An initial isolated Node run lacked the tracked citation file.
Restoring the exact repository copy fixed that test environment. The affected check and full suite passed.
A clean installation matched the package. All 77 installed Python scripts compiled.

### Windows file handling

An open reader could make a verified CSS change revert when the tool saved the journal.
The [writer](../skills/web-style-system/scripts/style_transaction.py) now retries the journal replacement once after 10 ms.
It limits the retry to Windows errors 5 and 32 on the expected journal after the CSS swap.
It checks the journal, grant, binding and file identities again.
It never repeats the edit or browser verification.
A changed journal requires recovery. A persistent replacement error triggers restoration when safe.

The [batch tests](../tests/style_transaction_test.py) cover transient locks, persistent locks, unrelated errors and concurrent edits.
A real open handle exercised the batch journal on Windows.
The [existing tests](../tests/correction_transaction_test.py) covered the head, journal and stage files there.
The runner passed all 4 tests without skips.

### Current Chrome and inherited controls

[Chrome 158.0.8127.88](https://github.com/ThoseGormans/web-style-system/actions/runs/50087876536/job/154425821053) rendered Orders and Returns at 320 × 710, 768 × 1024 and 1280 × 800 CSS pixels.
The browser and driver versions matched. Each case used the same guest, theme, scale and scroll position.

| Browser result | Duplicate removal | Shared color |
| --- | ---: | ---: |
| Verified page and viewport combinations | 6 of 6 | 6 of 6 |
| CSS bytes before and after | 423 → 411 | 411 → 411 |
| Identical views | 6 | 0 |
| Approved changed pixels | 0 | 32,253 |
| Unexpected pixels | 0 | 0 |
| Layout shifts | 0 | 0 |
| Detected activation or accessibility regressions | 0 | 0 |

All 12 [image hashes](v11-2/chrome-158/trial.json) and pixel masks matched independent checks.
The shared token changed only the primary backgrounds. The approval and Cancel measurements stayed unchanged.

![Chrome 158 comparison of the primary color on Orders](v11-2/chrome-158/shared-orders-320.png)

The [initial browser job](https://github.com/ThoseGormans/web-style-system/actions/runs/50086524760/job/154420987273) passed the separate single-button correction before the other samples stopped.
That case restored padding from 2px to 18px. The corrected image matched the reference exactly.
The test supplied synthetic editor events. It provides browser evidence only.

[Measurements](https://github.com/ThoseGormans/web-style-system/actions/runs/50086945218/job/154422495281) showed 14px and 15.390625px of clearance around a label.
The 320 × 710 sample also overflowed. The document measured 305 × 799.
The samples now use a unitless line height of 1.375. It scales from 22px to 44px with enlarged text.
The button recheck also reduces outer spacing. The original sample, target sizes, tolerances and expected defects remain intact.
At 320px, 393px and 768px, each set matched 12 valid cases and detected all 8 deliberate defects.
All 60 outcomes met expectations.

The first compatibility attempt stopped at archive validation.
Reading both checksum headers verified both archives. The [Linux driver](https://github.com/ThoseGormans/web-style-system/actions/runs/50086945218/job/154422494515) then rejected startup.
Chrome for Testing 151.0.7922.138 and its matching driver passed on Windows.
Required fields, focus, page size, navigation and refresh worked across 5 preference states.

### Live rollback and Style Health

The [negative trial](https://github.com/ThoseGormans/web-style-system/actions/runs/50088719900/job/154428815541) served an unapproved Cancel color only during final verification of Returns at 1280px.
Chrome detected the computed style and preview image mismatch.
The comparator classified all 5,852 changed pixels in that view as unexpected.
The count includes the planned primary color because the complete image differed.
The transaction restored the original CSS bytes. A fresh browser check confirmed restoration across all 6 conditions.
The protected files stayed unchanged. The dashboard recorded 1 rollback.

A separate incomplete inventory exercised the dashboard at 320px, 768px and 1500px.
All 3 widths displayed 56 measurements in 4 sections without horizontal overflow.
The test opened the duplicate record and checked its source, consumers and prior value.
Refreshing preserved 2 observations. A source change hid the stale totals.
See the [results and image hashes](v11-2/chrome-158/dashboard-rollback.json), [phone view](v11-2/chrome-158/dashboard-320.png) and [desktop view](v11-2/chrome-158/dashboard-1500.png).

### Native Codex delivery remains unverified

The [native preflight](v11-2/verification.json) used Codex CLI 0.172.0-alpha.2 and a fresh, isolated installation.
The local training page returned HTTP 200. The preference was enabled. The watcher stayed inactive.
Setup registered the exact PostToolUse, Stop and Interrupt commands.
The disposable profile required project trust. No trust setting changed.
An independent empty workspace-write thread could not start because the sandbox helper lacked `NETLINK_ROUTE`.
The local ChromeDriver was unavailable. The hosted browser tests ran on separate machines.

Preflight returned exit 2. The host produced 0 native edits and 0 of 3 required receipts.
The test removed its adapter and verified all 11 fixture files.
No browser check, simulated event or earlier editor result supplies these receipts.

Resume only the [native editor trial](../examples/verify-v2/README.md#prove-native-codex-execution-separately) on a compatible, authorized host.
Use a disposable project with trusted hooks, a working sandbox and matching local Chrome and ChromeDriver.
Keep the watcher off. Record the 16px reference first.

| Separate editor turn | Required fresh result for Orders, Returns and Shipments |
| --- | --- |
| Set the shared heading to 14px | 3 adjustments |
| Restore 16px | 3 matches |
| Stop the driver and set 15px | 3 unverified checks and an incomplete result |

Confirm 1 automatic receipt per turn, the edited source, unchanged approvals and exclusion of About.
Preserve the existing approvals. Record David’s visual and usability decision separately.

## Earlier checkpoint on December 17, 2026

The following historical results cover [d73acb7](https://github.com/ThoseGormans/web-style-system/commit/d73acb76dc178493d1a5435d9bcaf27a8a3c757a) before the continuation.
The [9 earlier comparisons](v11-2/comparison/README.md) used a different fixture and browser.
The current browser results above supersede the earlier platform gaps.

| Suite | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Python 3.12.16 | 924 | 0 | 4 |
| Node 24.24.0 | 162 | 0 | 0 |
| Total | **1,086** | **0** | **4** |

The final Python run covered 94 test modules in 3 groups.
The groups ran 332, 309 and 287 tests. The second group included all 4 skips.
No test required weaker assertions.

3 tests require Windows file replacement semantics. The inherited control test requires a dedicated Chromium 151 driver.
The separate V11.2 live trial stopped before navigation because this environment lacks a working Chromium executable.
It has no passing browser result in this count.

The demo rebuild matched all 10 existing pages and related files.
The isolated installation matched the package. All installed Python scripts compiled.
Initial discovery found 13 sources and 753 declarations.

Discovery reported 4 gaps in the demo. These covered a complex selector, a withheld value and 2 unsupported at-rules.
The tool proposed no automatic edits from this review.

## Earlier disposable trials

| Measurement | Before cleanup | After cleanup | After the shared color change |
| --- | ---: | ---: | ---: |
| CSS files | 1 | 1 | 1 |
| CSS declarations | 21 | 20 | 20 |
| Exact duplicates | 1 | 0 | 0 |
| CSS bytes | 448 | 436 | 436 |
| Gzip bytes | 288 | 284 | 290 |
| Verified saved conditions | — | 3 of 3 | 3 of 3 |
| Identical views | — | 3 of 3 | 0 of 3 |
| Intended pixel differences | — | 0 | 17,207 |
| Unexpected pixel differences | — | 0 | 0 |
| Layout changes | — | 0 | 0 |
| Detected accessibility or activation regressions | — | 0 | 0 |

Cleanup saved 12 bytes, or 2.68%. The new color changed the compressed size.
The 3 recorded conditions covered Orders at 320px and 1280px and Returns at 768px.
This is half of the planned 6 page and viewport combinations.

A separate negative trial changed Cancel without approval. Every case failed the image comparison.
The gate counted all 18,103 changed pixels as unexpected because the approved preview hashes differed.
The transaction restored the exact CSS bytes. A replay confirmed the restored appearance.

The original trial used Qt WebEngine with embedded Chromium 83. The subsequent workflow replay reused those image and DOM observations.
The replay checked CSS bytes, rollback, approval hashes, dashboard counters and 1 permitted recurrence.
It bypassed live capture. Separate simulated driver tests checked local HTTP responses and current approval enforcement.

### Shared token change

![Orders shows a new primary background and unchanged Cancel button](v11-2/comparison/token-320.png)

### Rejected change

![A second highlight identifies the unintended Cancel color](v11-2/comparison/regression-320.png)

### Style Health

This earlier dashboard example shows a separate partial inventory.
It predates the final history, timing and source count corrections.
The tests checked the updated counters and dashboard data. The Chrome 158 checks above cover the updated dashboard.

![Earlier local Style Health view with incomplete coverage](v11-2/dashboard.png)

## Defects and their checks

| Area | Defect or risk | Verified response |
| --- | --- | --- |
| Discovery | Quoted URLs, nonstandard spaces, runtime changes and missing tokens could hide dependencies | [Scanner tests](../tests/style_scan_test.py) preserve ambiguity and identify unresolved inputs. |
| CSS conflicts | Browser color normalization and missing page evidence could distort the winning declaration | [Cascade tests](../tests/style_cascade.test.mjs) check normalized values, priority, source order and uncertainty. |
| Scoped approvals | A rule could reach the wrong state or lose its tolerance | [Workflow tests](../tests/style_workflow_test.py) check exceptions, route, state and consumer coverage. |
| Permissions | Local permission could reach a shared entry | [Onboarding tests](../tests/style_onboarding_test.py) restrict writes to the selected source and token. |
| Existing design | A preview could ignore an approved 48px minimum | [Capture tests](../tests/style_live_test.py) reject missing, ambiguous, clipped or conflicting measurements. |
| Preservation | Missing pages or changed evidence could receive credit | [Preservation tests](../tests/style_preserve_test.py) reject stale captures, changed images and unauthorized differences. |
| Transactions | Interrupted writes or concurrent edits could lose work | [Transaction tests](../tests/style_transaction_test.py) cover recovery, conflicts and safe restoration. |
| Continuous checks | A missing browser or unauthorized recurrence could imply success | [Authority tests](../tests/style_authority_test.py) check simulated hook delivery and limits. |
| Dashboard | Damaged history and conflicting counts could inflate coverage | [Python](../tests/style_health_test.py) and [Node](../tests/style_health.test.mjs) check history, timing and reported totals. |

4 saved conflict probes selected the expected winners for type, class, ID and important declarations.
The resolver recorded 3 deviations and 0 unresolved winners. This sample cannot prove universal conflict detection.
Unresolved layers, unsupported selectors, runtime dependencies and unverified routes remain review items.

## Local performance

5 paired source scans covered 100 fictional pages using 1 shared sheet with 301 declarations.
The median full scan took 45.35 ms. The median cached scan took 26.44 ms.
Every pair returned identical results with 100 duplicate candidates and 0 discovery gaps.

The measurement covers local source analysis. It excludes browsers, editor delivery and rendering.
The scanner made 0 AI calls. This measurement cannot establish total assistant token savings.

## Scope and security

The system binds 1 entry and its modules per application. It preserves the original design record and archives previous bindings.
It requires exact edit IDs, source versions, preview evidence and scope-specific grants.
It does not infer authenticated identity from an owner alias.

Supported writes cover selected duplicate declarations, shared token changes and explicit token reuse or creation.
Dynamic applications, complex components, governed exceptions and uncertain unused CSS remain review-only.
The test results do not establish 100% discovery, compliance or rollback coverage for every application.

The changed-line secret scans reported 0 matches. The earlier 9 comparison PNGs contained no extra metadata.
All 14 new PNGs also passed metadata and SHA-256 checks.
This run provides no new Gitleaks, ClamAV or CodeQL result.
GitHub-managed CodeQL excludes fork pull requests.

During the earlier checkpoint, automatic approval review rejected a rendering attempt because Slicer tried to download a file.
The offline replay used retained observations. No dependency, network permission or trust setting changed.

## How to reproduce the checks

Run the commands from the repository root with its existing dependencies.
The serial Python command covers the same modules as the grouped run.

```sh
python3 -B -m unittest discover -s tests -p '*_test.py'
node --test
```

1. Use a dedicated matching ChromeDriver on loopback.
2. Set `WSS_CHROMIUM_BINARY` to the installed browser executable.
3. Select new private output paths.
4. Run the [6-condition trial](../tests/style_live.py).

```sh
python3 -B tests/style_live.py http://127.0.0.1:9515 \
  --output "$NEW_REPORT" --comparisons "$NEW_COMPARISONS"
```

5. Check the 12 labeled comparisons for 2 pages at 320px, 768px and 1280px.
6. Verify 0 unexpected pixels and unchanged Cancel controls in each accepted batch.
7. Check the approval hash and dashboard totals against the result file.
8. Run the [4 Windows tests](https://github.com/ThoseGormans/web-style-system/blob/7fc4647da7b355c5c37507f82a3abac04acf696c/.github/workflows/wss-v112-acceptance.yml) on Windows.
9. Run the [inherited controls](../tests/preference_compatibility_test.py) with a matching Chrome 151 driver.
10. Verify real editor edits and receipts in a disposable project.
11. Record the owner's visual and usability decision separately.

The scripts for [browser comparisons](https://github.com/ThoseGormans/web-style-system/blob/200c1b5d7de1e0b4bbe09d8a38d06a3cdd73b60d/.github/workflows/wss-v112-acceptance.yml) and [live rollback](https://github.com/ThoseGormans/web-style-system/blob/dcee2991e4328b65e8b5ef9cbda24d36c6bbafd2/.github/workflows/wss-v112-acceptance.yml) remain in Git history.
The temporary workflow is absent from the current branch. No workflow installation is required to read the evidence.

Keep the previous native preflight limits in [the validation history](../VALIDATION.md).
Simulated hooks cannot establish editor delivery. Scripted button activation cannot establish physical keyboard or screen reader behavior.
QA, acceptance and production remain outside this checkpoint.
