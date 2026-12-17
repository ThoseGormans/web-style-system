# V11.2 shared styles and CSS cleanup

**Recommendation — Keep acceptance open.** The automated checks passed for the tested scope.
Current Chromium, native editor delivery and owner review remain open.

The tested code is [d73acb7](https://github.com/ThoseGormans/web-style-system/commit/d73acb76dc178493d1a5435d9bcaf27a8a3c757a) on `develop`.
The trial used disposable projects. No application, approval history, production data or release settings changed.

[Owner workflow](../skills/web-style-system/references/central-styles.md) · [KPI definitions](V11-2-KPI.md) · [9 comparisons](v11-2/comparison/README.md) · [Image hashes](v11-2/comparison/evidence.json)

## Regression results on December 17, 2026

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

## What the disposable trials showed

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
The tests checked the updated counters and dashboard data. The current rendering still needs browser review.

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

The changed-line secret scans reported 0 matches. The 9 comparison PNGs contained no extra metadata.
This run provides no new Gitleaks, ClamAV or CodeQL result.
GitHub-managed CodeQL excludes fork pull requests.

Automatic approval review rejected a repeat rendering attempt because Slicer tried to download a file.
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
8. Run the 3 file replacement tests on Windows.
9. Verify real editor edits and receipts in a disposable project.
10. Record the owner's visual and usability decision separately.

Keep the previous native preflight limits in [the validation history](../VALIDATION.md).
Simulated hooks cannot establish editor delivery. Scripted button activation cannot establish physical keyboard or screen reader behavior.
QA, acceptance and production remain outside this checkpoint.
