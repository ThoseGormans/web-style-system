Use Web Style System in Verify mode for the page I just updated.

Load the complete skill using this assistant's supported invocation or file access. Read its [verification procedure](../references/verify.md), assistant capability guidance and this project's current instructions.

## Inputs

- Page/local route and current candidate: <PAGE_LOCAL_URL_AND_SOURCE_VERSION>
- Approved Phase 1 specification, shared CSS and exact version/digest: <APPROVED_STANDARD_PATHS_AND_VERSION>
- Approval record, accepted rule IDs and named exceptions: <APPROVAL_PATH_AND_RULES>
- Approved page/component references: <REFERENCE_PATHS_AND_PROVENANCE>
- Viewports, themes, roles and relevant states: <PROJECT_CAPTURE_CONDITIONS>
- Scope: <READ_ONLY_VERIFY_OR_EXPLICIT_AUTHORIZED_FIX_PROPERTIES>
- Existing branch and fresh report/ignored evidence paths: <PROJECT_BRANCH_AND_RUN_PATHS>

Infer known inputs from the current task/repository. Ask only for missing context that affects verification. Missing approval, current rendering, reference or state is a blocker or Unverified check, never a pass. Proposed rules are not accepted requirements.

Apply [Button Alignment and Padding](../references/button-alignment.md). Record all 4 inner clearances and group offsets per action. Hold unverified proposals.

Inspect the actual updated render, its full scroll range and safely reachable relevant states. Check titles/H1/H2/H3/body typography, all applicable button roles, links/navigation, tables/charts, forms/feedback, icons and approved frame/component variants. Measure the text leaves and controls against the exact approved rules and CSS/component bindings. Preserve copy, icons, meaningful fills, layout outside the approved property scope, workflows and data. Do not submit business actions to test a style.

For each object, record its rule ID, role/state, observed and expected values, CSS binding, evidence and Match/Adjust/Unverified. Keep readable fit, semantics/accessibility and owner acceptance separate from numerical conformance. Identify shared-style consumers and report relevant regression coverage and unverified consumers without claiming a whole-site pass.

Compare the approved reference and actual render at the same scale, viewport, fixture, theme, state and scroll position. Check the caption against the measured engine and viewport and resolve the selector in the final render. Label historical locators. Follow the [control checks](../references/control-quality.md) within this mode's permitted scope. Unreachable states remain gaps. Report the actual source checkpoint, artifact hashes, inspected consumers and owner acceptance separately.

Default to read-only. Apply corrections only if the session expressly authorizes the concrete presentation properties; then follow apply.md's implementation/check requirements while retaining this mode's report outputs, preserve preexisting work, check shared impact and recapture/re-verify. Leave missing rules, new variants and unrelated repairs pending. Do not change the approved standard to make the page pass.

Use the approved [component and formatting decisions](../references/component-standard.md) for this page. Verify the full table and pager, typed text/date/money examples, effective locale/zone/currency and control states. Cite current build-test evidence for storage or duplicate effects. Mark unsupported claims Unverified.

## Outputs

- PAGE-VERIFICATION.md and an illustrated offline PAGE-VERIFICATION.pdf; render and inspect every PDF page, or report its unfinished gate.
- page-verification.json following the verification procedure's evidence contract, with truthful outcomes and coverage gaps.
- Show the labeled approved reference beside the actual updated page in the response and provide direct image links. For [Verify after edits](../references/verify.md#turn-on-verify-after-edits), also show the before-edit capture when available. State what changed and identify any missing view.
- AI-FIX-PROMPT.md for remaining confirmed adjustments, tied to the exact rules/properties/candidate and marked awaiting authorization unless already granted.

Use fresh run paths and sanitize all shared material. Finish with the scoped outcome, differences, limitations, report links and owner decisions. This mode does not require the full Phase 2 audit. It grants no branch, commit, push, Actions, merge or deployment permission and produces no automatic release handoff.
