# Verify after page edits with the V3 dashboard

## Continuous design governance

V5 adds an optional project record within the same four phases. Install or upgrade the whole skill using the existing installer, preserve the project instructions and run the existing setup with the same host, approved plan, driver and origin. Check doctor, the preference and actual client trust after an upgrade. Keep an opt-out in force. Never assume a changed hook is trusted. In an enabled verification project, with separate owner agreement to governance, run from the project root

```sh
python -B .agents/skills/web-style-system/scripts/governance_decisions.py enable
python -B .agents/skills/web-style-system/scripts/verify.py run --full
python -B .agents/skills/web-style-system/scripts/governance_decisions.py guide --page orders
```

Replace orders with the exact plan ID before an edit. Check component, source, decision ID, version, expected properties and conditions. Reuse the shared CSS. Missing coverage needs mapping and review. A shared change expands through the configured imports and consumers. Normal automatic verification remains the trigger. Never use a manual run to claim native execution.

Use the same decision script with `inspect` for the local history. For unresolved choices, show the owner the matched evidence, scope, rule and reason. Offer restoration first when an approved rule already applies. Ask about variants or deferral only for outstanding decisions. Prepare a private project-relative JSON proposal outside source roots. Always include kind, rule ID in `rule`, distinct exact plan IDs in `pages`, and a short non-sensitive `reason`.

| kind | Additional fields |
| --- | --- |
| adopt or replace | Distinct version and expected map with the same property keys |
| withdraw | None |
| rollback | target equal to the earlier applicable decision ID |
| exception | One page only and future expires in UTC ending in Z |
| revoke | One page only and target equal to its exception ID |
| defer | Optional due in UTC ending in Z |

Run `preview --proposal proposal.json`. Review before, after, impact, newly uncovered views, invalidation and unchanged approvals together with the exact evidence. With the named approver's explicit response to that preview only, run `record --proposal proposal.json --reviewed HASH --owner "APPROVER" --consent`. Include `--reject` for explicit rejection. Replace HASH with reviewed and APPROVER with the exact approved name. Fictional plans require `--fictional-consent` instead, only for synthetic trials. A digest detects changes and cannot authenticate a person. Re-preview any changed input. Never promote a candidate capture. Reverify after rule changes and rollback. A different expectation still needs independently approved references.

Exceptions apply only to a measured, evidenced difference for one version and condition. They preserve Adjust, required accessibility checks and the recorded outcome. At expiry, use `python -B .agents/skills/web-style-system/scripts/local-result.py` without editing. Refresh a historical dashboard with `verify.py dashboard` from the installed scripts directory using the project root as working directory. Keep Unknown and Unavailable visible. No report action grants permission.

Use `disable` to stop applying governance and retain its history. Check the remaining base standard before relying on a new full review. To revert software, preserve private evidence, remove only the owned integration using the installed verifier's original removal procedure, restore the earlier complete package and repeat the original setup and verification. Do not overwrite the decision journal. On interruption, conflicting heads or integrity failure, stop writers, preserve both files, compare with a trusted matching project backup including all later decisions and revocations, and recover only an intact current pair. Otherwise leave governance unknown and escalate for owner review.

The preference expresses the owner's choice. A running watcher or observed client event supplies the trigger.
A current result needs its own evidence. Keep these facts separate when you report status.

## Set up an existing project

Use an authorized local test project. Read its effective instructions, including more specific rules and imports.
Check for an opt-out, contradictory instructions, duplicate installed copies and older hooks.
Only the owner can resolve a genuine conflict. Never change a global or customer installation implicitly.

Start in the project root with the complete skill installed at `.agents/skills/web-style-system`.
Use the Python and Node executables already approved for the project.
Prepare an authorized `plan.json` using the layout below.
Keep the plan, instructions and evidence outside the watched source directories.

**Setup command**

```sh
python -B .agents/skills/web-style-system/scripts/verify.py setup --host codex --plan plan.json
```

**Diagnostic command**

```sh
python -B .agents/skills/web-style-system/scripts/verify.py doctor
```

