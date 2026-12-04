# Guided records for the assistant

Run these helpers from the skill directory with Python 3.11+ and the Phase 1 PDF tools. Linking a decision to its printed PDF page uses PDFium or Poppler's `pdftotext`. When Pillow is unavailable, use the verified PDF page raster for the visual. Phase 2 validation also uses Node.js 22+. For the conversation and the exact approval questions, follow [guided review](guided.md). The owner can answer naturally in chat.

## Open or recover a review

Run `python scripts/guided.py init STATE --root PROJECT --owner NAME` once. Use an ignored private path for STATE. On every later turn read `python scripts/guided.py status STATE`. Respect `stopped`, outstanding operations, `current` and `nextAction`. Initialize the private [worksheet](phase-one-source-and-visual.md) with `stage1.py init --guided`. Give each version its own manifest, pack folder and PDF inspection folder so earlier artifacts remain reproducible.

Submit one JSON event with `python scripts/guided.py event STATE EVENT.json`. Each event has a `type` and `atRevision` copied from the last status. A stale event must be reconsidered against the latest state. For example, after delivering the current card and receiving its reply, an individual choice could look like this:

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
| `show` | Current decision `id`, project-relative `visual` and one-based `pdfPage`. Use a sealed image or its inspected PDF page raster. Set `nextMeansApprove` only if the owner sees that exact offer. For a revised example, provide the inspected working `bundle` that contains it. |
| `visual-failed` | Current `id` and `reason`. Repair delivery before collecting visual approval. An owner may explicitly defer an unseen choice and record the visual gap. |
| `choose` | Current `id`, `choice` (`approve`, `adjust`, `defer`), `reply`, `messageRef`, and narrower `scope` when applicable. Include `amendment` for an adjustment or `visualGap` for an explicit deferral with missing evidence. |
| `revise` | Current `id`, updated `terms`, `scope` and `expected` mapping member IDs to their revised canonical records. For changed token values include `tokens` mapping referenced names to exact values. Present the refreshed visual. Use `reopen` with `id` and `reason` to revisit a prior choice and its dependents. |
| `final` | Fresh revised `bundle`. Copy the JSON from `guided.py decisions STATE` into `worksheet.decisionHistory` in Phase 1 or `page-audit.json`'s `decisionHistory` in Phase 2 *before* building the final package. |
| `approve` | Owner's `reply`, `messageRef`, accepted member `ids`, exact `scope` and boolean `advance`. Use true only for an affirmative answer to the combined question. With false, freeze the approval and wait. A later explicit continuation uses `proceed` with the real reply and message reference. |
| `operation-start` / `operation-end` | Record owned operation `id`, `description` and authorized finding `ids` for implementation before launch. Record `outcome` on completion or confirmed cancellation. |
| `checkpoint` / `finish` | Store lists of `completed` and `remaining` work. Use `finish` with the inspected Phase 3 `bundle` to reach the named deployment question. |

## Bind the artifacts

All paths below are project-relative. Bind only finished artifacts. Keep full versions and inspection receipts across all handoffs.

| Phase | Bundle descriptor | Next authorized input |
| --- | --- | --- |
| 1 | `manifest`, versioned `folder`, `inspection` | After combined approval run `python scripts/guided_packages.py seed STATE --phase 2 --out FRESH.json`. Use its frozen style and references, consume its audit prompt, and reconcile its newly uninspected inventory. |
| 2 | `version`, `folder`, `inspection`, plus `plan` in the final package | The plan JSON has the same `version` and a `fixes` array with `id`, `scope`, `correction`, `verification`. After combined approval, seed with `--phase 3`; use only the returned selected fixes and scopes. |
| 3 | `version`, `folder`, `inspection`, `ledger`, `environment`, `releaseScope`, `testEvidence` and `visualEvidence` path lists | Record every selected finding in the ledger's `findings` array. For verified fixes link actual tests and comparisons, and give the reason for every unresolved status. Deliver the artifacts and ask about the testing destination. |

In Phase 2 copy the seed's `style` into the audit record. In `inventoryReconciliation` map each inherited condition `id` to current `checkIds`; include a specific reason for empty or changed mappings. Keep new routes in the current inventory. Use the [page audit reference](page-audit.md) for findings and comparison metadata. In Phases 2 and 3 render the completed human PDF using `python scripts/guided_packages.py render-inspection PDF --out FRESH_DIR`. Inspect each resulting image, record the actual checks and reviewer in `inspection.json`, and correct and rebuild if necessary. Automated verification checks file identity and the recorded inspection; the owner and reviewer judge what is visible.

Apply both the individual choice's scope and the final approval's scope. If a choice covered all entry forms and the owner finally selected registration only, the audit covers registration. Phase 3 additionally respects the scope of the accepted plan row. If those boundaries are unclear, hold that correction and continue independent authorized work.

For a Phase 2 finding, use `comparison.reference` and `comparison.current` for image paths relative to the audit record, list both in the finding's evidence and supply `comparison.context` from the matching approved specimen in the seed. Record the actual capture conditions. Explain a legitimate difference with `differences`. If either image or a comparable state is unavailable, use `{"comparison":{"gap":"<specific reason>"}}` and keep the missing check unverified.

For Phase 3 the ledger file contains a `findings` array. Here is a fictional row to illustrate the fields. Use a real pair and its independently observed context when recording verified work.

```json
{
  "id": "F-04",
  "status": "verified",
  "testStatus": "passed",
  "testResult": "The form closed once and the keyboard focus returned to the entry list.",
  "testEvidence": ["evidence/form-check.txt"],
  "visualEvidence": ["evidence/approved.png", "evidence/implemented.png"],
  "comparison": {
    "reference": "evidence/approved.png",
    "actual": "evidence/implemented.png",
    "context": {
      "system": "signed-in", "page": "/entries/new", "role": "editor", "fixture": "empty-entry",
      "engine": "Chromium", "renderer": "app-form", "theme": "light", "scroll": {"x": 0, "y": 0},
      "state": "empty", "viewport": {"width": 390, "height": 844}
    }
  }
}
```

Use project-relative paths and list the files in the Phase 3 bundle as well. The reference must match the frozen specimen for the finding's approved rule. A fix affecting multiple page/state checks uses a `comparisons` array with one entry per authorized `checkId`, each carrying its own reference, actual and context. To narrow a multi-page fix, include the selected `checkIds` in the final plan row and obtain that scope's approval. For `implemented-unverified`, `failed`, `blocked` or `deferred`, give a specific `reason` on the ledger row. When all evidence for one category is missing, link a written account of the gap in the bundle and keep the corresponding finding unverified.
