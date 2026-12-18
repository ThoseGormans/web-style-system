# Install Web Style System

[Web Style System](../README.md) · [Owner guide](BEGINNERS-GUIDE.md) · [4 phases](README.md) · [Update an existing copy](BEGINNERS-GUIDE.md#update-an-existing-installation) · [Technical guide](PROJECT.md)

[Codex](#install-in-codex) · [Claude Code](#install-in-claude-code) · [Other assistants](#use-another-ai-assistant) · [First review](#start-with-a-clear-request)

**Update notice** · An earlier version interrupted reviews. Back up that copy before you [reinstall from main](BEGINNERS-GUIDE.md#update-an-existing-installation). Keep your project's saved decisions and reports.

## Before you start

Use [main](https://github.com/ThoseGormans/web-style-system/tree/main) for regular installs and updates.
Choose [develop](https://github.com/ThoseGormans/web-style-system/tree/develop) to try the new [Phase 4 dashboard and project instructions](process/04-release.md).
Use a separate test folder for this preview.
Use an assistant with permission to open the project and the site.
Check any subscription requirements before you start.

Use Node.js 22 or later for the installers and JavaScript tools. They need no npm packages.
For PDF reports, use Python 3.11 or later with the [report packages](README.md#rebuild-the-example-documents).

1. Download your selected branch with **Code → Download ZIP** on GitHub.
2. Extract the folder.
3. Check that it contains the [implementation evidence guide](../skills/web-style-system/references/implementation-evidence.md).
4. Open a terminal in the Web Style System folder.
5. Follow the instructions for [Codex](#install-in-codex), [Claude Code](#install-in-claude-code) or [another assistant](#use-another-ai-assistant).
6. Open a fresh chat in your application project.
7. Confirm which copy the assistant loaded.

If you already have a checkout, use the [update guide](BEGINNERS-GUIDE.md#update-an-existing-installation) first.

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

## Start with a clear request

For a quick start, open your project and ask your assistant for a review.

> Start Web Style System. Show me where my pages differ. Ask before changing my design.

For a guided review, use the longer request below. [See the 4 phases](README.md).

Open your application project and paste this into **Codex chat**. In Claude Code, begin with `/web-style-system`.

```text
Use $web-style-system to guide me through the complete visual review of this
project. Show me the illustrated proposal, then walk me through the
Phase 1 choices. Preserve the wording and workflows. Use my approved choices to
audit the pages automatically. Give me one summary before I decide on Phase 3.
```

Open `STYLE-STANDARD.pdf` to see the proposal. The matching `proposed.css` contains the exact style rules. As you review each choice, you can say “Approve this for entry forms,” “Show me a different option,” “Keep the existing exception,” or “Leave this for later.”

The assistant revises both files and asks whether you approve that version and want to start the audit. Phase 2 preserves your choices. It finishes the available checks before asking any questions together. You get one summary and decide whether to authorize local fixes. Once you approve a transition, the assistant continues without asking you to paste another prompt. [Walk through the decisions](BEGINNERS-GUIDE.md#start-the-guided-review)

To stop after the style proposal, ask for Phase 1 only. Earlier prompts that say “Stage 1” still work. If the site requires sign-in, ask for a browser handoff so you can sign in yourself. [Phase 1 prompt with sign-in guidance](BEGINNERS-GUIDE.md#2-paste-this-basic-phase-1-prompt)

```text
Use $web-style-system for Phase 1 only on my existing website.
Use this repository and its authorized test site to define the theme. Scan
the full application source, then inspect every in-scope page, nested view
and relevant state in the running application. Record gaps and their scope.
Show current and proposed components side by side. Define headings and body
text, color roles, controls, table variants and pagination, shared layouts,
and date, time and currency formats. Preserve content and workflows.
Start a fresh versioned folder and preserve earlier runs. Give me direct
links to the illustrated STYLE-STANDARD.pdf and matching proposed.css.
List decisions and gaps, prepare AI-AUDIT-PROMPT.md, and stop for my approval.
```

For a smaller review, say “Limit Phase 1 to the invoice list and detail pages.” If you only have a URL, say “Review the authorized site visually and mark source bindings unverified.” The report lists what the assistant could inspect. Once you approve the PDF and stylesheet version, you can request the Phase 2 audit. [Phase 1 procedure](../skills/web-style-system/references/phase-one-source-and-visual.md) · [Phase templates](../skills/web-style-system/templates)

## Verify a page after editing

**Start here** · [Set up Verify and check the trigger](../skills/web-style-system/references/verify-runtime.md) · [Run the fictional trial](../examples/verify-v2/README.md) · [Test evidence](../VALIDATION.md)

The [V3 dashboard](PAGE-VERIFICATION.md#open-the-v3-dashboard) shows the latest result, affected pages, missing checks, repeated problems and next actions. Open `.local/web-style-system/v2/dashboard.html` after an edit. Refresh an open tab to see a new result. [Explore ten fictional edits](../examples/verify-v3/README.md).
An edit without current rendered evidence stays open. Your visual approval remains separate.

The V2 verifier can check affected pages through a local watcher or supported project hooks. Suppose a shared table header switches from 16 px to 14 px. The assistant checks the pages that use it and shows the **Approved reference** beside **After this edit**. It includes **Before this edit** when a comparable capture is available and lists any pages or states it couldn't check.

Phase 1 saves a preference by default when the project allows instruction changes. This includes “Phase 1 only.” The assistant respects any saved choice to turn it off.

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
