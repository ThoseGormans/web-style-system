# Keep every observed object in the review

A new Phase 1 build creates a private `OBJECT-WORKSHEET.json`.
Keep this file with its versioned build.
An illustrated example cannot establish how many buttons a page contains.

## Record each occurrence

1. [Capture each button](object-capture.md) in each permitted page, state, role, viewport, theme, fixture and scroll position.
2. Match each visible object, including non-button components, to its reviewed rule IDs.
3. Add the objects to the matching `worksheet.coverage.rows` condition.
4. Keep hidden or unmapped objects visible with an empty `styleIds` list.
5. Run the normal Phase 1 build.

This example shows 2 controls in 1 condition.

```json
{
  "objects": [
    {
      "objectId": "save",
      "selector": "html > body:nth-of-type(1) > button:nth-of-type(1)",
      "styleIds": ["action"],
      "styles": {"font-size": "14px"},
      "button": true
    },
    {
      "objectId": "more",
      "selector": "html > body:nth-of-type(1) > button:nth-of-type(2)",
      "styleIds": [],
      "styles": {},
      "button": true
    }
  ]
}
```

Use stable, nonpersonal object IDs. Record current CSS measurements in `styles`.
Do not copy a proposal into the current baseline.
Empty style mappings and missing measurements stay open.
An explicit list cannot omit a known illustrated or mapped occurrence.

## Check the private record

Each row identifies 1 condition, 1 object and 1 style.
An unmapped object has a null style ID.
The same button can have several style rows.
An inferred row has `enumerated: false`. Preserve the gap until each occurrence has evidence.

**Keep current** preserves the measured baseline without granting an edit.
The worksheet cannot grant approval or replace an exception.

New receipts use `stage1-build/4` and bind the worksheet with `objectWorksheetSha256`.
Verification checks the digest and rebuilds the object list from the original manifest.
Keep earlier approved packages unchanged.

## Follow each decision

1. Keep the first worksheet and every approved revision private.
2. Record the explicit owner answer for the displayed decision.
3. Use the final approved version in the Phase 2 and Phase 3 seeds.
4. Match every row to its condition and current measurement.
5. Compare the full expected style on every control in each view.
6. Correct only authorized differences.
7. Repeat the affected checks before requesting acceptance.

The assistant prepares the worksheet. The owner never needs to fill it in.
For an explicit **Keep current** answer, record `choice: "keep-current"` on the individual Phase 1 choice.
The export declines the proposal and sets `keepCurrent: true`. This preserves the measured properties for that style.
A rejection alone leaves the decision unresolved for verification. Use `retain` only for an existing documented exception.
A choice to keep a value cannot add a correction or approve a new stylesheet rule.

From the installed scripts folder, inspect the current private worksheet with the project checkpoint.

```sh
python -B guided.py objects /path/to/private/checkpoint.json
```

The read-only view includes the worksheet digest, decision, baseline and approved target when available.
Before final approval, all choices remain provisional.
After the implementation report, look up individual results by row ID.
A stale source or changed receipt requires new evidence. Keep prior approvals intact.

## Check later captures

Use the original structural paths in [Phase 3 measurements](implementation-evidence.md).
If a selected control moves, record its historical selector and verify its new source binding.
A different selector alone cannot authorize a substitution.
Use the complete collector sample for each comparison, including `buttonInventory`.
A passing correction cannot cover a missing neighbor or a second control with the wrong style.

For a view without a selected repair, the assistant can add a read-only observation to the implementation ledger.

```json
{
  "objectChecks": [
    {"checkId": "orders-mobile", "measurement": "private/measurements/orders-mobile.json"}
  ]
}
```

Use a check ID from the audit reconciliation. Include the image in the descriptor's visual evidence.
Supply the same measured context, sample, image receipt, source hash, raster scale, method and state origin as other comparisons.
The supplemental observation cannot mark an approved repair complete.
Explicit exclusions receive no credit and require no new access.

Use a guided checkpoint or its frozen Phase 1 approval in the verification plan.
Set the view's `system` to the original system ID in its context.
During later authorized checks the local driver compares the inventory before and after the screenshot.
The dashboard labels counts for the latest edit separately. Missing or stale evidence cannot restore an earlier pass.
Standalone approvals and earlier packs retain their original checks. They have no worksheet coverage claim.

For unsupported surfaces, record coverage gaps. Do not infer counts from labels or guess a button's purpose.
Collect the relevant state through authorized navigation. Use [output checks](phase4-protection.md) for email and report renders.
