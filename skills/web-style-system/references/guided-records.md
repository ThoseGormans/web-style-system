# Guided records for the assistant

## Phase 1 package approval

Follow the [design guide procedure](design-guide.md) first. Include `guideInspection` in the package descriptor. Present the complete checked package once via `guided.py owner STATE`. For a complete approval of the untouched proposal use `{"type":"approve-guide","atRevision":N,"messageRef":"actual message ID","reply":"actual owner reply","advance":false}` with the current revision and original reply. Set advance only for an explicit Phase 2 request. This event derives scope and IDs from the displayed package. For edits use the regular decisions below. Never replay one reply across many cards.

Run these helpers from the skill directory with Python 3.11+ and the Phase 1 PDF tools. Linking a decision to its printed PDF page uses PDFium or Poppler's `pdftotext`. When Pillow is unavailable, use the verified PDF page raster for the visual. Phase 2 validation also uses Node.js 22+. For the conversation and the exact approval questions, follow [guided review](guided.md). The owner can answer naturally in chat.

## Phase 2 exception to the individual review protocol

Use [Phase 2 owner review](phase2-summary.md) for all new and resumed audits. Process the entire available audit internally.
Use `present` with a verified bundle and optional grouped questions. Use `summarize` for an earlier unapproved package.
Use `python scripts/guided.py owner STATE` for the single outgoing message.
The private status and event results are never owner prompts. A delivery updates the revision.
The individual cards, decision export and separate final presentation below describe Phase 1 and historical records.
Only an actual reply to the Phase 3 question can bind the proposed corrections and authorize local work.

## Phase 3 owner messages

Use the [local implementation review](phase3-summary.md). Keep the private JSON internal. After an event, use the latest revision.
Use `python scripts/guided.py owner STATE` once for each new owner message. An empty result means no new message.
A delivery updates the revision. Preserve the exact question, answer and message reference.

## Open or recover a review

Use an ignored private path for `STATE`.
Run `python -B scripts/guided.py start STATE --root PROJECT --owner NAME`.
This opens a matching checkpoint without changing earlier approvals. Use a new path only for a new review. Check the [workflow version](v12-foundation.md) before interpreting a phase number.

