# Continuous design governance

V5 extends the existing four phases and the [verification path](PAGE-VERIFICATION.md). Keep the project-local pack, existing preferences, workflow and approved thresholds. No migration, watcher, additional model call or new dependency is required. Governance is off until the project explicitly chooses it. See the [installed operating guide](../skills/web-style-system/references/verify-runtime.md#continuous-design-governance) for installation, upgrade, decision syntax, recovery, opt-out and rollback. Try the [fictional exercise](../examples/verify-v5/README.md) first.

## After each edit

Before changing a mapped page, use the installed guide command for that plan ID. Inspect the applicable shared implementation, component, variant and scope. Each consumer and condition has its own plan ID. Matching includes the configured route, state, role, fixture, viewport, engine, theme, locale where supplied and scroll conditions. Never extend approval based on selector similarity. An unmapped file or unresolved import needs coverage review. Static mapping cannot discover every dynamically generated consumer.

Use the [native preflight](PAGE-VERIFICATION.md) for the chosen client. With explicit trust, PostToolUse observes changes, Stop performs the review and Interrupt records unfinished work. Check actual client events and the new receipt. A configured client alone proves nothing about delivery. Keep the watcher off during native testing. A manual review, watcher or simulated event must be identified separately.

A valid receipt binds the source and approved inputs to measured checks and report artifacts. The ledger preserves Match, Adjust and Unverified. Review the measurement and the actual images before attributing a difference. One mapped declaration corroborated by a browser measurement can identify a shared source. Otherwise treat a possible cause as provisional. Fix an existing standard in the shared implementation first. A fresh Match can resolve its own condition. A repeat, interruption or missing capture cannot. Review unresolved gaps and exceptions even when the latest affected subset passes.

## Decisions and trust

Use the existing guided approval conversation for real choices. Record exact responses only. The private `.local/web-style-system/v2/decisions.v5.json` holds the initial evidence identities and ordered events with UTC time, owner, fictional flag, disposition, preview, reviewed digest, previous head and ID. The checksummed config anchors the current head. Checks detect damage and inconsistent publication. They do not protect against a person who can rewrite the entire project or establish who authorized a choice. Keep these files out of source control. Never copy them to a different project.

Preview a change with all affected consumers, exact evidence and remaining obligations. An explicit replacement resolves an existing variant conflict. Withdrawal removes its authority. Rollback appends a new event targeting an earlier applicable version. A changed standard or new consumer may need an explicit adoption against its reviewed base. A candidate image cannot supply its own approval. Reverify after changing the approval, reference, mapping, plan, runtime or rule. Never edit the stored history to force a Match.

A deferral remains visible for the same scoped decision until its due time or supersession. A scoped exception affects correction counts only and needs current evidence, the approved rule version, one exact condition, reason, owner and UTC expiry. Revocation preserves the event. No exception waives missing evidence, approval integrity or required accessibility. Check the scope again at expiry without waiting for another edit.

## Read-only contract

The compatible `dashboard.html` and `dashboard-summary.v3.json` stay under `.local/web-style-system/v2`. In an enabled project, the optional `governance` object uses schema `governance/5`. Its time, source revision, status and scoped outcome describe a snapshot. Read causes with views, resolution evidence and source, owner choices, exceptions, gaps, change and metrics together. Raw reports retain the evaluation at review time. A historical render cannot grant consent or authorize release. Use the installed `verify.py dashboard` to refresh from local evidence.

Run `python -B .agents/skills/web-style-system/scripts/local-result.py` in the project. It reads the current scope and re-evaluates decisions and expiry without writing, taking a writer lock, opening Chromium, contacting a service or starting AI. Exit codes remain 0 for the scoped pass, 1 for adjustment, 2 for incomplete and 3 for unavailable. Unknown governance may have no metrics. Never interpret absent, null or unknown fields as zero or clearance.

| Measure | Evidence, denominator and window |
| --- | --- |
| Coverage | Latest comparable receipt per plan page and rule. Count measured conditions with reference over known required conditions, including one gap for a page without a rule. Show other unmapped scope separately. |
| Conformance | Raw Match divided by Match plus Adjust for those latest conditions. Count Unverified separately. Exceptions preserve Adjust. Empty denominators are unknown. |
| Drift | Replay fresh rows in journal order for the current rule identity. Count distinct causes by rule, decision and supporting source or condition. Open includes new and recurring. Count affected pages once among active views. Track first and last observation, resolutions and recurrence. |
| Decisions | Group outstanding choices by rule and decision state, keeping affected pages together. Pending excludes deferred. Oldest is elapsed whole days from earliest available observation. Duplicates count repeated queue IDs after grouping, not messages sent to a person. Reused decisions are distinct decision IDs supporting covered views. |
| Exceptions | At evaluation UTC count exact granted scopes by status. Expiring is still active through the last seven days before expiry. Expired begins at the instant. Revoked and inapplicable are separate. |
| Automation | Eligible journal rows on this branch, fresh receipts, missing outcomes and excess receipts per edit. Valid unchanged repeats are separate. Compare with independent observations to detect edits absent from the journal. A manual row is not proof of hook delivery. |
| Timing | Median internal elapsed milliseconds over fresh comparable receipt rows, sample count alongside. Separate external lookup timing and full-review median percentage change use only a supplied controlled comparison. No token estimate. |

Governance covers the plan across comparable history. Dashboard history filters select historical edits independently. Missing or damaged inputs can make a projection unknown. Retain the original logs for any failed attempts.

### Optional independent timing observations

Benchmark tooling can use the installed `verify_state.save` envelope to store a private `performance.v5.json` in the same evidence directory. Use schema `performance/5`, base `1f3801c`, current revision, governance identity, engine, conditions digest and pairs. Each pair includes a distinct V5 full run ID in run, its exact source digest in source, a distinct V4 run ID in baseline, positive internal V4 elapsed v4Ms and independently timed V5 lookupMs. Require at least five full pairs including the current revision. Mixed cycles can include earlier source variants. Match each against the same V4 candidate hashes, engine, conditions and session count before recording. Compare each V5 internal time with the corresponding baseline using 100 × (median V5 / median V4 − 1). Each pair supplies one lookup sample.

The reader validates local receipts and the envelope. It cannot independently authenticate externally supplied timings or the separate V4 installation. Keep both underlying ledgers and timing logs for audit. Missing, stale, duplicate or malformed observations supply no comparison. Never use these data to pass a check. See [validation](../VALIDATION.md) for the measured workload and its limits.
