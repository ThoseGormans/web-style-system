# Authorized release and human handoff

This is Phase 4. The skill describes evidence and checks; it does not install a hosting integration or grant release permission. Start delivery only on the owner's later authorization of the identified environment and release scope. The [guided process](guided.md) keeps release authority separate. Finish with the [owner handoff](workflow.md#owner-handoff) even for a blocked or simulated release. Follow the target project's current instructions and the user's actual authorization. A prior release instruction is not standing permission for later work when the project requires each release separately.

Carry the approved [component and formatting decisions](component-standard.md), candidate-bound test evidence, affected consumers and open checks into the owner handoff. Identify which results came from local tests and which were observed at the authorized destination.

## Owner authorization

After Phase 3 acceptance, explain what Phase 4 will do. Provide one ready-to-copy prompt using the exact tested version, approved scope and named testing destination.
Honor restrictions and existing approvals. If release is unavailable, provide a preparation-only prompt.
The owner must separately authorize delivery. The local acceptance reply cannot double as release permission.

## Before delivery

Read the selected standard, implementation plan/status, actual local checks and owner decisions. Confirm repository, designated branch, complete queued change scope, exclusions, allowed destination and exact version. Preserve existing work and keep secrets, private evidence and machine-specific files out. Follow any explicit complete-work check-in policy; do not silently publish only the latest task's files.

Treat application edits, branch creation, check-in/push, Actions, merge and hosting deployment as separately governed operations. A request limited to Git publication does not authorize deployment. Prevent automatic deployment side effects from a Git-only push. Do not create an extra hosted verification deployment when local testing is required. Do not switch environment settings, access, identity or customer data merely to make release checks pass.

## Observe the actual result

Use the project's authorized delivery mechanism and destination. Verify the committed source version agrees with the remote branch and deployment identity, then run only permitted availability/release checks at that destination. Keep deep functional/regression testing local unless separately authorized. Inspect actual released assets or metadata when needed to establish version; an HTTP 200 alone does not prove the intended version is live.

Record failures and exclusions, including blocked checks. A prepared release prompt, source commit, build success or generated hosting URL is not evidence that the intended destination has been updated. Do not call blocked, simulated or local-only work deployed. Keep owner visual/usability acceptance distinct from delivery.

## Required handoff

End with the observed result, what happens next and a complete maintenance or recovery prompt.
A simulated, blocked or unauthorized attempt must never imply successful delivery.

Produce `RELEASE-HANDOFF.pdf` with:

- Stage/status, project, accepted style version and authorized destination.
- Exact source/remote/deployment version evidence, or why identity remains unverified.
- Illustrated approved/implemented examples, with capture conditions and honest provenance. Reused local captures must say local rather than pretending to be released captures.
- Actual release checks and results, exclusions, known issues and coverage limits.
- Owner acceptance status, rollback/reference point when applicable, and a next maintenance or remaining-work AI-assistant prompt in `AI-CONTINUATION-PROMPT.md`.

Also keep a machine-readable release/check record and update the documentation index/checkpoint according to project rules. Avoid a follow-up documentation commit that accidentally makes a claimed source/deployment match false; bind the report to the actual released version. Store final receipts in the project's appropriate release-artifact location when self-referential commit metadata cannot be embedded beforehand.

Use readable normal paper sizes, embedded media/fonts and inspected final PDF renders. A blocked release still gets a truthful report. A public fictional sample must be labeled **Fictional demonstration - Simulated - not deployed** throughout, use no real private application design and invent no deployment ID, commit identity or passing production check. The sample may illustrate the checklist and explicitly pending observations.
