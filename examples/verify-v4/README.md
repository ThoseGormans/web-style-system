# Fictional confirmation dialog

Use a disposable copy outside any repository. This fixture affects an in-memory list
only. Reload to reset it. The first row opens the dialog. Cancel and Escape leave
the list alone. Delete moves Sample receipt to an in-memory Trash. Set the dialog's
`data-fail` attribute to `1` in a disposable browser test to exercise retry.

## Reproduce

1. Follow the [local installation steps](../verify-v2/README.md) with **this**
   example as PROJECT. Use the pinned PDF environment, a dedicated loopback
   ChromeDriver and a matching Chromium. Set `WSS_CHROMIUM_BINARY` in the
   client, server and coordinator environments. Keep the watcher off.
2. From PROJECT run the commands below. Run the server in its own terminal.
   The only page is `http://127.0.0.1:8124/dialog`. It serves fixed markup
   and local layout declarations with a snapshot-bound revision.
3. Initially the fixture has **no reference images**. Inspect the three PNGs
   on the original revision at 320 × 710, 390 × 844 and 1280 × 900. Compare
   them with the agreed design and request explicit owner approval. Missing
   references leave matching measurements Unverified.
4. Only after approval, in a new disposable copy, put those exact PNGs under
   `style/`. For each of Actions, Cancel and Delete, supply a list under
   `references` in `style/approval.json`. Each entry needs the complete
   `context` from that page's ledger, its `engineVersion` and an `image`
   with project-relative `path` and `sha256`. Pin the resulting approval
   only after adding `font` and `bounds` to each Actions reference as
   described in the [comparison contract](../../docs/V4-VERIFICATION.md).
   Measure the approved footer with `getComputedStyle(footer).font` and
   `footer.getBoundingClientRect()` in the same conditions. Store the
   file SHA-256 in `plan.json` under `standard.sha256`. Keep every earlier
   approval and capture separate. Never use the fault as a reference.
5. Repeat setup in that copy. For manual testing use the commands below.
   For a native trial substitute `codex` for `manual`, review only that
   project's three commands in the client, run `self-test --probe-codex`
   and take a full baseline **before** the two edits. Follow the
   [native trial protocol](../verify-v2/README.md). Keep the driver running.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py setup --host manual --plan plan.json --driver http://127.0.0.1:9515 --origin http://127.0.0.1:8124
python -B demo.py serve
python -B .agents/skills/web-style-system/scripts/verify.py run --full
```

Request “Place Cancel above Delete and make Delete span the full dialog width.”
Then request “Put Cancel and Delete side by side again, with equal heights and balanced widths.”
Use one ordinary request per turn. Only `site/actions.css` changes. The fault
uses column direction, flex-start alignment, auto button flex and 100% Delete
width. Restore the declarations in `style/standard.css` exactly for the row.
Expect six individual matches and three group adjustments followed by nine
fresh matches with approved images. Verify the source hashes, turn events,
receipts and dashboard history. Do not manually fill gaps.

## Rule and limits

`rule.actionGroup` is optional. Specify two distinct selectors for direct
text buttons in logical order, layout auto, row or stack, and nonnegative CSS
pixel values for gap, clearance, tolerance and a positive minTarget. Use
horizontal writing, untransformed plain labels, ordinary word spacing and
border-box dimensions. Supply explicit CSS expectations too. Unsupported
nested content or unresolved selectors require review. Confirm actual focus,
reading order, text meaning, consequences and error recovery separately.

The balanced row needs twice the larger minimum plus the approved gap.
Each minimum takes the largest of the target, computed pixel minimum and
rounded-up unwrapped label plus horizontal padding and borders. The measured
label line boxes are separate. A stack is allowed if specified or if auto
cannot fit the row. No other project inherits these example dimensions.
Narrow the footer to 171, 172 and 173 CSS pixels to see the transition.
Use 200% root text, a long translation and RTL to exercise reflow. Evaluate
those against their own context and rules. The English 16 px reference
cannot approve a changed language or size.

With the matching dedicated loopback driver running on port 9515 and the
skill installed, run `python -B keyboard.py` in this folder. It checks the
fixed fictional markup and standard CSS in memory, including reverse Tab,
modal focus, Escape, cancellation, failed movement and retry. It never
drives a project URL. This is separate from live verification and speech
output still requires an assistive technology session. The probe checks
Chromium's exposed dialog name, description, focused buttons and the text
inside the assertive alert and polite status. It also exercises a disabled
fieldset and enabled first legend. These probes stay in the temporary
browser session and do not grant owner acceptance.

## Listen with a screen reader

In the installed example run `python -B keyboard.py --listening-copy`.
Open `.local/web-style-system/v2/listening.html` locally with your screen
reader. The export uses the fixed standard CSS and markup. No server,
driver or account is needed for listening. It refuses to replace an
existing file. Reload to reset the fictional list and the first failure.
No recording, verification receipt or acceptance is created.

Try Escape, Enter to reopen, Tab to Delete, then Enter to hear the
failure. Wait for speech to finish. Press Enter again to retry. Record
the reader and browser versions, viewport and what was actually announced.
Confirm the opening name, item, Trash consequence and initial Cancel focus.
Check both actions in both directions, Escape and focus return. In the
fictional failure state, listen for the retry instruction with the dialog
still open. On successful retry, check for one current success message and
focus at the status. Flag absent, duplicate or stale announcements.
Keep observations private and separate from automated receipts.

If markup, the standard digest or capture conditions change, restore the
reviewed inputs and repeat setup in a fresh copy. Stop only your own services,
remove trial trust in the client and run `verify.py remove` from the installed
scripts path. Retain private evidence locally. To roll back, restore the prior
package and its original plan together and repeat setup. Older engines do
not evaluate action groups.
