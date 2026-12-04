# Phase 1 · Define a theme from source and rendered pages

Use this procedure when defining a site-wide theme with access to the application repository, or when the owner requests a full source and visual review. The two evidence sets answer different questions. Source identifies which views and rules can exist. Rendering establishes what a person actually sees. Phase 1 uses both to propose the standard. Phase 2 uses an explicitly approved version to identify page repairs.

### 1. Set the baseline

Read the project's instructions, designated branch, approved brand references and prior decisions. Record the revision and any queued work relevant to the render. Preserve the working tree, index and previous runs. Give this proposal a fresh version and run ID. Use the project's document paths or `docs/web-style-system/style-packs/<version>/` for reviewed artifacts and ignored `.local/web-style-system/<run-id>/` for private evidence.

Record the requested breadth separately from the permitted CSS properties. Full discovery can support a typography-only proposal. An explicitly scoped review or URL-only starter can cover representative views. For a full request with missing source, roles, fixtures or renderer access, keep the original scope and record the gaps. Never silently apply a page cap from an earlier run.

### 2. Map the presentation source

Enumerate the application source in the current checkout, including relevant queued source files. Trace entry points, route registrations, layouts and nested views through shared components to their consumers. Follow actions that mount tabs, sheets, menus, dialogs, forms, portals and alternate views. Reconcile routes generated at runtime with navigation, configuration, feature flags and permission gates where accessible. List exclusions such as vendored dependencies or duplicate build output with a reason. Include first-party generated or runtime-only presentation when it is the effective source.

Maintain separate inventories for the public site, authentication, signed-in app, email templates, print styles and generated PDFs, where present. Identify the renderer for each. Trace tokens, theme selection, loaded font/icon assets, stylesheet order, scoped and inline declarations, style injection, responsive and print rules. For each relevant conflict, record the shared rule, local override, consumer, state and likely precedence. Use computed styles or output inspection to establish the winner. Label unresolved dynamic bindings and source-only hypotheses.

### 3. Review the running interface

Visit every in-scope page and distinct subpage discovered above. Reconcile new views found through navigation back to the source map. Inspect the entire scroll area, long content and transitions. Check the iPhone-sized portrait, narrower mobile and desktop widths appropriate to the project. Record actual viewport dimensions, browser engine, emulation, zoom, role, theme, scroll position and fixture. Identify any real-device or Safari checks separately.

Open safe controls to reach menus, dialogs, forms, tabs and alternate views. Check applicable empty, populated, loading, error, selected, disabled, focus, validation and permission states. Prefer seeded fixtures. Exercise state-changing paths only in authorized isolated local fixtures with disposable data and external writes, messages, payments and provider calls disabled. Record any state that cannot be reached safely. Keep sessions and credentials out of all evidence.

For email, render actual templates with synthetic data in the available preview or mail client and identify it. For print, inspect print output including page breaks. For PDFs, generate a local fixture document through the application's own generator and inspect its rendered pages. Identify missing client coverage or unavailable renderers separately for each system.

### 4. Reconcile coverage

Keep the matrix in the versioned review pack. Use one row per distinct page/subview, component and applicable state/condition, expanding rows where viewport or role changes the outcome. Repeated records can share a fixture when their presentation and behavior are equivalent. Retain all consuming routes and explain any unvisited record batches or unknown denominator. Use sanitized paths, fixtures and evidence IDs.

| Presentation system and page/subview | Component, state, role and viewport | Source file/line or binding | Rendered evidence and comparison IDs | Disposition, reason and approval impact |
| --- | --- | --- | --- | --- |
| App · record list (illustrative) | Table header, populated, member, narrow mobile | Record-list template → shared table header | Current C01 and proposed P01, same fixture and scroll | Reviewed for this condition |
| Email · invitation (illustrative) | Action link, long label, desktop email client | Invitation template → email action | Template available, client render missing | Blocked pending client access. Email typography remains open. |

Use **Reviewed** for inspected rendering, **Blocked** for an unmet prerequisite, **Deferred** for an explicitly postponed check and **Excluded** for an agreed scope boundary. Record a reason for each gap and the next evidence needed. A reviewed current view can still lack a proposed comparison. Count dispositions by presentation system and identify gaps that prevent site-wide approval. A route count, source declaration or screenshot of a shared component cannot establish coverage of all its consumers.

### 5. Define and demonstrate the candidate

Bind each rule to its purpose, token or selector, exact property values, applicable components, states, breakpoints, source and visual evidence. Use the [component decision sheet](../templates/COMPONENT-DECISIONS.md) for typography roles, borders, table cells, paginators, value formatting and control behavior. Also cover palette and usage, spacing and alignment, cards, headers and footers, icons, dialogs and responsive behavior. Identify existing approved rules with provenance, observed inconsistencies and new proposals. Give every justified exception a name, scope and rationale, including channel-specific limits for email, print or generated documents.

Build `proposed.css` as a review artifact. Load it only in an isolated preview of the actual component. Show **Current** and **Proposed** side by side with identical data, viewport, state, theme, scroll position and renderer. Add the approved reference where one exists. Point from actual objects to measured values, selectors and proposed changes. Compare like controls across pages and show buttons as actual component-only crops in the button catalog. Preserve wording, icons, meaningful fills, workflow and properties outside the selected scope. For a non-CSS renderer, identify the equivalent source binding or an unverified mapping. Record missing pairs explicitly.

### 6. Review independently, then present for approval

Use the project's designated specialists one at a time. Have a source reviewer trace the rules and overrides, a visual reviewer inspect matched pairs and an independent QA reviewer reconcile the coverage matrix, gaps and PDF with the final stylesheet. Use the project's role names when available. Record who reviewed which evidence, discrepancies, corrections and any unresolved impact. Recheck affected captures after corrections. If an independent reviewer is unavailable, label any self-check and keep the independent check open.

Deliver the following in the fresh version folder:

- **STYLE-STANDARD.pdf** with version, date and the status `Proposed — awaiting <owner>’s approval`, substituting the approver's name. Include exact values, named exceptions, labeled pairs, coverage by system, unresolved gaps and explicit choices for the owner.
- **proposed.css** with the same version. Record the file's SHA-256 in the standard, verify each published CSS rule/value against the delivered file and its preview, and document non-CSS bindings separately. Regenerate affected examples and the PDF if the CSS changes.
- The searchable standard, coverage matrix, specialist findings and a draft **AI-AUDIT-PROMPT.md** bound to this version. Link the pending proposal in the project's documentation index.

Embed the evidence, render every page of the final PDF and inspect it at a readable scale for clipping, missing images, broken callouts and illegible text. Open the final file links. Present two direct clickable links, one to the PDF and one to the proposed stylesheet. State the approval impact of remaining gaps and ask the named owner to approve the version and scope or request revisions.

Stop at presentation. Only after explicit owner approval, record the version, dated decision, precise rule/exception scope and matching stylesheet identity as the source of truth. Keep any outstanding rules pending. A revision gets a new version and fresh checks. Starting Phase 2, changing application source or performing a release requires its own instruction.
