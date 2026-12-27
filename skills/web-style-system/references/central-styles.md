# Manage shared styles and CSS cleanup

Say **Start Web Style System**. This request starts a read-only review.

## What the owner sees

For a Phase 2 audit, follow the [single summary](phase2-summary.md). Discover the existing shared entry without edits.
Keep the individual previews private. The owner decides once whether to authorize Phase 3.

For a separate request to change a specific style, use these steps.

1. Review the proposed visual standard beside the current pages.
2. Choose the standard or retain the approved version.
3. Review the affected pages, controls and exceptions.
4. Select a change from the preview.
5. Authorize only the listed files and work.
6. Compare the original pages with the updated pages.
7. Check **Style Health** for missing evidence.

For example, ask “Change all primary buttons to 20px horizontal padding.”
First locate approved button rules and existing padding tokens.
Show each affected button at all required widths.

If an approved rule already requires another value, request a separate design decision.
Keep its original version and decision history. An implementation grant cannot change a design approval.
Do not ask again about unchanged decisions.

## How the assistant starts

1. Identify the selected application, checkout, branch, project instructions and current permissions.
2. Check for opt-outs and existing approvals.
3. Use [project discovery](project-discovery.md) to identify candidate applications and source folders.
4. Run discovery on these folders only.
5. Reconcile the result with the actual routes, states, components and protected pages.
6. Present the existing [design review](design.md) with examples and open coverage gaps.

Use `APP` for the application root. Use `SCRIPTS` for the installed skill's scripts directory.
Replace `site` with a project-relative source folder. Repeat `--source` for other folders.

```sh
python3 -B "$SCRIPTS/project_discovery.py" --project "$APP"
# Check the proposed source folders and unresolved routes before continuing.
python3 -B "$SCRIPTS/styles.py" discover --project "$APP" --source site
```

This step writes no files. It can propose `site/styles.css` for a new empty source folder.
A new project still needs an approved design and source files before verification.
Multiple entry choices need a decision. Never create a competing stylesheet automatically.

The inventory finds local CSS, imports, page links, embedded styles and inline declarations.
It also flags preprocessors, templates, script changes and runtime styling for review.
Unresolved dependencies can hide consumers. Do not remove an apparently unused selector from a static count.

## Connect an approved design

Follow [Verify setup](verify-runtime.md) only when the owner permits project setup.
Keep the existing host, approval, project settings and opt-outs.
Use 1 maintained CSS entry. Separate imported CSS modules can stay in place.

Add the following fields to the reviewed `verify-plan/2` configuration.
The first example identifies the shared entry for observation.

```json
{"styleAuthority":{"entry":"site/actions.css"}}
```

Each page needs the correct rule IDs, context, dependencies and route.
Give each state, theme, role, language, text direction and viewport combination a separate ID.
This example inherits the other context fields from the plan.

```json
{
  "id": "orders-phone",
  "file": "site/orders.html",
  "route": "/orders.html",
  "rules": ["ACTION-01"],
  "context": {"viewport": {"width": 320, "height": 710}},
  "styleButtons": ["#send", "#cancel"]
}
```

For a reviewed static application copy, set `fictional` to `false`.
Set `styleAuthority.sanitizedStatic` to `true` only after confirming the copy contains no private data or scripts.
Never label an application as fictional to bypass controls.

Use a dedicated local ChromeDriver with the installed Chromium executable.
Set `WSS_CHROMIUM_BINARY` to its absolute executable path.
The following setup example applies to a new manual project with approved loopback endpoints.

```sh
python3 -B "$SCRIPTS/verify.py" setup --project "$APP" --plan plan.json --host manual \
  --driver http://127.0.0.1:9515 --origin http://127.0.0.1:8080
python3 -B "$SCRIPTS/styles.py" scan --project "$APP"
```

Inspect the returned `inventory` under `.local/web-style-system/v2`. Keep the evidence private.
The inventory lists definitions, IDs, approval links, versions, selectors, source lines, properties, consumers, tokens and conflicts.
Record the named owner's decision before binding. Use a local owner alias in `OWNER`.

```sh
python3 -B "$SCRIPTS/styles.py" bind --project "$APP" --owner "$OWNER" --reviewed "$INVENTORY_REVIEW"
python3 -B "$SCRIPTS/styles.py" scan --project "$APP"
```

Use the exact `review` digest from the reviewed scan. A binding records the application map.
It grants no write access. Keep the original Phase 1 approval and prior bindings.

## Check reuse and preview a change

```sh
python3 -B "$SCRIPTS/styles.py" suggest --project "$APP" --name padding --value 16px
python3 -B "$SCRIPTS/styles.py" explain --project "$APP" --name=--action
```

