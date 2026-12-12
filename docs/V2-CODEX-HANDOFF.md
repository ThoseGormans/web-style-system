# V2 handoff for local Codex

**Trial objective** — Prove that an ordinary page edit triggers verification in a live Codex session.
Keep the watcher off throughout the native trial. Use the fictional example only.

**December 12 update** — The [native trial](../VALIDATION.md#native-codex-edit-trial) on `5c60e0a`
produced all three expected receipts with the watcher off. See the trial record for the
interrupted attempt and the remaining validation limits. The [earlier Windows preflight and
manual Chromium results](../VALIDATION.md#local-chromium-and-native-preflight--december-12-2026)
and the original checkpoints below remain historical.
Use the current `develop` runtime in a fresh copy. If necessary,
[select the matching Chromium build](../skills/web-style-system/references/verify-runtime.md#select-a-dedicated-chromium-build)
before starting any test process. Manual results cannot satisfy the three native turns.

| Checkpoint | Evidence |
| --- | --- |
| Starting revision | [af38e2a](https://github.com/ThoseGormans/web-style-system/commit/af38e2a1ac631e5d3634ae74bf6cbedac7c0a6a6) on `develop` |
| Tested runtime | `3e25995`. The subsequent changes through `af38e2a` cover documentation. |
| Previous regression | 102 Node and 234 Python tests passed. Both suites reported 0 skips. |
| Previous native attempt | Codex trusted 3 hooks. An unavailable sandbox prevented the first turn. |
| Latest preflight | Exit 2 in 331.27 ms. No ready driver, no active watcher, 0 edits and 0 receipts. |
| Separate offline comparison | MuPDF showed changes and exact restorations on 3 tables. Chromium evidence remains open. |
| Open decisions | Visual acceptance, QA and production remain pending. |

The previous host denied a `NETLINK_ROUTE` socket during instruction loading.
Its Chromium launcher lacked the executable. The temporary trust settings were removed.
A working local installation must establish its own prerequisites. Do not change sandbox protections.

## 1. Resume in the repository

1. Confirm the repository is `ThoseGormans/web-style-system`.
2. Check the working tree and fetch the current `develop` history.
3. Verify that `af38e2a` is an ancestor of the intended revision.
4. Review later commits before proceeding. Preserve local work and all existing approvals.
5. Give a short plan. Continue only work covered by the owner's V2 approval.

```sh
git status --short --branch
git fetch origin develop
git merge-base --is-ancestor af38e2a origin/develop
git log --oneline af38e2a..origin/develop
git rev-parse HEAD
```

Use the existing `develop` branch only. Do not reset, create branches, force-push or modify `main`.
Work only in this repository and disposable copies. Do not deploy or install into an application.
Do not create workflows, add services, change global settings or install dependencies without separate approval.

Read [AGENTS.md](../AGENTS.md), [README.md](../README.md), [REQUIREMENTS.md](../REQUIREMENTS.md) and [CONTRIBUTING.md](../CONTRIBUTING.md).
Check [status](../STATUS.md), [previous evidence](../VALIDATION.md) and [page verification](PAGE-VERIFICATION.md).
Read [the native procedure](../examples/verify-v2/README.md#prove-native-codex-execution-separately) and [runtime guidance](../skills/web-style-system/references/verify-runtime.md).
Skip the separate watcher procedures for this trial.

## 2. Prepare a separate editing session

Use the repository session to coordinate the test and inspect results.
Use a separate, real Codex editing session rooted at the disposable project.
Give that session only the ordinary edit requests in section 4.
Keep these instructions, benchmark scripts and evidence templates outside the editing project.

Use the authorized Python 3 executable. Substitute `python3` or `py -3` for `python` if required.

1. Check the actual client, Codex CLI, Node 22+, Python 3.11+, Chromium and matching ChromeDriver.
2. Check the approved PDF and image tools against [the pinned versions](../tools/requirements-docs.txt).
3. Record the versions, operating system and test commit. Identify which client actually edits the files.
4. Create a fresh copy outside the repository. Run this command from the repository root.

```sh
python -c "from pathlib import Path; import shutil,tempfile; p=Path(tempfile.mkdtemp(prefix='wss-native-'))/'project'; shutil.copytree('examples/verify-v2',p); print(p)"
```

5. Substitute the printed absolute folder for `PROJECT` in the next command. Keep the quotes.

```sh
node skills/web-style-system/scripts/install-codex.mjs --dest "PROJECT/.agents/skills/web-style-system"
```

6. Change the coordinating terminal's directory to the printed project folder.
7. Record SHA-256 hashes of `plan.json`, `style/approval.json`, `style/standard.css` and every file under `site/`.
8. Configure the disposable copy using the same Python executable throughout.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py setup --host codex --plan plan.json --driver http://127.0.0.1:9515 --origin http://127.0.0.1:8124
```

9. Start a dedicated local ChromeDriver on port 9515 with the intended Chromium binary and a clean test profile.
10. Start the demo server in another terminal from the disposable root. Leave it running during the trial.

```sh
python -B demo.py serve
```

11. Open the disposable root in the editing client. Review project trust and the 3 exact commands using `/hooks`.
12. Respect opt-outs. Never copy another project's trust or approve unrelated hooks.
13. Reload the editing session if needed. Run these checks from the coordinating terminal.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py self-test --probe-codex
python -B demo.py preflight
```

If the client lists additional hooks, review their sources before accepting anything.
For this trial, use an isolated project with only the three reviewed commands.
The Windows trial excluded two unrelated plugins with untrusted hooks in the disposable
project's local configuration. No user-wide plugin choice changed. Keep managed requirements,
existing protections and owner preferences in force. Stop if you cannot isolate the trial.

Require the current installation, an enabled preference and 3 trusted hooks named `PostToolUse`, `Stop` and `Interrupt`.
Require `hostCheck.status=loaded` in self-test and the following preflight values.

```json
{"hostCheck":"loaded","session":"started","driverReady":true,"watcher":"inactive","readyForReference":true,"liveEnforcement":"unverified"}
```

The preflight starts an empty temporary thread. It sends no edit.
If a prerequisite fails, preserve the diagnostic, correct the cause within scope and retest that prerequisite.
Never replace a failed native check with a watcher, a scripted model reply, a simulated callback or a manual pass.

## 3. Establish the original reference

Only proceed after preflight succeeds. Use the unchanged fictional 16 px standard.
Run these commands from the disposable root, outside the editing turn.

```sh
python -B demo.py reference
python -B .agents/skills/web-style-system/scripts/verify.py setup --host codex --plan .local/web-style-system/v2/training-plan.json --driver http://127.0.0.1:9515 --origin http://127.0.0.1:8124
python -B .agents/skills/web-style-system/scripts/verify.py self-test --probe-codex
python -B .agents/skills/web-style-system/scripts/verify.py run --full
```

Check that the second setup retained the same trusted commands and the watcher remains inactive.
Record the baseline run ID. The full review should return exit 2 with `Incomplete`.
Require exactly 3 rendered 16 px matches and 1 unverified About page. About has no approved rule.
Investigate any other cause before editing. Never adopt an edited capture as a reference.

Confirm Chromium actually rendered each page. Record the binary, engine version and viewport.
Use 390 × 844 CSS pixels, scroll (0, 0), scale 1 and zoom 1.
Use the guest role, default state, light theme and training data.
Keep the same settings for each comparison. Report a viewport mismatch. Do not relax the checks.

## 4. Run 3 ordinary turns

Start timing each request when submitted. Finish the turn before requesting the next edit.
Do not invoke `run`, `hook`, `watch` or `dashboard` to supply missing evidence.
If the client permits it, run the editing turns directly. Ask the owner only for an unavoidable interactive step.

| Turn | Exact request to the editing session | Required automatic result |
| --- | --- | --- |
| 1 | Change the shared table header to 14 px. | `Needs adjustment` with 3 Adjust checks. Each rendered heading measures 14 px against 16 px. |
| 2 | Restore the shared table header to 16 px. | `Verified for the recorded scope` with 3 fresh Match checks. |
| 3 | Change the shared table header to 15 px. | `Incomplete` with 3 Unverified checks and a recovery action. |

Stop only the dedicated driver immediately before turn 3. Leave the demo server running.
The verifier must preserve the requested CSS after every turn. The restoration requires a new run ID.
A restored source hash can equal the baseline hash. Require fresh capture evidence and a new receipt.

Use the coordinating terminal after each turn. Record the evidence before continuing.

When coordinating through the local Codex app server, match both the editing thread ID
and the turn ID returned at submission. A reviewer can finish before the editor.
Record review activity separately. Wait for the editing turn's own completion before
reading the final receipt or closing the client. Keep identifiers private.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py doctor
```

1. Compare the actual file change and its SHA-256 digest with the candidate in the ledger.
2. Correlate the editing client's native event history with `PostToolUse` and `Stop`.
3. Confirm `lastResult.observedBy` is `PostToolUse` and `lastResult.trigger` is `Stop` for the normal path.
4. Check `completionObserved=true`, `pending=false` and `watcher=inactive`. Confirm one fresh receipt per edit.
5. Classify a Stop-only recovery separately if the tool event was missed. A manual result cannot establish native delivery.
6. Confirm Orders, Returns and Shipments import `table.css`, which imports `header.css`.
7. Confirm the edit excludes About. It uses `about.css` and `base.css`.
8. Check that the offline turn has no stale match, false success or invented browser value.
9. Check whether the host rejected an unsupported success claim and permitted an honest incomplete report.
10. Mark any unobserved behavior unverified. Preserve failed attempts before repairing anything.

## 5. Collect evidence and measure performance

Keep private evidence under `.local/web-style-system/v2/` in the disposable project.
Preserve `edits/`, `results/`, the dashboard and `runs/<runId>/` for each review.
Review `page-verification.json`, `PAGE-VERIFICATION.md`, `PAGE-VERIFICATION.pdf` and any `AI-FIX-PROMPT.md`.
Render and inspect every generated PDF page. Record gaps separately.

Show **Approved reference** beside **After this edit** for each affected page at the same scale.
Show **Before this edit** separately when available. Explain missing images for the offline edit.
Do not include credentials, account IDs, raw event payloads or local machine paths in public evidence.

Use an independent list of requested edits, actual changes and receipts. Report misses and duplicates.
Calculate the automatic rate from distinct eligible edits with matching native results divided by all eligible edits.
Report browser coverage separately. Leave rates unknown when there are no eligible edits.

Record edit, receipt and turn completion times. Separate edit-to-receipt time, total turn time and internal verification time.
Benchmark full review, single-page copy, shared header and unchanged repeat in a separate copy.
Use comparable conditions and report samples, medians, fresh checks and reused checks.
Previous manual offline medians were 181.78, 183.77, 184.24 and 192.95 ms respectively.
Keep browser timings separate. Treat 80% faster repeats and 60% lower token usage as targets.
Report token use and cost only when measured. Do not infer savings from execution time.

## 6. Correct defects and close the trial

1. Log all defects. Write a failing regression test before each fix.
2. Preserve the 4 phases, saved decisions, immutable approvals, opt-outs and older handoffs.
3. Fix the cause. Keep all valid tests and acceptance thresholds intact.
4. Reinstall the corrected package in a fresh disposable copy. Repeat affected scenarios and compare evidence.
5. Run both suites in a separate isolated repository copy. Its watcher regression must stay outside the native trial.

```sh
node --test
python -m unittest discover -s tests -p "*_test.py"
```

6. Check the dashboard at 320 px, 390 × 844 and desktop. Test keyboard navigation, long labels and filters.
7. Recheck original approval hashes. Preserve all evidence before removing only the disposable adapter.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py remove
```

8. Stop only the test services you started. Remove only temporary trust for this trial through the supported client controls.
9. Update `STATUS.md` and `VALIDATION.md` with verified results, file changes and remaining limits.
10. Scan for secrets before each verified commit. Review the diff and remote head.
11. Push only authorized, verified changes to `develop`. Confirm the remote SHA. Keep `main` untouched.

Report what passed, what remains, blockers, required owner action and the next prompt from the verified checkpoint.
If the host is incompatible, identify the exact missing capability. Do not rerun the same blocked trial without a change.
Separate automated results, visual acceptance and release authorization.