Both commands were exercised in disposable projects. Replace the script path when using another installation.
For Claude Code use `--host claude`. For instruction-only projects use `--host manual`.
The default instruction file is `AGENTS.md` or `CLAUDE.md`, respectively for Codex and Claude Code.
Supply `--file path/to/rules.md` if the actual client loads a different file.
Keep one active adapter per worktree. Review host settings before installing anything.

Use a regular instruction file with one link. If Verify reports that instructions
changed during inspection, let the other editor finish, review the current file
and retry the same command. A failed inspection does not mean the owner opted in.
Keep existing instructions and opt-outs intact.

Add both `--driver http://127.0.0.1:9515` and `--origin http://127.0.0.1:8124` to setup for an authorized local render.
Use distinct loopback ports. Only connect an existing dedicated browser driver to a sanitized local test build.
The command never installs a driver. Omit both switches to record missing browser access.
When repeating setup, include all intended switches. An omitted driver clears the render connection.

### Select a dedicated Chromium build

When the default Chrome installation differs from the approved test browser, set
`WSS_CHROMIUM_BINARY` to the absolute path of an already trusted local Chromium executable.
Use a matching ChromeDriver. Set the variable only in the processes for this trial.
Start the fixture server, coordinating commands and local Codex client from shells with
the identical value. Verify inherits it in the hook process. A different selection
changes the revision for a configured Chrome review. Keep executable paths out of plans and reports.

In PowerShell, set the value before starting those processes.

```powershell
$env:WSS_CHROMIUM_BINARY = (Resolve-Path -LiteralPath 'PATH-TO-APPROVED-CHROMIUM.exe').Path
```

This option starts headless Chromium with a fresh driver profile. It requests the declared
CSS viewport and device scale through ChromeDriver's device metrics command. A narrow desktop
window can otherwise be wider than the requested page. Verify still measures the resulting
view, zoom, scroll and image dimensions. A mismatch stays unverified. With the variable unset,
the driver uses its default browser and the ordinary window sizing procedure.

## Confirm execution

Read `protection` in the local `doctor` or `self-test` result. The Phase 4 dashboard checks this status at refresh.
An opt-out takes priority. Respect the existing project settings during setup and updates.

| Status | Evidence |
| --- | --- |
| Manual | The project uses checks on request. |
| Configured | Settings or a watcher exist. Verify the current session with a new edit. |
| Active | A new automatic receipt matches this setup, session and revision. The real application has complete comparison evidence. |
| Attention required | Check the stated problem. A partial comparison, changed installation or missing receipt needs a fresh check. |
| Disabled | The project turned checks off. Keep manual checks available on request. |

For the local watcher, the process must still hold its lock.
A restart gives the process a new identity.
For a client adapter, Verify pairs the observation and completion events in the same session and turn.
It saves hashes of identifiers. A manual run, an unchanged retry or a practice comparison cannot establish active protection.
A complete comparison can find a difference. Check the outcome separately.

Project callbacks alone cannot authenticate the editor. A replay can imitate an event.
Run the independent editor trial below before claiming native enforcement.
Recheck after a client restart. A local dashboard records the last refresh and cannot detect an idle client closing.
After an upgrade, review the original approved plan and refresh its adapter within existing permissions.
Check the same paths, host, build and driver. Never accept project trust automatically.

1. Run `python -B .agents/skills/web-style-system/scripts/verify.py self-test`.
2. Compare the script location, version fingerprint, setting, host registration and manual command.
3. Check project trust with the owner. Never accept trust or grant permissions from a callback.
4. Reload the project in its intended client.
5. Make one ordinary authorized edit in the disposable example.
6. Recheck `doctor` and the matching run. Record the trigger, revision, affected pages and missing evidence.

