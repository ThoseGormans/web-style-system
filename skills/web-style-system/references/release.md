# Authorized release and human handoff

Release and Protect is Phase 5 for [V12](v12-foundation.md) and Phase 4 for older reviews. Use the [independent review procedure](independent-cross-validation.md) before the V12 release handoff. Keep release drafts private. A V12 owner dashboard or independent visual report can show work in progress while release or protection is on hold.

The skill describes evidence and checks. It cannot install a hosting integration or grant release permission. Start delivery only on the owner's later authorization of the identified environment and release scope. The [guided process](guided.md) keeps release authority separate. Finish with the [owner handoff](workflow.md#owner-handoff) even for a blocked or simulated release. Follow the target project's current instructions and the user's actual authorization. A prior release instruction is not standing permission for later work when the project requires each release separately.

Carry the approved [component and formatting decisions](component-standard.md), candidate-bound test evidence, affected consumers and open checks into the private record. Identify which results came from local tests and which were observed at the authorized destination.

## Dashboard and project instructions

Follow [design protection](phase4-protection.md) at startup. Share the verified dashboard link during the handoff.
Review existing instructions before changing them. Preserve project settings and explicit opt-outs.
Show [paired evidence](visual-mismatch.md) for future design differences. Keep the application link and final availability result separate.

## Owner authorization

At an eligible release handoff, explain what release and protection will do. Provide one ready-to-copy prompt using the exact tested version, approved scope and named testing destination.
Honor restrictions and existing approvals. If delivery is unavailable after independent completion, provide a preparation-only prompt. Keep instruction changes in a separate decision.
The owner must separately authorize delivery. The local acceptance reply cannot double as release permission.

## Before delivery

Read the selected standard, implementation plan/status, actual local checks and owner decisions. Confirm repository, designated branch, complete queued change scope, exclusions, allowed destination and exact version. Preserve existing work and keep secrets, private evidence and machine-specific files out. Follow any explicit complete-work check-in policy; do not silently publish only the latest task's files.

Treat application edits, branch creation, check-in/push, Actions, merge and hosting deployment as separately governed operations. A request limited to Git publication does not authorize deployment. Prevent automatic deployment side effects from a Git-only push. Do not create an extra hosted verification deployment when local testing is required. Do not switch environment settings, access, identity or customer data merely to make release checks pass.

## Observe the actual result

Use the project's authorized delivery mechanism and destination. Verify the committed source version agrees with the remote branch and deployment identity, then run only permitted availability/release checks at that destination. Keep deep functional/regression testing local unless separately authorized. Inspect actual released assets or metadata when needed to establish version; an HTTP 200 alone does not prove the intended version is live.

Record failures and exclusions, including blocked checks. A prepared release prompt, source commit, build success or generated hosting URL is not evidence that the intended destination has been updated. Do not call blocked, simulated or local-only work deployed. Keep owner visual/usability acceptance distinct from delivery.

## What the owner sees

Use the [completion message](../templates/PHASE-COMPLETION.md) for every client, including standalone reviews.
Show one short result in everyday language. State what changed, where the owner can see it and what needs attention.
Include the [automatic final results](final-results.md) in this one reply. Link the owner overview, detailed report and local dashboard. Keep raw timestamps, version numbers, hosting details, test receipts and the technical release handoff private unless requested.

| Verified result | Owner message |
| --- | --- |
| All required checks passed | Name the actual destination. Link **Open your updated application** to the verified address. Include the short checklist and screenshot advice. End without a prompt. |
| Right changes visible, checks still open | Give the verified link. Explain what remains and whether the owner needs to act. Omit the ready message. |
| Missing, stale or conflicting proof | Explain that availability is unconfirmed. Withhold the link until the address and changes match. |
| Permission withheld, practice run or blocked attempt | Say what happened. Never imply the changes are available. Never repeat delivery. |
| Unexpected customer impact | Alert the owner first. Stop further changes and follow the project’s incident instructions. |

