# Explore the V3 dashboard

The fictional Fieldnotes example uses three table pages and an unrelated About page.
`scenarios.json` defines the expected arithmetic for the portable calculator tests.
Run `node --test tests/verify_metrics.test.mjs` from the repository root to check it without a browser.

## Build a local interactive demonstration

Use a completed, authorized [native training trial](../verify-v2/README.md#prove-native-codex-execution-separately)
with its original local journal, frozen plan, images, ledgers and receipts. A separate, independently
confirmed interrupted **V2** training attempt is optional. Select only fictional projects.
From the repository root, replace the example paths with the two training roots and a new output directory.

```sh
python -B examples/verify-v3/replay.py --completed ../completed-training --interrupted ../interrupted-training --out ../training-views
```

Omit `--interrupted` if that archive is unavailable. The replay reads only the named trial records,
checks their scope and evidence, and creates separate output folders. The combined view treats
the named old pending change as a confirmed miss based on the external interruption evidence.
Do not use this option to classify an active edit. No client, driver or watcher is started.
No trial archives are distributed with the repository.

Open `.local/web-style-system/v2/dashboard.html` inside each output folder.
The adjacent `dashboard-summary.v3.json` carries the same rows. Keep the sibling image
and report folders together. The demonstration uses archived comparison images and fictional
edit dates. Its synthetic IDs are separate from the live receipts. It cannot provide real
performance, cost, usage, artifact-completeness or live-host evidence.

| Folder | What to check |
| --- | --- |
| `completed` | Three native results, six of nine checks measured, one verified edit. The last result is Incomplete. |
| `combined` | Three results over four edits. Three missing checks remain separate from three reported Unverified checks. |
| `demo` | Nine of ten results. Six verified, three needing adjustment and one miss. |

Select **08**. Expect three missing checks, a recovery action and no current comparison.
Select **10**. Switch among Orders, Returns and Shipments. Each compares the approved
16 px heading to a 14 px capture. One shared issue first appeared at 02, resolved at 03,
returned at 05, resolved at 06 and returned at 10. Edit 09 cannot supply evidence for 08.
Look for 3 occurrences, 2 returns and 3 open pages. Use the keyboard in both directions,
then try a phone width, a producer filter and reset. Final visual and usability acceptance
belongs to the owner.
