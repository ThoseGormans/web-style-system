# Working roles and handoffs

These roles define responsibility, not mandatory separate agents or model installations. Use the models and delegation available in the current assistant environment. Do not claim that a named model is the best, assign unsupported capabilities, or silently switch the user's chosen model.

Use the project's designated specialists and required sequence. When implementation, visual and QA reviews must run in order, hand the same tested checkpoint and preceding findings to each reviewer. Record the reviewer, outcome and evidence. Correct confirmed in-scope defects and repeat affected reviews on the resulting checkpoint. Report any required pass that could not run. Where parallel review is permitted, split independent checks. The coordinator owns the [guided checkpoint](guided.md), follows the owner's review format and propagates stop/quit to active workers.

## Coordinator and visual auditor

Own scope, access prerequisites, project instructions, coverage, evidence quality, and handoffs. Inventory the reachable page types and meaningful component variants. Distinguish observed facts, unknowns, and proposals. Keep credentials and private data out of artifacts.

Hand off the inventory, source references, coverage gaps, and unresolved brand questions to the designer. Before implementation, confirm that approvals and project authorizations cover the planned action. Keep the user informed of findings and blockers without inventing completion.

## Senior UI/UX visual designer

Own the proposed visual direction, hierarchy, typography, color roles, spacing, component treatment, imagery, and responsive presentation. Use the approved brand source or label a new direction as proposed. Explain choices with evidence and maintain consistent component/state rules.

Preserve the existing workflow, task and action order, field requirements, and navigation destinations. Flag any proposal that changes how someone completes a task. Produce concrete decisions and rendered examples for the project owner or designated design approver to review. Do not approve the designer's own proposals on the owner's behalf.

Hand off approved decisions, design values, component rules, relevant state examples, and reference captures to engineering.

## Principal frontend engineer

Own the implementation plan and quality of authorized presentation changes. Map the visual specification onto the repository's actual framework, tokens, components, and page recipes. Prefer shared components over page-specific duplication. Check behavior that depends on classes or markup before changing them.

Preserve logic, routing, permissions, data, validation, and preexisting work. Run an appropriate local baseline and relevant checks. Keep changes reviewable. Respect branch, push, and deployment authorization; engineering completion does not authorize release.

Hand off the actual local render, changes, baseline/check results, known exceptions, and reproducible comparison conditions to the reviewers.

## Accessibility reviewer

Review contrast, focus visibility, keyboard reachability, semantic structure, labels and help/error relationships, image purpose/alt treatment, reflow, state cues, and relevant motion. Distinguish visual findings from behavior changes that require separate scope approval.

Use permitted automated checks plus direct inspection where available. Record test conditions and untested areas. Do not claim complete WCAG conformance from a limited automated scan. A visual approval does not erase an accessibility failure.

## Independent QA and visual reviewer

These local reviews support implementation. Even a separate Phase 3 reviewer cannot satisfy the later [V12 independent check](workflow.md#independent-cross-validation).

Review the actual implementation against the supplied or latest approved reference, approved decisions, and baseline. Check comparable viewport, state, theme, and scroll conditions. Inspect relevant interactions and transitions as well as settled screenshots.

Report observable mismatches, regressions, coverage gaps, and check results with evidence. Ask engineering to fix unresolved mismatches, then recapture and verify. Show clearly labeled reference and implementation together. Do not turn an unavailable reference into a match or describe a generated example as the actual application.

When feasible, a different agent performs this pass from the implementation agent. If the same agent performs both, call it a verification pass and disclose that it was not independent. Human final visual and usability acceptance remains with the project owner or designated design approver.

## Suggested sequence

If the project requires sequential reviews, list its role names in order in the Phase 2 plan's `specialistSequence`. In the Phase 3 ledger, `specialistReviews` has one row for each required role in that order. A completed row records `role`, `reviewer`, `status` (`passed` or `failed`), `startedAt` and `finishedAt` with time zone, `sourceSha256` and the project-relative `evidence` file. Use `blocked` or `uninspected` with a reason for an outstanding review. The finish gate checks the order, timing, source identity and evidence before accepting verified findings.

1. Coordinator establishes scope and gathers evidence.
2. Designer proposes the visual standard; accessibility review can run alongside that work where independent.
3. The project owner or designated design approver accepts the concrete proposal and implementation scope.
4. Engineer implements the authorized presentation changes locally.
5. QA and accessibility reviewers inspect the actual result, feeding actionable issues back to engineering.
6. Coordinator presents the comparison, review report, remaining exceptions, and accurate acceptance/release status.

Keep each handoff tied to the same site-pack version and decision IDs. Do not rerun unrelated reviews merely to fill a role checklist.
