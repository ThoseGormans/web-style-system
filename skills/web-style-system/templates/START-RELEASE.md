Use the web-style-system skill for Phase 4, following this project's current release rules.

Load the complete skill using the current assistant's supported invocation or explicit file access. Follow its [assistant compatibility guidance](../references/assistant-compatibility.md), including the capability check and portable handoff rules.

Start [design protection](../references/phase4-protection.md) using the accepted checkpoint. Share the verified private dashboard link.
Ask before replacing existing style instructions. Install the approved section only in the reviewed project files.
Keep checking new and changed pages, reports, PDFs and emails under the owner's verification settings.
Show [side-by-side evidence](../references/visual-mismatch.md) with the visible impact and next correction.

Finish with [Final results](../references/final-results.md). Record the outcome once. Present the executive summary, both PDFs, dashboard and any remaining action automatically. A missing report never authorizes another delivery.

## Required release inputs

- Operation authorized in the current request: <EXPLICIT_RELEASE_AUTHORIZATION_OR_PREPARATION_ONLY>
- Repository and existing designated branch: <REPOSITORY_AND_BRANCH>
- Approved destination/environment: <EXACT_DESTINATION>
- Frozen style version, final tested source checkpoint and verified implementation-report hashes: <STYLE_AND_IMPLEMENTATION_PATHS>
- Source version to release, complete queued scope and exclusions: <VERSION_SCOPE_AND_EXCLUSIONS>
- Required local/release checks and owner decisions: <CHECKS_AND_ACCEPTANCE>
- Release output/artifact location: <REVIEWED_RELEASE_FOLDER>

A guided Phase 3 creates this as a proposal. Activate it only on a later explicit deployment instruction for the identified destination and scope. Read project instructions, the skill release guidance, implementation evidence and acceptance record. If the current request authorizes preparation only or leaves delivery authorization missing, prepare the concrete reviewable release plan and report **Not deployed**; do not deploy. A Git-only publication request does not authorize hosting. A prior release instruction is not standing permission when this project requires a fresh instruction for each release.

For an explicitly authorized release, preserve all queued work, apply the project's complete-work/exclusion policy, confirm repository/branch/destination and use only its permitted delivery mechanism. Keep secrets, private captures/session material and machine-specific files out. New branches, Actions, merges, production or environment/access changes need their own authorization where required. Prevent unintended deployment side effects and do not create an extra hosted verification deployment when local testing is required.

Verify the remote source version and intended deployment identity agree. Check the authorized destination and required basic availability/assets; HTTP success alone is not version proof. Keep deeper functional/regression testing local unless separately authorized. Record exact outcomes, failures, exclusions and remaining owner review without claiming visual acceptance.

Carry the exact [component and formatting decisions](../references/component-standard.md), tested candidate, evidence layer, shared consumers, open cases and owner decisions into the release handoff.

## Private evidence

- `RELEASE-HANDOFF.pdf`: illustrated human summary of stage/status, approved style/version, actual destination/source/deployment identity, checks, exclusions, known gaps, acceptance and next action.
- Release identity/check record and updated documentation index/checkpoint under the project's artifact rules.

Preserve release checks, approval records and any remaining work. Identify local captures clearly.
Embed images and fonts. Inspect every rendered PDF page. Keep the technical release handoff private unless requested. Always share the owner overview, detailed Final Results Report and updated dashboard.
Label public examples **Fictional demonstration - Simulated - not deployed**. Never invent delivery evidence.

## What to tell the owner

Use the [completion message](PHASE-COMPLETION.md) and [destination checks](../references/release.md).
Say what changed and where. Give a clickable link to the confirmed application. Say what to check and what happens next.
Explain whether the owner needs to act. Never claim success with outstanding checks. Never repeat the release.
If no action is required, end without a continuation prompt.
