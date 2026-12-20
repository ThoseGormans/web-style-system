# Brand, component and symmetry contract

Use this when defining or checking a site's approved visual language. Consistency means matching approved semantic roles and component variants across their consumers. It does not mean identical styling for every object or forced geometric symmetry when content needs a different layout.

## Two change scopes

| Scope | Permitted once explicitly accepted | Still preserved |
| --- | --- | --- |
| Format review, the default | Named existing selectors/states; approved font family/size/weight, text color and scoped action-control colors | Markup, composition, copy, assets, meaningful fills, dimensions, spacing, geometry, order and workflows |
| Component alignment | The above plus named component/layout properties, variants, symmetry groups, responsive rules and tolerances | Copy, icons/assets, meaning of states, routes, action/field order, validation, permissions, business logic and data |

A request to propose symmetry authorizes investigation and a concrete recommendation. Applying proposed geometry requires acceptance of that rule/scope, unless already authorized in the session. Record the exact selectors/components, properties, baseline/proposed values, affected pages, responsive behavior, exceptions and acceptance evidence. Do not ask again for already authorized work. Existing project release rules remain separate.

## Define positive usage rules

| Family | Required definition and examples |
| --- | --- |
| Brand/theme | Logo variants and clear space; semantic color roles; surface/text/border/interaction/status/chart usage; approved light/dark themes and contrast evidence. A color swatch alone is not a usage rule. |
| Typography | Site H1/H2/H3/body roles, size/family/weight/leading, actual CSS token/class and use/avoid examples. Ordinary body/table/chart/form/help/status/navigation/button labels share the body-size token unless a named exception is accepted. |
| Actions and links | Primary, secondary/Cancel, destructive, tertiary, icon, selection, disabled, busy, focus and error treatments. Preserve labels and behavior. Cancel is enabled secondary; a navigation link is recognizable as navigation. |
| Forms | Label/value/help/error treatment, required/optional cues, grouping, control height and focus. Do not alter required fields or validation to fit a visual recipe. |
| Cards and groups | Purpose, padding/gaps, icon/image treatment, text hierarchy, intended equal edges/heights and allowed content-driven differences. Keep meaningful icon and card fills. |
| Tables | Named standard-data, report/financial and compact variants where actually needed; header/body/row-title/numeric roles, alignment, density, borders/striping, totals, sorting, selection and responsive overflow. Compact density is not permission to shrink ordinary text. |
| Charts/media | Actual chart types, units/scales/series meaning, label/value/legend typography and colors; image roles, fit/crop, alt purpose and loading/missing treatment. Do not invent an inspected chart type or recreate a logo/icon. |
| Header/footer/navigation | Shared component and approved variants, logo/avatar/icon preservation, heights/padding, content rails, alignment, active/focus states, sticky/fixed behavior and responsive transitions. A report print footer may differ from app navigation by an explicit variant. |
| Feedback and overlays | Dialogs/portals, loading/empty/error/success and unresolved-data states. Known data stays visible while uncertain values remain unconfirmed. Genuine retry and stale post-save refresh remain usable. |

Every rule has a stable ID, purpose, exact token/component binding, states, approved values, usage example, exception/approval status and reference evidence. Use named approved variants rather than ad hoc page overrides. Record unknown or not-applicable families honestly.

## Measure symmetry in context

Define each comparison group: which sibling cards, button group, table columns, content rail, header/footer or repeated page recipe should align. Record the reference viewport/state, CSS measurements, accepted tolerance and intended responsive changes. Do not derive exact CSS values from screenshot pixels alone.

Check shared left/right edges, grid tracks, consistent gutters, padding, component radii, label baselines, control sizes and icon/text alignment. Equal-height cards belong to a named comparable group; do not stretch unrelated content, crop text, add empty wrappers, remove icons or change content to force equality. Separate intended equal dimensions from legitimate content-driven height. Compare states and responsive breakpoints independently; a desktop match does not establish mobile alignment.

For tables, distinguish header from body and numeric from descriptive columns. Apply the approved variant across all its consumers, including totals, empty/loading/error rows and nested report tables. Verify meaningful column widths, numeric alignment, full labels, focus and horizontal/vertical scroll. Do not silently replace a table with cards, hide columns, truncate meaning or reduce font size to conceal overflow. Propose a responsive variant when needed.

For headers/footers, compare the whole shared frame and selected state, not just a logo crop. Preserve navigation order/destinations and meaningful icons. Fixed elements must not cover content, focus or final actions. Keep print/report and app-navigation variants distinct.

### Text placement in repeated components

In Phase 1, pick the reference consumer for each repeated detail summary or table variant. Identify where the first line starts on **both axes**. For a summary beside an image, for example, the owner might choose the top and leading edges of the text pane for the title and a shared leading edge for its metadata. Record the inset from each named edge, the gaps between fields, and where a wrapped value resumes beside its icon or label. Document approved changes at narrow widths, in right-to-left layouts where supported, or when an optional field or action disappears.

Compare the same fixture on the detail page and each in-scope subpage that repeats the summary. Include a short text group beside taller media, then a title or value that wraps. At matched viewport, state and scroll, measure from the local pane or cell's inner border edge to the first rendered text line in CSS pixels. A browser text range can measure that line even when its wrapper fills the pane. Use the same text, edge and measurement method in both renders. A matching left inset can coexist with a different top inset. For tables, use the [cell comparison](tables-and-pagination.md#compare-text-placement-in-a-tall-row).

Put labeled reference and candidate crops together in the human report, with the expected and observed insets and the approved tolerance. Record the result per consumer. In a one-page Verify run, compare the selected page with its approved specimen and identify siblings still unchecked. Where a capture shows drift but its scale, reference or measurement is unavailable, describe the observation and leave the numerical comparison **Unverified**.

## Audit and implement without false passes

Link each confirmed mismatch to a rendered page/state/viewport, actual selector/component, current measurement, expected accepted rule, evidence and affected consumers. If only source evidence exists, mark it source-only/candidate. The current page-audit helper supports layout, symmetry, color, table and frame findings as `kind: "other"`; identify their specific category through the rule ID and object description rather than inventing unsupported schema values.

Check visual fit independently: clipping, split words, overlap, overflow and hidden controls remain failures even when type or geometry equals the reference. A reference can itself contain a documented unresolved issue. Fix only within approved scope; otherwise retain a concrete recommendation and decision. Unknown role, unavailable rendering and inaccessible state are not passes.

Use one shared approved component/token treatment and verify all affected page families, portals and late-loaded states. Do not silently normalize functionally different controls or hide real data failures. Preserve exact copy, data and behavior in matched baseline/implemented fixtures. Source binding, numerical conformance, readable fit, local verification, deployment and owner acceptance are separate statuses.
