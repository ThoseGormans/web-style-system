# Independent Phase 1 inventory

“Scan my application and recommend design standards” starts full discovery. Audit-only controls writes. Source counts, old inventories, illustrated pages and proposed decisions are **not** the denominator. A previous workflow could count only supplied worksheet rows and then pass that same subset to the page audit. Avoid that circular check by recording the independent inventory first.

## Establish the baseline

Run the [worksheet startup](phase-one-source-and-visual.md#build-and-check-the-worksheet) in an authorized private working directory. Use `--audit-only` for a read-only review. It skips project instruction changes. Keep repository and hosted access, credentials, fixtures, branch, commit and release restrictions intact. Use `--access url-only` or `--access source-unavailable` when appropriate. Neither supports whole-application source coverage. Use `--scope scoped --owner-scope "actual user instruction"` only for an explicit limit. An access problem never narrows the request.

The new worksheet has a sibling `*.discovery.json` draft. Complete it **before choosing examples**. Preserve each finalized version. The agent performs discovery. The helper reconciles records and local evidence and cannot infer an unseen route from a screenshot.

- Record the checkout revision including queued work, sourceFiles actually examined and a fresh inventory version. List unknown totals and reasons in unknowns. Keep historical counts separately in historicalCounts. Do not turn historical estimates into expected conditions.
- For all six systems record inventory and basis. Use enumerated, unknown, absent or excluded. Absent includes a specific reason for non-applicability. Excluded needs an explicit ownerDecision and supports only narrower conclusions.
- Check every inputs entry, including router and navigation separately, nested/detail screens, dynamic variants, dialogs, reusable components, each consuming location, earlier inventories, approved standards and newer decisions. Record status checked, absent or unknown, reason and affected surface IDs in surfaces. Checked entries link a sanitized local evidence file using `{"path":"routes.json","sha256":"actual SHA-256"}`. Paths are relative to the ledger, kept beside the worksheet. Reconcile consumers independently of illustrations. Include each surface in the consumers index. Where access is incomplete use unknown, name the missing proof and continue independent checks.
- Cross-check historical IDs against current files, routes, navigation and observations. Use history rows with id, reason and status. Current and new entries require surface, obsolete needs a hashed evidence receipt, unresolved keeps the inventory open. Record renamed, split and merged entries and their evidence. Preserve discrepancies. Do not silently discard unknowns or copy a previous count into the current total.
- Supply one surface group per consumer and applicable combination of dimensions. Use stable IDs and explain applicability, including breakpoints, device themes, roles, repeated fixtures and full scroll extent. Separate non-Cartesian variants into groups. For example, a local public page with two states might include this group.

```json
{"id":"visitor-list","system":"public","page":"/visits","component":".list","consumer":"visitor-index",
 "basis":"Single guest theme. No inner scrolling. Additional widths and states are separate groups.",
 "role":["guest"],"theme":["light"],"viewport":[{"width":390,"height":844}],
 "state":["empty","populated"],"fixture":["synthetic"],"scroll":[{"x":0,"y":0}]}
```

Identify actual responsive transitions on both sides, narrow mobile, 390 × 844 and desktop. Include scrolling containers, offscreen sections, loading, empty, populated, long content, failures, focus, disabled, selected, busy and invalid states where applicable. Include authentication, signed-in and public pages, email clients, print and generated PDF pages. Use only authorized local synthetic data without live effects.

## Bind and inspect

Use `stage1.py inventory` to expand the independent axes and create a new worksheet. The ledger digest and scope are bound. Each generated condition begins uninspected. Work in resumable, versioned batches, saving new files. Run `stage1.py progress` on each batch. Before proposals use empty sheets and current-only captures. Do not stop at a batch size or sample. If a new screen appears, extend the ledger under a fresh version and run inventory with the latest worksheet. Existing IDs carry forward for revalidation. Reconcile replaced or retired conditions in a fresh baseline with evidence rather than rewriting history.

For each inspected condition attach a source binding and hashed sourceEvidence, current sheet ID, measurements (named rendered values as strings with units) and assessment (conforms, exception, conflict, gap or proposed). Place current-only objects in coverage.captures with id, page, state, viewport, image and the same measured/1 provenance as a Current specimen. No proposal or callout is required for these. Use coverage.rows[].sheet to reference the capture. A reviewed condition can be in conflict. Inspection is distinct from conformance. Respect narrower applicable exceptions. Reuse only within the same verified capture context, give each consumer a row and justify repeated evidence with equivalence. Different contexts need fresh captures.

For blocked, deferred, excluded or uninspected rows record reason, approvalImpact, resume and source or sourceGap. An exclusion needs ownerDecision. Keep all remaining independent work moving. Before deriving standards, revisit each topics entry across all consumers. Summarize evidence, conformance, conflicts, gaps and any scoped exceptions, or explain inapplicability. Preserve settled choices. Use only a few examples when sufficient to illustrate a rule. Keep pending decisions separate from inventory counts.

Reconcile previous approvals under priorRules. Each entry is a path and sha256 receipt for a sanitized project decision plus conditions listing exact applicable condition IDs. Use the first inventory expansion to obtain IDs, then bind the complete ledger in a new version. A decision contains project, id, status approved, version, at, scope, decision, expected style values and exceptions. Verify these against actual dated grants. Preserve exceptions in the original scope. Never synthesize an approval, implicitly supersede an ID or treat a source observation as permission.

## Deliver and resume

Report examined source files, rendered conditions and dispositions, matched proposals, PDF inspection and owner approvals separately. Unknown totals stay visible alongside known counts. `coverage.claimSiteWide=true` makes unmet coverage a hard validation error. Without this flag deliver partial work honestly, with the precise unresolved evidence and next action. Previously reviewed packages stay immutable. Unbound legacy evidence is insufficient for a whole-application claim. Use a new worksheet for renewed discovery.

Use the [guided records](guided-records.md) to bind the same inventory independently, record batch progress and freeze selected applicability. Phase 2 starts fresh read-only comparisons over the **complete** inventory, including gaps. Use the [owner handoff](workflow.md#owner-handoff) with the current status, short reply and separate new-session link only when necessary. Preserve stops and all implementation and release gates.