For Codex, also check whether the installed client loads the exact hooks.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py self-test --probe-codex
```

This explicit diagnostic starts a temporary local Codex app server.
It requests `hooks/list` for the current project and closes the server without starting a turn.
The check compares the project path, command, event, enabled state, execution mode and trust.
It does not approve a project, save hook trust, sign in or invoke the hooks.
The check reports manual mode for missing, disabled, changed or untrusted hooks.
If the CLI lacks this query, the probe reports unavailable. Use a watcher or the manual command.

`registered` means the local file contains the expected entries.
`adapterScope` identifies the configuration check. A ready configuration alone cannot establish live delivery.
`hostCheck.status` of `loaded` means this CLI reports all 3 expected trusted hooks.
`trusted, execution unconfirmed` means the probe confirmed trust before any event arrived.
The current editing session may still need a reload. Inspect `/hooks` in that client.
`completionObserved` means the adapter processed Stop for the current receipt after setup.
`lastResult.observedBy` identifies the first recorded observer of the edit.
`lastResult.trigger` identifies the command or event that produced the report.
A Stop event can process an existing manual report. Check both fields and the native event history.
A PostToolUse observation alone cannot set that flag. A different revision invalidates it.

Self-test checks the local adapter configuration and requests driver readiness when configured.
It cannot establish live enforcement. A configured hook may be disabled, untrusted, unavailable or never invoked.
An observed event records delivery to the adapter. A simulated event can produce the same record.
Only an ordinary host edit and its actual completion behavior establish a client test.

| Observed state | Action |
| --- | --- |
| Preference disabled | Leave it disabled. One-time manual reviews remain possible. |
| Manual or unconfirmed | Use the foreground watcher or the exact manual command below. |
| Old installation, changed plan or copied worktree | Inspect the paths. Repeat setup using the intended copy and reviewed plan. |
| Pending or damaged evidence | Run a new check. Keep the historical record for diagnosis. |
| Missing approval | Restore the frozen approval or resolve the affected decision. Keep unrelated approvals. |
| Missing or mismatched render | Confirm the local driver, source identity, view conditions and approved reference. Rerun. |
| Another writer | Let that run finish. Reconcile again if the edit remains pending. |
| Corrupt settings | Preserve the damaged folder. Restore valid settings from a trusted copy before setup. |

**Automatic local fallback** — Start this foreground process before editing. Leave it running until the report arrives.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py watch
```

It checks source and index hashes every 350 ms. A stable observation starts one review of the pending changes.
Use Ctrl+C to stop. A second watcher cannot take the same lock.
A paused or closed watcher cannot observe transient saves. Large source trees can cost more to hash.
A watcher can produce automatic evidence independently of a host. It cannot control a host's final response.

