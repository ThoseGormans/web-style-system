# Visual standards for an individual object

Owner Phase 1 defines what the owner wants to see. A captured value describes an example. Only an explicit decision can make a proposal a standard. Keep the project's design choices and exceptions private to that project. A lesson about missed coverage may improve the skill without turning a project's chosen look into a default.

## Prepare a review

Use the [guided workflow](workflow.md), [object worksheet](object-inventory.md) and [shared component rules](component-standard.md). New `stage1.py init --guided` drafts set `worksheet.standardVersion` to `visual-standards/1`. Keep the original manifest and receipts of every existing review. If an older checkpoint needs a fresh blank worksheet, use `init --guided --historical` for that draft only. Never remove a version from a saved package. Keep [migration](v12-foundation.md#reversible-migration) explicit and reversible. Resume the same checkpoint after interruption. Restore missing files from the exact saved version. Never restart, infer prior decisions or synthesize evidence.

1. Keep one coverage row per applicable condition. Use the existing page ID, system, route, view ID, component, role, fixture, state, theme, viewport and scroll. Distinguish full screens from individual views and shared layouts. Include the relevant engine and renderer revisions when known. A page or a parent can itself be an object.
2. Give each instance a stable `objectId`, a distinct selector and the applicable shared `styleIds`. Reuse the original rule and token. Record the actual source of each property and applicable overrides using the worksheet's source evidence. Include the parent, adjacent element or grid track used for a comparison, even if it has no applicable rule. Identify repeated cards or controls separately.
3. Put a `visualStandards` list on the applicable worksheet rule. For each mapped occurrence, enter one case with its local measurements. The free-form `kind` and owner-facing `label` can describe a new type without changing the format. Use the rule's `useWhen` to explain the affected uses. Include new layout or renderer targets only within explicitly authorized `component-alignment` scope. The narrower formatting workflow retains its CSS limits.
4. Use [paired rendered examples](design-capture.md) for both the full view and the individual object. Include the exact occurrence and its references in the preview's `objects`. Use the preview ID with its device suffix. Each CSS measurement needs the matching specimen for that selector and rule. Never present a drawing or a screenshot from an unrelated condition as measured evidence.

This fictional fragment belongs on a shared action rule that already defines `font-size`. The numbers illustrate one proposed decision. They carry no authority elsewhere.

```json
{
  "visualStandards": [
    {
      "conditionId": "invoice-mobile",
      "objectId": "pay",
      "kind": "action",
      "label": "Pay invoice",
      "previewId": "billing-open-mobile",
      "measures": [
        {"metric": "css.font-size", "label": "Text size"},
        {"metric": "gap-below", "to": "balance", "referenceLabel": "Balance",
         "label": "Space below", "expected": 12, "unit": "px", "tolerance": 0},
        {"metric": "align-left", "to": "balance", "referenceLabel": "Balance",
         "label": "Left edges", "expected": 0, "unit": "px", "tolerance": 0},
        {"metric": "width", "comparison": "minimum", "expected": 96, "unit": "px"},
        {"metric": "fact.focus", "label": "Keyboard focus", "gap": "No keyboard example was available."}
      ]
    },
    {
      "conditionId": "invoice-offline",
      "objectId": "pay",
      "kind": "action",
      "label": "Pay invoice",
      "gap": "This view could not be reached offline."
    }
  ]
}
```

## What to cover

| Object or condition | Decisions to show when applicable |
| --- | --- |
| Pages, shared headers, footers, navigation, sidebars, groups, sections, cards and panels | Gutters and boundaries, nested insets, symmetry, repeated spacing, row and column gaps, shared edges, fixed or sticky placement, absolute anchors and reflow |
| Titles, headings, body text, labels, descriptions and links | Family, size, weight, style, line height, letter spacing, emphasis, alignment, wrapping, overflow, truncation and heading rhythm |
| Fields, selectors, checkboxes, radios, buttons and icons | Label distance, field spacing, padding and margins, icon spacing, control dimensions, hit area, focus visibility, contrast and feedback |
| Tables, headers, rows, columns, pagination, images, illustrations, charts and indicators | Grid relationships, number alignment, date and currency formats, proportional sizing, cropping, captions and meaningful alternatives |
| Dialogs, drawers, menus, tooltips, notifications, loading, empty, error and success displays | Placement relative to the trigger, layering, foreground and background colors, borders, transparency, radii, shadows, visibility and reading order |
| Reports, PDFs, emails and supported templates | Use the actual renderer and output context, native or shared values, page boundaries, units, value formats, accessibility and real paired output examples |

Compare desktop, tablet and mobile for each browser view and meaningful state. Include applicable light and dark themes, hover, focus, selected, active, disabled, expanded, collapsed, validation and error states. Use distinct rows for roles, application modes, data and content lengths. Optional `visualContext` on the coverage row and matching preview context records `breakpoint`, `orientation` (portrait or landscape), `zoom` and `textScale` (positive percentages), `content`, `permissions` and `mode`. Omission means unspecified. The static browser helper does not simulate additional interactions, zoom or protected access. Supply inspected, matching evidence from an authorized renderer or record a gap. An unavailable condition needs a reason and approval impact in coverage. Never assume that an unchecked size, state or permission is covered by another.

## Measurement contract

- `css.<property>` references the existing canonical declaration. The register keeps its binding, resolved value, current and proposed measurements and source where available. Use CSS for typography, appearance, min/max sizes, padding, margins, positioning and responsive rules. Avoid duplicate declarations or separate copies for consumers. Demonstrate the active property in the proposed specimen.
- Both preview sides give the same object's measured `box` with `x`, `y`, `width` and `height` in CSS pixels at 1× capture scale, and `styles` for requested CSS properties. Include `rootFontSizePx` when resolving rem units. Use `x`, `y`, `width`, `height` or `aspect-ratio` for direct measurements. Ratios use `ratio`.
- A relationship includes `to` and `referenceLabel` for the other object in the same condition. Use `gap-left`, `gap-right`, `gap-above` or `gap-below` from the reference to the target. Overlap gives a negative gap. Use `inset-left`, `inset-right`, `inset-top` or `inset-bottom` for the distance inside a parent edge. For `align-left`, `align-right`, `align-top`, `align-bottom`, `align-center-x`, `align-center-y` or `align-baseline`, subtract the reference coordinate from the target coordinate. Supply both measured `baseline` values for text. For `width-ratio` and `height-ratio`, divide target by reference. Record a relationship once.
- Other renderer measurements use `fact.<name>` with a plain label. Supply `facts` on each side of the preview object, keyed by name. For example, `"facts": {"price": {"value": "£42.00", "unit": "text"}}` describes a displayed value. Use exact text for inspected wording, formatting or behavior. Numeric facts can use px, pt, mm, em, rem, %, ratio, count, ms or deg. These are supplied observations. The guide does not independently measure accessibility or validate a renderer's assertions.
- A numeric proposal needs `expected`, `unit` and explicit `tolerance` in that unit. Zero means exact. Alternatively specify `comparison` as `minimum` or `maximum` and omit tolerance. Use a documented limit. If unknown, replace the target with a specific `gap`. Never round away a mismatch. Resolve conflicting targets before approval or separate genuinely different conditions.

## Decisions, changes and recovery

Follow the [design guide](design-guide.md). Show the paired examples and what each group affects, explain deliberate differences and list unknowns separately. Preserve David's final visual and usability acceptance. Offer the complete package and individual adjustments. Use the generated copyable prompt for each owner action. Stop or pause immediately when requested and otherwise continue within the authorized scope. Approval alone grants no edits or publication.

For a requested amendment keep the previous approval receipt and add a fresh rule ID. Its `amends` object specifies the earlier `id`, `version`, receipt `sha256`, exact replacement `conditions` and owner-facing `reason`. Bind the previous decision through the existing inventory and the proposal through `proposalReview`. Show the old decision alongside the proposed change. Explicitly demonstrate every previous property for each affected instance. The automatic replacement path covers complete CSS replacements for named conditions only. If a previous exception or partial replacement makes that ambiguous, preserve the original, record the conflict and obtain a separate scoped resolution. Never combine overlapping replacements. Unchanged conditions retain the original decision. A deferred, declined or retained proposal cannot silently supersede it.

The private `DESIGN-COVERAGE.json` stores versioned observations, proposals, reference rows, image hashes and uncovered worksheet rows. Empty or partial coverage confers no extra approval. Separate declined, deferred, retained, approved and approved-exception decisions through the existing register and receipts. After approval, `guided.py standards STATE` rechecks the frozen package and returns the scoped records. Use the same object, condition, rule and version keys in the [V12 records](v12-foundation.md) and read-only audit handoff. Keep unverified measurements open. Discovery, verification and independent review each supply evidence. Release requires independent replay and separate owner permission.
