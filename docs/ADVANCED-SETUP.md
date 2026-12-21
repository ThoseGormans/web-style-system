# Other installation methods and earlier versions

[One-command project setup](INSTALLATION.md) · [Owner guide](BEGINNERS-GUIDE.md) · [Troubleshooting](TROUBLESHOOTING.md)

Use these installers for a new explicit destination or a personal copy.
For an existing project copy, check the [update options](INSTALLATION.md#update-a-project-copy) first.
Run these commands from the reviewed Web Style System checkout.

## Install in Codex

Use a new folder in your Codex skills directory. For a project install, use the full path to `.agents/skills/web-style-system` in that project. Check the destination in the dry run before you install.

```sh
node skills/web-style-system/scripts/install-codex.mjs --help
node skills/web-style-system/scripts/install-codex.mjs --dest /YOUR/CODEX/SKILLS/web-style-system --dry-run
node skills/web-style-system/scripts/install-codex.mjs --dest /YOUR/CODEX/SKILLS/web-style-system
```

The installer copies the whole skill folder and stops if the destination already exists. It leaves your application source alone.

Start a new Codex session and begin your request with `Use $web-style-system …`. The included `agents/openai.yaml` controls how the skill appears in Codex.

## Install in Claude Code

For one project, set the destination to the full path of its `.claude/skills/web-style-system` folder. For a personal installation, use `~/.claude/skills/web-style-system`, replacing the tilde with the path to your home folder.

```sh
node skills/web-style-system/scripts/install-claude.mjs --dest /YOUR/PROJECT/.claude/skills/web-style-system --dry-run
node skills/web-style-system/scripts/install-claude.mjs --dest /YOUR/PROJECT/.claude/skills/web-style-system
```

Open a local Claude Code session in your project and enter `/web-style-system`. Claude.ai, Cowork and cloud sessions have separate setups. [Claude Code skill locations and commands](https://code.claude.com/docs/en/skills)

The Codex and Claude Code installers copy the same instructions, references, scripts and license to a new folder. They leave your project's instructions and browser setup alone. [Installation paths and tested capabilities](AI-COMPATIBILITY.md)

## Use another AI assistant

If your assistant loads skills from a folder, replace the example destination with the full path recommended by that assistant.

```sh
node skills/web-style-system/scripts/install-skill.mjs --dest /YOUR/ASSISTANT/SKILLS/web-style-system --dry-run
node skills/web-style-system/scripts/install-skill.mjs --dest /YOUR/ASSISTANT/SKILLS/web-style-system
```

Otherwise, give your assistant access to the whole skill folder. Ask it to read [`SKILL.md`](../skills/web-style-system/SKILL.md) and the guidance for your phase, then tell you which tools it can use. [Copy the loading prompt](AI-COMPATIBILITY.md#assistants-without-a-skill-loader)

Check file, browser, terminal and PDF access in the session you plan to use. A chat-only assistant can work from examples you provide. A live page comparison requires a browser, and inspecting a PDF requires a way to render its pages.

## Verify a page after editing

**Start here** · [Set up Verify and check the trigger](../skills/web-style-system/references/verify-runtime.md) · [Run the fictional trial](../examples/verify-v2/README.md) · [Test evidence](../VALIDATION.md)

The [V3 dashboard](PAGE-VERIFICATION.md#open-the-v3-dashboard) shows the latest result, affected pages, missing checks, repeated problems and next actions. Open `.local/web-style-system/v2/dashboard.html` after an edit. Refresh an open tab to see a new result. [Explore ten fictional edits](../examples/verify-v3/README.md).
An edit without current rendered evidence stays open. Your visual approval remains separate.

The V2 verifier can check affected pages through a local watcher or supported project hooks. Suppose a shared table header switches from 16 px to 14 px. The assistant checks the pages that use it and shows the **Approved reference** beside **After this edit**. It includes **Before this edit** when a comparable capture is available and lists any pages or states it couldn't check.

When project rules and your request allow instruction changes, Phase 1 can save a preference for future checks. A read-only request or a saved opt-out takes priority. Check [what actually runs](PAGE-VERIFICATION.md#check-what-actually-runs) after setup.

The assistant usually saves the setting in `AGENTS.md` for Codex or `CLAUDE.md` for Claude Code. A saved instruction alone cannot prove that a check ran. You can also request setup directly.

> Use $web-style-system to turn on Verify after every page edit for this project.

At the end of Phase 3, you get a side-by-side review of fixes and remaining differences. The assistant checks the setting again. It restores a missing rule only if permitted and reports where it saved the setting.

Say **“Turn off Verify after page edits”** to keep checks on demand. That choice survives a Phase 1 restart and the Phase 3 handoff. Say “Turn on Verify after page edits” to restore the preference. For a one-time review, use `$web-style-system verify` in Codex or `/web-style-system verify` in Claude Code. [Manage Verify after page edits](PAGE-VERIFICATION.md#manage-verify-after-page-edits)

## Earlier installation tests

<details>
<summary>Historical installation tests for v0.3.1</summary>

These commands document a Windows installation test of `v0.3.1`, an earlier release that predates the guided review. They require Node.js 22.20+ and Skills CLI 1.9.1. Use the installers from `main` for the current workflow. [Skills CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

| Assistant | Command tested in a fresh project | Stage 1 request for that release |
| --- | --- | --- |
| Codex | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent codex --copy` | `Use $web-style-system for Stage 1 only.` |
| Claude Code | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent claude-code --copy` | `/web-style-system Stage 1 only.` |
| Cursor | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent cursor --copy` | Ask the agent to use `web-style-system` for Stage 1 only. |
| GitHub Copilot | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent github-copilot --copy` | Ask the coding agent to use `web-style-system` for Stage 1 only. |
| Gemini CLI | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent gemini-cli --copy` | Run `/skills list`, then ask to use `web-style-system` for Stage 1 only. |

The list command shows the contents of that release without installing it.

```sh
npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --list
```

Check the CLI's destination summary before confirming an install. It can replace a skill with the same name. Without `--global` it installs in the current project. The bundled installers refuse to overwrite an existing folder. [Agent directory reference](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

All five commands delivered the 35-file skill for `v0.3.1`, and the installed helpers ran successfully. The tests left existing global installations intact. They covered installation and helper execution only. [AI compatibility and live testing](AI-COMPATIBILITY.md)

</details>
