# Measured visual audits

Development Phase 3 enhances owner Phase 2, Audit Application. Use the existing read-only authorization and work in the private review folder. Never write to the audited app, run its build, follow links automatically, change data, grant access or submit forms. Respect opt-outs, pauses and stops. Use only explicitly authorized roles, fixtures, local snapshots and already available renderers. Omit secrets and personal data. Record unavailable work as a gap.

Start with [discovery](audit-discovery.md), the approved [standards](visual-standards.md) and the existing Phase 2 package. Keep historical reviews and approvals intact. Never restart or convert a review just to obtain measurements.

## Prepare the checks

Run `python -B scripts/guided_packages.py seed STATE --phase 2 --out SEED` from the skill folder during an authorized audit. Follow [the page procedure](page-audit.md) and [object reconciliation](object-inventory.md#prepare-the-phase-2-audit). New seeds with `visualStandards` retain the approved pages, tokens, worksheet and per-condition decisions. Reuse these exact IDs. Keep a separate draft and evidence folder for each submission.

- Review the [shared stylesheet](central-styles.md). Trace canonical variables, imports, inherited declarations and local overrides. Check all consumers and local variations, including exceptions. Follow each shared source, rule and token in the resulting consumer list. A potential effect still needs confirmation at the individual occurrence. Record an unknown if an import or override cannot be verified.
- Use one stable page ID per page and one check per rendering condition. Keep each alternate `viewId` distinct. Give every discovered condition a disposition, including blocked and excluded checks. Preserve inherited exclusions and give explicit reasons. Record `system`, `role`, `state`, `fixture`, `theme`, `viewport`, `scroll`, any `visualContext` and applicable `pageId`, `component` and `consumer` on the check. Map the approved condition to one exact check through `inventoryReconciliation`. Multiple matches remain ambiguous.
- In an authorized browser, inspect each settled state and its actual capture. Use a trusted in-memory copy of `scripts/collect-dom.js` with `includeVisualCensus` set to true. Supply `visualTargets` as a JSON array of reviewed unique pairs such as `[{"selector":".action","objectId":"pay"}]`. Serialize the data with JSON.stringify and a replacement callback. Never interpolate application code, use raw private IDs, or run an imported sample. Reuse existing project anchors. Give repeated components distinct occurrence IDs and precise selectors. Never add attributes to a running application.
- Keep both independent inventories and the full `visualCensus`. Its ordered nodes map selector, parent, visibility, clipping, overflow, gaps and optional identity. Inspect text runs, pseudo-elements, generated content, frames and unsupported surfaces separately. Mark unsupported captures unverified. Do not invent a complete inventory from the preview or clear a gap by hand.
- Keep the actual image, JSON sample, distinct input snapshots and their SHA-256 receipts under the audit folder. Use sanitized, regular, unlinked files only. Capture at 1× in the same CSS frame and scroll position as the approved example. Use a matching full-page capture or split the view if a box falls outside the frame. Include the matching frozen proposed image in check evidence for a CSS proposal.

## Bind each measurement

Add `visualCapture` to the reviewed check. This example shows field names only. Replace all placeholders with measured records. Attach the sample and image as separate `evidence` entries with a short note.

```json
{
  "sample": "phone.json",
  "image": "phone.png",
  "sha256": "<hash of final sample>",
  "inputs": [{"path":"source/index.html","sha256":"<hash of reviewed input>"}]
}
```

The image entry's `capture` contains `imageSha256`, `rasterScale` of 1 and the actual `context`. Include the exact page route as `page`, the same context fields as the approved preview, browser or output `engine` and `renderer`, and any applicable revisions. Use numeric scroll coordinates. Keep the same context as `auditContext` in the sample. Save `inputs`, `imageSha256`, `pageId` (the audit page's id), `checkId` and a unique `captureId` in the sample before hashing. Replace changed inputs and recapture affected consumers. Verify the snapshots still represent the current application before reuse. Hashes alone cannot prove the origin or freshness of a snapshot outside this folder.

For authorized non-browser output, use the appropriate native renderer and `schemaVersion` of `visual-output/1`. Include the same bindings, `viewport`, `scroll`, `scanned` object count, `truncated` false and an `objects` array with unique selector, boolean visible, measured styles and visible bounds. Supply `visualCensus` versioned by `schemaVersion` of `visual-census/1`, with gaps and ordered nodes. Give each node its selector, parentSelector (null for a root), visibility as `visible`, gaps and any approved objectId. Use actual renderer measurements for optional baseline and typed facts such as `{"price":{"value":"£42.00","unit":"text"}}`. Never infer a baseline, readable label, accessible interaction or formatted value from a screenshot alone.

## Resume and report

Save partial work through `python -B scripts/guided.py event STATE EVENT.json`. Use an event like `{"type":"audit-batch","atRevision":12,"draft":"private/draft.json"}` with the actual current revision. Run `guided.py status STATE` after interruptions. Check draft freshness, reusable captures, outstanding checks and previous counts separately. Refresh changed inputs, restore missing files or document an unavailable check. Reconcile added and removed conditions, rerun affected checks and checkpoint again. Never trust old counts as current. A stopped review requires explicit resume.

Use `python -B scripts/guided_packages.py reconcile STATE DRAFT` before rendering. Reconciliation generates a new `page-audit.json` with `visualAudit` and a private `VISUAL-AUDIT.html`. Keep the submitted package immutable. Recover an interrupted generation with identical evidence or submit from a new private folder. Follow the usual rendering and inspection procedure. Inspect every paired page and close-up locally before delivery. Compare alignment, spacing and responsive states at the same viewport, scroll position and state. Explain genuine differences. David retains final visual and usability acceptance.

- `visual-audit/1` stores condition, layout relationships, stable row and measurement identities, results, equivalent consumers, limits and evidence hashes. Checked includes verified differences. Unknown denominators remain null. A known count only describes the reconciled scope. Classify retained appearances, exceptions, exclusions, deferrals, conflicts, missing objects, stale captures and unverified relationships separately. Keep case-specific preferences in the project. Use [the V12 records](v12-foundation.md) for missed issues, equivalent occurrences and regression follow-up.
- Give [one summary](phase2-summary.md) with the comparison link. Describe the effect and correction of each related group. The numbered list contains only eligible scoped CSS proposals. Measurements alone, protected choices, unknown conditions and new objects grant no edit authority. Record other differences for follow-up. Do not promote a geometry observation to a stylesheet change.
- For an owner's exact “Leave out 1, 3.” reply, send a `narrow-audit` event with the current revision, real messageRef and verbatim reply. Show the revised list once. Only the subsequent explicit approval of the displayed list can authorize the existing local workflow. Never assume consent. No audit evidence clears independent cross-validation or permits publication.
