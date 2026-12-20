# Controlled CSS correction

Start with [page verification](PAGE-VERIFICATION.md) and [V5 discovery and decisions](V5-GOVERNANCE.md). Copy the complete skill with the existing installer into a fresh fictional project. Review current installation status before upgrades. Archive private evidence locally, revoke grants, update the skill, rerun setup and take a full review before any new permission. No automatic migration, new dependency or hosted service is required.

See [permissions and recovery](../skills/web-style-system/references/verify-runtime.md#controlled-corrections), [exercise](../examples/verify-v6/README.md) and [metrics](V6-METRICS.md). Existing V4 acceptance covers only its approved conditions. These exercises confer no authority over another application.

## From edit to evidence

1. Read approved guidance for the page. An observed PostToolUse edit and a matching Stop can invoke the configured mode. Manual correction requires an explicit command. Keep the watcher disabled for native proof. A probe or manual result cannot establish automation.
2. Store the unmodified measurements first. Group differences by selector and property across affected pages. Require a single changed, authorized CSS file, exact approval and context, no active exception, matching consumers, agreement on the change and complete evidence. A design decision and write permission are separate.
3. Compare the browser declaration and inline stylesheet digest with the literal local file or supported local import expansion. Recheck permission, scope and current bytes under the writer protocol. Preview records the diff and exits without writing. Automatic stages the smallest replacement privately, preserves the original and uses moves that refuse to replace a concurrent edit.
4. The local fixture serves the current source on each navigation. A separate application would need a fresh, revision-bound local build. Any uncertain or stale build must remain Unverified. Recheck every affected view and sibling. Keep the correction only after fresh matching target checks and regression checks. Restore on failure when safe. Never grant owner acceptance automatically.
5. One cause and edit pair gets one attempt. The primary result describes the final source. Original and intermediate ledgers remain private. Inspect the journal after interruption. Do not publish it or alter evidence to clear a result.

## Supported boundary

One literal declaration in a simple class, ID or element selector. Supported values include explicit font lists, numeric weights, positive pixel sizes and line heights, pixel spacing, text and flex alignment, flex direction and wrapping, and opaque RGB colors including measured hex equivalents. A validated rule may nominate a token by property in `correctionTokens`. The replacement must still measure correctly. Keep intentional variants, responsive stacking, keyboard focus and content differences intact.

Refuse guesses from pixels, multiple simultaneous differences on a target, ambiguous declarations, nested or inaccessible rules, complex selectors, importance overrides, generated styles, unsafe paths, links, stale decisions, gaps and conflicting siblings. This limited grammar deliberately leaves other CSS to a developer. For skipped items inspect the recorded reason, fix the cause manually and rerun verification. Ask the owner only when the standard itself needs a decision.

## Local data

Under the existing ignored verification directory, `policy.v6.json` stores a project and branch grant bound to setup, inputs, decisions and consumer graph. `corrections.v6.json` stores ordered cause events and private patch details. `correction-evidence/` stores pointers to the measured runs. The additive correction projection leaves governance/5 and the primary receipt contract intact. Integrity checks detect mismatches within the local trust boundary. They are not a signing service. Do not trust an unreviewed project or execute arbitrary builds from it.
## Checkpoints and limits

Keep policy.v6.json with policy-head.v6.json and corrections.v6.json with corrections-head.v6.json in the private project folder. A pending corrections-next.v6.json may contain the committed transaction if the process stopped before renaming it. Preserve that file during recovery. Swapping in a previous policy or event list by itself cannot renew a grant or remove a conflict. An actor able to replace all local state and checksums remains outside this trust boundary. Never recreate missing heads to force acceptance.

A repair must retain proof of the selector and supplying stylesheet after the build as well as before it. Equal computed values from a substituted stylesheet cannot validate the correction. An already verified repair or reverified rollback can finish publication after restart only when the pending edit and exact current source still match. A Stop that failed before publication cannot create its own edit authorization by running again.
