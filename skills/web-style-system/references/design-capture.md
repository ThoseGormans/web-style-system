# Capture the proposed design

Use this optional local helper for the browser examples in a Phase 1 design guide. Start with the [authorized inventory](phase-one-source-and-visual.md). Select actual layouts and meaningful states, including repeated tasks, dense content and exceptions. Use representative fictional records throughout. Record which pages and states still need inspection.

## Prepare a private working folder

1. Copy the authorized, settled HTML for each state and its local styles, fonts and images. Keep the original relative layout of the files. Review every copy for private text, account identifiers, values, image contents and embedded metadata. Remove credential material and remote dependencies. Keep all captures outside source control.
2. Place the worksheet's exact `proposed.css` and a UTF-8 `plan.json` beside the copies. Use one plan entry per state, with a unique ID and the same system, page and state as the worksheet. The browser systems are `public`, `authentication` and `signed-in`. A role describes the copied state. The helper never signs in.
3. Give every displayed style its worksheet rule ID and property names. Choose a single visible example with `selector`. For a repeated rule, put its broader worksheet selector in `ruleSelector`. Use `devices` on specimens and alignment groups to match responsive variants. Include at least one specimen at every width. Record short, owner-facing observations in `notes`.
4. For [visual standards](visual-standards.md), add optional `viewId` and `objects` directly to the page entry. Use each object's worksheet ID. Select one distinct, visible element per object at each applicable width. List supported computed properties, or use `[]` to capture geometry alone. Include both ends of each relationship. Limit an entry to specific widths with `devices` when appropriate.

In this fictional example the page contains one title, a row of totals and a color-coded balance. The second specimen represents a rule used by several cards.

```json
{
  "synthetic": true,
  "assets": ["snapshot/site.css", "snapshot/mark.svg"],
  "pages": [{
    "id": "billing-open",
    "viewId": "invoice-list",
    "title": "Open invoices",
    "file": "snapshot/invoices.html",
    "context": {
      "system": "signed-in", "page": "/invoices", "role": "Manager",
      "state": "Open", "theme": "light", "fixture": "Fictional invoices"
    },
    "specimens": [
      {"ruleId": "TITLE-01", "selector": "h1", "properties": ["font-family", "font-size", "font-weight"]},
      {"ruleId": "TOTAL-01", "selector": ".total:first-child", "ruleSelector": ".total",
       "properties": ["border-radius", "padding"]}
    ],
    "objects": [
      {"objectId": "total-open", "selector": ".total:first-child", "properties": ["padding"]},
      {"objectId": "total-due", "selector": ".total:nth-child(2)", "properties": [],
       "devices": ["Desktop", "Tablet"]}
    ],
    "align": [{"selector": ".total", "edge": "top", "devices": ["Desktop", "Tablet"]}],
    "preserveColors": [".balance"],
    "notes": ["The three totals share a common top edge on wide screens."]
  }]
}
```

Use simple local names with letters, numbers, dots, underscores and hyphens. Start each segment with a letter or number. Use forward slashes between segments. List only copied CSS, PNG, JPEG, SVG, WebP, WOFF and WOFF2 assets. Keep each input under 16 MiB. Supply no scripts, private URLs or storage files. The credential checks catch common patterns only.

## Run and inspect

From the installed skill folder, use Node.js 22 or later and an already available, trusted Playwright installation with Chromium.

```sh
node scripts/design-capture.mjs /private/review/plan.json --out captured
```

Add `--channel chrome` or `--channel msedge` for an approved system browser. The output name selects a **new** folder beside the plan. The helper uses independent offline contexts with page scripts and service workers disabled. It serves only the selected snapshot and listed assets from memory. The candidate runs against the same HTML with the proposed stylesheet added inside its own context. The application stays unchanged.

The screenshots cover the full page at 1×, from the top, with reduced motion and the selected light or dark theme. Desktop uses 1440 × 900, Tablet 1024 × 768 and Mobile 390 × 844. These are browser viewport sizes. Verify real devices, forced colors, interactions, focus and motion separately where applicable.

- Check the same page pair at each width. Inspect typography, imagery, spacing, visibility, active states and meaningful fills. Horizontal tables and navigation may show only the first part of an existing scroll area. Inspect its remaining contents separately.
- For each requested object, inspect the same element on both sides. The capture records its box and requested styles separately under `current` and `proposed`. Use the actual measurements for the named view and device only. Record missing evidence as a gap.
- The helper compares visible structure, copy, links, icons, generated content and common state colors. Add project-specific semantic elements to `preserveColors`. It rejects horizontal overflow, new horizontal scroll areas, clipped vertical overflow, extra lines in direct text and displaced alignment groups. For `align`, choose `top`, `bottom`, `left`, `right`, `centerX` or `centerY`. Explicit groups need at least two visible members. The half CSS pixel threshold applies only to this preview check. Never use it to infer an approved tolerance.
- Visible standard buttons use the [default alignment and padding checks](button-alignment.md). Inspect glyphs and artwork as well. Use separate scoped evidence for approved exceptions, unsupported controls, nested text wrapping, occlusion or complex states. The measurements alone cannot certify usability.
- Fix failed previews within the authorized proposal and recapture in a fresh folder. A failed run can leave partial images. Only a completed run writes `preview.json`. Attach its relative path and SHA-256 as `worksheet.designPreviews`. Keep the exact CSS, screenshots and inspection together. Show the current and proposed pages side by side. Owner approval remains separate.

## Other approved capture tools

If Playwright is unavailable, or an application requires a different rendering API, use an existing authorized local adapter with equivalent evidence. Use actual output renderers for email, print and generated PDFs. Do not run application scripts from a copied snapshot or substitute a drawing of a page. Record missing access, unsupported conditions or unmeasured checks as gaps.

Produce a `design-previews/1` JSON record with `synthetic: true`, `cssSha256` for the exact candidate and a `pages` array. Each entry needs a unique ID, title, device, context, two independently captured image records (`current` and `proposed` with relative `path` and `sha256`), specimens, notes and measured checks. Extend the example context with `engine`, `renderer`, `viewport` width and height, and zero scroll x and y. Use `Output` as the device for non-browser renders.

For each proposed specimen record its rule ID, selector, actual rule selector, measured `box` in page coordinates (x, y, width, height) and computed `styles`. Include `rootFontSizePx` for relative type and independently measured `expected` values when the engine resolves relative units or grid tracks. Include `buttonFacts` for actions. Browser receipts need matching `receipt.current` and `receipt.proposed` preservation fingerprints, measured `alignment` deviations, `wrapRegressions` and `proposedOverflow`. Set each of `checks.overflow`, `checks.wrapping`, `checks.alignment` and `checks.preservation` only from the actual result. Leave unsupported previews out of the passing set and identify the remaining gaps.
