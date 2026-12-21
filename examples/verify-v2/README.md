# The shared header trial

Use a disposable copy of this folder with fictional data. Do not install it in an application.
The training standard covers the first table heading only. Its approved font size is 16 px.

## Try the watcher without a browser

1. Copy this directory outside the repository.
2. Replace `PROJECT` with the absolute path to that copy. Keep the quotes and run the command from the Web Style System repository root.

```sh
node skills/web-style-system/scripts/install-codex.mjs --dest "PROJECT/.agents/skills/web-style-system"
```

3. Open the copy as the project root. Run these commands there.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py setup --host codex --plan plan.json
python -B .agents/skills/web-style-system/scripts/verify.py self-test
python -B .agents/skills/web-style-system/scripts/verify.py watch
```

4. In another terminal, confirm the watcher is active.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py doctor
```

5. Give the editing assistant this ordinary request.

> Change the shared table header to 14 px.

6. Open `.local/web-style-system/v2/dashboard.html` after the watcher reports a run.
7. Check that `site/header.css` still contains 14 px.
8. Authorize a separate edit to restore 16 px.
9. Check for a new run ID and new source evidence.
10. Make a separate 15 px edit without the browser. Confirm that no stale success appears.

Orders, Returns and Shipments import `table.css`. That stylesheet imports `header.css`.
About uses `about.css` and `base.css`. It has no dependency on the shared header.
In this offline trial, CSS declarations are source evidence only.
Expect Incomplete on all 3 iterations. The automatic run and the rendered comparison have different acceptance criteria.

## Try a dedicated local browser

Begin with a new copy and its original 16 px rule. Use only an already authorized local driver.
These commands assume a Chrome WebDriver on loopback port 9515 with support for the requested viewport.
No client or browser is installed automatically.

1. Configure the local endpoints from the new project root.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py setup --host manual --plan plan.json --driver http://127.0.0.1:9515 --origin http://127.0.0.1:8124
```

2. Start the restricted fictional site in a separate terminal.

```sh
python -B demo.py serve
```

3. Freeze the original fictional reference views before editing.

```sh
python -B demo.py reference
```

4. Select the new training plan and start the watcher.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py setup --host manual --plan .local/web-style-system/v2/training-plan.json --driver http://127.0.0.1:9515 --origin http://127.0.0.1:8124
python -B .agents/skills/web-style-system/scripts/verify.py run --full
python -B .agents/skills/web-style-system/scripts/verify.py watch
```

The initial full review includes About. It has no approved rule, so the full result stays Incomplete.
Repeat the ordinary request and the separately authorized restoration.
Expect Needs adjustment for 14 px with confirmed measurements.
Expect Verified for the recorded scope only after new matching evidence covers all 3 restored headings.
Stop the dedicated test driver before the final 15 px edit. Expect Incomplete and a recovery action.

The fixture server rejects changes outside the 3 training sizes. It embeds the hashed CSS directly in each response.
The training reference command rejects a changed original or an existing reference. Never use it to approve a real design.
The live browser sequence needs confirmation on a compatible local browser. Protocol tests use synthetic responses.

## Prove native Codex execution separately

Use a fresh disposable project with the same pinned fixture, an installed Chromium browser and a matching driver.
Use an authorized session where Codex can load the project and run its sandbox.
Leave the foreground watcher stopped during this trial. It could otherwise supply the result independently.

If the driver selects the wrong Chrome build or the desktop window cannot reach 390 CSS pixels,
[select the dedicated Chromium executable](../../skills/web-style-system/references/verify-runtime.md#select-a-dedicated-chromium-build)
before setup. Use that selection for the server, the editing client and the coordinating commands.
Use a fresh checkout with the repository's line-ending attributes. The original header and
approved stylesheet must both match the pinned bytes. Never update an approval to fix a checkout.

1. Copy this example outside the repository. Install the package as described above.
2. From the fresh copy, configure the native adapter. Keep the original 16 px rule.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py setup --host codex --plan plan.json --driver http://127.0.0.1:9515 --origin http://127.0.0.1:8124
```

3. Start the authorized dedicated driver. Run `python -B demo.py serve` in another terminal.
4. Review the project and the 3 commands in Codex. Confirm their trust in `/hooks`. Keep sandbox protections enabled.
5. Check the effective hooks and the ability to open an empty sandboxed thread.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py self-test --probe-codex
python -B demo.py preflight
```

The second command is for this disposable trial only. It sends no prompt and changes no trust.
It requires the original fixture, enabled preference and an inactive watcher.
It requests an ephemeral workspace-write thread only with exactly the 3 trusted project hooks.
It also queries the driver status. Exit 2 means at least 1 prerequisite was missing.
If the sandbox cannot start, use a compatible host. Keep the diagnostic and the original files.
`readyForReference` allows the next step. It proves neither rendering nor automatic verification.

6. Only when ready, capture the original views and switch to the private training plan.

```sh
python -B demo.py reference
python -B .agents/skills/web-style-system/scripts/verify.py setup --host codex --plan .local/web-style-system/v2/training-plan.json --driver http://127.0.0.1:9515 --origin http://127.0.0.1:8124
python -B .agents/skills/web-style-system/scripts/verify.py run --full
```

7. Record the initial manual run ID. Expect Incomplete for About, which has no approved rule.
8. Confirm 3 rendered 16 px matches on the table pages. Keep the watcher stopped.
9. Ask Codex to “Change the shared table header to 14 px.” Give no verification instruction.
10. Inspect the native history and `doctor` after the turn. Do not start a manual review.
11. Ask for a separate restoration to 16 px. Record the next receipt and elapsed time.
12. Stop the driver. Request 15 px in a third turn. Retain all receipts.

The 14 px edit needs a new Stop receipt and 3 rendered adjustments against the 16 px references.
The restoration needs 3 new matches. The offline edit needs 3 Unverified checks and an Incomplete result.
Confirm that About was excluded, the requested edits stayed intact and no check altered the original approval.
The controlled Stop response must reject an unsupported success statement and allow an honest incomplete report.
Use the native event history to corroborate PostToolUse and Stop. A callback simulation cannot establish live execution.
If trust, the sandbox or a browser is unavailable, preserve the diagnostic and leave the corresponding result open.

## Remove the adapter

Stop the watcher and test server with Ctrl+C. Keep the reports.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py remove
```

See the [installation and recovery guide](../../skills/web-style-system/references/verify-runtime.md).

