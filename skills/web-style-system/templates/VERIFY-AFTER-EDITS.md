<!-- web-style-system:verify-after-edits:begin -->
## Verify after page edits

Verify after page edits is on. The equivalent Codex setup request is `Use $web-style-system to turn on Verify after every page edit for this project.` Apply the rule below directly when editing a page.

For every edit or rework that affects a rendered page in this project, use the Web Style System skill's Verify mode before reporting the iteration complete. Include new pages, visible changes to existing pages and pages affected through shared styles, components, assets or layouts. Use the project's current, owner-approved Phase 1 version and its recorded scope. If approval is missing, stale or ambiguous, identify the gap and leave conformance unverified. Check only approved rules and named exceptions.

When possible, capture the current page before editing. After the last change, inspect each affected page locally using comparable viewport, state, data and scroll position. Show the owner the labeled **Approved reference** beside the **Updated page**, plus **Before this edit** when available. Present the actual images in the response with direct links and the scoped Verify report. If a view is unavailable, show the available evidence and say which comparison is missing. Recheck after further edits.

If this project opted into V5 governance, first read only the applicable decisions with `python -B .agents/skills/web-style-system/scripts/governance_decisions.py guide --page PAGE_ID` for each affected plan view. Reuse the approved shared component. Keep unresolved choices separate from corrections. Do not change decisions or exceptions in Verify.

Verify is read-only. Follow existing limits on edits, access and release, and honor stop or quit immediately. If this assistant cannot load the skill or inspect the actual page, report the limitation.
<!-- web-style-system:verify-after-edits:end -->
