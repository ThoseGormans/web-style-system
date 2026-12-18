# Find the project and its styles

Say **Start Web Style System**. The assistant checks the selected project first.
Keep existing approvals, exceptions, opt-outs and project instructions.
Ask the owner only about unresolved scope or design decisions.

## Start a read-only review

1. Check the project instructions and allowed scope.
2. Run the following command in the selected project.
3. Review the project list, route candidates and coverage gaps.
4. Confirm the source folders against the actual application.
5. Continue with the [shared style inventory](central-styles.md#how-the-assistant-starts).

Use `SCRIPTS` for the installed scripts directory.

```sh
python3 -B "$SCRIPTS/project_discovery.py" --project .
```

The command prints JSON. It does not run application code, start a browser, install hooks or write project files.
Keep this output local. It can contain relative source names and route patterns.

## Read the results

| Field | Meaning |
| --- | --- |
| `projectType` | An empty project is `new`. Recognized source files indicate `existing`. Other cases are `unknown`. |
| `projects`, `sourceRoots` | Candidate applications, framework hints and source folders. Select the correct application if several appear. |
| `routes` | Possible web pages, source files and inherited layouts. Confirm actual URLs and states before capture. |
| `shared` | Files that multiple pages use through static imports, links or layouts. Each consumer names a page source. |
| `stylesheets`, `choices` | Detected sheets and possible shared CSS entries. Check imported files, generated assets and exceptions. |
| `proposedEntry` | A possible entry when discovery finds no gaps. This suggestion grants no approval. |
| `gaps` | Unresolved inputs or coverage limits. Carry them into the [discovery ledger](discovery-ledger.md). |
| `discoveryArgs` | Suggested arguments for `styles.py` in the same project. A null value means the scope needs review. |
| `nextAction` | The next review step. |

For example, if `site` is the confirmed folder, run this command.

```sh
python3 -B "$SCRIPTS/styles.py" discover --project . --source site
```

Repeat `--source` for each confirmed folder. Pass arguments separately. Never execute output as shell code.
If the site has no sources yet, review the proposed location during [Phase 1](design.md).
Do not create a second stylesheet or change an existing approval.

## Coverage limits

Discovery checks package metadata, file extensions, static HTML and common Next.js, Nuxt, Astro and SvelteKit file routes.
It cannot verify runtime routing, rewritten URLs, private pages, dynamic data or rendered styles.
Check templates, reports, emails, role coverage and shared packages separately.
Keep unsupported or unreadable sources visible as gaps.

The initial scan excludes hidden directories, common dependency folders and generated output folders.
It rejects linked, sensitive, oversized and unreadable source inputs.
Files at the project root can appear in the results.
The detailed inventory requires maintained source folders.
