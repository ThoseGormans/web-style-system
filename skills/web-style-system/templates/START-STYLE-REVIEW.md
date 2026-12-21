Use the web-style-system skill for Phase 1: define a visual style standard from this existing application and demonstrate it for the owner.

Begin [object tracking](../references/final-results.md) now. Record each page, view, output and object with durable IDs and current measurements. Retain this baseline through the automatic Phase 4 report.

Automatically generate the [Visual Design Standards Guide](../references/design-guide.md) in isolated HTML and PDF form. Show every style, real sample layouts and matching current and proposed pages across screen sizes. Verify them and offer one package decision or individual adjustments. Keep the application unchanged.

Load the complete skill using the current assistant's supported invocation or explicit file access. Follow its [assistant compatibility guidance](../references/assistant-compatibility.md), including the capability check and portable handoff rules.

Default to full source and rendered discovery, including audit-only requests. Use the [independent ledger](../references/discovery-ledger.md) before selecting examples. Complete all accessible conditions. Preserve late discoveries, explicit owner scope, unknown totals, gaps, measured evidence and approval limits in every batch. Keep source, render, example, PDF and approval counts separate. Pass --audit-only when changes are prohibited.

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

Follow the [Phase 1 startup command](../references/phase-one-source-and-visual.md#build-and-check-the-worksheet) to initialize the [worksheet record](STAGE1-WORKSHEET.json) and, only where authorized, set up Verify in project instructions. Do this for standalone and guided reviews. Tell the owner the saved setting or any setup limitation. Honor opt-outs and limits on instruction writes. Extend the worksheet's rules, capture sheets and coverage rows to match the agreed scope. Give every required topic a demonstrated example or a specific evidence gap. Use its six presentation systems when reconciling the source inventory with rendered coverage.

Use a fresh version. Follow the full review's page, state, device and scroll checks, retaining the owner's scope and any unknowns. Exercise state-changing paths only with authorized disposable local fixtures and external side effects disabled. Apply the [property and symmetry scope](../references/consistency.md) and retain the existing content, colored icons, meaningful backgrounds, compact metadata and workflows.

Use measured Current and Proposed examples and separate control-only crops. Use the [site decision sheet](COMPONENT-DECISIONS.md) for variant-specific geometry, paging behavior, format precedence and positive/negative control expectations. Record rule and exception decisions individually. The worksheet and coverage ledger may grow independently.

## Outputs

- A fresh versioned `STYLE-STANDARD.pdf` with date and “Proposed — awaiting <owner>’s approval.” Include exact values and usage, named exceptions, matched current/proposed pairs and decisions for the owner.
- Matching `proposed.css`, searchable `STYLE-STANDARD.md` and HTML, and page recipes with approval status. Record the final CSS version and SHA-256 in the standard.
- A coverage matrix linking source and rendered evidence, with dispositions and approval impact. On full runs, have the designated specialists check the findings one at a time, resolve discrepancies and disclose unavailable reviewers.
- `DECISION-REGISTER.json` with stable IDs, exact values, callout references and history. Record approvals, amendments, retained exceptions and deferrals distinctly. Use the owner's requested review format, defaulting to 100 unique recommendations and 25 comparisons per group.
- `AI-AUDIT-PROMPT.md` populated from the Phase 2 template with the exact standard/version, scope, branch/access rules and fresh output paths. If selection is pending, label it draft. Creating this prompt does not execute Phase 2.
- Updated documentation index/checkpoint with coverage and exact next step.

Run the worksheet checks, build the versioned packet, render every final PDF page, inspect it and verify the saved page results. Present the direct PDF and stylesheet links. Report document readiness (inspected pages / final PDF pages) and application coverage (reviewed conditions / known in-scope conditions), with unknown totals, exclusions and approval impact. For Phase 1 only, ask for approval of named rules in their demonstrated scope and finish at handoff. For the complete [guided workflow](../references/guided.md), initialize the worksheet with `--guided`. Use the [Phase 1 opening](GUIDED-DECISION.md#phase-1-opening) at the top of the first response with the initial package and first decision. Give the distinct count, mark provisional totals “so far” and start immediately after [occurrence validation](../references/phase1-bulk.md). Incorporate the recorded choices into a fresh complete version and re-present it with both hashes. A final approval covering this version, named scope and proceeding to Phase 2 activates the internal audit handoff.

End with the [phase completion card](PHASE-COMPLETION.md). Say that the application is unchanged. Offer one reply if approval is needed.
When the owner already approved the transition, continue without another reply. Preserve all restrictions and honor a stop.
Keep the full handoff available for switching assistants. Never infer release authority.
