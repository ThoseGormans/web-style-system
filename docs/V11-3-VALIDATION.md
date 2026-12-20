# V11.3 • Implementation and test record

[Owner guide](BEGINNERS-GUIDE.md) · [Install](INSTALLATION.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Developer guide](PROJECT.md)

Work started on `develop` from [c626795](https://github.com/ThoseGormans/web-style-system/commit/c626795e7127b6262cced5a7bbf45ed6ee134041).
This record covers the reusable package and disposable projects. No application release, deployment or merge took place.

## The 10 improvements

| # | Improvement | Check |
| --- | --- | --- |
| 1 | [One-command setup](../skills/web-style-system/references/installation.md) | Detect the assistant. Check Python and reporting tools without installing dependencies. Refuse ambiguous targets. |
| 2 | [Project discovery](../skills/web-style-system/references/project-discovery.md) | Find source roots, framework hints, route candidates and shared styles. Flag dynamic routes and ambiguous entries. |
| 3 | [Simpler workflow](../skills/web-style-system/references/owner-flow.md) | Start or return to the same review. Respect pauses, older prompts and unchanged approvals. |
| 4 | [Continuing protection](../skills/web-style-system/references/verify-runtime.md#confirm-execution) | Bind new automatic evidence to the setup, revision and observing session. Retest after restart or update. |
| 5 | [Scoped corrections](../skills/web-style-system/references/verify-runtime.md#controlled-corrections) | Check each consumer and opt-out. Restore the original after a failed check. Report unconfirmed recovery. |
| 6 | [Conflicting instructions](../skills/web-style-system/references/owner-flow.md#review-instruction-conflicts-once) | Show possible conflicts together. Require the reviewed text and an explicit choice for each replacement. |
| 7 | [Dashboard](process/04-release.md#open-the-dashboard) | Separate receipt counts, complete comparisons and differences. Keep detailed checks available on demand. |
| 8 | [Verified upgrades](../skills/web-style-system/references/installation.md#update-or-restore) | Back up recognized versions. Check the result. Restore verified bytes or hold changed files for review. |
| 9 | [Shorter guides](README.md) | Separate owner, setup, troubleshooting and developer instructions. Keep the main page short. |
| 10 | [Affected page performance](#local-processing-trial) | Reuse identical inputs within one check. Include all affected consumers. Preserve coverage gaps. |

## Regression results

Linux with Python 3.12.16 and Node.js 24.24.0. The suites ran in a separate working copy.

| Suite | Passed | Failed | Could not run |
| --- | ---: | ---: | ---: |
| Node | 202 | 0 | 0 |
| Python | 1,069 | 0 | 5 |
| **Total** | **1,271** | **0** | **5** |

4 tests require Windows file replacement behavior. The remaining test requires a dedicated Chromium 151 driver.
The suite kept all 5 tests. No other test failed or skipped.

The documentation check resolved 516 local links across 24 Markdown pages, including 137 section links.
The new guides retained all 22 destinations from the earlier project introduction.

Use these commands from an isolated checkout with the [test prerequisites](../CONTRIBUTING.md#validate-locally).

```sh
node --test
python -B -m unittest discover -s tests -p '*_test.py' -v
python -B tests/v113_performance.py
```

### Defects found and retested

- The dashboard counted a partial receipt as a complete check. It now requires measurements and paired views.
- An opt-out during a correction could leave a write in place. The recheck now triggers restoration.
- A shared declaration could affect another finding. The correction now stops for review.
- Returning to an installed or held instruction choice repeated the question. Unchanged choices now remain settled.
- Ambiguous imports, route names and private paths produced unsafe suggestions. Discovery now records gaps or omits those paths.
- A partial update could replace a usable copy. The installer now rejects missing workflow and verification modules.

## Upgrade and restart trial

The installed programs ran against a disposable copy of the [table example](../examples/verify-v2/README.md).
The update recognized all 166 original package files from `c626795`.
Rollback restored their exact bytes. The second upgrade and unchanged repeat preserved project settings, approvals, hooks and plan.
Discovery found 4 page routes. [The installed application test](../tests/v113_installed_test.py) also checked the saved review, exception and opt-out.
The installer tests exercised interrupted operations, concurrent writers, edited backups and damaged records.
The [protection tests](../tests/v113_protection_test.py) also check stale sessions and edited receipts.
[Instruction tests](../tests/v113_conflict.test.mjs) retain prior approval identifiers and hold ambiguous text for manual review.

The foreground watcher started 4 times after the upgrade.
The header changed from 16 px to 14, 16, 15 and 16 px in order.
Each edit produced 1 distinct receipt covering Orders, Returns and Shipments. Each excluded About.
All 12 comparisons stayed unverified without a browser. No receipt reported a pass.
The trial removed its adapter and checked the original bytes of all 13 example files.

The local page returned HTTP 200. The Codex CLI probe required project trust.
It started no native session and changed no trust settings. The local Chromium executable and ChromeDriver were unavailable.
Synthetic Codex and Claude Code callbacks tested the protocol. They cannot establish live client delivery.
Run the [native trial](../examples/verify-v2/README.md#prove-native-codex-execution-separately) on an authorized host.
Keep the watcher off during that trial.

## Visual evidence

The offline dashboard example used a fictional Orders page, an email and a report.
The approved 26 px heading and current 14 px heading appeared beside the explanation.
The test opened all 6 comparison images and 12 local links.
Print checks used matching widths of 320, 390 and 630 pixels. They used the generated content and a print layout.
Live browser layout, native delivery and owner acceptance remain open. No message was sent.

## Local processing trial

[Reproduce the measurement](../tests/v113_performance.py) · [Inspect all 12 pairs](v11-3/performance.json)

The trial alternated the base and new code in 1 warm process.
It used 100 pages, 5 variants per page, 100 shared CSS imports and 100 references to 1 test asset.
The program checked equal results for every pair.

| Operation | Base median | V11.3 median |
| --- | ---: | ---: |
| Source inventory | 40.656 ms | 26.698 ms |
| Affected page lookup | 1.385 ms | 0.290 ms |
| Reference validation | 39.710 ms | 4.494 ms |

These samples exclude browser capture, reporting and editor delivery.
The dashboard uses independently timed automatic single-page comparisons for its median and 95th percentile.

## Acceptance targets

| Measure | Target | Evidence in this trial |
| --- | --- | --- |
| Eligible edits with complete automatic comparisons | 100% | 4 of 4 watcher receipts arrived. 0 of 4 had complete browser measurements. |
| Applicable approved checks that match | 100% | Unknown for the live trial. Incomplete comparisons receive no pass. |
| Unapproved changes, lost choices and repeated settled questions | 0 | No violations in the tested cases. Arbitrary free-form text still needs human review. |
| Verified restoration after rollback | 100% | Package rollback matched exactly. Failed correction evidence stays open. |
| Typical single-page check | Under 10 seconds | No qualifying live sample. |
| False passes | 0 | 0 across the 12 missing-browser comparisons. |

A dashboard entry cannot grant permission to correct code, send an email or release an application.

## Follow-up review for missed buttons

[Read the owner example](OBJECT-WORKSHEET.md) · [Inspect the private worksheet](../skills/web-style-system/references/object-inventory.md) · [Review the tests](../tests/object_review_test.py)

This change follows [828bafe](https://github.com/ThoseGormans/web-style-system/commit/828bafe65ad902b74b1e0b1e5b6e158d6ce5d1d7) on `develop`.
The regression table above describes the original 10 improvements. The following checks cover the additional worksheet and review.

| Test | Observed result |
| --- | --- |
| Capture past 500 sampled components | The separate inventory retained repeated, disabled, off-screen and hidden controls. Hidden controls received no style credit. |
| Compare 2 buttons using the same approved style | The selected button matched. Its neighbor still differed. The review stayed open. |
| Assign 2 styles to 1 control | The review counted 1 button and tested both styles. |
| Record the same page under 2 components | The review kept separate checks and counted each occurrence once. |
| Change the original kept value or approved exception | The review flagged the difference without authorizing an edit. |
| Remove a control and add another | Both remained visible. The unchanged count could not hide the substitution. |
| Change the saved choice, build, page, role, state, theme, fixture or viewport | The review refused mismatched evidence. |
| Edit a verified page again | Only a current receipt for the accepted worksheet can show the latest edit's counts. |
| Upgrade from `c626795` or `828bafe` | Both trials preserved settings and approvals. Rollback restored all 166 or 175 original files respectively. |

A fictional Orders example verified 3 of 4 buttons. The second button used 14px text instead of 16px.
After the simulated correction, all 4 matched. The kept style and exception stayed unchanged.
The dashboard used the measured example counts. Its offline print layout fit widths of 320, 390 and 860 pixels.
The browser protocol test also rejected an inventory change during the screenshot.

The local watcher produced 4 distinct receipts in each upgrade trial. All 12 comparisons per trial stayed unverified without Chromium.
These checks used disposable fixtures. They cannot confirm which buttons differ in a customer application.
Earlier approvals remain valid. Earlier packages without the worksheet cannot claim full object coverage.

### Regression after the corrections

| Suite | Passed | Failed | Could not run |
| --- | ---: | ---: | ---: |
| Node | 210 | 0 | 0 |
| Python | 1,111 | 0 | 5 |
| **Total** | **1,321** | **0** | **5** |

The 4 Windows cases and 1 dedicated Chromium case remain open.
After adding recognition for the unchanged 175-file checkout, the full Node suite and affected Python checks ran again.
The original checkout and its CRLF copy passed. Adding 1 byte stopped recognition.
The documentation check resolved 584 local links across 34 pages, including 145 section links.
The short README retained all 22 original destinations through the supporting guides.