Use `python -B scripts/guided.py next STATE` on each later turn.
Follow the [next action](owner-flow.md#start-or-return) and respect active operations or stops.
Use `python -B scripts/guided.py status STATE` for private details.

New `start` and `init` records use V12. Phase 4 is the pending independent check. In legacy reviews the short view shows Phase 4 at the accepted release handoff. These records keep their Phase 3 number and original handoff step internally.

Initialize the worksheet with the [Phase 1 project startup command](phase-one-source-and-visual.md#build-and-check-the-worksheet) and add `--guided`.
Give each version its own manifest, pack folder and PDF inspection folder.

Use `lastDecision` to recover an individual choice, a batch, an approved subset or separate permission to proceed. A stop, resume or checkpoint note cannot replace it. Read `progress.summary` before opening the full records. Counts come from local files only. A missing count appears as `unknown` in the summary and `null` in structured fields.

Count pending choices and requested adjustments as open decisions. Count reviewed checks against known in-scope checks. Keep approved exclusions and incomplete discovery visible. Phase 3 carries forward the approved audit counts and uses only the selected IDs for verification. Inspected PDF pages count report pages separately from application checks. Report owner acceptance independently.

Submit 1 JSON event with `python -B scripts/guided.py event STATE EVENT.json`.
Set `type` to the event name and `atRevision` to the latest revision from `next` or `status`.
Check stale events against the current state before trying again.

This example records the reply to a displayed choice.

```json
{
  "type": "choose",
  "atRevision": 2,
  "id": "D-04",
  "choice": "approve",
  "reply": "Yes, keep Cancel outlined on entry forms.",
  "messageRef": "fictional-turn-12",
  "scope": "Entry forms"
}
```

Use the real reply and a unique conversation reference (a local turn number is sufficient). The assistant interprets the reply in the context of the actual preceding question. Record only safe text; exclude credentials and private account data.

| Event | Required inputs and effect |
| --- | --- |
| `present` | `bundle` descriptor and ordered `items`. Each item has `id`, `name`, `members` (rule or finding IDs), `scope`, `terms` and optional `dependsOn`. Assign every member once. Put a prerequisite before its dependent. |
| `review-format` | Record the owner’s request in `reply` and `messageRef`. Choose `format` (`single` or `batch`). `formatScope` defaults to `phase`; use `workflow` only if requested. |
| `show-batch` / `choose-batch` | Show each card with `id`, `visual` and `pdfPage`. Record one identifiable choice per item in `choices`, including the owner’s exact `quote`, with the full `reply` and `messageRef`. Clarify an ambiguous answer. An explicit approval of all displayed cards covers just those cards. |
| `show` | Current decision `id`, project-relative `visual` and one-based `pdfPage`. Use a sealed image or its inspected PDF page raster. Set `nextMeansApprove` only if the owner sees that exact offer. For a revised example, provide the inspected working `bundle` that contains it. |
| `visual-failed` | Current `id` and `reason`. Repair delivery before collecting visual approval. An owner may explicitly defer an unseen choice and record the visual gap. |
| `choose` | Current `id`, `choice` (`approve`, `adjust`, `retain`, `defer`), `reply`, `messageRef`, and narrower `scope` when applicable. Include `amendment` for an adjustment or `visualGap` for an explicit deferral with missing evidence. `retain` preserves an existing approved exception and its scope. |
| `revise` | Current `id`, updated `terms`, `scope` and `expected` mapping member IDs to their revised canonical records. For changed token values include `tokens` mapping referenced names to exact values. Present the refreshed visual. Use `reopen` with `id` and `reason` to revisit a prior choice and its dependents. |
| `final` | Fresh revised `bundle`. Copy the JSON from `guided.py decisions STATE` into `worksheet.decisionHistory` in Phase 1 or `page-audit.json`'s `decisionHistory` in Phase 2 *before* building the final package. |
| `approve` | Owner's `reply`, `messageRef`, accepted member `ids`, exact `scope` and boolean `advance`. Use true only for an affirmative answer to the combined question. With false, freeze the approval and leave the next phase pending. Offer one short reply only when appropriate. A later explicit continuation uses `proceed` with the real reply and message reference. |
| `operation-start` / `operation-end` | Record owned operation `id`, `description` and authorized finding `ids` for implementation before launch. Record `outcome` on completion or confirmed cancellation. |
| `checkpoint` | Store lists of `completed` and `remaining` work. |
| `ask` / `clarify` | In Phase 3 group all open factual questions once. Show the review. Record one `reply` with its `messageRef`. No change in authority. |
| `finish` | Bind the entire inspected Phase 3 `bundle`. Resolve recoverable failures internally. Show the verified local result once at `implementation-review`. |
| `correct` | Record the actual correction request in `reply` and `messageRef`. Supply only the requested approved `ids`. Use a fresh report and verify the complete selection. |
| `accept` | Bind the actual `reply` and unique `messageRef` to the displayed local result. Show the next owner message once. V12 enters independent cross-validation. |
| `recheck` | Supply a `reason` to repeat incomplete or stale verification within the approved scope. |

## Resume an earlier review

Keep the private checkpoint and its original artifacts together. For an earlier Phase 2 review, status validates the audit, findings, plan and stored hashes. It calculates additional counts in memory. Approval also checks the exact PDF and its inspection. A newer renderer can produce different HTML and Markdown for unchanged data. Only the previously inspected, unchanged files can use those saved receipts.

If current checks reject an earlier record, present a fresh version. This includes inconsistent links, duplicate viewports or changed counts. Restore missing files from the exact reviewed copy when available. Never edit a saved hash or transfer approval to changed evidence.

## Recover a blocked report

1. Read `qa.blockers` and `nextAction` privately. Complete available work automatically.
2. Keep the report available. Disclose only material limitations unless the owner requests more.
3. If a frozen approval changed, restore the approved files or obtain a fresh scoped review.
4. For a blocked or stale implementation report, submit a `recheck` event with the current revision and a specific reason.
5. Correct only the approved findings and repeat affected checks.
6. Prepare a new version in a fresh folder.
7. Submit `finish` again after inspection.

The checkpoint keeps earlier PDF receipts in `previousReports`. An explicit stop prevents rechecking. While stopped, status reads the saved checkpoint without launching verification. On resume, status checks the frozen approvals, active files and recorded source inputs. Changed evidence suppresses the question.

`qa.reportComplete` records report completion. `qa.eligible` requires local acceptance and matching verification evidence. Neither establishes independent cross-validation or authorizes delivery.
A legacy `deployment-question` step is an invitation for a separate decision. It grants no permission.
A previous approval remains valid only for the same tested result and scope. Keep earlier evidence when corrections reopen verification.

## Bind the artifacts

All paths below are project-relative. Bind only finished artifacts. Keep full versions and inspection receipts across all handoffs.

| Phase | Bundle descriptor | Next authorized input |
| --- | --- | --- |
| 1 | `manifest`, versioned `folder`, `inspection` and `guideInspection` for the visual guide | After combined approval run `python scripts/guided_packages.py seed STATE --phase 2 --out FRESH.json`. Use its frozen style and references, consume its audit prompt, and reconcile its newly uninspected inventory. |
| 2 | `version`, `folder`, `inspection`, with a saved `plan` only for older reconciled packages | After explicit authorization, the helper stores the plan separately. The plan JSON has the same `version` and a `fixes` array with `id`, `scope`, `correction`, `verification`. Put any project-required ordered roles in `specialistSequence`. After combined approval, seed with `--phase 3`; use only the returned selected fixes and scopes. |
| 3 | `version`, `folder`, `inspection`, `ledger`, `sourceCheckpoint`, `testResults`, `environment`, `releaseScope`, and the `testEvidence` and `visualEvidence` path lists | Record every selected finding in the ledger's `findings` array. For verified fixes link actual tests and comparisons, and give the reason for every unresolved status. Keep the detailed records private. Show the local comparison, get acceptance and then explain the recorded next step. |

In Phase 2 copy the seed's `style` into the audit record. In `inventoryReconciliation` map each inherited condition `id` to current `checkIds`; include a specific reason for empty or changed mappings. Keep new routes in the current inventory. Use the [page audit reference](page-audit.md) for findings and comparison metadata. In Phases 2 and 3 render the completed human PDF using `python scripts/guided_packages.py render-inspection PDF --out FRESH_DIR`. Inspect each resulting image, record the actual checks and reviewer in `inspection.json`, and correct and rebuild if necessary. To carry over identical pages, supply both `--previous-pdf` and `--previous-inspection`. Check every pending raster at readable scale. File identity supports the reviewer’s judgment about what is visible.

Apply both the individual choice's scope and the final approval's scope. If a choice covered all entry forms and the owner finally selected registration only, the audit covers registration. Phase 3 additionally respects the scope of the accepted plan row. If those boundaries are unclear, hold that correction and continue independent authorized work.

For a Phase 2 finding, use `comparison.reference` and `comparison.current` for image paths relative to the audit record, list both in the finding's evidence and supply `comparison.context` from the matching approved specimen in the seed. Record the actual capture conditions. Explain a legitimate difference with `differences`. If either image or a comparable state is unavailable, use `{"comparison":{"gap":"<specific reason>"}}` and keep the missing check unverified.

For Phase 3, use the [implementation evidence reference](implementation-evidence.md) to capture the final source, link current selectors and test real control states. Run the prepare step before authoring the report. Use its counts and artifact identities in the PDF and release handoff. Keep the release draft private. Ask for separate permission for this exact version, scope and environment only at an eligible release handoff.

## Recover the next action

Include the public project label and current limits in the normal checkpoint event before a handoff. Preserve actual completed and remaining work. A fictional example follows.

```json
{"type":"checkpoint","atRevision":8,"completed":["Review"],"remaining":["Audit"],"handoffContext":{"project":"Harbor Museum","branch":"exhibit","auditOnly":true,"restrictions":["Local fixtures only","No publishing"]}}
```

Set handoffContext before the final decision. Verify the project label, current checkout and existing branch against the project itself. Keep the checkpoint and generated files in an ignored private directory outside reviewed packages. For a legacy checkpoint missing branch information, supply it in a checkpoint event preserving the existing limits and progress. Mark auditOnly true for a run restricted to review. It remains read-only through recovery. An implementation request needs separate scope and explicit authority. Do not change permissions to make a handoff work.

Follow the [owner handoff](../templates/PHASE-COMPLETION.md) for each phase. Phase 1 retains the dated decision record and portable handoff.
Use the combined Phase 2 or Phase 3 message without additional prompts. Confirm current permissions and evidence privately.
A stop overrides the card. Restore stale evidence before relying on a decision. Standalone work follows the same owner experience.

## V12 Phase 4

The [V12 record guide](v12-foundation.md) defines the measurement, missed issue, regression and independent observation events. They change no approval or permission.

After acceptance, read `next` and relay the pending-check message with `owner` once. The `cross-validation` step cannot authorize protection or delivery. See [Independent Cross-Validation](workflow.md#independent-cross-validation). Never submit release events, infer a pass or replace the checkpoint to continue.

<a id="phase-4-result"></a>

## Release and Protect

V12 enters Phase 5 after current independent evidence replays successfully. Its release request uses `start-phase5`. Earlier four-phase checkpoints use `start-phase4`. Independent completion alone grants no preparation, protection or delivery permission.

Before Phase 3 acceptance, bind the [destination and required checks](release.md#private-verification-record) when known.
After legacy Phase 3 acceptance, follow the separate [release procedure](release.md). Record the actual outcome with a project-relative PDF.
Use [protection startup and instruction decisions](phase4-protection.md) before delivery.
Record the matching `reply` and a unique `messageRef` in the startup event for this workflow. In V12, use `guided.py instructions STATE` to show the current proposal, then record a separate `protect` decision even when the proposed additions have no conflict. Keep the exact approved `reviewUrl` and required checks in the accepted release descriptor. Historical V12 packages without an exact destination can still use local preparation.
Use the [grouped comparison](owner-flow.md#review-instruction-conflicts-once) only for open rules.
An empty `ownerReply` means the instructions need no new decision.
Use `instructions STATE --reopen` only if the owner explicitly asks to revisit a held choice.
When that start already recorded release permission, omit both reply fields from `release-report`.
Otherwise a delivered result requires its own exact reply and unique message reference for the displayed version, scope and destination.
A preparation-only decision never permits delivery.
An accepted review, generated draft, simulated outcome or preparation prompt cannot prove delivery.

```json
{"type":"release-report","atRevision":24,"path":"handoffs/v4/RELEASE-HANDOFF.pdf","outcome":"simulated"}
```

The report records `delivered`, `simulated`, `blocked` or `not authorized`. Only a separately authorized delivery may include `verification`.
Keep observations and original check outputs in private files. A report alone never permits a link or a ready message.
The helper validates records. It never performs delivery. A missing record never licenses a retry.

To finish pending checks for the same authorized delivery, use `release-checks` once new evidence exists.
Keep the original report and every earlier check ID. Use fresh files and the current revision. A completed result rejects a repeated event.

```json
{"type":"release-checks","atRevision":26,"verification":"handoffs/v4/observations-2.json"}
```

Read the new message once with `python scripts/guided.py owner STATE`. Include [Final results](final-results.md) in the same response for every outcome. Check links to both PDFs and the dashboard. When the V12 descriptor requires hands-on owner review, use the displayed test-copy request and its separate reply in `release-checks` before recording that check as passed. Explain any missing output. Retry local reporting only. Keep the release handoff private unless requested.
The private status lists `ready` separately from local acceptance. A changed source, approval or receipt removes the ready message and link.
The owner gets no continuation prompt when finished. Keep old handoff files intact.

## Phase 1 discovery checkpoint

Before presenting, submit an inventory event with atRevision and receipt (project-relative path and sha256 of the independent ledger). During preparation, use inventory-batch events with the same event fields for each fresh measured worksheet snapshot. Status rechecks the ledger and batch. Changed evidence suspends coverage credit. On pause retain the latest version. On explicit resume verify it and work through all uninspected and recoverable conditions.

For late discoveries before approval submit an expanded inventory under a new version. Preserve earlier IDs and update the worksheet. Reconcile and rebuild without replaying settled choices. After approval preserve the frozen record and reconcile new routes in the current audit or a fresh review. Never edit historical evidence.

For `approve-guide`, let the helper derive the reviewed conditions. Never add IDs, scope or conditions. For `approve` with `proposalReview`, keep the derived mapping. For an older ledger-backed `approve` without that mapping, supply `conditions` with each selected rule ID and its reviewed condition IDs within both approved scopes. Keep inherited approvals and exceptions from the ledger. Review the mapping with the owner. Do not infer applicability from examples. The Phase 2 inventory carries phase1 observations alongside the new uninspected state. Include system, component, consumer, theme, scroll and fixture on mapped checks, as well as route, role, viewport and state. Preserve excluded dispositions. Each finding must be within its approved conditions. A missing reference remains a comparison gap.

## Phase 1 pace

Use this queue only for requested adjustments or individual review after showing the complete guide.

Use `decisionQueue.summary`, `display` and `comparisonBatches` after each answer or resume. The Phase 1 decision queue uses reviewVersion 3. This is separate from the workflow version. Older checkpoints retain their pace and historical evidence. Use a fresh version for renewed discovery. Do not rewrite approved artifacts. Group equivalent members before allocating stable IDs. Reconcile [occurrences](phase1-bulk.md) first.

- Defaults are 100 decisions and 25 changed pages per set. For “12 at a time” record review-format with format batch and the original reply and messageRef. “8 pages” changes only comparison size. “One” sets single. A pace request is never approval.
- Show only ready independent decisions. Use show for one, show-batch for several. Offer “Next” explicitly for the displayed choices only, setting nextMeansApprove on the show event, never on individual cards in a batch. If visuals fail, repair them before acceptance.
- For an unqualified Approved, Approved all, announced Next or clear supported typo, choose-batch can omit choices. It expands the displayed IDs and records them separately. For mixed replies include exact clauses and IDs. Use reject for explicit rejection. For an answer combined with “Five at a time” or “One at a time” include the exact separate pace clause in pace. Preserve original replies. Do not guess at qualifications or ambiguous answers.
- Immediately revalidate all affected occurrences, show progress and present the next group. Respect explicit stops. For late independent discoveries use extend-review with fresh, inspected evidence and the complete ordered register. Append without renumbering. Preserve earlier terms and exceptions. For changed values use adjustment and a revised visual, never silently extend scope.
- Keep package approval and handoff separate. A batch reply grants no authority outside the displayed choices.
