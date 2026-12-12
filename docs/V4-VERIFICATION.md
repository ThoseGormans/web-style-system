# Visual regression and accessibility

V4 extends the [existing verifier](PAGE-VERIFICATION.md). It keeps the same
project-local setup, plan, opt-out, hook protocol, report paths, exit codes
and read-only local lookup. Use an authorized local build and synthetic data.
No automatic screenshot approval, hosted service, new runtime dependency
or new watcher is required.

## Installation and migration

Back up the package, plan, approved standard and evidence separately.
Install a fresh copy following the [runtime guide](../skills/web-style-system/references/verify-runtime.md).
Keep the original approval immutable. Select the original plan for legacy
checks or a separately reviewed version for new checks. Repeat setup after
an installation or plan change. Confirm project trust, effective hooks and
an ordinary test edit. A successful probe alone cannot establish automation.
Use only the requested producer. Keep the watcher off for native validation.

Use [the disposable dialog](../examples/verify-v4/README.md) for a worked
example. V4 fields are additive within each style rule's `rule` object.
The existing nonempty CSS `expected` map and context-specific approval
are still required. An approval for one view cannot supply another.
Keep CSS, image and accessibility scopes explicit to avoid silently
imposing checks on historical standards.

```json
{
  "selector": "#cancel",
  "role": "button",
  "accessibility": ["name", "role", "label", "contrast", "target", "keyboard", "fit"],
  "visual": {"pixels": 0, "geometry": 0}
}
```

### Optional concurrent Chromium sessions

Leave `WSS_CHROMIUM_SESSIONS` unset for sequential review. Set it to
`2` or `3` only in the local process environment for an authorized
read-only build with independent pages, enough memory and a dedicated
driver that supports simultaneous sessions. Keep the value consistent
across the client, local build, verifier and lookup. Recheck the source
after changing it. The effective limit contributes to the Chromium
evidence identity. No approval changes. Do not use this with stateful
routes or shared mutable test accounts.

Each page keeps its own fresh browser session, context checks, screenshots
and cleanup. The verifier waits for every inspection, then writes a single
ordered report. A failed capture remains unverified. Use the default and
recheck if the machine is overloaded. Other values, mixed engines, missing
Chromium binary settings and overlapping page filename prefixes use serial
review. If affected IDs could share filenames, the run uses numbered file
stems such as `view0` while retaining original page IDs in the ledger.
Use recorded links instead of guessing filenames.

### Diagnose a failed browser review

Read the affected check in the dashboard or ledger. Driver errors identify
startup, browser configuration, navigation, route check, measurement,
screenshot or cleanup. Check the dedicated driver if it refused a connection
or disconnected. For a timeout, check host load and session capacity before
trying a fresh full review with the default limit. A timed-out startup may
have opened a browser without returning a session ID. Check for leftover
sessions on the dedicated test driver before rerunning.

The verifier does not replay the request. If cleanup also fails, the original
capture reason stays visible. An invalid cleanup acknowledgement alone also
leaves the affected checks unverified. Keep the failed run for comparison.

## Capture contract

The example uses an exact image budget for the footer and tests each
button separately. Set both tolerances explicitly. Pixels count changed
raster positions per captured viewport. Geometry bounds each absolute
change in x, y, width and height in CSS pixels. Never infer a project
tolerance from the sample. Provide each approved visual reference with
its exact browser build, context, computed CSS `font` shorthand, `bounds`
as [x, y, width, height] and full viewport PNG image path and SHA-256.
For each additional scroll position include an entry in `scrollImages`
keyed by decimal CSS scroll y, with its own path and SHA-256. Retain the
approved captures independently. A raw image alone cannot attest to fonts,
route, role, state, zoom, theme, data or scroll position. The font check
compares declarations after loading. It cannot identify the actual fallback
font file. Keep the host font inventory fixed.

Explicit exclusions go in `visual.ignore`. Each needs a nonempty reason,
a selector for one leaf time or data-wss-dynamic element and an integer
rect in the same coordinates as bounds. Only one screen at scale 1 is
supported. The approval must include the matching ordered rect list in
`dynamic` and control bounds in `protected`. The measured node must match
exactly. Touching the interior of the tested target or a protected control
invalidates the comparison. Review illustrative content and other tested
areas before authorizing any exclusion. Use no masks for this dialog.

