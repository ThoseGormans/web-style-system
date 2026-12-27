# Protect the approved design

This procedure belongs to Release and Protect. [V12](v12-foundation.md) opens Phase 5 after the current independent result passes. Use `start-phase5` for the exact preparation or delivery request. Show `guided.py instructions STATE` and record a separate `protect` decision before changing instructions, including additions with no conflicts. An owner decline or deferral leaves the applicable files unchanged. Earlier four-phase reviews use the Phase 4 startup and bundled no-conflict choice below. Existing automatic checks continue under their saved permissions and opt-outs.

Give the owner the [private dashboard](owner-dashboard.md). V12 can open it before release. Keep application navigation unchanged.
Apply this process to new and updated pages, components, forms, dialogs, reports, PDFs, emails and templates.
Keep [delivery](release.md), project instructions and permission to change source files separate.

Use the [same worksheet](object-inventory.md) on each authorized page check.
Include the Phase 1 system, role, theme, fixture, viewport, state and scroll position in the verification context.
Check repeated controls even when the selected rule matches. Show the approved and current renders together when available.
Explain changed values. Keep missing images and new objects open. Preserve every kept value and approved exception.
For reports, PDFs and emails, use the existing output review with the matching approved reference.
Use the latest valid measurement for the current revision and worksheet. A recheck must not add an edit.
Report the scope of the check. List all available open rows and link the current comparison when available.
Show separate counts for objects, buttons, open items, kept choices and exceptions. Keep a partial check separate from full coverage.

## Start from the accepted version

