# Managing independent applications locally

V9 is optional. No registration is needed for Define, Audit, Implement or Release. Keep each project’s original rules, Verify preference, client setup and release authorization. Registration has no authority to activate hooks, change a brand, copy decisions or permit repairs. Never register or inspect an unselected application.

## Before switching

Use a private, local, access-controlled directory outside all projects for the store. Keep its contents out of source control, shared drives, published reports and caller logs. The registry holds absolute local paths. Portfolio summaries omit roots, repository URLs, screenshots and raw owner text. Use non-sensitive aliases, branches, task IDs and rule labels.

Run these examples from the trusted skill scripts folder with Python 3.12. Replace uppercase placeholders with explicit local values. Use absolute paths without traversal. Run with bytecode writing disabled.

```text
python -B portfolio.py STORE register HARBOR "Harbor Maintenance" web ios
python -B portfolio.py STORE register PAPERTRAIL "Papertrail Documents" web android
python -B portfolio.py STORE register CEDAR "Cedar Catalog" web
python -B portfolio.py STORE list
python -B portfolio.py STORE open ID
```

Use the returned application ID, never a display name or list position. Before any application write show the application ID and alias, checkout, branch, revision, platform and exact scope. Resolve the binding again immediately before publication. Switching is a read operation, with no mutable global current application. A pending review stays in its original checkout. Registration records a checkout identity independently of the application ID. A folder without Git has unknown Git revision. Use its validated source fingerprint for evidence.

For a new project first follow the normal discovery and site-pack workflow. Inventory authorized pages, tasks, components, variants, states, platforms and missing evidence before proposing a standard. Existing installations retain their records. Check guidance and the affected consumers using the installed helpers. Never reset the project to attach it. Verify changes in the selected checkout with its existing approved workflow. Read-only verification, preview and automatic corrections stay independent. Keep explicit opt-outs. No portfolio command batch-applies changes.

## Observe and publish

```text
python -B portfolio.py STORE validate ID
python -B portfolio.py STORE refresh
python -B portfolio.py STORE lookup
python -B portfolio.py STORE lookup ID
python -B portfolio.py STORE dashboard
```

* **Open** validates one existing local result, including source and receipt ownership. Unavailable evidence returns a nonzero exit. The original local-result.py command remains available from each application.
* **Validate** reads current evidence for one ID or, without an ID, all explicitly registered applications. This can be expensive. A successful command means the inspection ran. Check each status and coverage before drawing conclusions.
* **Refresh** regenerates the saved summary in the private store. It uses the registry writer lock, validates associations and publishes by atomic replacement. An interrupted publication leaves the prior snapshot or a complete new one. Inspect the generation timestamp. Never use a cached result to approve work.
* **Lookup** reads the saved summary and registration metadata only. It does not check the filesystem of each application, detect subsequent changes or establish current conformance. It starts no client, browser, watcher, server or build.
* **Dashboard** writes a standalone offline portfolio.html from the saved observation. Rebuild after refresh. Open locally with scripting enabled for filters and navigation. No action on this page writes an application. For full private images and history, open the original project dashboard in the verified checkout and match the task, receipt and decision IDs. Keep exports private.

All commands return JSON on standard output. Data and binding failures return 2. A portfolio containing unavailable apps can still be inspected. Use the original per-project commands and their own exit codes for automation. Do not run a project-supplied copy of a helper or source selected from report data.

## Lifecycle and recovery

Use `rename ID "Label"`, `archive ID`, `restore ID`, `relink ID PATH` or `unregister ID` after the store argument. Refresh and regenerate the portfolio after registry changes. Unregister removes only the association. It cannot delete evidence, an approval, a checkout or its correction policy. Previously exported static reports remain historical. Archive instead if the original ID must be retained.

A changed Git revision or branch requires explicit reconciliation. Relink only the same physical checkout after verifying its identity. A moved installation may also require the normal standalone path reconciliation. Stop if the previous identity cannot be established. Never reuse a root digest from a different directory. Aliases, nested roots, linked Git worktrees and copied verification history are refused. For a genuinely independent checkout sharing an origin or revision, inspect its provenance first and use the explicit register option `--independent` only when justified. It cannot override physical identity or evidence ownership.

If the project cannot be read, keep its last observation separate from current results. Restore the original location or reconcile explicitly. Preserve damaged records for investigation. Rebuild a derived snapshot from the original applications. Restore a damaged registry only from a known-good private backup and recheck every binding. Operating system locks release on process termination. Do not steal a live lock. Recover an interrupted V6 correction within that project before resuming reviews.

Use shared_standards.py to preview one exact participating application at a time. Read the scope, conflicts, local overrides, platform gaps and affected pages. Use the existing governance decision process only with the owner's exact authorization. Preview, defer, reject, adopt and roll back independently. Never convert a decision into permission to edit source. A rollback changes only the selected pin. Verify again after changes. Keep intentional variants, list preferences and platform conventions local.

To disable the portfolio stop using its commands. Keep the store private and return to direct application guidance, lookup, verification, evidence and dashboards. No migration or service shutdown is needed. Existing decisions remain in force until explicitly changed in their original application.
