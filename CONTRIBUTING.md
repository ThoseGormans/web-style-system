# Contributing

Share questions, suggestions or examples in [Discussions](https://github.com/ThoseGormans/web-style-system/discussions). To report a vulnerability privately, follow [SECURITY.md](SECURITY.md).

## Propose a change

Before you start a substantial change, describe the problem and how you expect the skill to behave. Keep the change focused and submit a pull request from your fork. Follow the [contributor instructions](AGENTS.md), [requirements](REQUIREMENTS.md) and [process guide](docs/README.md).

AI-assisted contributions are welcome. Review the diff yourself and describe what you tested. Agents need to follow the repository’s authorization rules for creating branches, changing permissions, running tools and publishing. The maintainer reviews and merges contributions.

## Preserve the contract

- Make changes in the shared skill used by Codex, Claude Code and other assistants. Name the clients you tested.
- Preserve the application’s wording, icons, meaningful colors, data, permissions and workflows. Check the approved scope before changing sizes, spacing or layout.
- Keep the design approval, read-only audit, implementation approval and release decision separate. Proceed to the next phase only when the project’s approval requirements are met.
- Review instructions and templates as carefully as code. Look for requests that exceed tool permissions, conflict with project rules or hide gaps in the evidence.
- Use fictional or sanitized examples. Keep credentials, session files, private screenshots, raw account identifiers and local machine paths out of the submission.
- Keep the skill self-contained, minimize runtime dependencies and retain all license and third-party notices.

## Validate locally

Use an isolated copy with Node.js 22+ and Python 3.11+. The core Node helpers need no runtime npm packages. The optional [design guide capture tool](skills/web-style-system/references/design-capture.md) uses Playwright and a local Chromium browser. For PDF checks, use the [document setup](docs/README.md#rebuild-the-example-documents).

Run both suites from the repository root. The Python command includes the guided review, worksheet, evidence and PDF tests.

```sh
node --test
python -m unittest discover -s tests -p "*_test.py"
```

Record the revision, runtime versions and pass, failure and skip counts for each suite. Report any missing tools or differences from the specified package versions.

When you change a script, check the result a user sees, cases the script should refuse, and compatibility with existing inputs. Report failures and skipped checks, including pre-existing failures. Name an assistant, browser or site as tested only if you used it.

For the fictional HTML/CSS example, `npm run demo:build` rebuilds the pages and preserves the reviewed audit record. Show the rendered reference and updated page at the same viewport, state and scroll position. Explain any differences. If a view is missing, mark the comparison unverified.

For PDF changes, use the optional dependencies pinned in [`tools/requirements-docs.txt`](tools/requirements-docs.txt). Render and inspect every changed page, and keep the original screenshots and review records. [Document build instructions](docs/README.md#rebuild-the-example-documents)

The authorized security checks run tests, CodeQL, dependency and secret scans, and ClamAV on disposable GitHub-hosted runners. A maintainer must approve runs for outside contributors. Local checks and maintainer review are still required. New integrations and automatic publishing need separate authorization. Never test unfamiliar code on a trusted machine with production credentials. [Security workflows](docs/REPOSITORY-SECURITY.md)

If you change `tools/requirements-docs.txt`, regenerate and review `tools/requirements-docs.lock.txt` on Linux with Python 3.13. The audit rejects mismatched versions for direct dependencies, missing hashes and unsafe requirement syntax. It checks the full dependency tree using downloaded wheels verified by hash. Dependabot updates require a manual merge. [Dependency maintenance](docs/REPOSITORY-SECURITY.md#maintain-the-dependency-lock)

## Open the pull request

Explain what changed for the user, which components or phases it affects, and how you checked the result. Call out gaps, dependency changes and any effect on earlier installations or records. For visual changes, include the reference and the updated result together. [Pull request checklist](.github/PULL_REQUEST_TEMPLATE.md)