Only confirm that customers saw no change if you checked their site separately.
Use “preview” or “test copy” for testing. Never describe a preview as the live site.
If a project independently authorizes a live release, name the actual customer site after verification.
The guided helper only permits the existing test destinations. These instructions grant no additional authority.
Keep required human acceptance separate. If the owner must check something, ask only for that action.
Check current evidence again before replying after an interruption. Do not replay a finished message.

## Private verification record

Before Phase 3 acceptance, add both fields to the descriptor for a known review destination.

- `reviewUrl` holds the exact owner-safe HTTPS application address from the project. Use the final address without redirects, credentials, query strings or fragments.
- `requiredReviewChecks` lists every additional required check ID. Use an empty list only when the project has no additional checks. Include `ownerReview` only if a separate hands-on decision is required. Never create an extra approval for a settled decision.

Use the actual authorization for this address, version and scope. Never infer a site from its name.

V12 uses the decision from the current `start-phase5` exchange. When an earlier V12 package lacks an exact approved testing address, offer local preparation. New V12 release records bind the PDF and any destination observations to the journal. Supplemental observations stay linked to the original authorized delivery and preserve the earlier checks. Refreshing reports never repeats delivery.

When the accepted descriptor explicitly requires `ownerReview`, keep that check pending through the initial release report. Once the other required checks pass, show the current test-copy review request. Record the owner's actual matching `reply` and unique `messageRef` with the subsequent `release-checks` event and its new verification receipt. Earlier V12 results without this separate owner decision remain open for hands-on review. The legacy four-phase receipt keeps its original contract.
Keep earlier approvals without these fields. A bare delivery record cannot establish availability.
If proof is incomplete, report the limit and finish only permitted checks. Never repeat delivery to get evidence.

For the [guided record](guided-records.md#phase-4-result), supply a project-relative JSON file as `verification`.
Record the exact `version`, `sourceSha256`, `environment`, `releaseScope`, `url` and `reportSha256` of the approved result and release PDF.
Its `checks` object maps each check ID to the project-relative `path` and `sha256` of its observation file.
Every observation includes its `id`, intended `url`, approved `sourceSha256` and actual `status`.
For an observed result, bind its original nonempty output in `evidence` with `path` and `sha256`.
Use the observed data. Never copy expected values into observation fields to fill a gap.

- `availability` must pass at the final address. Capture `observedUrl` after navigation and check owner access.
- `identity` must pass with `observedSourceSha256` established from the released version and its source evidence.
- Use `passed`, `failed`, `pending`, `blocked` or `skipped` for checks. Missing or unsuccessful checks prevent completion.
- Record `customerSite` separately when verified. Use `changed` or `unchanged` with independent evidence. Missing proof never supports an unchanged-site claim.
- Keep outputs, screenshots and proof private. Exclude secrets, credentials and customer data. The helper reads these files without contacting the site.

Track confirmed access, matching identity, outstanding checks, owner actions and customer impact separately in the private records.
Count a result only once. Include unresolved checks in the existing dashboard without adding statistics to the owner message.

## Required evidence

Keep these items in the private `RELEASE-HANDOFF.pdf`.


- Stage/status, project, accepted style version and authorized destination.
- Exact source/remote/deployment version evidence, or why identity remains unverified.
- Illustrated approved/implemented examples, with capture conditions and honest provenance. Reused local captures must say local rather than pretending to be released captures.
- Actual release checks and results, exclusions, known issues and coverage limits.
- Owner acceptance, the earlier safe version when applicable, and any unresolved work.

Also keep a machine-readable release/check record and update the documentation index/checkpoint according to project rules. Avoid a follow-up documentation commit that accidentally makes a claimed source/deployment match false; bind the report to the actual released version. Store final receipts in the project's appropriate release-artifact location when self-referential commit metadata cannot be embedded beforehand.

Use readable normal paper sizes, embedded media/fonts and inspected final PDF renders. A blocked release still gets a truthful report. A public fictional sample must be labeled **Fictional demonstration - Simulated - not deployed** throughout, use no real private application design and invent no deployment ID, commit identity or passing production check. The sample may illustrate the checklist and explicitly pending observations.
