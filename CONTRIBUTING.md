# Contributing

Questions, suggestions and examples are welcome in [Discussions](https://github.com/ThoseGormans/web-style-system/discussions). Report security issues through [SECURITY.md](SECURITY.md).

## Propose a change

Read [AGENTS.md](AGENTS.md), the [requirements](REQUIREMENTS.md) and the relevant [process guide](docs/README.md) first. For a substantial change, explain the problem and intended behavior before implementing it. Keep changes focused and use a fork and pull request for contributions. AI agents must follow the repository's branch and execution authorization rules; a contribution or skill invocation does not grant permission to create branches, change access or publish.

The maintainer reviews and merges changes to the official repository. AI-assisted contributions are welcome; the contributor remains responsible for understanding the diff, validating it and accurately describing what was tested.

## Preserve the contract

- Keep one shared skill for Codex, Claude Code and other capable assistants. State which integrations were actually exercised.
- Preserve application copy, icons, meaningful colors, data, permissions and workflows. Geometry changes require the scope and approvals defined by the skill.
- Keep style selection, read-only audit, authorized implementation and release separate. A report or passing test is not approval for the next stage.
- Review Markdown instructions, references and templates as carefully as scripts. They must not expand tool permissions, override project authority or conceal missing evidence.
- Use fictional or sanitized examples. Do not submit credentials, session files, private application captures, raw account identifiers or machine-specific paths.
- Retain license and third-party notices. Keep the installable skill self-contained and runtime dependencies minimal.

## Validate locally

Use **Node.js 22+**. The Node helpers need no runtime npm dependencies:

```sh
node --test
```

Run checks relevant to the change. Test observable behavior, refusal paths and compatibility when changing scripts. Report failures and skipped checks, including failures that predate the change. Do not claim a live assistant, browser or website was tested merely because package tests passed.

For changes to the fictional HTML/CSS example, `npm run demo:build` regenerates its pages and preserves the reviewed audit ledger. Compare actual rendered reference/result pages at matching viewport, state and scroll conditions. Show both views and explain differences; do not claim a match when a view is unavailable.

PDF changes use the optional pinned dependencies in [`tools/requirements-docs.txt`](tools/requirements-docs.txt). Follow the [documentation build instructions](docs/README.md#rebuild-the-example-documents), render and inspect every changed PDF page, and retain reviewed evidence. Do not regenerate screenshots or rewrite historical evidence just to make a check pass.

Authorized [security workflows](docs/REPOSITORY-SECURITY.md) run tests, CodeQL, dependency and secret checks, and ClamAV on disposable GitHub-hosted runners. External contributor runs require maintainer approval. Local checks and maintainer review remain required; adding further integrations or automatic publishing needs separate authorization. Never run an unfamiliar contributor revision on a trusted machine with production credentials merely to validate a contribution.

When changing `tools/requirements-docs.txt`, regenerate and review `tools/requirements-docs.lock.txt` on Linux with Python 3.13. The audit rejects direct-pin drift, missing hashes and unsafe requirement syntax, then downloads hash-verified wheels to check the complete dependency closure. Follow the [dependency maintenance instructions](docs/REPOSITORY-SECURITY.md#maintain-the-dependency-lock). Dependabot proposals are never merged automatically.

## Open the pull request

Describe the problem, resulting behavior, affected components or skill stages, validation actually run, remaining limits and any changed dependencies. Include reference/result evidence for visual changes and document backward-compatibility effects. The [pull request template](.github/PULL_REQUEST_TEMPLATE.md) provides the review checklist.
