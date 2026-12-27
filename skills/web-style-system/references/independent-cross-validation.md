# Independent Cross-Validation

Development Phase 5 implements owner Phase 4. It starts with the exact locally accepted candidate, frozen visual standards and selection. Follow the active checkpoint and the project's existing permissions, opt-outs and stop requests. Keep the review and evidence private. Historical four-phase reviews follow their recorded workflow.

## Assign a separate reviewer

The implementation author and the independent reviewer work in separate sessions. Use a separate agent with fresh context or a separate human reviewer. The coordinator verifies the assignment and controls what evidence is shared. Give the reviewer the approved references, scope, source version and instructions for operating the authorized local application. Keep the earlier screenshots, audit findings, verification conclusions, acceptance discussion and technical comparisons with the coordinator until the new observations are sealed.

Run `python -B scripts/guided.py next STATE` before work. Use `guided.py event STATE EVENT.json` for each event and replace `atRevision` with the current revision. During `cross-validation`, record an `independent-start` event using these additional fields.

| Field | Use |
| --- | --- |
| `session` | Fresh stable ID for this independent inspection. |
| `reviewer`, `implementer`, `coordinator` | Distinct operator labels for the reviewer, original implementer and coordinator. Keep private identities out of the evidence. |
| `method` | `separate-agent` or `separate-reviewer`. |
| `role` | The reviewer’s role in this inspection. Use a plain role label. |
| `blind` | True only when the reviewer has received the approved scope and candidate and has yet to see the original findings or conclusions. |

Use `python -B scripts/guided.py independent-brief STATE` to project the approved scope. Do not hand the reviewer the full implementation handoff, checkpoint, audit folder or verification report. The tooling checks saved assignments and evidence identities. The coordinator must verify that the reviewer actually worked independently. When a separate reviewer or authorized access is unavailable, record `independent-unavailable` with a plain `reason`. The review stays on hold.

## Capture fresh evidence

1. Independently [discover](audit-discovery.md) pages, alternate views and their consumers using the accepted source and rendered application. Check reusable layouts, repeated objects, native output, shared components, templates and conditional surfaces. Include available roles, fixtures, themes, display sizes, modes, data and interaction states. Reuse approved identities when their occurrence matches. Record unexpected surfaces in the independent discovery receipts.
2. Review only the authorized local app and approved fixtures. Follow the [measured capture procedure](visual-audit.md#bind-each-measurement). Use the actual viewport, scroll, state, browser, engine, data, role and matching 1× frame. Include approved zoom, scaling, orientation and responsive context when relevant. Keep actual page captures, full visual census and screenshots. For native output, use the applicable render and object census.
3. Document accessibility, formatting, interactions, clipping, wrapping and visible details the collector could not verify. Keep the measured properties, typed facts, units, geometry and exact relationship endpoints. Compare against the approved values and tolerances. Mark unavailable, deferred or ambiguous work open and preserve approved exemptions. Never fill a missing measurement from the reference or from CSS alone.
4. Save fresh unlinked files in a private evidence folder. Use separate append-only batch files. Capture IDs and sample records must be new. Preserve the original candidate snapshot bytes and sanitize all images and JSON before keeping them. Omit credentials, private content, raw account identifiers and browser session data.

Each batch JSON has `candidate`, `session`, `reviewer`, `blind` and `observation`. The first four fields match the independent brief. In `observation` use `runId` equal to the session ID, `pages`, `inventoryReconciliation` and [`visualDiscovery`](audit-discovery.md#bind-the-evidence). For each frozen page use its existing `id` and `checks`. Reviewed checks carry an `id`, `disposition` of `reviewed`, `coverage`, `visualCapture` and `evidence` for exactly the fresh image and measured sample. For inaccessible checks record `blocked` or `not-inspected` and no invented capture. Existing exclusions remain excluded.

The sample carries `capturedAt` with a UTC offset during the assigned review, `runId` and the accepted `sourceSha256` in addition to the [usual capture bindings](visual-audit.md#bind-each-measurement). Snapshots in `source/` match the source checkpoint and link all reviewed dependencies. Use optional `observations` to record visual details requiring follow-up. Each entry has a measured `checkId`, an exact observed `selector` (or null for a view-level note), a `kind` of `difference` or `gap`, and a short sanitized `summary`. Record the observation before seeing the earlier conclusions.

Submit the saved package with an `independent-batch` event and its project-relative `path`. Intermediate batches are checkpoints. Reuse valid evidence from the same session in the next cumulative batch. Include all required conditions in the final batch and list the unresolved ones. After interruption use `next` to resume the existing session. Resume a paused checkpoint only after an explicit owner instruction.

## Reconcile and show the result

1. When independent discovery and observations are finished, submit `independent-seal` with `session`. The coordinator can then run `python -B scripts/guided.py independent-report STATE` to get the reconciled technical report and its digest. Retain the independent and earlier evidence. A repeated measurement counts only once and identical pixels alone establish neither independent provenance nor a copied capture.
2. Investigate discrepancies and missing coverage at the same occurrence, viewport, state and scroll position. Check shared styles, related components, equivalent occurrences and protected exceptions. Confirm disputed cases using a fresh independent check and preserve the two accounts. Counts describe checked details, including differences. An unknown total has no percentage.
3. Add `--examples PRIVATE/INDEPENDENT-VISUAL.html` to generate the offline comparison beside the independent batch. Inspect the actual HTML in a local browser. Compare the full views, object close-ups, measured values and any ordinary data or rendering differences. Give David one plain summary with the labeled comparisons, practical effect and what remains. Give a copyable request when owner input is needed. Keep detailed evidence separately available.
4. If a confirmed difference matches an exact selected property and occurrence, use `independent-return` with the current `session`, report `sha256` and a project-relative `analysis` file. This JSON lists one entry per eligible returned discrepancy with its `id`, `whyMissed`, `cause`, `regression` and `scope` of `project` or `general`. Follow [implementation verification](implementation-visual.md) to correct and rerender within existing authority. Check equivalent uses and capture the regression evidence. A changed candidate requires a fresh owner review and separate independent validation. Keep the last reviewed candidate as history. Work outside the selected scope needs a separate proposal and authorizing decision.
5. When the evidence is eligible, submit `independent-complete` with the current `session` and exact report `sha256`. The checkpoint replays the saved evidence and opens owner Phase 5 only after a valid independent result. Permission for delivery and instruction changes still requires the existing separate decisions. David retains final visual and usability acceptance.

If independent evidence changes after submission, restore the exact evidence or use the guided recovery route indicated by `next`. Preserve the previous inspection as history. If the candidate itself changed, return to local review. A held, stale, incomplete or unsupported inspection cannot clear the release gate.
