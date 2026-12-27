# Show a design difference

Review every affected page, report and email after creation or an update. Respect the owner's Verify opt-out.
Use private test data. Never send an email, publish a report or change a style instruction during review.

1. Find the approved Phase 1 rule, scope and exceptions for each affected item.
2. Render that item with the same data, role, state, size, scroll, theme and renderer as the approved view.
3. Compare the approved design on the left with the current render on the right.
4. Show both labeled images in the reply when supported. Link the private report and dashboard.
5. Name the item and explain the visible effect. Include the expected and measured values when available.
6. Recommend the shared component or stylesheet correction. Confirm any additional work before editing.
7. After an authorized fix, repeat the checks for each affected use.

> Web Style System found smaller text in the Orders heading.
> The approved size is 16px. The page uses 14px. This can make the heading harder to read.
> Restore the shared heading style and check the other pages that use it.

## Web pages

Run [Verify](verify.md) on the affected pages and states.
The private `PAGE-VERIFICATION.md` opens with measured differences and labeled pairs.
Use the [visual comparison guide](verify-visual.md) for annotations.
The page before the edit can help explain a change. Only an approved reference can establish a match.

## Reports, PDFs and email previews

Use the actual print output, rasterized PDF page or authorized email preview. Save each view as a local PNG.
An HTML template alone cannot verify a delivered layout. Never substitute a worksheet inspection page.

1. Resolve the standard with `python -B scripts/guided_packages.py verify-standard PROJECT --checkpoint STATE.json`.
2. Find the selected rule and the approved reference for this view.
3. Check the current capture conditions independently. Include all matching context fields, including bounds, origin or scale when present.
4. Record the current PNG and all relevant source files with SHA-256 digests in a private project-relative JSON file.
5. Run the comparison from the installed skill directory.

```sh
python -B scripts/verify_review.py --project PROJECT --input private/output.json
```

Replace the example identifiers, context and digest placeholders with the actual records.
Use `email`, `print` or `generated-pdf` for `system`. Set `fictional` to true for training data.

```json
{
  "standard": {"kind": "checkpoint", "file": "private/review.json"},
  "fictional": false,
  "label": "Order confirmation",
  "rule": "TITLE-01",
  "context": {
    "system": "email", "page": "order-confirmation", "role": "guest",
    "state": "default", "fixture": "sample", "theme": "light",
    "engine": "preview", "renderer": "preview-1",
    "viewport": {"width": 390, "height": 844}, "scroll": {"x": 0, "y": 0}
  },
  "sources": [
    {"path": "emails/order.html", "sha256": "TEMPLATE_DIGEST"},
    {"path": "styles/shared.css", "sha256": "STYLE_DIGEST"}
  ],
  "current": {"path": "private/current.png", "sha256": "CAPTURE_DIGEST"}
}
```

Repeat for each affected view. Set `current` to `null` when the render is unavailable.
The helper stores the pair and pixel comparison under `.local/web-style-system/v2/output-reviews/`.
It refreshes the configured local dashboard. The dashboard shows these reviews separately from page edits.

**Adjust** means pixels differ. Inspect the highlighted area before attributing the change to a style rule.
**Match** covers only the pixels in this view. Check behavior and accessibility separately.
Report missing, stale or incompatible evidence as **Unverified**. Name the missing evidence and keep the decision open.