**Manual fallback** — Use this command after setup if neither trigger is available.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py run --full
```

Use `run` without `--full` for incremental verification. A first manual review includes the declared plan.
An unchanged, fully supported result can be reused. An incomplete result needs a new attempt.
`dashboard` reconciles the independent inventory and rebuilds the offline HTML without rendering pages.
An edit with no valid receipt counts as missing or pending. No system can count edits that leave no observable trace.

| Command result | Meaning |
| --- | --- |
| 0 | Successful administrative command, or Verified for the recorded scope on a review |
| 1 | Needs adjustment. At least one rendered difference is confirmed. |
| 2 | Incomplete review. Required evidence is absent. Argument errors also use argparse exit 2 with usage text. |
| 3 | Invalid setup, integrity issue, contention or inaccessible input. Inspect the diagnostic. |

Callbacks use host JSON responses instead of review exit codes.
PostToolUse inventories actual final bytes, independent of tool name or arguments.
Stop reconciles again, including a change for which an edit event never arrived.
A watcher or manual report can finish between the edit event and Stop.
The originating turn still receives its result. Unrelated sessions cannot consume that result.
The adapter retains hashed session and turn identifiers locally for this purpose.
A failed check requests a truthful outcome once. Begin the reply with `Incomplete` or `Needs adjustment` as applicable.
A repeated unsupported completion requests a halt. Never apply corrections from this message alone.
A Codex Interrupt stops work for that turn. Resume on a later authorized turn or explicitly reconcile.
Clients that ignore a response cannot enforce this rule. A hook cannot prove the meaning of arbitrary natural language.

## Define the plan

```json
{
  "schema": "verify-plan/2",
  "source": ["site"],
  "standard": {"kind":"checkpoint","file":".local/web-style-system/project/state.json"},
  "context": {
    "role":"guest","state":"default","theme":"light","fixture":"training",
    "viewport":{"width":390,"height":844},"scroll":{"x":0,"y":0},
    "scale":1,"zoom":1,"engine":"chrome"
  },
  "pages":[
    {"id":"orders","route":"/orders.html","file":"site/orders.html",
     "dependencies":["site/table.css"],"rules":["TABLE-01"]}
  ]
}
```

Use the actual checkpoint path and approved rule IDs. The sample values are illustrative.
For a frozen exported Phase 1 approval, use `kind` of `approval`.
For standalone approvals use `kind` of `standalone` and the immutable SHA-256 of the approval file as `sha256`.
The file contains `kind`, `style` and `references` in the same shape as the guided standard.
The training example alone uses `fictional: true` with a fixture record.
Never apply that switch to a real standard. Changing a plan requires renewed setup.

Declare every authorized consumer. Use distinct IDs for different roles, states, viewports or themes.
A page may override individual context keys with `context`.
Include a separate route or deterministic fixture for each required interaction state.
Explicitly list generated inputs, shared layouts, copy, tokens, fonts and framework imports that static discovery cannot resolve.
The inventory follows literal local imports, includes, CSS URLs and HTML resource links.
Use real directories under the project root. The scan rejects nested directory links,
including Windows junctions. Remove a linked path from the declared scope or choose
the authorized source folder directly. Preserve the original target and its contents.
It compares previous and current dependency paths, actual working bytes and the Git index.
Unresolved changed files or routes broaden the review and keep gaps visible.
Move unrelated documentation and generated output outside the declared source roots.
The static discovery rules cannot infer every dynamic route, runtime data dependency or framework convention.

## Supply current evidence

Serve each test page from an authorized local build without private content, credentials or external resources.
Bind the build to the exact source fingerprint in `doctor.revision` at build time.
Read the fingerprint from the same snapshot that generated the delivered content.
Never stamp an old build with the latest revision at request time.

Include a `meta` element with `name="wss-revision"` and the build fingerprint as its `content`.
Set `data-wss-state`, `data-wss-role`, `data-wss-fixture` and `data-wss-theme` on the HTML root.
Use plain local paths. Never include a session or query key.
The driver creates an isolated session, checks the final URL and view, samples approved properties and captures scroll positions.
The adapter rejects embedded or form content. These checks cannot detect all private text.
Always use an isolated, sanitized fixture. Never point this tool at a signed-in customer system.

Each approved reference needs a frozen image path, digest and corresponding capture context.
Require one compatible reference per rule and condition. Keep previous captures distinct.
Use exact CSS computed values or an explicitly approved numeric tolerance in the same unit.
Unsupported multi-element bindings, clipped targets, unrepresented states, virtual content or inaccessible controls need a separate review.
An otherwise matching value without a confirmed fit stays Unverified. A measured difference
still appears as Adjust with any fit concern recorded separately.
The script covers the declared rule scope. Continue the [full Verify procedure](verify.md) for remaining objects and interaction checks.
A scoped result cannot establish whole-site accessibility, PDF inspection, owner acceptance or release authority.

## Read the local results

For a separate synthetic check see [Required fields](#required-fields). Keep fixture evidence separate from application receipts.

Open `.local/web-style-system/v2/dashboard.html` locally.
Each run has a private `runs/<id>/` folder with the ledger, Markdown, available PDF and applicable correction prompt.
The optional PDF and image tools are unchanged. A missing PDF needs separate recovery. Inspect every page before delivery.
The journal uses independent `edits` entries, result receipts, hashes and an atomic state checkpoint.
Retain the ignored storage and its permissions. Never commit it. Checksums detect damage rather than proving who made a decision.

The V2 storage path is intentional. Open the HTML directly. The adjacent
`dashboard-summary.v3.json` contains the same `dashboard/3` snapshot. Both use
the same Node 22+ calculator. The HTML embeds the calculator and data, uses system fonts
and references local artifacts. Keep the folder structure when reviewing an authorized copy.
An open tab needs a reload. Filters never request a capture. To reconcile and rebuild, run

```sh
python -B .agents/skills/web-style-system/scripts/verify.py dashboard
```

If publication fails, preserve the previous snapshot and the source records. Check free space,
permissions, Node availability, the correct project path and plan hash. Rebuild after fixing
the cause. Inspect any reported damage. A static copy only describes its last successful build.
Use `doctor` to check for outstanding work. Recheck the current revision when evidence is missing.

## V3 counting rules

- **Scope.** The current project uses the latest observation or review for the local snapshot.
  A plan ID and a digest of its capture context identify each declared page view.
  Declare distinct IDs for different routes, states, roles, viewports or themes.
  A changed dependency includes every known consumer. An exclusion is outside that review.
  Deleted paths, possible renames based on identical contents and unmapped inputs need investigation.
  Earlier evidence is historical. Neither a matching value nor an import path proves a particular CSS declaration caused a change.
- **History.** Each eligible journal ID counts once, even without a receipt. An observed restoration
  counts again. The last ten, all local history or an inclusive UTC interval can be filtered by producer.
  Pages and Issues show project scope. The selection remains available when returning to history.
  Source changes without any observable trace cannot be recovered. Manual baselines, separate benchmarks,
  unchanged attempts and duplicate results add no eligible edit. Use a separate project for benchmarks.
- **Delivery.** Divide eligible edits with a valid Stop or PostToolUse receipt by eligible edits.
  The broader V2 count also includes the watcher. Show manual, unknown, watcher and Stop-only
  recovery separately. Preserve the original observer and producer. An adapter name alone cannot
  prove live execution. Match real client events, thread and turn, source hashes and receipt ownership.
  A valid Incomplete counts for delivery. A missing or damaged receipt never earns credit.
  Pending, explicit interruption, superseded edits, damaged records and uncertain legacy states stay distinct.
- **Browser and design.** Count supported rendered checks over expected in-scope checks, including
  known missed checks. Match divided by all required checks measures compliance. Show Adjust,
  reported Unverified and missing checks separately. Zero or unreliable denominators give Unknown.
  A pass needs compatible evidence. Never substitute a source hint or an old image.
  Use **Before this edit** only for a compatible preceding capture.
- **Issues.** Group comparable findings by approval identity, component, rule, property and
  context across pages. Keep each affected page open until a confirmed Match. A later failure
  after all affected pages were resolved is a return. Unchanged evidence, a miss or a different
  approval cannot close the prior issue. Older V2 style digests and new approval digests may
  produce separate histories. Check the displayed version and group identity before comparing.
- **Artifacts.** Count the ledger, Markdown, PDF, correction prompt when needed, captures
  and approved references against the required set. An unknown scroll extent has a minimum
  of one required capture. Historical before images are optional. Separately check unresolved
  approvals, scoped exceptions and deferrals, inspected pages, tests and owner acceptance.
  Do not infer approval delays or overdue work without owner dates.

## Local records and timing

The verifier reads existing V2 ledgers and receipts. `edit/3` adds the expected scope,
sequence, snapshot and predecessor digests, branch and working-copy identity, approval and browser
conditions and applicable retry or rename links. `interruptions/` records observed interrupts.
`repeats/` saves individual passing reuse attempts. A legacy `repeat.json` alone describes only
its one recorded sample. Never extrapolate a series. `timings/` records dashboard preparation
after publication. The first snapshot shows its own preparation time at the top level.
The next rebuild can include it in historical groups. No index can authorize verification.

If a writer stops between saving an edit and updating an intact checkpoint, retry the same
revision with the same setup. The verifier identifies the existing observation by the installation,
checkpoint and source revision. It keeps the original observer and observation time. A later
manual report still counts as manual. Repeated sequence numbers after checkpoint loss do not
merge distinct reports. Missing sequence entries or unmatched result files with normal edit IDs
leave the rates and current result Unknown. Verified duplicate receipts remain separate.
The sequence covers the working copy before branch filtering. A receiptless V2 entry without
branch identity needs the exact current snapshot digest to count. Otherwise the dashboard
warns and excludes it. If the original V2 edit and all traces of it are lost, no rate can
account for that unobserved edit.

Compare like workloads, measurement modes, engines and contexts by sample count, median and range.
The ledger records internal verifier time. The dashboard clock covers collection and preparation,
excluding final serialization and writes. The default edit-to-receipt estimate spans first journal
observation to receipt file time and can be affected by copying. Total editing time requires an
independent observation. It can include analysis, source edits and review.

Optional `observation.v3.json` beside a ledger can supply independent times in milliseconds.
Use `schema` = `observation/3`, `scope` = `single-edit`, the exact `runId` and `ledgerSha256`,
and the available `receipt` and `turn` durations. Supply `usage` only for a reliable
`exclusive-turn` scope from source `client` with `model`, `input`, `cached` and `output`.
Input includes cached input. A recorded `cost` also requires `currency`, `pricingSource`
and `pricingDate`. Never assign a cumulative thread total, duplicate cached input, fetch prices
or infer savings. Use nonnegative whole token counts below 2⁵³ with cached input no larger
than total input. Use a real calendar date in `YYYY-MM-DD` form and nonblank printable
labels for the model, currency and pricing source. Omit private paths, account identifiers,
URL queries and fragments. Cost can be zero. Invalid pricing leaves cost Unknown while
valid token counts remain visible. Invalid usage does not erase valid independent durations.
The observer remains responsible for the accuracy of the supplied figures.

## Upgrade or remove

1. Stop the watcher.
2. Keep the old installation and project records available.
3. For a managed project copy, use the [project upgrade instructions](installation.md#update-or-restore) with the same host and destination. The installer backs up the current copy. For an older, separately installed copy, choose a new empty location ending in `web-style-system` outside the active installation.
4. Run setup from the verified installation with the same host, instruction file, plan and intended endpoints.
5. Recheck diagnostics and a disposable ordinary edit before using it elsewhere.

For a fresh Codex installation only, run this from the reviewed repository root. Replace `PROJECT` with the absolute path to the authorized project. The destination must not already exist.

```sh
node skills/web-style-system/scripts/install-codex.mjs --dest "PROJECT/.agents/skills/web-style-system"
```

The runtime fingerprint includes the dashboard scripts and stylesheet. Recheck the three exact
commands after a change. A new installation or changed capture conditions invalidate current reuse.
Never replace an approved standard or recapture it from the edited page during an upgrade.

If setup finds previous Verify hooks without matching project records, it refuses registration.
Keep the previous hooks intact. Restore the matching private configuration from this working copy's backup.
Review the project and the exact command paths before retrying. Never borrow trust settings from another project.
If a write fails, check for independent changes before retrying. The rollback leaves independently changed files in place.

To unregister the adapter, run `python -B .agents/skills/web-style-system/scripts/verify.py remove`.
Removal preserves previous project instructions, other hooks, saved opt-outs, historical runs and existing approvals.
If a managed block changed, review the conflict instead of deleting unrelated text.
For rollback, remove the new adapter first. Restore the old package path.
Repeat setup with the previous options, check existing preferences and trust, then verify the trigger.
Retain a backup of the complete local journal, including V3 sidecars that older versions do not display.
Older instruction-only releases retain their manual workflow. Preserve all `CODEX-*` handoffs.

## Client references

- [Codex hooks](https://learn.chatgpt.com/docs/hooks)
- [Claude Code hooks](https://code.claude.com/docs/en/hooks)
- [WebDriver protocol](https://www.w3.org/TR/webdriver/)


## Record independent inspections

After an actual inspection, place a separate `review.json` beside the relevant run ledger.
This example shows the shape only. Replace all example values with measured counts, times and SHA-256 digests.

```json
{
  "runId":"copy the exact run ID",
  "updated":"2026-12-11T17:30:00Z",
  "ledgerSha256":"digest of page-verification.json",
  "pdfSha256":"digest of PAGE-VERIFICATION.pdf",
  "inspected":[1],
  "tests":{"passed":10,"total":11,"skipped":1,"source":"test-results.txt","sha256":"digest of the test record"}
}
```

List only inspected page numbers, starting at 1. Include the local test record in the same run directory.
The test block and PDF inspection can be recorded independently.
Regenerate the dashboard. A checksum mismatch invalidates the affected observation.
Inspection and tests cannot change the verification outcome or grant acceptance.
## Controlled corrections

The installation has no write grant. Run commands from the disposable project root. Substitute the installed scripts directory for S below. Keep the existing project opt-out in force. Never trust a parent folder or grant access from a dashboard.

1. Complete discovery and review the mapped consumers, variants, inaccessible states, shared files and coverage gaps. Obtain separate approvals for the exact design conditions. Configure Verify, explicitly enable governance and take a full baseline. Consult applicable guidance before each page edit.
2. Inspect current permission and choose a mode only with explicit owner authorization. Example for the fictional table exercise only:

```
python -B S/governance_decisions.py guide --page orders
python -B S/correct.py status
python -B S/correct.py preview --rule TABLE-01 --file site/header.css
```

Preview records a private unified diff for the next eligible edit. Inspect it with `correct.py history`. Check every affected view, risk of changing a shared style and the original bytes before considering automatic mode. Repeat each flag for additional exact rules and relative CSS files. Each grant replaces the old list. Scope covers the supported declarations in those rules. Never use globs.

```
python -B S/correct.py automatic --rule TABLE-01 --file site/header.css
python -B S/correct.py run
python -B S/local-result.py
python -B S/correct.py verify
```

The explicit run is the manual correction path. A trusted Codex Stop may act on a matching pending PostToolUse observation. Verify runs, dashboard refreshes, lookup, installation and the watcher cannot apply patches. Use a fresh edit for each experiment. Changing permission does not replay earlier findings. The last command revokes future writes immediately without waiting for capture. A write already in flight may require recovery. Recheck status and history. Disable correction before disabling governance or upgrading. Reconfigure the project and review scope again after installation, plan, branch, reference, decision or consumer changes.

If interrupted, stop concurrent editing and inspect history. Use `python -B S/correct.py recover` under the same valid grant for a pending transaction. It tries to restore only the recorded source and remeasure it. A restored defect can still need correction. If permission was withdrawn, bytes changed or evidence is missing, preserve current work, compare the private original, patch and current file manually, reconcile only the intended declaration, then run read-only verification. Never reset the project. A conflict blocks that grant. Obtain fresh authorization before resuming.

## Required fields

Use a project-relative `--output` path with forward slashes, including on Windows. The destination must not already exist. With partial event telemetry, a positive count is a lower bound shown as “At least N”. A zero observed under incomplete coverage remains Unknown.

Run the bundled [synthetic cases](required-fields.md#acceptance-cases) explicitly in an authorized disposable project. Use the existing dedicated loopback ChromeDriver and matching trusted Chromium described above. Set `WSS_CHROMIUM_BINARY` to the absolute path of the approved executable for this process. Use the approved Python environment with Pillow for PNG checks. From the project root, with the full skill installed and a **new** output directory, run

```sh
python -B .agents/skills/web-style-system/scripts/required_fields.py --driver http://127.0.0.1:9515 --output .local/web-style-system/v2/required-fields
```

Inspect `required-fields.json` (schema `required-fields/1`), `receipt.json`, the PNG captures and `dashboard.html` together inside the new directory. Retain the complete folder privately with its revision. Before another run archive that folder intact under a unique name, keeping relative links together. Never replace a page ledger or infer that an application form was exercised. Preserve project opt-outs, hook trust settings and correction permissions.

The [assertion row](required-fields.md#verify-evidence) associates each RF and AC ID with revision, fixture, condition, viewport, evidence type, expected and observed result, Match / Adjust / Unverified, artifact, reason and next action. Check initial, incomplete Save, partial and complete correction, deliberate resubmission, server rejection and service failure. Inspect computed tokens, active element, description IDs and retained synthetic values. Audit draft writes separately from final requests, queue admissions and navigation. Browser observations cannot prove speech. Record direct listening separately.

Exit 0 requires all Match. Exit 1 reports observed adjustments. Exit 2 signals unverified coverage or an invalid run. Inspect the report and diagnostics before interpreting any result. Speech is Unverified in an automated run.

For an existing enabled Verify project, `python -B .agents/skills/web-style-system/scripts/verify.py dashboard` rebuilds the local dashboard. It reads the optional synthetic report in the specified default folder separately from edit totals. In the RF-32 summary compare tested and applicable cases, Adjust and Unverified by evidence type, invalid submissions, invalid queue admissions and duplicates. All three safety targets are zero. Treat missing measurements as Unknown, keep untested applicable cases in the denominator and document genuine exclusions separately.
