# V10 policy decisions

V10 attaches review obligations to existing V9 registration IDs, checkouts and verification rules. It never edits the application's V5 journal, changes the V9 standard version, grants a repair permission or creates a release authorization. A local variant can reference an existing V5 decision. Verify the exact rule, version, page, evidence and checkout again during evaluation. An enterprise decision cannot fill in missing verification.

## Decision table before implementation

| Situation | Result |
| --- | --- |
| No adoption | No application obligation from the proposal. Preserve existing decisions. |
| Active v1, approved v2 awaiting adoption or deferred | Keep v1. Show the undecided invitation separately. |
| Adopted v2 before its UTC activation | Keep v1 through the instant before activation. At activation require current evidence. |
| Two policies set different requirements for the same platform, rule and page | Refuse conflicting adoption. Explicitly withdraw one or publish and review a compatible version. |
| Mandatory becomes advisory | Reject replacement. Require explicit withdrawal and a new reviewed proposal. |
| Approved variant | Exact invited application, platform and component only. No wildcard, implicit inheritance or extension to siblings. |
| Stale preview, changed checkout, missing dependencies or unverified identity | Refuse the operation. Refresh from the original records. |
| Missing required independent review | Leave pending. Neither author nor approver can stand in for an independent reviewer. |
| Exact permitted exception | Keep raw Adjust. Recheck decision, application, scope, evidence and UTC expiry. Expired at equality. |
| Missing evidence, consent, isolation, integrity or mandatory accessibility | Never waive. |
| Rollback | Record a new decision restoring the previous adoption in this application only. Require new evidence. |

## Permissions

| Role | Operations |
| --- | --- |
| Owner | Propose, review subject to independence, approve or reject catalog entries, adopt, defer, withdraw, roll back, grant and revoke exceptions, record evaluation, export |
| Author | Draft only |
| Reviewer | Review, scoped export |
| Maintainer | Scoped application adoption, deferral and evaluation, scoped export |
| Auditor | Scoped export only |

Reading a selected private store requires local access. No role above authorizes source edits or publication. Existing project policies still control edits and releases. Roles are checked at the writer or export boundary. Simulations are fictional, never identity proof. There is no identity provider in this package. Protected operations without established identity remain blocked in non-fictional stores. Changing a typed label or passing a role dictionary cannot authenticate anyone.

The checksum and previous-event digest detect damaged or rearranged records. A person controlling the filesystem could replace the entire store or regenerate digests. Keep the private store access-controlled and independently backed up. On corruption preserve the original and recover the last complete authenticated backup in isolation. Never infer prior grants from current measurements.

## Rehearsal procedure

Run from the trusted skill scripts directory with Python 3.12, a private V9 store and explicitly registered fictional roots. Run `python -B enterprise_policy.py STORE enable --fictional` only for a separate disposable exercise. The simulated setting is immutable. Without that flag no actor can make protected decisions in this build. Read with `snapshot`. Use `disable` to suspend the overlay and keep its history. Re-enable with the original mode. No project scan runs at activation.

For a draft, replace APP with a fictional registration ID. Use recent UTC dates in the exercise.

```json
{
  "id":"labels", "version":"v1", "rule":"TABLE-01",
  "purpose":"Readable table headings", "reason":"Align existing table checks",
  "platform":"web", "pages":["orders"], "invited":["APP"],
  "role":"maintainer", "mandatory":true, "severity":"high",
  "expected":{"font-size":"16px"}, "remedy":"Restore the reviewed heading size",
  "effective":"2026-12-01T00:00:00Z", "review":"2027-12-01T00:00:00Z",
  "evidence":["receipt"], "dependencies":[]
}
```

For every operation, inspect before, policy, affected scopes, exceptions, conflicts and renewal needs. Keep the payload and preview private. Each confirmed operation consumes its own reviewed digest. A concurrent decision invalidates a stale preview.

```text
python -B enterprise_policy.py STORE preview --operation draft --payload draft.json
python -B enterprise_policy.py STORE record --operation draft --payload draft.json --reviewed DIGEST --fictional --role author --alias Writer
```

Repeat with review by reviewer and approve by owner using different fictional aliases and the exact policy and version fields. Adopt each application separately with app added. Maintainers require explicit --app scope. Use defer, withdraw or rollback with app, policy, version and reason. A catalog rejection needs policy, version and reason. Changes always require a new immutable version. A draft can include variants keyed by invited app ID with the same expected property keys. Dependencies are policy IDs.

The exception operation takes app, policy, version, condition (one exact page), evidence (receipt ID), expiry, risk, mitigation and reason. Only mandatory TABLE-01 is eligible. Matching the current failure and excluding accessibility remain mandatory during evaluation. Revoke with app, policy, version, target decision ID and reason. Expiry is derived on read even if nobody records expire with the same identifiers. Use enterprise.py review to derive the application, policy, version, scope, evidence and outcome. The writer recalculates these fields before accepting an evaluation. Such an event is an audit observation and never establishes current conformance on its own.
