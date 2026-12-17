# Mandatory Button Alignment and Padding

Apply this check to every standard action during discovery, design, proposals, audits, implementation, automatic correction and Verify.
Include single controls, pairs, nested labels, icon actions, loading and disabled states.
Preserve approved exceptions in their exact contexts. Never infer approval from existing CSS.

## Geometry in CSS pixels

| Check | Default without a project decision |
|---|---|
| Horizontal and vertical alignment | Center the entire visible group on both axes inside the border |
| Left and right padding | Equal, at least 16 each |
| Top and bottom padding | Equal, at least 10 each |
| Height | At least 44 including borders |
| Icon and label | Center together with an 8 gap and aligned vertical centers |

1. Start with the approved component, typography and spacing. For new controls, use inline flex or grid with centered alignment.
2. Measure the rendered group after fonts and images settle. Include punctuation, symbols, outer characters and icons.
3. Compare each clearance with its minimum. Include the border thickness only when locating its inner edge.
4. Compare opposing clearances. Allow 0.5 px center displacement for rounding. Require equal computed padding without rounding.
5. Compare dimensions within the same approved variant and pair. Allow intentional full width and necessary wrapping.
6. Inspect the actual image for obscured glyphs, icon artwork, uneven space, truncation and focus clipping.
7. Correct spacing or available width within scope. Never shrink approved fonts, hide content, or reduce accessibility.
8. Repeat measurements and visual inspection after every change.

A 16 px CSS declaration can leave less visible space when a glyph overhangs.
Increase both sides equally when needed. Test actual gap support in the target engine.

## Discovery and audit

1. Run collect-dom.js on authorized, sanitized rendered states. Record each button separately, including each member of an actionGroup.
2. Save only reviewed local evidence. Use the following command from the installed skill directory.

```sh
python -B scripts/verify_buttons.py sample.json
```

3. Use optional --policies policies.json for approved geometry keyed by sample component ID. Check the selector mapping for every capture.
4. Record each failing rule, state, viewport, measured values, reference and recommended correction. Keep unknown coverage separate.
5. Repeat for short, long, localized and enlarged labels, icons, pairs, full width, loading, disabled and keyboard focus.
6. Check narrow phones and desktop sizes. Review the first and last visible marks with the owner-approved reference.

Exit 0 requires a nonempty, untruncated sample with every measured button passing. It covers that sample only.
The collector uses text ranges, single-run canvas overhang and icon boxes. It does not segment painted pixels.
Check complex scripts, multiline ink, shadows, interior clipping and icon view boxes visually.
Unsupported native input labels, transforms, generated content, multiple icons and missing geometry remain Unverified.
Do not count invisible, absent, private or untested states as passes.

## Proposals and approvals

1. Treat every generated preview as an internal draft until measured. Never present an unchecked button proposal.
2. Identify button rules with the appropriate button topic or explicit buttonGeometry. Record tag or role for custom actions.
3. Attach the unchanged buttonFacts from the same render to each proposed worksheet callout. Match selector, state, screenshot and bounds.
4. Build the worksheet. The builder refuses missing, invalid, failing or size-mismatched button evidence.
5. Hold any failed or Unverified design. Present only the inspected result beside the reference. Keep owner acceptance separate.

Use approved resolved CSS or scoped buttonGeometry on the rule.
For example, an approved compact variant can use `{"x":12,"y":8,"minHeight":40,"gap":8}`.
Cite the existing decision in buttonApproval for overrides on proposed rules.
Do not invent exceptions. Never rewrite frozen records.
Optional width and height specify expected variant dimensions.
Optional maxClearX and maxClearY bound empty space per side.
Without an approved spacing rule, padding above twice the default minimum triggers review.
Full-width expansion alone does not trigger that check. Inspect excess width against comparable controls.

## Implementation and Verify

Respect the current scope and format-only limits. Request separate authority for layout changes outside that scope.
Use existing permission, exception, source mapping, rollback and recheck controls.
Only correct an identified approved declaration automatically. Leave ambiguous causes for review.
Inspect changed pages and affected siblings. Reject new geometry problems or missing evidence.

The dashboard counts fresh rule observations across retained history. Reused results do not count.
Alignment includes both axes, icon spacing and icon offset. Padding includes symmetry, minimum clearance and excess space.
Report clipping and avoidable wraps as counts. Show Unverified separately.
Automatic success divides corroborated repairs by attempted automatic repairs with an observed button geometry failure.
A zero denominator means Unknown. A successful measurement never grants release permission.
