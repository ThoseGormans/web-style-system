# Fictional list controls

This exercise uses a dedicated loopback ChromeDriver, a compatible Chromium binary and a new folder outside the checkout. Keep the watcher off. Use only these fictional pages. The fixture refuses existing destinations, changed templates and any CSS other than its approved declaration or the specific 14 px fault. A synthetic approval is valid only for this exercise.

From the repository root run

```
python -B examples/verify-v6-lists/demo.py create lists ../fictional-lists
node skills/web-style-system/scripts/install-codex.mjs --dest ../fictional-lists/.agents/skills/web-style-system
cd ../fictional-lists
python -B demo.py serve 8124
```

From another shell in the new folder, replace S with `.agents/skills/web-style-system/scripts`. Set `WSS_CHROMIUM_BINARY` as described in the [verification guide](../../docs/PAGE-VERIFICATION.md). Start the dedicated loopback driver on port 9515.

```
python -B S/verify.py setup --host manual --plan plan.json --origin http://127.0.0.1:8124 --driver http://127.0.0.1:9515
python -B demo.py reference
python -B S/verify.py setup --host manual --plan .local/web-style-system/v2/training-plan.json --origin http://127.0.0.1:8124 --driver http://127.0.0.1:9515
python -B S/governance_decisions.py enable
python -B S/verify.py run --full
python -B exercise.py
```

The reference is generated once from the pinned, unmodified demo. The plan checks the first five rows at 390 × 844. Orders is a table, Documents uses cards, and Gallery is a separate grid without sorting. The first two consume the shared pager file. Gallery never imports it. Inspect the compact and outlined examples at `/orders#original` and `/documents#original` in separate fresh tabs. These examples demonstrate different starting presentations and capabilities. They are outside the correction grant.

### Behavior

- Orders and Gallery always show five per page. Documents can show five or fifteen. The plain Documents URL temporarily selects five for comparison. Open `/documents#saved` from another page in the same tab to use the saved size, initially fifteen. Only explicit size changes write that preference in session storage.
- Search, group, sort and size changes return to page one. Clear removes the search and group while retaining size and order. Previous, Next and the Documents page selector preserve the active choices. Refresh and Back restore the matching history entry.
- The independent exercise checks exact IDs, ties, boundaries, totals, filters, sort direction and selection history. It uses WebDriver keyboard actions for Tab and Enter, and DOM events for other controls. It checks 320 × 710, 390 × 844, 1280 × 900 and a 640 × 450 CSS viewport at device scale two for desktop reflow. It separately verifies 2× pinch zoom. These are distinct from changing browser UI zoom.
- The exercise prints a unique local evidence folder under `.local/web-style-system/v2`. Inspect the PNGs and `measurements.json`. A failed process can leave partial measurements. Require successful exit before counting the run.

### Scoped correction

After a fresh passing baseline, review guidance and use a disposable project for each mode.

```
python -B S/governance_decisions.py guide --page orders
python -B S/governance_decisions.py guide --page documents
python -B S/correct.py preview --file site/pager.css --rule Previous --rule Next
```

Change only `16px` to `14px` in `site/pager.css`. Run `python -B S/correct.py run` and inspect the proposed one-value patch. Preview must preserve the faulty bytes. For an authorized automatic trial, repeat in a fresh project with `automatic` instead of `preview`. Confirm one correction, both consumers rechecked, unchanged Gallery source, and no extra correction on repeat. Reintroduce the same fault to check recurrence.

```
python -B S/correct.py history
python -B S/local-result.py
python -B exercise.py
python -B S/correct.py verify
```

Compare the behavior observations before and after correction. Shut down the dedicated services. Manual verification and these functional checks cannot establish native hook execution or owner acceptance.
