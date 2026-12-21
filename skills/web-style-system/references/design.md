# Define the site's visual standard

Apply [Button Alignment and Padding](button-alignment.md) to every action. Verify the rendered content before owner review.

This is Phase 1 of the [four-phase workflow](workflow.md). Use `STYLE-STANDARD` filenames. The default format-only document/PDF is **CSS Format Review**; an explicitly scoped broader component standard is **Visual Style Standard**. Its output is a measured rulebook, shared CSS and verified annotated examples. `AFFECTED-PAGES` and implementation/release evidence belong to later stages. Read [consistency.md](consistency.md) for brand/theme, table, header/footer and symmetry rules.

Use the [site decision sheet](../templates/COMPONENT-DECISIONS.md) in the Phase 1 packet. Show the owner the complete table and pager on representative consumers, plus typed examples and distinct decisions for appearance, behavior and formatting. See [approval examples and evidence](component-standard.md).

## Establish the source of truth

For forms show the [five states](required-fields.md#state-matrix) and [visual examples](../examples/required-fields/specimens.html). Compare normal, focused, missing, invalid and corrected views using actual project tokens. Show focus with an error, one resolved error beside an unresolved one, optional and conditional controls, a group and custom picker at desktop and narrow widths. Use the [fictional exercise](../examples/required-fields/index.html) for illustration. Keep the existing layout and record separate permissions for presentation, copy, semantics and validation.

Use the supplied brand guide, approved package, or latest approved reference. Record which version governs. If none exists, propose a direction from the site's current logo, colors, and component language and label it **Proposed** until the designated owner approves it.

Separate three views throughout the review:

- **Observed:** what the inspected site currently does, with evidence.
- **Proposed:** what the skill recommends and why.
- **Approved:** what the designated owner has explicitly accepted, including scope, date, and exceptions.

An observed majority is evidence, not authority. Consider accessibility and brand fit within the agreed property scope. Record unresolved alternatives; do not silently merge meaningful colors or treat generic design advice as authorization to change the composition.

## CSS format contract

This narrower contract governs **format-only** work. Write the proposed allowlist before rendering changes: exact existing selector/component, state, property, baseline value, proposed value and approval status. The default candidate properties are `font-family`, `font-size`, `font-weight` and text `color`. A specific action control may additionally list `background-color` and `border-color` when its color treatment is explicitly in scope. This is a candidate list, not blanket permission to alter every element or color. Broader component alignment requires the separate explicit scope defined below.

Keep all unlisted properties unchanged. In particular, preserve `line-height`, letter spacing, padding/margins/gaps, dimensions, borders/radii, layout/display/position, alignment and responsive behavior unless separately authorized. Preserve meaningful surface/status/selection fills; permission for one button's color does not extend to cards, navigation, icons, badges or chart series.

Lock markup and component composition, content/copy, field/action order, compact metadata/icon representation, images and colored icons. Add no explanatory text to the rendered application, no extra labels, groups, cards, wrappers or reflowed metadata. Retain existing equal boxes; changing geometry to create new symmetry is a separate recommendation until the relevant component-alignment rule is accepted. Do not paraphrase. A verified typo correction is separately reported and approved, not bundled into formatting.

Preserve existing inline style and presentation attributes byte-for-byte, including original SVG classes, paths and color attributes. Existing component CSS/assets stay in their original order; append the single shared override after baseline styles. Do not add per-page or inline overrides. A text-color change on an ancestor must not recolor an icon using `currentColor`; check computed icon `color`, `fill` and `stroke`, not only unchanged image/SVG identity.

Typography can change wrapping or intrinsic height. Report that measured impact and preserve the existing layout constraints; do not compensate by resizing boxes, rearranging content or reducing unrelated text. Keep any geometry proposal outside the format candidate.

## Approved component alignment

When the owner explicitly requests and accepts broader alignment, extend the standard with the named rules in [consistency.md](consistency.md). Define approved brand color/theme usage, table variants and their consumers, cards/symmetry groups, shared headers/footers, spacing/alignment properties and responsive recipes. Record exact allowed properties, states, tolerances, references and exceptions. This scope can include geometry or shared component treatment; it does not permit changing copy, icons, meaningful status semantics, routes, task order, requirements, permissions or data.

Show concrete page and component examples so the owner can judge the proposed alignment. Keep proposed geometry unapproved until accepted; then apply the accepted values without requesting the same permission again. No new page-specific style forks or silent small-font exceptions should replace shared rules. New markup/classes must be explicitly scoped and verified for behavior rather than forbidden categorically or assumed harmless.

## Semantic typography roles

Choose the site's H1, H2, H3 and body size tokens explicitly, with a clear heading hierarchy; record their exact proposed/approved values in that site's pack. Reuse its existing font stacks. This reusable skill does not prescribe one project's numeric scale or branding for other sites. Heading weights and permitted body/label emphasis are separate named role values; emphasis does not create a smaller text size.

| Visual role / token | Use when | Correctness check |
| --- | --- | --- |
| H1 / page-title size | Principal title of the current page, view or report | Context establishes the principal title; avoid treating every prominent product/value as H1 |
| H2 / section-title size | Major section within that page/view/report | Introduces a real section, not a column, status badge, control or category value |
| H3 / subsection-title size | Subsection within an H2 section | Its parent section and content grouping justify the role; it is not a convenient intermediate font size |
| Body / base size | All ordinary non-heading UI text, including buttons | Every listed ordinary text role resolves to this same site body-size token |

The **same body size** applies to paragraphs/summaries, table column headers, table body and row titles, chart category/tick/value/legend labels, form labels/values/placeholders, help, status/date text, navigation labels, secondary text and all button labels. A `small`, `th`, `strong` or button tag does not grant a size exception. Role-specific weight may distinguish a label/header from ordinary body copy; preserve approved colors and icon meaning. Do not silently shrink help, badges, table labels, navigation or chart text to fit. Keep existing line-height/layout declarations locked unless separately authorized, and report clipping/reflow for review.

Keep **size conformance**, **semantic usage** and **visual fit** as separate checks. A correct computed size does not pass visual fit when a cell clips text, a badge splits inside a word, labels overlap or a control hides content. Check individual objects as well as document overflow. Record the affected object and an explicit wrapping/space recommendation; leave geometry changes unapproved when outside the format contract. A readable guide may faithfully show an unresolved application fit problem, but must label it **Needs review** and never present it as an accepted implementation.

Only explicitly named, justified value/KPI exceptions may use another non-heading size. Record exception ID, semantic purpose, exact selector/context, value and owner review/approval state; unreviewed exceptions remain recommendations. Do not classify an ordinary count, date, row label or status as a KPI merely to bypass body consistency. Equal body and button size remains the default unless the owner explicitly accepts a scoped exception.

Record the **observed DOM tag** separately from the **intended visual role and context**. Infer neither from font size alone. An existing H2 tag may be a visually misclassified label, and a table `th` remains ordinary table text. A CSS format review records the discrepancy without retagging the DOM, adding headings or changing copy; semantic markup repairs are separate Recommendations.

Include a local role/object conformance table, linked to measured callouts:

| Object / context / state | Observed tag | Observed role / size | Expected role / resolved size token | Recommended existing CSS/class/selector | Result |
| --- | --- | --- | --- | --- | --- |
| Existing table category, such as Design | Record actual tag | Record measured role/size | Body / site body-size token | Actual table row selector | Correct, Adjust or Context unverified |
| Same category in chart legend/bar label | Record actual tag independently | Record measured role/size | Body / same site body-size token | Actual chart-label selector | Correct, Adjust or Context unverified |

Show exact measured and expected sizes with units as well as token names. Use **Correct** only when context supports the role and the measured value conforms; use **Adjust** for a verified role/value mismatch; use **Context unverified** when semantics or measurements are missing. Record approval separately: Correct against a Proposed scale does not mean owner-approved. Compare the same category label in table and chart callouts so consistent body treatment is visible. Recommended selectors/classes identify existing source; adding a class or retagging is outside a format-only review.

### Decide what deserves a heading

Start with the task the person came to this view to do. Read the visible titles in order, then inspect the headings and levels available to someone navigating by heading. Can they tell which page they are on and find the section they need? For a proposed heading, identify the content it introduces and its parent section. For supporting text, identify the field, value, instruction or action it explains. Inspect visually prominent plain text as well as elements exposed as headings. If the task or grouping is ambiguous, record the question for the owner.

For example, “Studio visit” could be the main title on a booking detail page. On its rescheduling form, “Reschedule visit” may better identify the task while “Studio visit” identifies the booking. “Available times” can introduce a section when it groups several scheduling options, or serve as a field label when it names one selector. In Phase 1, show the owner both views and explain the proposed roles using the visible content and task.

## The style standard

Use the [object catalog](object-catalog.md) as supporting evidence. The review explains each role through measured object images, baseline/proposed formatting, exact values, stable rule IDs, provenance, status and preservation checks. Include observed locked values where useful, clearly distinguishing them from the change allowlist. Link observations instead of repeating an audit log or mixing in a page-adjustment inventory.

Use the structured site records as the source for generated documents. Populate observations from evidence; keep chosen proposal values distinct from measurements.

The specification should communicate:

1. Project, review scope, roles, viewports, reference, and coverage gaps.
2. Brand basis and approved or proposed visual principles.
3. Site-chosen H1/H2/H3/body tokens and usage, one ordinary body/button size, explicit KPI exceptions, allowed color changes and locked values.
4. Existing component roles and states, with actual specimens and supporting observations.
5. Exact baseline-to-proposed values and role/object conformance by context/tag/selector/state, with approval status separate from correctness.
6. Preserved copy, assets/icons, meaning, order and workflows; geometry/structure locks or exact approved component-alignment differences.
7. Checks, coverage gaps, unresolved questions, owner acceptance and separate unapproved Recommendations.

Use the actual existing renderer/source DOM and baseline stylesheet. Format-only work adds one small shared override containing only allowlisted changes and keeps the renderer unchanged. Approved alignment uses the real shared components and accepted scope. Record provenance; do not substitute simplified HTML or recreated iconography and call it faithful. If the real baseline cannot be rendered, document the gap and use observed captures. An independently fictional demonstration illustrates the workflow, not preservation of a private application. Keep site values in the site pack, not the reusable skill.

## Annotated visual guide

Lead with object-focused evidence from the actual renderer and numbered callouts or arrows. A reader should see which role applies and exactly which formatting changes. The button catalog uses **component-only crops of actual rendered buttons**, including their existing text/icons/border, with baseline/proposed details at a readable scale. Do not surround button specimens with an app header/footer, form or invented context page. Broader page annotations may explain non-button objects, but they must not substitute for the isolated button details.

Each sheet identifies its title, style-pack version, **Observed**, **Proposed** or **Approved** status, source/date and verification scope. Record mixed-status material per panel/callout. Approved means explicit owner acceptance of that scope; a source file or existing screenshot does not confer approval.

| Visual coverage | Show and explain without redesigning |
| --- | --- |
| Branding and typography | Logo/artwork, semantic colors, page/section/card titles, summaries, body, help, captions, labels and numeric text; show which role applies where |
| Actions and navigation | Cropped actual primary, enabled secondary, destructive, selection and disabled buttons; retain icons/labels/states. Inspect existing navigation without adding a shell to the button catalog |
| Tables | Each supported table structure; headers, row titles, body, numbers, units, dates and status use the same body-size token, with named weight differences |
| Forms and feedback | Existing labels, values, help, errors and reachable states; preserve grouping, wording and composition |
| Graphs and media | Chart/category/tick/value/legend text shares the body-size token; classify real chart section headings by context. Preserve original images, fit, icons, series meaning and colors |
| Composition | Record existing gutters, spacing, alignment, equal boxes, borders and surfaces as locked evidence; geometry ideas belong in Recommendations |

Cover as much as the actual source and permitted rendering support. Maintain a small coverage map linking each supported role to a sheet/example and marking source-only, unverified live, not observed or not defined. Do not invent chart families, states or approvals merely to fill the guide.

Callouts identify observed tag, intended role/context, exact existing CSS class/selector, rule ID and conformance result. Include measured/expected font family, size, line height and weight plus relevant colors/spacing; label changed and retained values. Make equal body-size usage visible across tables/charts/forms/buttons rather than documenting silent small-text variants. Keep annotation labels in the report and link crops to actual objects. Preserve original colored icons/images.

Keep source stylesheets and the small shared override available as readable appendix/download material, with clear baseline provenance. Use a normal readable PDF page size and embed screenshots/fonts for offline iPhone review. Record browser viewport separately from physical PDF size. PDF captions are document typography, not evidence of the application's font. Put **Recommendations** in a clearly separate unapproved section/document, excluded from the applied override.

## Measured callouts

Capture the rendered DOM geometry and relevant computed properties in the same viewport, state and scroll conditions as the screenshot. Record the browser engine, CSS viewport, raster dimensions, screenshot mode/crop, scroll offset and scale/device-pixel ratio where available. Keep only sanitized geometry and styles, not private page text or HTML.

Use the real element's bounding box to place a callout. Convert CSS coordinates into screenshot coordinates using the capture's scale and crop origin; for full-page captures, account for the page scroll origin. Validate boxes against the image bounds and visually inspect that every arrow/number points to its stated object after scaling or cropping. Label any enlarged crop and its scale. Do not draw an apparently measured arrow from guessed coordinates, or present stylesheet declarations as computed browser values. If geometry is unavailable, use a clearly labeled unmeasured specimen without a claimed DOM target.

Document declared rule values and actual computed values separately, including inheritance, state overrides, browser-resolved font stacks and rounding differences. A computed `font-family` stack does not establish which font face loaded. Resolve material discrepancies before claiming the example follows the standard; record any remaining unverified values explicitly.

When a native PDF export is part of the existing visual system, label its font roles and measurements as native PDF points rather than browser CSS. Use top-left page coordinates for atlas annotations, converting bottom-left PDF rectangles first. Do not invent CSS classes or line-height measurements for native text. Keep native export styling distinct from the guide's own caption typography.

## Components and design values

Map semantic role names to existing components/selectors and tokens. Do not introduce new application classes, wrappers or structural values merely to demonstrate a CSS format proposal. Keep allowed changes in the shared override; inherited/locked values stay in the baseline.

Document state differences explicitly. The approved appearance should include hover, keyboard focus, selected, disabled, loading, empty, and error states where applicable. An inaccessible proposal remains a recorded finding even if its appearance is approved.

Reference the real React/Vue/framework component or existing renderer. A generic HTML showcase can explain an abstract role but is not evidence that the actual page was preserved.

Do not rename action labels, move tasks, add/remove fields or labels, change validation, alter destinations or introduce interactions. Layout, copy and icon-representation changes require a separate scope decision.

## Render and review

Render baseline and proposal through the same actual renderer, fixture, assets, viewport, state and scroll position; apply only the small CSS override. Verify exact static strings/fixture values, DOM composition, original inline/presentation attributes, SVG path/class counts/colors, assets, meaningful fills, ordering and locked values. Check every sampled ordinary text and button label against the same body-size token; verify H1/H2/H3 usage by context, not tag/size alone, and enumerate exceptions/unverified objects. Compare typography-induced wrap/height effects explicitly. Keep privacy-safe assertions/hashes rather than private DOM/text dumps.

Use the same authorized fixture on both sides. If synthetic data is needed for privacy, bind it through the unchanged existing renderer on both sides and label it in the report. Do not change copy, substitute assets or add explanatory labels inside only one version.

Inspect the generated HTML in a browser at the intended widths. Render and inspect every PDF page for readable screenshots/annotations, clipping, overlapping callouts, complete CSS and missing images. Check that the report and preview are readable and that content is escaped. Keep missing component states visible as review gaps rather than fabricating captures.

Present the supplied or latest approved reference and actual rendered proposal together, clearly labeled. Record matching viewport, theme, state, and scroll conditions. Explain intentional proposed changes and legitimate dynamic-data/rendering differences. Do not call a proposal a match to an unavailable approved reference.

## Recommendations and advisory sources

Place layout/geometry, copy, grouping, asset/icon and broader redesign suggestions in separate **Recommendations**, marked unapproved and excluded from the format override. Preservation checks must pass even when a generic design heuristic suggests another composition.

When the user names BuildWebApps or BuildiOSApps, discover what is actually available and consult relevant guidance only as advice. Record the plugin/skill name, availability, material consulted and advice used or declined. Do not silently install plugins, upload source/captures, start native iOS conversion or let outside heuristics expand scope. Report an unavailable tool honestly and continue the authorized CSS review with available evidence.

## Approval and later reuse

Offer the project owner or designated approver [the complete guide](design-guide.md) first. A single approval covers the listed uses. For requested adjustments or individual review, use the [saved groups](phase1-bulk.md). Record decisions, author and date. Leave rejected and deferred proposals out of the approved changes. Present a revised package for approval when the proposed styles or scope change.

Once approved, keep one site style pack with its specification, named design values, real component references, page recipes, and current visual reference. Generate short AI rules pointing to that pack. Preserve the site's existing `AGENTS.md`/`CLAUDE.md` instructions; insert a clearly bounded section rather than replacing the files.

Suggested site AI-rule content: read the approved specification before UI work; reuse the approved components and tokens; preserve page/task structure; propose missing components; run relevant local checks; compare reference and actual views; leave acceptance and release authorization with the owner. Keep the generated section under 150 lines.
