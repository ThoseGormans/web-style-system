# Keep every observed object in the review

A new Phase 1 build creates a private `OBJECT-WORKSHEET.json`.
Keep this file with its versioned build.
An illustrated example cannot establish how many buttons a page contains.

## Record each occurrence

1. Capture each permitted page, state, role, viewport, theme, fixture and scroll position.
2. Match each visible object to its reviewed rule IDs.
3. Add the objects to the matching `worksheet.coverage.rows` condition.
4. Keep hidden or unmapped objects visible with an empty `styleIds` list.
5. Run the normal Phase 1 build.

This example shows 2 controls in 1 condition.

```json
{
  "objects": [
    {
      "objectId": "save",
      "selector": "button.save",
      "styleIds": ["action"],
      "styles": {"font-size": "14px"},
      "button": true
    },
    {
      "objectId": "more",
      "selector": "button.more",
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
