# Phase 2 owner review

Carry the [original object inventory](final-results.md) through this review. Keep each finding and its affected objects behind the grouped decision. Check the counts of distinct objects separately from per-view checks.

This procedure controls Phase 2, including earlier saved reviews and single-phase requests.
Use it in place of individual finding cards, completion cards and continuation prompts.
Keep working until all accessible checks finish. Send no progress messages or requests to continue.
Respect a stop, pause or change of scope immediately.

## Run the audit independently

When the new audit seed includes `visualStandards`, use [measured visual audits](visual-audit.md). In the one owner summary, include the link to the inspected comparisons, measured progress and numbered changes. Accept a narrower list without treating the adjustment as approval. The approved stylesheet, individual scopes and explicit exclusions remain binding. Use the existing presentation for historical packages.

1. Read the project instructions, current checkpoint and dated approvals. Keep all earlier choices, scopes, exceptions, exclusions and deferrals.
2. Verify the frozen version, stylesheet, references and decision register. Restore matching evidence where possible.
3. For a guided run, use the authorized [audit seed](guided-records.md#bind-the-artifacts). Reuse valid checks for unchanged conditions. Recheck only missing, changed or invalid evidence.
4. Run the read-only [shared style inventory](central-styles.md#how-the-assistant-starts) when source access permits. Trace imports and consumers. Identify the approved shared entry or record the uncertainty.
5. Follow the [full audit procedure](page-audit.md#process-and-evidence). Reconcile source, navigation, sitemap and runtime discovery with every inherited condition. Inspect all authorized pages, roles, states, themes, screen sizes and scroll positions.
6. Continue through access or evidence gaps. Complete independent checks before any clarification. Use existing access only. Never submit forms, change settings, edit the application, install hooks or trigger business actions.
7. Compare actual and approved views under the same conditions. Resolve routine differences from existing rules. Keep behavioral changes, conflicting rules and unverifiable corrections out of the proposal.
8. In guided reviews, [reconcile the draft with the Phase 1 worksheet](object-inventory.md#prepare-the-phase-2-audit) before rendering. Use the resulting `page-audit.json` for all reports.
9. Save sanitized evidence, coverage, test records, reports, inspected PDF and handoff in the private review workspace. Keep them available on request. Do not add reports to application source or change its documentation.
10. Validate the complete audit. Record real barriers and affected areas. Never convert missing evidence into a pass. Resume outstanding accessible checks automatically.

The assistant runs these steps. A report renderer cannot discover pages or sign in.
If access or tooling limits verification, explain the affected views in plain language.
If the approved shared entry is uncertain, describe one shared stylesheet as the plan. Never claim it already works.
Preserve existing imports. Do not create another stylesheet during the audit.

## Prepare one decision

Keep status, event JSON, technical reports and historical prompts internal.
Use actual findings and a fresh private folder within the review project. Keep the checkpoint beside the private records.
Use the current revision from `python scripts/guided.py status STATE` for each event.

1. Send `present` with the inspected audit bundle. Omit `items` and `plan`. Leave new recommendations pending. Preserve previously recorded outcomes. Include any required project review roles in order as `specialistSequence`.
2. For an existing unapproved Phase 2 review, send `summarize` instead. Use the saved package and decisions. Never repeat a delivered review or replace an approved plan.
3. Omit `questions` when the records settle all material issues. Otherwise supply every unresolved factual question together. Group equivalent cases. Use short questions where “yes” includes the proposed scope and “no” leaves it out. Never ask about an existing approval.
4. Run `python scripts/guided.py owner STATE`. Send only the resulting text. An empty result means no new message. Never paste the checkpoint or add a second approval card.
5. At `clarify`, take one combined reply. Submit `clarify` with the actual `reply` and unique `messageRef`. A single yes or no works for 1 question. Use numbered answers for several. Leave unclear items unchanged. Run `owner` once for the resulting summary.

Example internal event for a new use of an approved style on a page with an uncertain audience

```json
{
  "type": "present",
  "atRevision": 12,
  "bundle": {"version":"audit-2","folder":"private/audit-2","inspection":"private/audit-2/review/inspection.json"},
  "questions": [
    {"members":["F7","F9"],"question":"Can guests see these booking pages?","example":"Guest → Booking list → Details"}
  ]
}
```

Use an accurate, simple visual example only when it helps. Use a label or short illustrated sequence.
Never expose private screenshots. Give requested details separately without restarting approval.

## One summary and one request

Show the overall result, a short table of approved styles, meaningful concerns and verification limits.
Keep the count of affected objects separate from the number of shared styles. State the measured difference when available.
A missing image, a protected value or an unclear mapping cannot authorize a change.
Confirm the shared stylesheet approach and explain which local corrections and tests Phase 3 would perform.
For eligible work, give a copyable reply and end with exactly one Phase 3 question.
Keep the application unchanged while waiting. A direct yes also works. Questions, silence and the generated prompt grant nothing.

For an authorized standalone audit without a guided checkpoint, follow the same presentation rules.
Preserve its named records and scope. Never invent checkpoint approvals. Use this wording for eligible work.

> I approve Phase 3. Make and test only the changes listed here in a private working copy. Keep my choices and exceptions. Keep all styles in one place. Do not share or publish changes.

> Do you approve Phase 3 for these fixes?

An explicit audit-only restriction keeps this run read-only. State that the application stays unchanged and omit the prompt. A separate request must authorize later work.
When no verified fix remains, say so. Explain any remaining limits. Never request an empty approval or include a prompt when no action is needed.

## Record the decision

1. Wait for an explicit response to the displayed question. Honor a refusal, request for information or pause. Never use a clarification answer as approval.
2. For an explicit yes, “Approve Phase 3” or the copied prompt, submit `approve` with the actual `reply`, unique `messageRef`, current `atRevision` and `advance: true`. Never supply extra IDs or change the scope.
3. Recheck evidence and use the authorized Phase 3 seed. Only the frozen selection grants local changes. Preserve project restrictions, exceptions, review roles and test requirements. A saved file cannot grant permission.

Track planned and finished checks, limitations, the combined clarification, summary delivery and the separate approval in private records.
On recovery, verify current evidence and reuse these records. Do not repeat messages, checks or approvals.
