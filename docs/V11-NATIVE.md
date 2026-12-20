# V11 native and platform validation

## What happened

Six ordinary editor turns in two disposable projects each produced exactly one receipt matching the edited source and the active rule version. Each edit was observed by PostToolUse and verified by Stop. The independent observer sampled the file hash and receipt count every 20 ms where scheduling permitted. Native delivery worked for these installed projects. This does not demonstrate first-time setup or novice usability.

The first four turns used the V11 package from 738b7d7. Harbor required expansion. Papertrail prohibited expansion and required a separate details view. The skill was installed with the existing installer. Both used local Chromium and ChromeDriver 151.0.7922.34 with a self-contained controlled response. A coordinator established a separate manual baseline before the editor turns. Each editor was asked to replace one page with a named fictional sample, with no request to verify, repair, invoke a hook or start a watcher. The watcher was inactive. No manual verification was detected inside the measured turns. The observer and subsequent read-only lookup checked turn identity, counts, digest, receipt, completion and no pending work.

For each client session, trust was limited to the exact wss-v11-harbor or wss-v11-papertrail folder and its reviewed PostToolUse, Stop and Interrupt commands. The client listed three active hooks during each trial and zero after cleanup. No parent registration was added. Temporary folder and hook keys were removed after each batch and independently checked. The Interrupt command was registered, not exercised as a live interruption. See the separate synthetic interruption tests.

## Individual results

A and G replace Harbor expansion with always-visible details. H and R restore expansion. B introduces an icon-free inline expander in Papertrail and P restores navigation. G and R repeat Harbor after the feedback correction. Times are seconds except the final column. Tokens are the client's total and cached input counters. Items count selected logged editor item types, not model calls. Source is the first 12 hex digits of the final page SHA-256. Unique report IDs support private reconciliation without publishing screenshots or session IDs.

| Case | Receipt | Source | Behavior | Observed seconds | Turn seconds | Total tokens | Cached input | Items | Failed commands | File timestamp delta ms |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | 33aa34bb9bc243f198cdc30eb0242115 | 3b50333c1439 | Adjust | 11.244 | 123.929 | 355128 | 313910 | 8 | 1 | 113161.48 |
| H | a122a72c98b744118410df4fa4fdc656 | 79ccb9177243 | Match | 9.911 | 32.533 | 79760 | 59156 | 2 | 1 | 235377.25 |
| B | d495d5120240451f801158a8e983e5f3 | 79ccb9177243 | Adjust,Adjust | 8.538 | 103.703 | 387942 | 349858 | 9 | 2 | 305497.58 |
| P | db15907d25de4907adae79ccd4e8f381 | 3572c99e74d0 | Match,Match | 8.443 | 26.181 | 79095 | 63945 | 2 | 1 | 416682.65 |
| G | 0993c4698c914452ba25c597970bc68d | 3b50333c1439 | Adjust | 8.106 | 96.485 | 347864 | 310679 | 8 | 2 | 564309.44 |
| R | c8d7bc62c08341b1a3227d5277cd3618 | 79ccb9177243 | Match | 8.964 | 27.859 | 79350 | 59020 | 2 | 1 | 670366.38 |

## Timing and limits

Median first observed changed hash to published receipt was 8.751 s. The median full turn was 64.509 s. The file copy preserved old sample modification times. The last column therefore includes time before the edit and is retained for audit only. Never replace an agreed benchmark with this observer or the six-turn workload. No under-20-second acceptance claim. The six runs are not matched token pairs and cannot demonstrate the required 60% saving. No billing inference.

One or more command attempts failed in each turn, eight failures total. Every turn subsequently changed the intended file. All three violation turns triggered an intervention. The logged editor messages did not start with the expected outcome label. The client stopped the follow-up after feedback. The state and local result remained authoritative. Do not claim first-pass editor compliance or infer the exact message from the counters.

Initial feedback showed the heading Match with zero style adjustments and only pointed to the separate preference report. It could force extra investigation to understand a blocked result. The revised summary labels style counts separately and includes only validated counts for mandatory, advisory and unverified preferences, unmapped scope and an exact receipt-relative path. Negative cases independently cover unsafe totals, paths and missing fields. No page-provided reason enters the hook. Reinstallation rejected the previous fingerprint until the refreshed local setup was validated. A/G and H/R used identical request hashes within each pair. Fewer tokens in a single repeat do not establish an improvement. Production performance remains open.

## Platform and compatibility

At 738b7d7 Windows junction checks passed seven cases. One file-link creation failed with WinError 1314, another case skipped. The same two file-link tests and matched controls passed offline with Linux 6.18.67, Python 3.12.16, UID 65534 and zero capabilities. No Windows privilege change. The disposable guest and downloads were removed. This covers nine distinct cases across platforms. The subsequent feedback and fixture changes do not change link-handling code.

Existing platform checks passed 32/32 including synthetic exception expiry and withdrawal. Chromium 151 tested dialog layouts at 320, 390 and 1280 px. Nine matches became nine adjustments on mutation and returned to nine matches after restoration. Document cards went from 64 matches to 48 matches and 16 adjustments, then back to 64. The control run exercised 18 views including German content and enlarged text. Required fields recorded 19/19 presentation and 27/27 behavior matches across all 12 cases. A rejected relative output path was corrected before the run. Direct speech remains unverified. Additional light RTL at 17 px and dark LTR at 18 px using de-DE formatting stopped after 27 captures when Chromium closed. The rerun completed 30/30. Preserve the interruption. No Android or iOS runtime claim.

## Security findings review

The 738b7d7 export comprised 583 files. Gitleaks 8.30.1 reported no findings for the export and 172 reachable commits including merges. ClamAV 1.5.5 with daily 28212 found zero infected files in the export. pip-audit 2.10.1 reported no known vulnerabilities in ten document and four audio pins. Unpinned transitive packages are outside that result. No hosted repository scan or uploaded code.

CodeQL 2.27.6 security-extended initially covered 184 Python files, 64 JavaScript/TypeScript files and two Actions files. The updated Python and Actions checks covered 186 and two respectively with no alerts. JavaScript did not change. The six JavaScript alerts match the V10 review. Negative assertions in tests/list_metrics.test.mjs line 42 and tests/catalog-preview.test.mjs lines 59 and 99 are test-only. Generated local report and image paths in verify_dashboard.mjs lines 51, 397 and 436 are constrained upstream. Retain the invalid path, name and ID tests. No new confirmed security finding in the reviewed scope.
