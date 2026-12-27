# Install Web Style System

[Owner guide](BEGINNERS-GUIDE.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Developer guide](PROJECT.md)

**Start with [main](https://github.com/ThoseGormans/web-style-system/tree/main).** It includes the visual design guide, final results and dashboard. Use [develop](https://github.com/ThoseGormans/web-style-system/tree/develop) only to try upcoming changes in a separate test project.

## Before you start

Use Node.js 22 or later. Project discovery needs Python 3.11 or later.
The installer checks for Python and [PDF tools](README.md#rebuild-the-example-documents).
It leaves missing tools for you to review.

1. Download or check out the reviewed version of Web Style System.
2. Open a terminal in your application folder.
3. Run this command with the path to your checkout.

```sh
node /path/to/checkout/skills/web-style-system/scripts/install.mjs
```

The installer selects the assistant when it can. It checks the installed files.
It leaves application code, instructions, approvals, exceptions and permissions intact.

| If the installer needs a choice | Add this option |
| --- | --- |
| Codex | `--host codex` |
| Claude Code | `--host claude` |
| Another assistant | `--host portable --dest assistant/skills/web-style-system` |

[Personal installations and other locations](ADVANCED-SETUP.md) · [Assistant support](AI-COMPATIBILITY.md)

## Start with a clear request

Open a fresh assistant session in the application. Say **Start Web Style System.**

For a read-only first look, say “Show me the proposed design on my pages. Leave my application and project instructions unchanged. Stop after Phase 1.”

The assistant checks the project and resumes your saved review.
It asks about unresolved choices together. [See what to expect during a review](BEGINNERS-GUIDE.md#what-you-will-see).

## Update a project copy

Run the same command from the reviewed new checkout with `--upgrade`.
It backs up a recognized copy, installs the update and verifies the files.
Reopen your assistant. Confirm automatic checks with a fresh authorized edit.
Updates to the repository do not replace installed copies. An upgrade preserves your approvals and permissions.

Use `--dry-run` to preview an operation. Use `--rollback` to restore the verified backup.
[Backup and recovery details](../skills/web-style-system/references/installation.md) · [Resolve an interrupted update](TROUBLESHOOTING.md)

## Verify a page after editing

Ask “Check this edit against my approved design.”
[Automatic checks](PAGE-VERIFICATION.md) require a working trigger and evidence from the actual page.
An installed package alone cannot confirm this.

## Earlier installation tests

[Earlier version tests and commands](ADVANCED-SETUP.md#earlier-installation-tests)
