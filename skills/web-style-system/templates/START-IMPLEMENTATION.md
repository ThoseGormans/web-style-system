Use the web-style-system skill for Part 3: implement and verify the explicitly accepted presentation findings below.

Load the complete skill using the current assistant's supported invocation or explicit file access. Follow its [assistant compatibility guidance](../references/assistant-compatibility.md), including the capability check and portable handoff rules.

## Bound inputs

- Project/repository, existing branch and local baseline: <PROJECT_BRANCH_VERSION>
- Frozen approved standard/CSS and exact version: <STYLE_PACK_AND_VERSION>
- Accepted rule/finding IDs and explicit deferrals: <DECISION_RECORD_AND_IDS>
- Page-audit ledger and human PDF: <AUDIT_PATHS>
- Authorized change scope/property allowlist: <FORMAT_ONLY_OR_APPROVED_COMPONENT_ALIGNMENT>
- Shared consumers, required roles/states/viewports: <IMPACT_AND_CAPTURE_SCOPE>
- Reviewed implementation output and ignored working folders: <FRESH_PATHS>

Read the project's instructions and the selected standard, audit, decisions, actual shared components, skill apply/consistency guidance and existing queued work. A finding or style selection alone is not implementation permission; confirm the current request covers these accepted changes. Do not ask again for authorization already provided. Use the designated branch; any new branch follows explicit project/user approval rules.

Prepare `IMPLEMENTATION-PLAN.md` with exact rule/finding mappings, properties/files/components, batches/dependencies, shared consumers, behavior-preservation checks, local baseline/regressions, comparison states, rollback and acceptance criteria. Format-only work keeps geometry locked. Component alignment changes only accepted table/card/header/footer/symmetry properties and responsive variants. Preserve exact copy, icons/assets, meaningful fills, routes, action/field order, validation, permissions, logic and data. Avoid new per-page forks; reuse the approved shared implementation.

Implement in reviewable batches. Verify actual text leaves and late-loaded descendants, portals/dialogs and navigation-entry variants. Check symmetry tolerances, table variants/fit, header/footer clearance, button/link/focus/selection/error states and responsive behavior. Correct sizes do not pass clipping, overlap, split words or hidden controls. Preserve known counts and genuine retry/refresh recovery; unresolved field meaning is not a load failure. Do not silently repair data/workflow logic outside this presentation scope.

Compare actual reference/baseline and implemented pages under matching authorized fixture, viewport/theme/state/scroll. Check preserved content/assets/behavior and only approved differences. Fix observable authorized mismatches, recapture and compare. Record gaps honestly; a source binding is not a verified fix, and local verification is not owner acceptance.

For affected components, exercise the approved [acceptance cases](../references/component-standard.md) on disposable local data. Reconcile expected record IDs, typed values, formatting and intended effects. Test keyboard use, invalid input, failure and recovery as applicable. Record storage results separately from UI or mock observations.

## Outputs

- `IMPLEMENTATION-REVIEW.pdf`: human-readable before/after pages and object callouts, applied rules, exact differences, checks, preserved behavior, fit/coverage gaps and owner decisions.
- Updated finding-status ledger, implementation plan, reproducible local evidence and documentation index/checkpoint.
- `AI-RELEASE-PROMPT.md` from the release template, identifying the proposed testing environment, tested version, complete release scope, exclusions and target project's delivery rules. The prompt itself grants no delivery authority.

Embed PDF media/fonts and render/inspect every page. Show clearly labeled reference and actual implementation together. Provide clickable links to the inspected PDF, ledger, test evidence and release handoff. For the [guided process](../references/guided.md), ask whether to deploy the tested version and identified scope to the named testing environment. Stop at that question. For a standalone implementation, finish within its authorized scope. Do not infer commit, push, Actions, merge, deployment or environment changes from passing checks.
