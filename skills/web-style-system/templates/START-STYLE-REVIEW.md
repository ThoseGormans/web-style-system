Use the web-style-system skill for Part 1: define a visual style standard from this existing application and demonstrate it for the owner.

Load the complete skill using the current assistant's supported invocation or explicit file access. Follow its [assistant compatibility guidance](../references/assistant-compatibility.md), including the capability check and portable handoff rules.

## Inputs

- Project/repository and permitted origins/paths: <PROJECT_AND_SCOPE>
- Existing designated branch and baseline: <BRANCH_AND_VERSION>
- Approved branding/references, or observed material: <REFERENCE_PATHS_AND_PROVENANCE>
- Roles, approved access process and viewport/theme set: <ACCESS_AND_CAPTURE_SCOPE>
- Change scope: <FORMAT_ONLY_OR_COMPONENT_ALIGNMENT>
- Existing accepted decisions and protected behavior/assets: <DECISIONS_AND_CONSTRAINTS>
- Reviewed output folder and ignored working folder: <FRESH_DOCS_AND_LOCAL_PATHS>

Read the project's current instructions and this skill's workflow, design, consistency and privacy guidance. Preserve existing work and use the designated branch; do not create a branch or change application source during this definition stage.

Review representative actual page types, component variants and reachable states to establish evidence. This is style reconnaissance, not the later every-page audit. Record which families/states were not inspected. Use approved access; no application submissions, customer-data changes, paid/provider work, credential/session exports or unapproved uploads.

Define semantic brand/theme colors and usage, H1/H2/H3/body roles, buttons/links/states, forms, table variants, charts/media, cards, shared headers/footers and feedback. Ordinary body/table/chart/form/help/status/navigation/button labels share one body-size token unless a named exception is accepted. Distinguish observed markup/measurements from intended role, proposal and approval.

For format-only scope, list exact selector/state/property changes and keep geometry/structure locked. For component alignment, additionally propose named symmetry groups, table/header/footer variants, exact geometry/spacing/alignment properties, responsive behavior and measurement tolerances. Applying proposed geometry requires acceptance within the actual session/project authorization. Preserve copy, icons/assets, meaningful state semantics, routes, action/field order, validation, permissions, logic and data. Do not force unrelated content into identical boxes or hide text to achieve symmetry.

Use the actual renderer, same authorized fixture, viewport/state/scroll and baseline styles to show the proposed shared stylesheet/component rules. Measure text leaves, inspect descendant overrides, meaningful fills, icons, fit and responsive behavior. Show page annotations with object arrows/cards identifying role, actual/expected values, CSS token/selector and usage. Provide actual button-only specimen sheets separately from page-context examples. Label any fictional demonstration independently; it cannot attest to preservation of a private application.

Use the [site decision sheet](COMPONENT-DECISIONS.md) in this version of the standard. Show proposed tables from border to pager on representative pages, typed text/date/money examples, time zone and currency precedence, and expected outcomes for positive and negative control tests. Obtain a decision for each rule or leave it pending.

## Outputs

- `STYLE-STANDARD.pdf`: readable illustrated rulebook with page examples, brand/color usage, typography/CSS callouts, components/table/frame variants, scope, provenance, exceptions and pending owner decisions.
- `STYLE-STANDARD.md` and HTML, readable shared CSS/tokens and approved page recipes.
- A selected version and per-rule/exception decision record; keep Proposed, Observed and Approved distinct.
- `AI-AUDIT-PROMPT.md` populated from the Part 2 template with the exact standard/version, scope, branch/access rules and fresh output paths. If selection is pending, label it draft. Creating this prompt does not execute Part 2.
- Updated documentation index/checkpoint with coverage and exact next step.

Render and inspect every PDF page for clipping, missing images and legibility; embed media/fonts for offline viewing. Show labeled reference and actual examples together. Keep private working evidence ignored and publish only reviewed authorized artifacts. Finish Part 1 only: no application edits, branch, commit/push, Actions, merge or deployment is implied.