1. Read current instructions and the approved rules, exceptions, stylesheet and actual application style entry point.
2. Check the [guided record](guided-records.md#phase-4-result). Resume its current step. Never repeat delivery.
3. Present the verified dashboard link in the handoff. Keep the release result separate.
4. Record the exact owner reply using `start-phase5` for V12 or `start-phase4` for a legacy review before doing any authorized work.
5. Show any `instructionReview.ownerReply` once. Collect the owner's decisions together.
6. Record one `protect` event for the displayed revision and digest.
7. Verify the saved text, unchanged passages and instruction counts. Explain any pending rules.
8. Follow the separate release decision. Keep local preparation private.
9. Refresh after changes and checks. Report missing evidence and preserve all prior approvals.

Use the actual project checkpoint in place of `STATE.json`. Run these commands from the installed skill directory.

```sh
python -B scripts/guided.py status STATE.json
python -B scripts/guided.py event STATE.json owner-start.json
```

In V12, the separate instruction request names the update even when there are no conflicts. In a legacy handoff the request can include a no-conflict addition explicitly.
The helper adds [one managed section](../templates/DESIGN-PROTECTION.md) after the applicable matching approval.
Existing invitations keep their original meaning. A prior permission that omitted instructions cannot authorize installation.
Local preparation never permits delivery. A ready message still requires the [destination checks](release.md#private-verification-record).

## Review existing instructions

Read applicable root and nested instructions, including shared imports. Identify any additional rules the helper cannot detect.
Check scope, conditions and approved exceptions. Do not infer a conflict from a keyword alone.
Preserve compatible guidance. Keep security, privacy, access, release, accessibility and unrelated rules intact.

Use this command for an earlier handoff, an interrupted decision, a changed file or independent protection without delivery.

```sh
python -B scripts/guided.py instructions STATE.json
```

The preview lists applicable files, line numbers, current text and proposed replacements for supported rules.
It includes a private digest and revision. Keep these identifiers out of the owner's question.
If the rule is complex, review it in its file. Do not automatically rewrite an exception or mixed instruction.
Give the owner a clear comparison of the affected styles and the expected result. Redact sensitive information.
Use the actual approved design as the authority. Never edit a frozen standard to make a check pass.

| Reply | Action |
| --- | --- |
| Yes | Replace only the listed, eligible rules and add the displayed protection section. |
| No | Keep all files unchanged. Record each choice as `keep`. |
| Decide later | Keep all files unchanged. Record each choice as `defer`. |
| 1 replace, 2 keep | Update only eligible files. Hold a file and its shared source if any rule there stays open or unchanged. |
| Missing, ambiguous or stale | Leave files unchanged. Resolve only the outstanding decision. |

If a rule needs manual review, hold it. Show the exact proposed edit separately before any authorized manual change.
Keep unaffected checks running. Review the resulting files again before claiming protection.
A changed file, approval or target invalidates the previous preview. Never reuse a reply for a new question.

## Record decisions

Use the actual current revision for each event. The following example uses placeholders for private values.

```json
{
  "type": "start-phase4",
  "atRevision": 42,
  "reply": "EXACT_DISPLAYED_REQUEST_RETURNED_BY_THE_OWNER",
  "messageRef": "UNIQUE_OWNER_MESSAGE"
}
```

Only use the actual reply. Send events through `guided.py event STATE.json FILE.json`.
For an instruction decision, map each displayed rule ID to `replace`, `keep` or `defer`.
Use an empty decisions object for a separate request covering only a new section.

```json
{
  "type": "protect",
  "atRevision": 44,
  "reviewed": "CURRENT_PREVIEW_DIGEST",
  "decisions": {"FIRST_RULE_ID": "replace", "SECOND_RULE_ID": "keep"},
  "reply": "1 replace, 2 keep",
  "messageRef": "SEPARATE_INSTRUCTION_MESSAGE"
}
```

The helper checks the current files again before writing. It preserves explicit verification opt-outs.
It does not install hooks, start watchers, grant correction privileges or publish the dashboard.
Restore missing permissions or evidence only with appropriate authorization. Recheck any change to the tested source.

For a project without guided records, use the same decision process.
Run `node scripts/project-protection.mjs preview --project PROJECT` with JSON on standard input.
Provide `standard` and `stylesheet` as approved project-relative paths. Review the discovered files.
Supply an explicit `files` list only when the verified project scope requires it.
Use `install` with the same inputs plus `reviewed`, `decisions` and explicit `consent` set to true after approval.
Use `status` with the original inputs to confirm the result. Preserve the decision in the project's private record.

## Verify each change

1. Find every consumer of the changed component, template or stylesheet. Include newly created views.
2. Reuse the approved shared styles. For email and print, derive any required inline styles from the same values.
3. Run [Verify](verify.md) on affected pages with matching data, role, state, size, theme and scroll position.
4. Compare each [report or email render](visual-mismatch.md) in its actual output format.
5. Show the approved view beside the current view. Name the element and explain the measured difference and its effect.
6. Recommend a correction to the shared style. Respect existing permissions and exceptions.
7. Recheck affected uses after each authorized correction. Preserve any unresolved findings.

An explicit opt-out limits checks to owner requests. Use an approved Verify plan for page tracking.
Automatic checks need an enabled, working [project trigger](verify-runtime.md).
For reports and emails, the assistant must supply authorized local renders. Never send test mail without permission.

## Read the dashboard

Guided startup creates `.local/web-style-system/v2/dashboard.html` and `dashboard-summary.v3.json`.
The dashboard checks the original evidence and preserves earlier history.
Open the HTML after file checks pass. Reload it after a new result.
Rebuild a missing snapshot with `python -B scripts/guided.py dashboard STATE.json`. This grants no release permission.

| Measurement | Meaning |
| --- | --- |
| Edits checked | Eligible edits with complete measurements and both views divided by eligible edits since setup. Missing history or no edits gives unknown coverage. |
| Automatic coverage | Complete automatic comparisons divided by eligible edits. See [status and limits](verify-runtime.md#confirm-execution). |
| Compliance | Matching measurements on fully checked edits divided by all measurements on those edits. Check incomplete edits separately. |
| Timing | Median and 95th percentile for independently timed automatic single-page comparisons. Exclude estimates, practice runs, retries and shared changes. |
| Corrections | Count verified fixes and confirmed restorations against rollback attempts since setup. Missing correction evidence stays unknown. |
| Automatic and manual | Separate recorded triggers. A saved preference alone proves no execution. |
| Affected views | Distinct page conditions. A shared edit affects multiple views. |
| Checks | Matches, differences and unverified checks. Coverage alone says nothing about compliance. |
| Fixed and returned | Issue transitions recorded since startup. A repeat observation is not a second fix. |
| Reports and emails | Distinct output reviews. Missing or stale comparisons remain unverified. Pixel changes require inspection. |
| Instructions | Files covered, pending rules, replacements, retained rules, deferred choices and disabled checks. |
| Release | Approved change sets, latest outcome, open checks, owner review and observed customer impact. |

Keep the dashboard private. At release phase completion, automatically share [Final results](final-results.md) with the owner. Include the overview PDF, detailed PDF and local dashboard even when delivery was blocked or changes stayed local. Explain any missing report and retry only the local report. An unavailable dashboard never authorizes another delivery.
