Use the web-style-system skill for Part 1: define a visual style standard from this existing application and demonstrate it for the owner.

Load the complete skill using the current assistant's supported invocation or explicit file access. Follow its [assistant compatibility guidance](../references/assistant-compatibility.md), including the capability check and portable handoff rules.

## Inputs

- Project/repository and permitted origins/paths: <PROJECT_AND_SCOPE>
- Existing designated branch and baseline: <BRANCH_AND_VERSION>
- Approved branding/references, or observed material: <REFERENCE_PATHS_AND_PROVENANCE>
- Roles, approved access process and viewport/theme set: <ACCESS_AND_CAPTURE_SCOPE>
- Discovery scope: <REPOSITORY_WIDE_SOURCE_AND_VISUAL_OR_EXPLICITLY_SCOPED_REVIEW>
- Change scope: <FORMAT_ONLY_OR_COMPONENT_ALIGNMENT>
- Design approver and available project specialists: <APPROVER_AND_REVIEWERS>
- Existing accepted decisions and protected behavior/assets: <DECISIONS_AND_CONSTRAINTS>
- Reviewed output folder and ignored working folder: <FRESH_DOCS_AND_LOCAL_PATHS>

Read the project's current instructions and this skill's workflow, design, consistency and privacy guidance. Preserve existing work and use the designated branch; do not create a branch or change application source during this definition stage.

For a repository-wide standard, use the [combined source and visual procedure](../references/phase-one-source-and-visual.md). Scan the full presentation source, including nested views, shared rules, overrides, inline/injected styles and responsive rules. Trace each in-scope page, subpage, component and state to source and actual rendered evidence. Cover public, authentication, signed-in, email, print and generated PDF systems separately. For an explicitly scoped or URL-only starter, record the available evidence and agreed limits.

Use a fresh version and preserve prior runs and queued work. Visit every in-scope page and distinct subpage in the full review. Open safe menus, dialogs, forms and alternate views. Check applicable populated, empty, loading, error, selected, disabled, validation and permission states at iPhone-sized, narrow-mobile and desktop widths, including long content and scrolling. Exercise data-changing paths only in authorized isolated local fixtures with external side effects disabled. Identify source-only findings and unavailable renders.

Define semantic brand/theme colors and usage, H1/H2/H3/body roles, buttons/links/states, forms, table variants, charts/media, cards, shared headers/footers and feedback. Ordinary body/table/chart/form/help/status/navigation/button labels share one body-size token unless a named exception is accepted. Distinguish observed markup/measurements from intended role, proposal and approval.

For format-only scope, list exact selector/state/property changes and keep geometry/structure locked. For component alignment, additionally propose named symmetry groups, table/header/footer variants, exact geometry/spacing/alignment properties, responsive behavior and measurement tolerances. Applying proposed geometry requires acceptance within the actual session/project authorization. Preserve copy, icons/assets, meaningful state semantics, routes, action/field order, validation, permissions, logic and data. Do not force unrelated content into identical boxes or hide text to achieve symmetry.

Use the actual renderer, same authorized fixture, viewport/state/scroll and baseline styles to show the proposed shared stylesheet/component rules. Measure text leaves, inspect descendant overrides, meaningful fills, icons, fit and responsive behavior. Show page annotations with object arrows/cards identifying role, actual/expected values, CSS token/selector and usage. Provide actual button-only specimen sheets separately from page-context examples. Label any fictional demonstration independently; it cannot attest to preservation of a private application.

Use the [site decision sheet](COMPONENT-DECISIONS.md) in this version of the standard. Show proposed tables from border to pager on representative pages, typed text/date/money examples, time zone and currency precedence, and expected outcomes for positive and negative control tests. Obtain a decision for each rule or leave it pending.

## Outputs

- A fresh versioned `STYLE-STANDARD.pdf` with date and “Proposed — awaiting <owner>’s approval.” Include exact values and usage, named exceptions, matched current/proposed pairs and decisions for the owner.
- Matching `proposed.css`, searchable `STYLE-STANDARD.md` and HTML, and page recipes with approval status. Record the final CSS version and SHA-256 in the standard.
- For a full run, a coverage matrix linking source and rendered evidence for each page, component and state. Record Reviewed, Blocked, Deferred or Excluded with reasons and site-wide approval impact. Have designated specialists independently check the findings one at a time, resolve discrepancies and disclose unavailable reviewers.
- A per-rule and exception decision record that distinguishes approved rules, observed inconsistencies and new proposals.
- `AI-AUDIT-PROMPT.md` populated from the Part 2 template with the exact standard/version, scope, branch/access rules and fresh output paths. If selection is pending, label it draft. Creating this prompt does not execute Part 2.
- Updated documentation index/checkpoint with coverage and exact next step.

Verify the PDF's rules and examples against the exact delivered stylesheet. Embed media/fonts for offline viewing, render every PDF page and inspect it for clipping, missing images and legibility. Present direct clickable links to the PDF and stylesheet. Ask the owner to approve this version and scope or request revisions, then stop. Only on explicit approval record the accepted version and corresponding stylesheet as the source of truth. Keep application edits, Phase 2 and release operations outside this task.
