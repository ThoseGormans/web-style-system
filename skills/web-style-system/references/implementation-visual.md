# Implement and verify selected visual changes

Use this alongside [the implementation review](phase3-summary.md) for owner Phase 3 with a V12 measured audit. Preserve saved packages and prior decisions. Do not convert older reviews in place.

## Local work

Export the guided Phase 3 seed. Read `visualScope.edits` and `editIds` together with the current project instructions, opt-outs and operation permissions. A plan describes the intersection of existing permissions. It cannot grant them. Honor pauses and stops. If a property has no unique source, leave it open. Compare all affected consumers, including retained appearances and exceptions. Keep the approved stylesheet and audit snapshots immutable.

1. Check the active checkpoint, approved standards and individual and overall decisions. Start an `edit` operation for the exact IDs before touching the application. Save a private reversible copy of the last valid files and checkpoint. Keep other edits intact. The live stylesheet must match the audit snapshot or an already documented change.
2. Inspect the selected source, imports, token, component, media condition, overrides and potential uses. Correct the shared declaration only when its effects are authorized. Keep the approved binding. Do not copy the declaration to each instance or change the token definition. An unresolved source, changed structure, new declaration, unrelated change or broader design request needs separate review. A measurement or diagnostic finding cannot extend edit scope.
3. Run the application locally under its existing permissions. Use an authorized UI, disposable fixture or applicable native renderer. Follow the [capture procedure](visual-audit.md) for every affected view, including indirect consumers, repeated instances and exceptions. Keep a consistent browser, engine, role, fixture, view, theme, interaction, rendering context, 1× frame, viewport and scroll. Include zoom, scaling, orientation, mode, data, permissions and breakpoints where applicable. Leave missing conditions open. Inspect layout, typography, formatting, accessibility, motion and interaction behavior alongside measurements.
4. End the operation with its observed outcome. Save fresh [implementation evidence](implementation-evidence.md). Run the applicable functional, accessibility, security and regression checks. Resolve any failure before asking for acceptance. If an unexpected regression or unsafe change occurs, stop the affected work. Restore only your known edits when safe, render the restored state and repeat the checks. Never overwrite intervening work.
5. Continue authorized work automatically. Follow the revision and stop checks for each operation. Use the existing [Verify](verify.md) correction tool only within its separate, active opt-in. It supports a narrow subset of simple declarations with complete evidence, a unique binding, the original audited bytes and eligible consumers. It rechecks after trial and restores failed edits. Run this tool before incremental checkpoints. For more complex or already changed files use supervised local work within the frozen plan. Always complete the full measured review.

## Evidence and checkpoints

The frozen `visualAudit` maps the original evidence, findings and measurements to the approved worksheet. Preserve it. The implementation ledger adds `visualChanges`. For each applied finding include one row per changed property. Copy `findingId`, `property`, `from`, `to`, `path`, `selector` and `binding` exactly from the current edit. Add the actual `cause` and current `sourceSha256`. The verifier reconstructs these substitutions from the audited CSS. Every other byte must remain unchanged. Keep original relative input paths in the source checkpoint, removing the reserved snapshot prefix `source/` once.

Use the existing capture JSON with a unique `captureId` and original `checkId` at the top level. Include the [complete visual census](visual-audit.md), both inventories and measured facts in `sample`. Use the current structural selector and original measured occurrence. Provide additional views via `objectChecks`. Never reuse an audit image as an implementation capture. The guide and the corresponding object checks share the same new image. Keep file names distinct across revisions. Work only with sanitized, unlinked, project-relative files in a private folder. Do not copy credentials, raw application text or personal data.

Bind captures to the full source checkpoint by default. For a view with a proven independent dependency set, a capture may instead bind to the checkpoint of its audited inputs, every potentially shared changed stylesheet for that view and all additional common files. Use the full checkpoint if dependencies are uncertain. The full-page guide receipt, ledger, tests and final report always bind to the complete candidate. Reuse a measurement only when its exact occurrence, source inputs, context, receipt and image remain valid.

In `testResults.cases`, link a passing functional test to each selected `findingId` and `checkId` using `purpose` of `functional`, `accessibility` or `usability` as applicable. Include separate regression and security checks and all applicable changed-control cases. Preserve output receipts independently of screenshots, measurement JSON and source files. Record failures and unavailable checks explicitly.

Between operations, send an `implementation-batch` event with the current `atRevision` and a project-relative `draft` JSON path. The private draft holds `sourceCheckpoint`, `testResults`, `testEvidence`, cumulative `visualChanges` and `measurements` (rows containing `checkId` and `measurement` paths). Save the actual files before submitting. A repeated identical batch adds no retry. Keep earlier files. Read `status.implementationBatch` on resumption.

| Next | What to do |
| --- | --- |
| `continue` | Export the remaining permitted IDs and work only on those. |
| `verify` | Refresh missing or stale evidence. Reuse only the listed unchanged captures. |
| `correct` | Diagnose the failed properties, search related occurrences and recheck the consumers. Correct within the remaining IDs, recapture and rerun tests. |
| `hold` | Stop retries. Resolve a regression, conflict or safety issue before continuing. Repeated results, oscillation or a third failed measurement stop the loop. A missing check cannot clear a hold. |
| `prepare` | Prepare the full package. All evidence is rechecked independently of the batch status. |

Record a [missed issue](v12-foundation.md) with the reason it escaped review, its underlying cause and regression plan. Review equivalent candidates from `guided.py records`. Distinguish a project choice from a general improvement. For an affected issue, link a passed `regression-check` to a current regression case using the same `issue` ID and evidence receipt. Use `recheck` if the issue was discovered after the report. Preserve the previous decision.

## Show the local result

Run the usual [prepare and finish procedure](implementation-evidence.md). Keep owner acceptance pending. Inspect the generated `IMPLEMENTATION-VISUAL.html` and PDF. Compare before, approved and actual captures, including full pages, states, individual objects and spacing. Explain practical impact and any genuine rendering or data variation. Group related corrections. Show known limits. A checked measurement may still differ. Unknown totals stay unknown. Readiness covers only the approved changes and their affected consumers.

Use the [owner summary](phase3-summary.md) once. David decides visual and usability acceptance. A requested adjustment narrows the editable IDs and requires a fresh report for the full selection. Keep technical evidence separate. After explicit acceptance, `python scripts/guided.py implementation-handoff STATE` rechecks and prints the private accepted candidate with exact approvals, scope, evidence receipts, attempts and limits. Keep it private. No independent outcome or release permission is generated.
