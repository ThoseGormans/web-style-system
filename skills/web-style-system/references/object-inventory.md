# Keep every observed object in the review

A new Phase 1 build creates a private `OBJECT-WORKSHEET.json`.
Keep this file with its versioned build.
Follow [object tracking](final-results.md) for durable IDs, named views, outputs, shared sources and individual change counts. The worksheet keeps every observation. The final report counts each distinct object once.
An illustrated example cannot establish how many buttons a page contains.

## Record each occurrence

1. [Capture each button and component](object-capture.md) in each permitted page, state, role, viewport, theme, fixture and scroll position.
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
Resolve conflicts between current values, illustrated examples and condition measurements before approval.
Keep the collector's `buttonFacts` and stable `anchor` when available.

For a known declaration, add a property location to that object. The example uses a line in the condition's source file.

```json
{
  "propertySources": {
    "font-size": {"startLine": 12, "endLine": 12, "localOverride": true}
  }
}
```

Use `true` for a local override, `false` for a shared rule and `null` for an unknown origin.
Omit the entry if the location is unknown. The property must be measured and mapped.
The build checks line ranges against the condition's `sourceEvidence` and verifies the file digest.
Inspect the actual declaration and cascade before assigning an override. A line range cannot prove which declaration won.

## Check the private record

Each row identifies 1 condition, 1 object and 1 style.
An unmapped object has a null style ID.
The same button can have several style rows.
An inferred row has `enumerated: false`. Preserve the gap until each occurrence has evidence.

For [visual standards](visual-standards.md), use the worksheet IDs to match each rule to the precise object and condition.
For a gap or alignment, identify both distinct objects in the same view and state. Two style rows for one button still describe one object.
Keep current measurements, proposed targets and approved values separate. A shared selector alone cannot extend a decision to another occurrence.

**Keep current** preserves the measured baseline without granting an edit.
The worksheet cannot grant approval or replace an exception.

New receipts use `stage1-build/4` and bind the worksheet with `objectWorksheetSha256`.
New `object-worksheet/1` records use `baselineVersion: 2`. Earlier sealed evidence keeps its original validation rules.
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
Before final approval, all choices remain provisional. The view includes the latest available Phase 2 or Phase 3 results.
For a private HTML copy, use a new filename in the private folder. The example runs from the installed scripts folder.

```sh
python -B guided.py objects /path/to/private/checkpoint.json --html > /path/to/private/worksheet-review.html
```

Select **Show only open rows** to isolate unresolved objects. Use the private dashboard for later checks.
A stale source or changed receipt requires new evidence. Keep prior approvals intact.

## Prepare the Phase 2 audit

1. Read the current guided audit seed and its worksheet.
2. Link each condition to its checks in `inventoryReconciliation`. Keep the same page, role, system, state, theme, fixture, viewport and scroll.
3. Save the audit as `draft.json` in a fresh private folder inside the review project.
4. Add 1 complete `dom-sample-1.0` measurement and the corresponding images to each reviewed check's `evidence` list.
5. Set the sample's `imageSha256` to the actual image digest.
6. Set the current image evidence's `capture` to the measured context, digest and raster scale.
7. Run the following command from the installed package root. Substitute actual checkpoint and draft paths.

```sh
python -B scripts/guided_packages.py reconcile /project/private/checkpoint.json /project/private/audit/draft.json
```

Each evidence entry has a relative `path` and a short `note`. Use separate files in the draft folder.

| File | What connects it to this observation |
| --- | --- |
| `sample.json` | Both inventories, actual image digest, viewport and scroll |
| `actual.png` | `capture.context` for that view, `capture.imageSha256` and measured `capture.rasterScale` |
| `approved.png` | Original approved reference bytes for this rule and the same context |

Keep the approved reference entry separate from the current capture. Never invent a matching context.
Document missing images or unsupported checks as gaps. A measurement alone can reveal a difference.
It cannot establish a paired comparison.

The command writes a new `page-audit.json` beside the draft. It preserves the draft and rejects an existing output.
Render and inspect the reports from this file. Use the [single owner summary](phase2-summary.md).
Only paired, measured differences within approved scope can produce pending fixes.
Keep conflicting properties, duplicate findings, ambiguous objects and unverified changes out of the plan.
Keep earlier decisions and deferrals. Approval of the style alone cannot authorize implementation.

## Check later captures

Use the original structural paths in [Phase 3 measurements](implementation-evidence.md).
If a selected control moves, record its historical selector and verify its new source binding.
A different selector alone cannot authorize a substitution.
Use the complete collector sample for each comparison, including `buttonInventory` and `componentInventory`.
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
The dashboard separates the latest edit from a later recheck of the same worksheet and source.
A recheck changes the measured totals without increasing the edit count. A cached result cannot replace fresh evidence.
Review all open rows. Missing or stale evidence cannot restore an earlier pass.
Standalone approvals and earlier packs retain their original checks. They have no worksheet coverage claim.

For unsupported surfaces, record coverage gaps. Do not infer counts from labels or guess a button's purpose.
Collect the relevant state through authorized navigation. Use [output checks](phase4-protection.md) for email and report renders.
