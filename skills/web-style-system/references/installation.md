# Install or update Web Style System

Use a reviewed local checkout and Node.js 22 or later. No package download is required.

1. Open a terminal in the application folder.
2. Run the command below with the path to your checkout.
3. Reopen your assistant in the application.
4. Say **Start Web Style System**.

```sh
node /path/to/checkout/skills/web-style-system/scripts/install.mjs
```

The installer checks the active assistant, existing project copies and instruction file names.
If the choice is unclear, add `--host codex` or `--host claude`.
For another assistant, use `--host portable --dest assistant/skills/web-style-system`.
Choose a folder inside the application. The older installers still support explicit destinations for new copies.

| Assistant | Project folder |
| --- | --- |
| Codex | `.agents/skills/web-style-system` |
| Claude Code | `.claude/skills/web-style-system` |

## Update or restore

Run the same command in the application folder with the option you need.
Use the same host and destination each time. Use `--project ROOT` to select a different application folder.

| Option | Result |
| --- | --- |
| `--dry-run` | Check the proposed action without writing files. Combine this with any operation. |
| `--upgrade` | Stage the update, save the existing copy and verify the new files in place. |
| `--rollback` | Check and restore the previous package. Keep the replaced copy as a backup. |
| `--recover` | After an interruption, check the saved operation and recover the last verified state. |
| `--json` | Report the selected folder, package digest, backup and next action. |

Repeating setup with the same files leaves the application copy unchanged.
The first matching run records the identity of an identical unmanaged copy.
The updater also recognizes original packages from `6851da5`, `828bafe`, `c626795` and `dd9c2b3`.
It checks file names and bytes, including line endings from Windows checkouts. It ignores generated Python bytecode.

The installer keeps private records and backups in `.local/web-style-system/installations/`.
It restores the previous copy if verification fails and the saved files still match.
If files changed during setup, preserve both copies for review.
Keep private records out of source control.

For an unknown, edited or duplicate package, compare it against its original checkout first.
Keep local changes and older copies outside the assistant's active folders.
Install into a new project folder if you need a separate trial.
Check personal installations in your assistant separately.

## Confirm what works

The installer compares the active package against the reviewed local files.
It leaves approvals, instructions, opt-outs, hooks, settings, reports and application code unchanged.
It does not start a review or refresh an approval.

The installer looks for Python 3.11 or later in trusted external runtime folders.
It checks for ReportLab, Pillow, pypdf and pypdfium2 without loading them.
It skips project programs, Python startup scripts and custom search paths.
It may miss virtual environments, user packages and nonstandard installations.
Detection cannot confirm that a report renders correctly.
You can install with Node.js alone and resolve the reported gaps later.

Use [project discovery](project-discovery.md) to propose the source folders.
When available, run the JSON `discovery` command from the application root.
Confirm which package the assistant loaded before you rely on it.

**Automatic checks remain unconfirmed.** Check [Verify](verify-runtime.md) after an update or rollback.
Recheck client trust if the installed files changed.
Confirm live protection only after a fresh authorized edit produces the expected evidence.
Keep any existing opt-out in effect.