Capture compares measurements across the screenshot, requires two
identical visual frames and checks each planned scroll position. Changing
content, private forms, embedded surfaces, missing assets, unresolved
selectors, nested scrollers and unsupported conditions require review.
Never use a stale successful capture for a failed attempt. A known failure
takes priority over unavailable evidence. V4 identifies a selector count
different from one as a target failure. A selector syntax error is a gap.
Image changes beyond budget require review even with matching CSS. A
changed region is the bounding box of changed pixels, not proof of the
cause. Use component geometry, changed files and dependency paths to
establish a cause. An intentional change needs an owner decision and a
new approved version. Historical evidence remains unchanged.

## Accessibility methods

Use [WCAG 2.2](https://www.w3.org/TR/WCAG22/) Level A and AA and the
[modal dialog pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/).
Select only applicable observations. An automated Match describes that
observation only. No result asserts full criterion or page conformance.

| Keys | Criterion | Measurement and limits |
| --- | --- | --- |
| name, role, state, modal | 4.1.2 A | Simple button text, title or ARIA naming, configured role, boolean expanded state and named active native modal. Check the actual accessibility tree separately. |
| label | 2.5.3 A | Visible words in the simplified name. Check complex rich text and translations manually. |
| relationships, heading, landmark | 1.3.1 A | Naming and description ID references, literal h1 through h6 against level and one main region. Review hierarchy and associations. |
| contrast | 1.4.3 AA | Relative luminance on opaque RGB foreground and background for ordinary text. The threshold is 4.5 to 1. Large, disabled, layered, gradient and uncertain cases need review. |
| target | 2.5.8 AA | Both dimensions at least 24 CSS px. For smaller targets inspect spacing circles, equivalent controls and exceptions. The fixture separately requires 46 px. |
| keyboard | 2.1.1 A | Enabled, sequentially focusable native button. Test real keyboard operation separately. |
| visibleFocus, obscured | 2.4.7 AA, 2.4.11 AA | Focused element outline contrast against a solid ancestor and a center hit test. Check the full indicator and overlays manually. |
| alternative | 1.1.1 A | Basic image alternative presence. Check meaning and decorative exceptions. |
| announcement | 4.1.3 AA | Live region or status semantics. Check actual announcement timing with assistive technology. |
| reflow, fit | 1.4.10 AA, 1.4.4 AA | Document width at 320 CSS px and target scroll dimensions at the recorded size. Repeat with enlarged text and inspect content loss. |

For keyboard observations separately test Tab, reverse Tab, activation,
focus return, Escape, containment and traps (2.1.1, 2.1.2, 2.4.3). Check
1.4.1 and 1.4.11 manually for color dependence and control contrast.
Check error identification and labels (3.3.1, 3.3.2). In the fixture the
red action is also explicitly labeled. The fixture tests a reversible
in-memory move only. Do not replay it against an application.

When a native modal is open, the verifier withholds accessibility credit
outside it. With multiple open modals it leaves the active layer for
review. Keyboard and contrast checks account for disabled state inherited
from a fieldset, including the first legend exception. Review custom
widgets separately. The [keyboard example](../examples/verify-v4/README.md)
also checks Chromium's accessibility tree on fixed synthetic data.
It never reads the tree from a project page or saves it in a report.

## Reading evidence and recovery

Open dashboard.html locally. Select an edit and a condition for images,
accessibility observations and event history. Differences marks changed
pixels in pink. Actual size allows scrolling. Before this edit is a
separate prior capture when available. Each dashboard is a snapshot.
Use local-result.py to check currency without a model turn. Check the
ledger for tile hashes, base checks, trigger, branch and revision. Markdown
links to the highlighted tiles. PDF includes measurements and comparison
images. Inspection and owner acceptance remain separate.

Trends uses eligible edits from the selected window. Each reference tile
is a view, including overlap between consecutive tiles. Valid comparisons
can include confirmed differences. Counts use available receipts. Failed
or missing captures cannot attest to the number of unseen scroll tiles.
The additive v4 object in dashboard-summary.v3.json covers all recorded
history including manual baselines and retries. Reused checks are counted
separately. Event histories are per rule, condition and property. Distinct
failing rules group potential shared causes, subject to review. Human
review counts are scopes requiring separate assessment. Owner-confirmed
false findings and local lookup duration are unknown without separate
evidence. Never translate lookup timing into token savings.

For missing evidence, check the selected build and all reference hashes,
then recheck the current revision. Restore lost approval bytes from the
original trusted copy. Preserve gaps and earlier receipts. For rollback
restore the backup package and its original plan together, repeat setup
and check trust again. An older package cannot verify V4 extensions.
Keep previous reports local. Never modify stored results to recover a pass.
