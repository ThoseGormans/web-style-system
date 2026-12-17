# Audit an existing site

Apply [Button Alignment and Padding](button-alignment.md) to every action. Verify the rendered content before owner review.

## Intake and access

Read the site's instructions and identify the allowed origins and path prefixes, page limit, roles, viewport set, and source of expected branding. Prefer existing approved references over guesses from the current site. If scope is ambiguous, start only with material that is clearly authorized.

Bind scope to the user's request and accepted corrections. State whether coverage includes page templates, object/state variants, every record batch, or a defined combination; record the finite set, known totals and unseen batches. Example viewport sizes or an assistant-generated launch template do not add requirements unless the user adopts them.

For an existing-site CSS format review, read the [format contract](design.md#css-format-contract). Record an explicit selector/state/property allowlist for typography and permitted text/control colors. Inventorying spacing, layout, copy, icons or backgrounds does not authorize changing them. Keep broader ideas as separate unapproved Recommendations, and do not start a page-by-page affected-page audit during Phase 1.

For Phase 2, read [Audit every in-scope page](page-audit.md) and freeze the selected style version and per-rule acceptance. The initial review defines the stylesheet; the later page audit applies that comparison basis without redefining it. Record a prepared launch prompt separately from an executed run.

Use the project's approved authentication method and protected-environment rules. Keep separate contexts or sessions for each role. Never place passwords, cookies, bearer headers, browser-storage dumps, or raw user identifiers in files, prompts, logs, URLs, screenshots, or reports. Do not export session files as a convenience. Use the tool's supported manual login or takeover process when required; do not invent a different credential path.

Confirm successful login with a known route or visible element. Stop on failure; do not run repeated credential guesses. In a live or read-only audit, the only permitted form submission is approved authentication. Account creation, password reset, and MFA changes are separate operations.

## Safe inspection

Inspect rendered pages using the browser and inspection APIs allowed by the current environment. Use repository files and package lockfiles for library/version evidence when available. Never infer an exact framework version from its appearance.

Treat links and buttons as potentially state changing regardless of HTTP method. Prefer known navigation routes. Check entry effects in available source because navigation can trigger requests or writes before a click. During live or read-only review, avoid business actions, data changes and application-form submissions, including validation submits. For a [full Phase 1 review](phase-one-source-and-visual.md), state-changing checks belong in authorized disposable local fixtures with external side effects disabled. Otherwise record the state as uncaptured.

Respect origin/path limits, page limits, and site-specific rate constraints. Group repeated records into representative page types without discarding different roles, layouts, or states. Record skipped routes and reasons. Never follow private identifiers into output filenames or logs.

When the requested scope is **every page**, discover and reconcile routes/page families from available source/router, navigation and sitemap evidence before making a completeness claim. Retain each page/role/state in a coverage ledger, including hidden-by-permission and source-only contexts. Inspect full scroll ranges and every rendered object in the agreed finite record set, including repeated/conditional objects; grouping findings does not reduce inspection scope. Do not silently keep an earlier 20-page cap, stop at the sampler's first 500 elements, or equate a shared template finding with rendered verification of every consumer. A large run may be batched with explicit continuation and unknowns; it is not complete while required coverage is unaccounted for.

When available, collect desktop, tablet, and mobile views around 1440, 1024, and 390 CSS pixels; use the project's actual target sizes when specified. Record viewport height, zoom/device scale where relevant, theme, role, state, scroll position, and evidence capture. Capture supported dark mode and reachable hover, focus, selected, disabled, empty, loading, and error states. Record unsupported or inaccessible conditions explicitly.

Use [the state and capture checks](page-audit.md#before-settling-a-check) before attesting coverage: identify the real scrolling container, distinguish loading from settled content, remeasure lazy updates and verify screenshot geometry. A form control's computed typography still needs inspection when its value is omitted from evidence.

## Inventory checklist

| Group | Inspect |
| --- | --- |
| Foundations | Color roles, type families/scales, spacing, radii, borders, shadows, container widths, breakpoints, icons, logo usage |
| Titles and text | Document title, h1-h6, body, captions, links, lists, code, heading hierarchy, capitalization |
| Navigation | Header, main and side navigation, breadcrumbs, tabs, pagination, footer, skip link |
| Actions | Primary, secondary, cancel, destructive, icon, link actions; groups and relevant states |
| Data | Tables, headers/cells, sorting appearance, cards, lists, badges, avatars, charts, empty states |
| Forms | Labels, controls, required marks, help, errors, grouping, field alignment, existing validation presentation |
| Feedback | Alerts, dialogs, tooltips, toasts, progress, spinners, skeletons |
| Media | Image proportions, crop, loading behavior, alt purpose, icons, logo treatment, video presentation |
| Layout | Page types, landmarks, section order, visual hierarchy, overflow, responsive reflow |
| Interaction | Focus visibility, keyboard reachability, state cues, transition appearance, reduced-motion treatment |
| Content presentation | Existing action wording, date/number presentation and empty/error wording; lock copy in a format review. Report verified typos separately |

## Button and link presentation

Compare each control with its selected style-pack role, purpose and state. A primary, enabled secondary, quiet/icon, destructive, selected or disabled button may intentionally look different. Record whether the actual control remains recognizably actionable, its label/icon is visible, its name is meaningful and its safe reachable focus/selected/disabled cues are distinguishable. Cancel remains enabled secondary unless the actual state says otherwise. A borderless approved action is not automatically a defect, and a button tag alone does not prove button-like presentation.

For links, check whether navigation text is recognizable as a link in context, distinct from ordinary copy, legible and meaningfully named, with the selected style's underline or other approved non-color cue where applicable. Record navigation destination/purpose from safe visible/source evidence; do not activate a business action to classify it. A navigation link may legitimately use a tab, card or button-like presentation. Keep appearance, semantic role, expected behavior and confidence separate; an anchor tag or a color alone is not a passing verdict.

Record button/link presentation, typography, visual fit, keyboard/focus checks and contrast as separate evidence-backed results. If access or state activation would require a prohibited business submission, mark that state unverified and give the reason. Recommendations describe the smallest presentation correction; they do not authorize changing the action, label, destination, task order, data or workflow.

Classify components by purpose and state. A destructive button and a primary save action are not drift merely because they differ. Group findings by meaningful variants, while retaining inspected consumers, object counts and the agreed finite record coverage.

Apply the site's [semantic typography roles](design.md#semantic-typography-roles). Record actual DOM tag, intended role/context and computed size independently. Check H1/H2/H3 usage without inferring semantic role from tag or font size alone. All ordinary text—including table headers/body/row titles, chart labels, forms/help/status/date/navigation/secondary text and buttons—uses the same site body-size token; different weight is not a size exception. Enumerate named value/KPI exceptions and approval state rather than silently treating small text as acceptable.

Produce a local conformance table with object/context/state, observed tag, observed role/size, expected role/size, recommended existing selector/class and **Correct**, **Adjust** or **Context unverified**. Keep missing measurements/context explicit. Compare the same category label, such as HVAC, in a table row and chart callout. In Phase 1 these examples explain the proposed rule within the documented coverage. Phase 2 uses the accepted rule to build the affected-page inventory. Preserve the existing markup during review.

Label the original/source size check separately from the proposed rendered check. Add a distinct **visual fit** finding for clipped cell text, broken words, overlap or hidden labels; a correct size and zero document overflow do not prove readable objects. Keep the shared body-size target and record any needed wrapping/space change as a separate unapproved recommendation.

For each meaningful component variant, retain the selector or real component reference, page location, observed properties, purpose/state, and sanitized evidence. Include computed style only when actually inspected. A screenshot alone does not establish a computed value or exact breakpoint.

For format comparisons, record the actual renderer/source DOM, stylesheet baseline and asset/icon identities. Preserve component composition, text/order, compact metadata/icon representation, existing equal boxes, meaningful fills and locked geometry. Use the same authorized fixture/state on baseline and proposal, and collect privacy-safe comparison assertions or hashes rather than saving private DOM/text. Recreated or simplified HTML is not a faithful baseline.

Count/compare original SVG paths/classes and color values, meaningful background fills, exact static strings and fixture/table values. Retain existing inline styles and presentation attributes byte-for-byte; do not strip them under a generic no-inline-style rule. Check computed icon color/fill/stroke to catch inherited `currentColor` changes caused by text-color overrides. Append only the shared external override after the original stylesheet order.

Capture button specimens from the real rendered controls as component-only crops. Retain their original text, colored icons and state; exclude app headers, footers and form context from the button catalog. Object-focused page annotations can document other roles separately. Do not recreate a missing icon or use a placeholder to imply captured coverage.

When the browser tool permits read-only DOM evaluation, [collect-dom.js](../scripts/collect-dom.js) can sample computed styles and structural selectors from the current document. It performs no navigation or requests and exports no text, HTML, field values, URLs, cookies, or storage. It samples up to 500 visible elements and reports truncation; it does not inspect shadow roots or iframes. Review the result for private data before saving, classify meaningful variants, and map sanitized observations into the [inventory schema](inventory-schema.json). The sample is not a completed audit or an accessibility result. If the active browser tool does not permit evaluation, use its supported inspection surfaces and record unavailable values.

For a full-page audit, continue collection and scroll inspection beyond any truncated sample using the permitted browser tools. Every in-scope object family and required state needs a disposition; missing measurements or inaccessible rendering remain unknown, not pass.

## Privacy and evidence

Default to test data. Do not capture input values or unrestricted body text/HTML. Redact names, contact details, account data, private record identifiers, query parameters, tokens, and embedded attributes before saving records. Check crops, thumbnails, filenames, logs, alt text, and the report itself as well as full screenshots. Configurable selectors can assist masking but do not guarantee a clean artifact.

Keep raw and private captures local and outside tracked source. Public or shared examples use synthetic data. A URL/selector citation must be useful without leaking a real private record; use a safe route pattern and an explanatory evidence label when necessary.

## Findings and completion

Use **Consistent**, **Drifting**, or **Single use** only within the inspected sample. Accessibility defects can exist even in a consistent component. Keep visual drift and accessibility findings distinct so neither hides the other.

Record every untested role, route, viewport, theme, and state. Explain any static/offline fallback. Do not report a whole-site audit or zero drift beyond the recorded coverage. Hand the evidence to the design mode; do not turn common current styling into an approved rule automatically.

Phase 2 finishes with `PAGE-AUDIT.pdf`, `AFFECTED-PAGES.md`/`.html`, `page-audit.json` and `AI-HANDOFF.md` under the run folder. The PDF is the user's readable findings/coverage review; the assistant handoff carries stable finding IDs, evidence, expected rules, affected source/consumers, unresolved decisions and later verification requirements. Render and inspect the completed PDF, update the documentation index and report the exact coverage status. No-change, blocked and uninspected pages are part of the output, not omitted exceptions. See [the page-audit contract](page-audit.md) for the fields and completion gate.
