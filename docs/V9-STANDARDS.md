# V9 shared standards

A shared standard expresses common intent. The approved local rule determines its selector, property set, exact page and state. The application keeps its own colors, typography, platform conventions and correction policy. A dashboard report never applies a standard.

## Prepare a private candidate

Choose explicitly registered participants with active V5 governance. Use their exact application IDs from the private registry. Store a plain JSON file under the registry directory at `shared/labels.json`. Keep the registry outside all applications. Example placeholders below describe fictional web rules. Replace the IDs and rule names with actual approved bindings before preview.

```json
{
  "schema": "shared/9",
  "standard": "labels",
  "version": "v2.1",
  "intent": "Keep inline (required) beside each required field label at the application's body size.",
  "participants": {
    "HARBOR_ID": {"rule":"LABEL-01","pages":["request"],"expected":{"font-size":"16px"}},
    "PAPERTRAIL_ID": {"rule":"LABEL-01","pages":["details"],"expected":{"font-size":"18px"}}
  }
}
```

Use a new version for each change. Keep names to letters, numbers, underscores and internal hyphens. Versions may also contain internal periods. The review digest covers intent, version and the individual mapping. Editing only another participant does not invalidate this application's review. Each mapping must supply all and only approved properties. Unlisted applications do not participate. Candidate membership confers no consent.

The approved inline marker remains the chosen pattern. These examples only describe a label property. They cannot authorize an HTML, script or service change. Preserve optional and conditional fields, inline feedback and deliberate Save behavior. Collect the separate required-field runtime checks. Apply the same separation for document type, dialog action layout and list controls. Keep pagination behavior, available page sizes, preferences, filtering and sorting local. A matching property does not prove task success. Native platforms need their own evidence and decisions.

## Review one application

Run from the package scripts directory with variables set to the absolute private registry directory and selected fictional IDs. Preview each participating application independently. Review the application, checkout, branch, revision, web scope, other declared platforms, rule, expected values, affected pages, components, conflicts and estimated page-rule checks. Missing evidence lists absent comparable rule references or changed expectations. Use the existing dashboard and local lookup separately to check current receipts and platform gaps.

```sh
python -B shared_standards.py preview "$STORE" "$A" labels adopt
python -B shared_standards.py preview "$STORE" "$B" labels defer
```

Conflicting local decisions, exceptions or unknown bindings prevent adoption. Resolve narrower decisions individually in governance. The same scope may advance from a prior shared version by an explicitly previewed V5 replacement. If the owner chooses rejection, preview `reject` instead. A preview cannot authorize any other action, checkout or stale version.

Only after explicit fictional approval, use the **respective** preview digests and exact fixture approver.

```sh
python -B shared_standards.py record "$STORE" "$A" labels adopt --reviewed "$A_REVIEW" --owner "Fictional owner" --fictional-consent
python -B shared_standards.py record "$STORE" "$B" labels defer --reviewed "$B_REVIEW" --owner "Fictional owner" --fictional-consent
```

The private V5 journal remains the sole decision history. A scoped reason binds the application and candidate hashes. Retain candidate versions privately for historical interpretation. Only the selected project receives a decision. Rejection and deferral leave the pin unchanged. Adoption grants no source permission. The registry and project writer locks protect publication. Record stages one temporary private proposal and removes it on normal return or handled failure. If interrupted, inspect the journal and configuration heads and recover from the last consistent private records before retry. Never clear a mismatch to obtain a pass.

## Verification and recovery

Run fresh verification after adoption. A changed expectation requires a matching approved reference. Only a complete reverse replay to the prior governance digest can narrow an otherwise global decision change. File changes still contribute their consumers. Unprovable history, changed engine or standard and unresolved dependencies retain conservative full coverage. A verifier update changes installation identity and requires setup and revalidation under existing trust controls.

The read-only summary distinguishes the latest decision and the effective pinned versions. A changed candidate flags drift. Missing or damaged source gives unknown drift. Neither updates a pin. For rollback, preview and explicitly record `rollback` on the same application with its new digest. The previous local target comes from the journal even if the candidate disappeared. Reverify. The other applications keep their own histories and versions.

See [controlled tests](../tests/shared_standards_test.py) for V9-05 and V9-10. These exercise real local journals in disposable fixtures, with synthetic exception timing controls. They do not supply native runtime or automatic editor evidence.

## Behavior-only proposals

To preview behavior without proposing any CSS property, use an existing explicit page-rule anchor in each application and `"expected": {}`. Choose `preview ... defer` for an unresolved task or `preview ... reject` for a proposed rejection. For example, use `"intent": "Keep page size across restarts and reset to the first page after filtering."` with an approved pagination anchor. Review the returned text, local components, check count and missing evidence. An explicit record command can then defer or reject. Empty expectations cannot become a CSS adoption. Review the markup, task behavior and implementation permissions separately under the existing application process. A standard without a mapped anchor requires discovery first. No automatic markup or behavioral rollout is supported.

[Behavioral scope tests](../tests/shared_behavior_test.py) use fictional 16 px and 18 px projects. They compare per-project typography previews, preserve independent saved list sizes (5 and 8), page-size options, filtering and sort order and reject invalid or crossed option sets. They also cover Cancel/Save keyboard order, optional and conditional required-field intent, invalid submissions and duplicate Save observations. All proposal previews leave project hashes and modification times unchanged. These are controlled policy and synthetic observation checks. They provide no live application, keyboard or browser runtime credit.

The dashboard counts each application and standard once under its most recent disposition. The separate currently pinned count overlaps those dispositions. Do not add it to the number of decisions. For example, deferring v3 or rolling back v3 can leave v2 active. A second rollback uses the original adoption behind the restored decision. The rule still requires a fresh preview and exact confirmation, and rejects ambiguous scopes.
