# V9 fictional exercise

Use only a trusted package checkout and an empty private location outside any repository. Run commands from the package root with the existing Python and Node environments. No external application, live account or system setting is required for the manual exercise.

## Inventory and attach

Run `python -B examples/verify-v9/prepare.py NEW_FOLDER` once. The generator refuses an existing destination. It creates three independent fictional inventories with overlapping page names, rule names, task identifiers and file paths. Each has four pages, including an unmapped About page. The in-scope rule tests the first table header at 16 px. Body text remains independent.

| Folder | Body | Required platforms | Intended policy when separately configured |
| --- | --- | --- | --- |
| Harbor | 16 px | Web, iOS | Automatic correction on approved table header only |
| Papertrail | 18 px | Web, Android | Preview only |
| Cedar | 17 px | Web only | Verify only, no shared adoption |

Follow [registration and recovery](../../skills/web-style-system/references/portfolio.md) using these three explicit folders. Do not install into a real application. A fresh registration alone has no reference evidence, correction permission or native pass.

## Render and verify

For an independent run with fictional approvals and a new unused destination, provide a dedicated local ChromeDriver compatible with Chromium 151. Set WSS_CHROMIUM_BINARY to the approved control binary and WSS_CHROMIUM_SESSIONS to 3. Only the owner of the driver may manage its lifecycle. Keep 9515 quarantined and use a fresh isolated loopback endpoint. The training site temporarily binds port 8124. Stop if either endpoint has an unrelated owner.

1. Run `python -B tests/portfolio_browser.py ABSOLUTE_NEW_FOLDER/apps DRIVER_URL`. The parent must exist and apps must be absent. The fixture sets up manual adapters, captures the original fictional references and performs controlled edits. Simulated hook calls give no native delivery credit.
2. Run `python -B tests/portfolio_audit.py ABSOLUTE_NEW_FOLDER` only on the generated disposable batch. It registers the applications, validates current results and temporarily substitutes one image at a time, restoring the original bytes and modification times. Keep this batch isolated from other writers.
3. Run `python -B skills/web-style-system/scripts/portfolio.py ABSOLUTE_NEW_FOLDER/audit dashboard`. Open portfolio.html in that private store. The report shows the snapshot time. Check Harbor and Papertrail separately and inspect the raw results beside their policy. The three unmeasured About checks and missing native evidence should stay visible.
4. Test [shared adoption](../../docs/V9-STANDARDS.md) in a separate exercise to preserve the original batch. Follow the [native procedure](../../docs/V9-NATIVE.md) only after the required authorization.
5. After reviews, stop only the resources started for this trial, preserve the private evidence inventory and remove disposable test copies when no longer needed. Do not commit generated reports, trust data, driver traces or absolute paths.

For scale checks see [V9 scale](../../docs/V9-SCALE.md). The [acceptance matrix](../../docs/V9-ACCEPTANCE.md) separates technical and owner decisions.
