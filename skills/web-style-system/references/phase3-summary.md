# Phase 3 local implementation and owner review

Compare each frozen page with an independent full-page implementation capture. Follow [the design baseline procedure](design-guide.md#use-the-approved-baseline). Keep finding-level checks separate. Show the approved and implemented examples together.

Collect [actual changes](final-results.md) for the final report. Include complete matching captures for unchanged and changed objects, including each affected output. Recheck every consumer after shared changes.

Use this procedure for guided, resumed and standalone work. The assistant performs the work in the authorized project.
The helpers bind evidence and decisions. They never publish an application.

## Work locally

1. Read the project instructions, private checkpoint, dated decisions, approved standard, Phase 2 selection and restrictions.
2. Verify the current source and all approval records. Preserve earlier choices, exceptions, exclusions, deferrals and work in progress.
3. Require explicit implementation permission. Reuse existing permission for its exact scope. Never infer permission from generated text.
4. Use the [implementation procedure](apply.md) for every authorized change. Retain the shared stylesheet and approved component structure.
5. Limit changes to the intersection of the approved rules, selected fixes, properties, pages and states. Leave already matching styles alone.
6. Keep the existing checkout and all changes local. Never commit, push, publish, merge, run release actions or deploy during Phase 3.
7. Resolve routine issues independently. Work through every accessible item before asking for help. Do not send progress cards, logs or repeated requests to continue.

The Phase 3 boundary applies even if a project normally commits each task. Record that action for a separately authorized later phase.
Never broaden access, bypass protections, expose private data or weaken tests.

## Verify and correct

1. Record the baseline and reproduce each defect. Add a failing check where practical.
2. Build the local result. Run applicable functional, accessibility and control checks with safe test data.
3. Test shared consumers and all approved conditions. Include success, failure, invalid data, access boundaries and preservation of saved data where applicable.
4. Capture the actual implementation through the application. Compare it against the approved reference under matching conditions.
5. Match the page, role, state, data, theme, display size, scale and scroll position. Compare both the visual result and measured styles.
6. Check clipping, wrapping, spacing, alignment, focus, contrast, interactions and preserved behavior. Never substitute a design mockup or a copied reference for the actual result.
7. Correct every authorized discrepancy. Rebuild and repeat failed checks. Refresh affected captures and compare again.
8. Run regression tests and the project's permitted local security checks against the final source. Review the local changes for secrets, access changes and unsafe data handling.
9. Follow required specialist reviews in order. Recheck affected work after every correction. Keep all checks for the approved scope current.
10. Use the [evidence procedure](implementation-evidence.md). Keep detailed comparisons, security records, test output, the inspected PDF and the release draft private unless requested.

Record a material gap if a required tool, safe state, test or reference is unavailable. Never claim a visual match without a verified pair.
Continue independent work. Never use remote publication to obtain a local check. Keep release on hold for missing required proof.

## Guided events

When the selected audit includes `visualAudit`, use the [measured correction procedure](implementation-visual.md) throughout. Include the private comparison link and a specific adjustment option. Never supply acceptance in the ledger.

Run commands from the installed skill. Use the actual current revision for each [event](guided-records.md).
Keep command output internal. Use the current approval for work. Never take permission from a saved prompt.

1. Use `python scripts/guided_packages.py seed STATE --phase 3 --out FRESH.json` during `implement`. Edit only `editIds`. Verify the full `fixes` selection.
2. Record local operations with `operation-start` and `operation-end`. Use the approved IDs and a `kind` of `edit`, `test`, `compare` or `security`.
3. If facts are still missing after independent work, submit one `ask` event. Group all remaining questions together. Never reopen settled choices.
4. Deliver the combined review with `python scripts/guided.py owner STATE`. Record one `clarify` event with the actual `reply` and unique `messageRef`. Resume authorized work automatically.
5. Submit `finish` with the inspected implementation bundle. Correct recoverable failures internally through `recheck`. Give the actual reason. Retain earlier evidence and use a new version and folder.
6. When ready, run `python scripts/guided.py owner STATE` once. An empty result means there is no new owner message. Recheck the revision after delivery.

Example factual review for a missing test condition

```json
{"type":"ask","atRevision":18,"questions":[{"question":"Where can I see an empty order?","example":"Sample orders → Empty cart"}]}
```

## Show one short summary

- Say what changed locally and what passed. Use a simple completion table.
- Show up to 2 labeled approved and implemented pairs side by side. Select from the actual measured comparisons.
- Use the host's working local image display for those exact images. If an image cannot display, explain the gap and restore it before asking for acceptance.
- Mention real concerns and material coverage limits in everyday language. Keep source locations, measurements, IDs and test logs private.
- Explain what you checked in the working copy. Use a copyable reply only if the owner must act. A blocked review offers safe recovery only.
- If the owner requests details, show those details without reopening settled decisions.

## Corrections and acceptance

For a correction, map the owner's words to the affected approved items. Submit `correct` with `ids`, actual `reply` and `messageRef`.
Leave unrelated items unchanged. Keep previous approvals. Handle a requested new design decision separately.
Correct, rebuild and verify the requested items. Check every selected consumer and rerun regressions and security checks.
Return only the corrected items and their comparisons. Disclose any material new problem. Do not repeat the full review.

Record a direct “Approved”, “Yes” or the copied acceptance prompt for the displayed review using `accept`, `reply` and `messageRef`.
This accepts the local result only. A clarification, prompt file or passing test cannot approve the result.
When prior owner acceptance already covers the exact source and scope, preserve it.

Before seeking acceptance, bind the agreed review address and required checks when known as described in [release.md](release.md). On acceptance, run `python scripts/guided.py owner STATE` immediately. Relay only the new message for the saved workflow.

- V12 enters [Independent Cross-Validation](workflow.md#independent-cross-validation). Start the separate review within existing permissions. Explain any missing access or evidence that puts the review on hold. Keep the release draft private.
- Earlier reviews keep the Phase 4 release invitation. Include the verified private dashboard link and the exact prompt. Use preparation only if the destination, access or release rules limit delivery. Follow [protection startup](phase4-protection.md) for instruction decisions.

Never treat Phase 3 approval as release authority. Follow the [release procedure](release.md) only within separate permission.

For standalone work, apply the same checks and owner experience to the verified exported approvals.
Use `verify-standalone` to check the package. Keep its technical output private. Never manufacture a checkpoint approval.
A standalone review cannot bypass the V12 hold. Fill any eligible release prompt from the actual result and named testing environment. Never expose placeholders or guess a destination.

## Internal measures

Keep the implementation, verification and acceptance counts separate. Track the number of corrected items and measured pairs.
Track regression and security outcomes, outstanding checks, combined reviews and the exact owner decision.
Use the existing private evidence and journal for these measures. Never add a dashboard to the owner summary.
