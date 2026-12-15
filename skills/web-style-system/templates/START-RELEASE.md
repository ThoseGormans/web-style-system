Use the web-style-system skill for Phase 4, following this project's current release rules.

Load the complete skill using the current assistant's supported invocation or explicit file access. Follow its [assistant compatibility guidance](../references/assistant-compatibility.md), including the capability check and portable handoff rules.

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

## Outputs

- `RELEASE-HANDOFF.pdf`: illustrated human summary of stage/status, approved style/version, actual destination/source/deployment identity, checks, exclusions, known gaps, acceptance and next action.
- Release identity/check record and updated documentation index/checkpoint under the project's artifact rules.
- `AI-CONTINUATION-PROMPT.md`: a ready-to-use maintenance or remaining-work AI-assistant prompt bound to the delivered version and unresolved findings.

Reuse local comparison captures only with clear local provenance; do not call them deployed captures. Embed images/fonts, render and inspect the completed PDF, and provide its actual download link. A fictional demonstration must say **Fictional demonstration - Simulated - not deployed**, with no invented deployment ID, source commit or passing production check. Report the actual delivery stage with the maintenance or recovery prompt and end the release task; do not turn completion into standing permission for another release.

Include the [phase completion card](PHASE-COMPLETION.md) with results and after a final decision, including checkpoint recovery. When permission is needed, quote the recommended short reply and link the separate filled new-session prompt. Only one is needed. Continue already authorized actions immediately, respect the requested phase limit and suppress the card on explicit stop. Never infer release authority.