Use `explain` with a token, selector or page ID. Review aliases and every affected route.
A matching value alone cannot establish a shared purpose. Use the exact declaration IDs from the inventory.

Choose **1** preview. These commands show separate examples.

```sh
python3 -B "$SCRIPTS/styles.py" preview --project "$APP" --only "$DUPLICATE_ID"
python3 -B "$SCRIPTS/styles.py" preview --project "$APP" --reuse=--pad --only "$LITERAL_ID"
python3 -B "$SCRIPTS/styles.py" preview --project "$APP" --introduce=--primary-inset --only "$FIRST_ID" --only "$SECOND_ID"
python3 -B "$SCRIPTS/styles.py" preview --project "$APP" --token=--action --value '#7b2155' --targets targets.json
```

A plain preview selects 1 eligible duplicate. Repeat `--only` for explicit selections.
Introduce a token only for matching simple values with no existing equivalent token.
Change a shared token only within its current value type.

For intentional changes, specify exact computed properties in a project-relative targets file.
Use the measured element IDs from each original page. The following example covers 1 condition only.
List all other intended changes separately. Omitted elements and conditions must stay unchanged.

```json
{"orders-phone":{"e2":{"background-color":"rgb(123, 33, 85)"}}}
```

For the padding request, specify both `padding-left` and `padding-right` as `20px` on each intended button.
Keep geometry and all other measurements unchanged. Hold any change that moves another control.
A preview can show intended differences. It cannot replace the frozen original.

## Apply only the reviewed scope

| Reviewed action | Required permission |
| --- | --- |
| Reuse a shared token in 1 eligible local file | `local` |
| Update 1 supported root token | `shared` |
| Remove an exact duplicate in the same block | `consolidate` |
| Introduce a token or link a maintained literal | `shared` and `consolidate` |
| Remove possibly unused CSS or refactor a component | Separate manual review |
| Release or deploy | Separate release approval |

Read the preview's `scopes` before applying. Mixed batches require the exact complete set.
Use the preview's `review` digest in `BATCH_REVIEW`. The following example covers duplicate removal only.

```sh
python3 -B "$SCRIPTS/styles.py" apply --project "$APP" --scope consolidate --reviewed "$BATCH_REVIEW" --owner "$OWNER"
python3 -B "$SCRIPTS/verify.py" run --project "$APP" --full
python3 -B "$SCRIPTS/verify.py" dashboard --project "$APP"
```

A changed source, selection, permission, preview or baseline requires fresh review.
The tool checks the original, applies the exact edits and captures the updated pages.
Unexpected differences trigger restoration. Check `restorationVerified` before claiming a verified rollback.

After interruption, use `styles.py recover --project "$APP"` to inspect and restore pending work.
Preserve independent edits if restoration detects a conflict. Run a fresh review after recovery.
Keep any unresolved or partial result visible.

## Continuous checks and limits

At the authorized release handoff, start [design protection](phase4-protection.md).
Show the owner any existing style instruction that could override the shared definition.
Ask before replacing it. Keep declined and deferred rules unchanged. Preserve earlier design decisions.
After each authorized change, [compare the affected views](visual-mismatch.md), including report and email previews.
Explain each visible difference and refresh the private dashboard.

Use the project's existing Verify hooks when enabled. Verify actual editor delivery separately.
An ordinary edit can trigger a new inventory, dependency check and review of affected pages.
Inspect the winning declaration, source order, importance, specificity, approved value and measured value.

Use existing governance decisions for exceptions. Check the rule, reason, alternative, page, context, approval, creation and expiration.
Keep expired or unsupported conditions visible. Governed projects and exception records block this automatic migration path.

Only fictional tests can add `--repeat-once` to 1 exact duplicate removal.
It permits 1 identical recurrence with matching source and hook context.
Use `styles.py revoke --project "$APP"` to cancel it.

The automatic capture path accepts direct static HTML with an explicit head and local CSS.
List 1 to 64 enabled, named native buttons in document order. Set each button's type to `button`.
Use the declared HTML context markers, scale 1, zoom 1 and initial scroll position 0.

For each application condition, include widths below 600px, from 600px through 1023px and at least 1024px.
Keep the approved selectors visible, unique and within their containers.
Use ordinary Verify for extended rules, including visual references, grouped actions, list controls and accessibility specifications.

Keep dynamic pages, scripts, external assets, protected forms and unsupported states under review.
The isolated checks cover button focus, label presence, hit targets and activation. They cannot certify business workflows or spoken output.

Open `.local/web-style-system/v2/dashboard.html` locally. Expand **Style Health** to inspect totals, history and affected files.
Compare page coverage, CSS bytes, duplication, shared tokens, exceptions, deviations, corrections, rollback results and unexpected pixels.
Unknown evidence prevents a compliance claim. A successful batch alone cannot certify the entire application.
