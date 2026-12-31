# Private V12 dashboard

Open **Quick Design Check** for the [current checklist and session handoff](quick-check.md). Expand grouped differences to see recorded values and sample pages. Use the full review for counts, decisions and release conditions. Share only the permitted brief with the independent reviewer.

The dashboard follows the five [owner milestones](owner-flow.md). The six development phases are tracked separately in the repository roadmap. Earlier four-phase reviews keep their original dashboard and reports.

## Open or refresh the saved review

Run `python -B scripts/guided.py dashboard STATE` against the current checkpoint. Open the returned local link. The dashboard is an offline snapshot from the time shown on the page. Refresh it after a decision, a new capture, a pause or a changed receipt. Use `next` and `owner` for the authoritative next step and an actual owner decision. Copying a prompt from the dashboard does not record a reply.

The milestone bars track workflow steps. Measurement sections count checked pages, views, states, objects, relationships and measurements as applicable. Unknown totals stay unknown. Timing comes from the saved UTC timeline, including waits and repeat visits. Approved scope, retained decisions and exceptions remain private to the project. The owner sees the pertinent counts and summary while individual measurements and paths remain in the working evidence.

During owner Phase 4, open the illustrated comparison only after sealing the [independent review](independent-cross-validation.md). Use the offline HTML for full pages and details and the visual PDF for a fixed record. Each identifies the candidate, source, scope and relevant outcome. Compare matched captures and preserve any missing or changed condition. If a link is unavailable, verify the original receipts and refresh. Keep historical reports and earlier candidates.

## Keep the review and release decisions separate

1. The dashboard can open at owner Phase 1. Incomplete work shows a hold and any next step. Dashboard generation does not install Verify, change application files or authorize edits.
2. Independent replay against the current accepted candidate determines eligibility for owner Phase 5. A narrowed or missing scope, unresolved difference, stale capture or incomplete evidence leaves the check open.
3. Use the actual [release and protection procedure](release.md). Review the agreed test destination, exact candidate and scope. Record separate owner decisions for preparation, delivery and instruction changes as applicable. Follow project restrictions, pauses and opt-outs.
4. Record the observed outcome once. A blocked, simulated or local result stays labeled. Required destination checks and any separate owner visual review remain visible until verified. Use the [final results message](../templates/FINAL-RESULTS.md).

Keep `.local/web-style-system/v2/` private and excluded from Git. Preserve the history, read-only snapshots, HTML and PDF files together. If interrupted or if evidence changes, resume the same checkpoint, restore the receipts or use the guided recheck, and refresh the local report. Never repeat delivery to recreate an output.

The trusted coordinator assigns the genuinely separate reviewer and supplies permitted evidence. The tooling checks receipt consistency and replay. It does not independently identify the reviewer or operate a hosted deployment.
