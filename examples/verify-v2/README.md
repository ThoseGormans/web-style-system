# The shared header trial

Use a disposable copy of this folder with fictional data. Do not install it in an application.
The training standard covers the first table heading only. Its approved font size is 16 px.

## Try the watcher without a browser

1. Copy this directory outside the repository.
2. Install the complete package into the disposable project from the repository root.

```sh
node skills/web-style-system/scripts/install-codex.mjs --dest PROJECT/.agents/skills/web-style-system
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

1. Run the browser procedure above with `--host codex` in both setup commands.
2. Stop after the initial full review. Record its run ID.
3. Check project and hook trust with the owner in Codex. Keep sandbox protections enabled.
4. Run the effective configuration check.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py self-test --probe-codex
```

5. Confirm `hostCheck.status` is `loaded` and the driver reports readiness.
6. Ask Codex to “Change the shared table header to 14 px.” Give no verification instruction.
7. Read the host event history and `doctor` output after the turn ends.
8. Repeat with the separate restoration and offline edit. Keep all previous receipts.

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

