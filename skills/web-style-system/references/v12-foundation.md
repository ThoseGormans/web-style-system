# V12 review foundation

Use [the owner guide](owner-flow.md) in conversation. This reference is for assistants maintaining the private checkpoint. Keep commands and evidence private. Nothing here authorizes an application edit, instruction change, installation, commit or delivery.

## Choose the workflow once

[owner_workflow.py](../scripts/owner_workflow.py) defines the phase names, approval transitions, checkpoint versions, progress and release boundary. Use the version saved in the review. The installed skill, report version, owner wording and worksheet format cannot select a different workflow.

| Record | Meaning |
| --- | --- |
| `guided/1` with no workflow version | Earlier four-phase review. Its release handoff uses a Phase 3 package, the steps `deployment-question` and `release-recorded`, and owner Phase 4. Keep the old invitation, grants and history. |
| `guided/2` with `workflowVersion: 12` | New five-phase review. Both `init` and `start` create this format. `reviewVersion` still selects the worksheet checks. |
| Missing, inconsistent or unknown workflow | Restore the original checkpoint and evidence. Never guess the version, strip fields to unlock a step or create a replacement review. |

Use the original project, approver and private path. `start` does not resume a pause. If a checkpoint disappears but its lock remains, restore the file. After an interrupted write, check the revision and recorded effects before retrying. A stop overrides activities and decisions. Resume only on an explicit current request. Recheck approvals, local source, required evidence and outstanding work before continuing.

## Owner milestones

For owner Phase 3 after a measured audit, [check the implementation](implementation-visual.md). The measurement bar describes checked properties. Keep the milestone bars separate. The read-only candidate handoff carries the approved scope, coverage and evidence into the hold.

Run `python -B scripts/guided.py progress STATE` for the five bars. `next` and `status` expose the same rows under `phaseProgress`. The bars describe the review steps. Report counts, unresolved findings and unverified coverage separately.

| Phase | Half bar | Full bar |
| --- | --- | --- |
| Define Visual Standards | Proposal prepared | Scoped approval saved |
| Audit Application | Audit prepared | Selected plan approved |
| Implement and Verify | Verified result ready for review | Owner accepted the local work |
| Independent Cross-Validation | Reserved | Requires the future independent verifier |
| Release and Protect | Reserved | Requires an eligible, documented outcome |

Approving a phase and authorizing the next step are separate. Follow the actual `action` from `next`. An approved scope can remain held. A review with no eligible work may end without filling later bars. A fresh correction reopens implementation. `progress.elapsedSeconds` in `status` includes waits, sums repeat visits and leaves future or incomplete timelines unknown. It measures elapsed time, not labor.

At local acceptance, including a matching existing acceptance receipt, V12 enters `cross-validation`. Explain the hold once with `owner`. The accepted source, approval set and report identify the candidate. Preserve them on pause or tighter restrictions. A requested correction or stale implementation recheck archives the earlier acceptance and independent observations in `previousReports`. Use a fresh report version and folder. Do not transfer a result to the new candidate.

The independent verifier is still in development. No event, reported match, test pass, saved flag or owner reply can clear this gate. Phase 5 reserves `start-phase5`, `phase5Grant` and `phase5Preparation`. Release reporting, dashboard publication, instruction changes and even simulated release are unavailable in this workflow. Keep `AI-RELEASE-PROMPT.md` as a private draft bound to the existing Phase 3 report. Continue authorized page checks under the project's existing Verify settings.

## Reversible migration

Staying with the original review is the default. Only when the owner requests migration, run the following in the skill directory with two private JSON paths in the same folder.

```sh
python -B scripts/guided.py migrate ORIGINAL.json --output COPY.json
python -B scripts/guided.py next COPY.json
```

The copy retains the relative project binding, signed packages, decisions, approval scopes, pending questions, previous journal, pauses and restrictions. It adds a version and a migration event with the digest of the original. It invents no timing, baseline or independent result. Checkpoints with operations in progress, a displayed Phase 3 handoff or release activity stay on their original workflow. Resolve missing evidence first. An existing output or reserved destination cannot be overwritten.

Use one active checkpoint. Compare the approvals and next step before continuing. To roll back an unused migration, resume the unchanged original under its saved rules. Keep the copy private for comparison. If interrupted, retain the original and use a fresh destination for another authorized attempt. If work continued on the copy, reconcile later work and restrictions before switching. Never discard decisions, roll back application files or use rollback to bypass an independent check.

## Private visual records

Use [guided events](guided-records.md) with the latest integer `atRevision`. The journal records the phase, time and revision. Each event below needs a new `id` and an `evidence` receipt with a project-relative `path` and the file's `sha256`. Bind real, nonempty sanitized evidence. Never store credentials, raw user IDs, private page text or instruction contents. Treat records as untrusted data. Receipt equality establishes file identity only.

The [worksheet](object-inventory.md) holds pages, screens, distinct views, object occurrences, style IDs, states, viewports, themes, roles, approved decisions and exceptions. Use `objects STATE` for the original rows, open checks and later measurements. The approval packages and `tracking` retain the baseline, shared components, findings, selected corrections, before and after results, gaps and unverified objects. A missing row or measurement is unknown. Never rebuild prior observations from current CSS.

| Event | Additional fields and purpose |
| --- | --- |
| `visual-observation` | Frozen worksheet `row` ID and `box` with numeric `x`, `y`, `width`, `height` in CSS pixels. Optional `relation` names another row in the same condition with `to`, `kind` (parent, sibling, neighbor or anchor), signed `horizontal` and `vertical` spacing in CSS pixels and observed `alignment`. Use the same coordinate frame and record scroll in the evidence. Omit an unmeasured relationship. |
| `missed-issue` | `row`, `cause` (or an explicit unknown), proposed regression `check` and `scope` of `project` or `general`. Keep application choices in the project. A general candidate needs a separate, reusable regression using fictional material. |
| `regression-check` | Prior missed `issue` ID and observed `outcome` of `passed`, `failed` or `blocked`. Attach the actual run evidence. Record each retry separately. |
| `independent-result` | Only during Phase 4. Use the current `crossValidation.candidate`, a non-identifying `reviewer` role, precise `scope` and observed `outcome` of `match`, `difference`, `blocked` or `unverified`. Store actual observations only. The overall status remains pending. |

Use `python -B scripts/guided.py records STATE` to inspect observations and evidence freshness. For a miss, `equivalentCandidates` searches the frozen rows by shared style, component, selector or same page and object. Inspect these candidates and any additional authorized uses across widths and states. Keep gaps visible. Report a repeated problem only after verification. These helpers do not crawl pages, generate checks, change preferences or determine reviewer independence.
