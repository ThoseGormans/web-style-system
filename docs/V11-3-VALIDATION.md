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
