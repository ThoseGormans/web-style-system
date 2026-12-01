# Cedar Studio - Stage 3 to Stage 4 handoff

[Example home](README.md) · [Human implementation review](03-IMPLEMENTATION-REVIEW.pdf) · [Stage 4 guide](../../process/04-release.md)

**This is a simulated release-preparation prompt. It cannot deploy anything.** A real project receives a newly filled prompt bound to its own release candidate, destination and explicit authorization.

```text
Use $web-style-system for Stage 4: prepare the Cedar Studio simulated release
handoff. Do not perform a real release.

Read this repository's current AGENTS.md, docs/process/04-release.md and the
three prior owner documents under docs/examples/cedar-studio/. Continue the
actual local implementation run and its finding/test evidence when available.
Keep the exact example manifest examples/cedar-studio/style-standard.json,
version 1.0.0, and its recorded SHA-256 binding to
examples/cedar-studio/styles.css. Verify that source binding against the actual
candidate. Preserve the finding IDs from the actual run; the seeded example
ledger at examples/cedar-studio/page-audit.json is illustrative unless its targets
were newly verified. Label approvals illustrative.

RELEASE STATUS
This demonstration has no authorized external destination and no live
deployment. It authorizes no branch creation, commit, push, Actions, provider
configuration, domain assignment or deployment. Do not invent a commit SHA,
deployment ID, live availability result or owner acceptance.
The repository remains private under its owner's current decision. A local
npm run demo:site preview on 127.0.0.1:4369 is not a deployment or permission to
publish the example externally.

PREPARE A CONCRETE HANDOFF
Inspect the candidate's actual local change list and relevant test results.
List its style-pack version, affected page/component families, applied finding
IDs, pending decisions, failed/skipped checks, unverified roles/states and
private/generated exclusions. Keep built, tested, deployed and accepted
separate. Preserve the difference between an example scenario and a real run.

For each real-release field that cannot be populated, write Not applicable -
simulated or Not performed. Explain that an authorized real release must verify
the remote source commit, deployment commit and assigned destination agree,
then perform only the destination checks allowed by that project's rules.
No test deployment is implied by a prepared document.

OUTPUT
Create a fresh .local/cedar-studio-release/ run folder and produce
RELEASE-HANDOFF.pdf, RELEASE-RECORD.md and CODEX-CONTINUATION-PROMPT.md.
The human PDF should show representative local before/after pages, the example
style version, candidate scope, actual local checks, clear simulated/not-deployed
status, remaining owner decisions and the next safe task. Embed its images,
render and inspect every page, and provide a link to the actual PDF.

Finish by stating that no deployment occurred. Do not execute the continuation
prompt or convert this example into publication authorization.
```

In a real project, release preparation finishes first. The owner then authorizes the exact operation and destination under that project's rules. The real handoff records verified source/deployment identity and availability after those operations, rather than copying the sample's simulated fields.
