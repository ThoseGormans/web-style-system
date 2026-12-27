# Reconcile discovery during the application audit

Keep the application read-only. Work from the [approved guide](visual-standards.md), [original inventory](discovery-ledger.md), current authorized sources and fresh local observations. Preserve the project’s instructions, opt-outs, exclusions and prior decisions. Use the [single owner summary](phase2-summary.md). Keep the records below private.

## Check the current scope

1. Start with a fresh private audit folder. Identify the authorized source revision and compare the current route registrations, files, shared layouts and templates with the earlier inventory. Review navigation, local sitemap evidence and documentation independently. Compare these leads with actual rendered views, including back paths and alternate destinations. Confirm repeated consumers individually.
2. Review public, sign-in and signed-in surfaces within existing permissions. Include nested routes, tabs, menus, dashboards, alternate screens, participating roles, modes, permissions, themes, sizes and meaningful data variants. Check dialogs, drawers, forms, focus and interaction states, loading, empty, success, validation and error views as applicable. Use the appropriate renderer for reports, PDFs, emails, print and templates. Never trigger a business action to obtain a state. Keep inaccessible or uncertain states open.
3. Record each new route or condition in the audit. Match [worksheet checks](object-inventory.md#prepare-the-phase-2-audit) by their actual context. Use distinct visual captures for different views that reuse a route and check combination. Keep original condition IDs in `inventoryReconciliation`. Explain every missing or changed use. A route absent from current observations is a lead to investigate, never proof of removal. A newly discovered use carries no inherited approval.
4. Collect only authorized, sanitized evidence inside the private audit folder. Preserve relative paths beneath `source/` for copied source snapshots. Never include credential material, personal data, session state, raw account identifiers, linked files, machine paths or private HTML containing live records. Keep snapshots out of version control and outside the owner report. Leave unsupported, unsafe or inaccessible sources out and record an unknown.

## Bind the evidence

For V12 object standards, add `visualDiscovery` to the audit draft. Its fields are `schema` set to `visual-discovery/1`, `sources` listing each snapshot's relative `path` and `sha256`, `inputs` keyed by discovery channel and `unknowns` listing unresolved areas. An empty list means none recorded. The assistant prepares this evidence.

For each input use `{"status":"checked","path":"discovery/routes.json","sha256":"…"}` with the actual local receipt and hash. Keep JSON receipts outside `source/`. For a missing input supply `status` as `unknown` or `not-applicable` with a specific `reason`. Unavailable access is unknown. Source and runtime evidence are necessary for known totals.

| Input | Evidence in its reviewed JSON receipt |
| --- | --- |
| `source` | Complete `sourceFiles` list matching the snapshot paths, reviewed routes and applicable conditions from source files, routers and registrations. |
| `navigation` | Destinations and conditional views from available links, menus and navigation. |
| `sitemap` | Authorized local destinations. A copied `source/sitemap.xml` also enables independent comparison of plain sitemap entries. |
| `runtime` | One condition per reviewed check with `checkId`, `viewport` and `imageSha256` matching that check’s distinct current capture, context and image. Include the reviewed source snapshot among the render inputs so their hashes agree. |
| `templates` | Applicable output and template conditions. Include `sourceFile` for each mapped snapshot. |
| `components` | `component` and `consumer` for each use. Include `sourceFile` to bind a shared dependency to every consuming route. |
| `documentation` | Additional routes, roles, states, permissions and screens described in current project records. |

This fictional source receipt illustrates the common fields. Omit `sourceFiles` for other inputs.

```json
{
  "schema": "discovery-input/1",
  "kind": "source",
  "project": "Example",
  "runId": "local-review",
  "sourceFiles": ["source/index.html"],
  "routes": ["/"],
  "conditions": [
    {"route": "/", "role": "reader", "state": "ready", "viewId": "main", "sourceFile": "source/index.html"}
  ],
  "unknowns": []
}
```

Use the exact audit project name, run ID and input kind. Each condition identifies `route`, `role` and `state`. Include applicable `system`, `pageId`, `viewId`, `visualContext`, `component`, `consumer`, `theme`, `fixture`, `viewport` and `scroll`. Identify conditional states using `sourceFile` and separate state or view IDs. Use the same fields on the audit checks. Preserve unknowns and scope restrictions across retries.

## Interpret the result

`audit_discovery.reconcile` reads the supplied files locally. It checks hashes, static file routes, literal navigation, framework hints, sitemap entries, conditional markup and shared dependencies. It executes no application code, follows no URLs and changes no files. It accepts up to 4,096 reviewed source snapshots, 4 MiB per snapshot or input receipt and 32 million decoded characters in total. Unsupported routes, dynamic behavior, ambiguous sources and missing inputs can leave discovery open even when the examples look complete.

Inspect added checks and routes, unmatched conditions, prior routes no longer confirmed and the remaining limits. Missing evidence leaves totals unknown. A positive result covers the supplied, reviewed scope only. It cannot establish that a source selection was exhaustive, verify every object, settle a design decision, authorize corrections or clear independent validation. Existing audits without this ledger gain no new coverage credit.
