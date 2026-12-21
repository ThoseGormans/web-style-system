# One review across 4 phases

An owner can say “Check my application against its approved styles.”
Start with the owner's agreed scope.
Keep earlier decisions, exceptions, opt-outs and limits.

| Phase | What the owner sees | What the assistant does |
| --- | --- | --- |
| 1 · Choose styles | [Visual guide](design-guide.md), PDF and full-page comparisons | Offer a single approval or individual adjustments. Save the selected styles and exceptions. |
| 2 · Check the application | 1 summary of differences and limits | Finish the available checks. Ask about local changes only when eligible. |
| 3 · Make and check local changes | Approved previews beside the actual working pages, with test results | Apply the agreed fixes, compare each page, correct differences and retest. Get local acceptance. |
| 4 · Protect the design | Proposed instruction changes, the private dashboard and [Final results](final-results.md) | Preserve exceptions. Ask separately about delivery. Include both PDFs and the dashboard automatically, even for a blocked or local outcome. |

A request for help needs only an explanation.
An audit-only request keeps the application unchanged. Approving the design alone saves it for later. Start Phase 2 only when the owner asks. For individual review, show [100 decisions and 25 page comparisons per set](phase1-bulk.md) by default. Remember changes to either size.
Use [guided review](guided.md) for the full procedure and [guided records](guided-records.md) for events.

## Start or return

Use these commands privately from the installed directory.
Replace `STATE` with an ignored checkpoint path, `PROJECT` with the project folder and `NAME` with the approver.

```sh
python -B scripts/guided.py start STATE --root PROJECT --owner NAME
python -B scripts/guided.py next STATE
```

The first command creates a checkpoint with short replies or opens the existing one.
It checks the project and approver.
It preserves previous invitations and instructions to stop.

The second command checks the evidence and returns 1 next action.
It leaves the original records unchanged.
Keep the output private.

1. Read `phase`, `step`, `revision` and `nextAction`.
2. Follow the matching `action` below within existing permissions.
3. Record each event with the latest revision and the actual reply when needed.
4. Read `next` again after each event or owner message.

| Action | What to do |
| --- | --- |
| `prepare`, `audit`, `implement`, `rebuild` | Continue the authorized phase privately. |
| `compare`, `revise` | Use only the choices in `display`. Show the evidence before recording an answer. |
| `summarize`, `review` | Reconcile an earlier review without reopening settled choices. |
| `owner` | Run `python -B scripts/guided.py owner STATE`. Show the returned message once. |
| `instructions` | Run `python -B scripts/guided.py instructions STATE`. Show only the current comparison. |
| `wait`, `stopped` | Keep the displayed question open or honor the stop. Never infer consent. |
| `recover`, `monitor`, `recheck` | Check the private status. Resolve evidence gaps or finish active checks within the existing scope. |
| `record` | Record the actual outcome. A preparation request grants no delivery permission. |
| `hold`, `done` | Keep the recorded result. Never repeat delivery or ask the same question again. |

`openDecisions` counts open choices at this step.
A summary can require 0 decisions.
A pending review can contain several choices and 1 reply.

Use `status` for full evidence and restrictions.
Use `resume STATE --message TEXT` only after an explicit request to continue.
The earlier `init` command and original permission prompts remain available.

## Review instruction conflicts once

Read the [Phase 4 protection procedure](phase4-protection.md).
Show the comparison from `instructionReview.ownerReply` when the start event supplies it.
Use `instructions` to recover a changed comparison or to review instructions independently.
An empty `ownerReply` means no new question.
Use `instructions STATE --reopen` only for an explicit request to revisit a held decision.

The helper groups fixed values by element and property.
For example, 2 files may set different primary button colors.
They can apply to different pages or reflect an approved exception.

| Rule | Current | Proposed |
| --- | --- | --- |
| 1 · Main pages | Use blue for primary buttons. | Use the approved shared color for primary buttons. |
| 2 · Reports | Use red for primary buttons. | Use the approved shared color for primary buttons. |

1. Compare the affected pages with the approved standard.
2. Explain what would change for each group.
3. Ask for 1 reply covering the displayed numbers.
4. Record each choice against its original rule ID and the current preview.
5. Check the result and report any held files.

Matching colors can use different names or hexadecimal values.
The helper recognizes a limited set of names and fixed font sizes.
It cannot determine the full scope of free-form instructions or prove a visual difference.

Keep protected, unclear or conditional text unchanged.
Review it privately in its file.
A retained or deferred rule holds its entire file and shared source.

Only the exact Phase 4 invitation can authorize that step.
Replacing existing rules requires a separate decision.
An instruction choice never grants permission to release an application.
