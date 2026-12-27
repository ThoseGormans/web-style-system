# Use Web Style System with your AI assistant

[Repository home](../README.md) · [Beginner guide](BEGINNERS-GUIDE.md) · [Process guide](README.md) · [Validation](../VALIDATION.md)

Use `main` for new installs and updates. Codex, Claude Code and other assistants use the same skill files. Where you install them and how you start a review depend on your assistant. For a full visual review, you’ll need a browser that can open your site and a way to render the reports. [Installation options](INSTALLATION.md)

The examples below stop after the proposal. You can also [start a guided review](BEGINNERS-GUIDE.md#start-the-guided-review) or [verify an edited page](PAGE-VERIFICATION.md). Older requests such as “Stage 1 only” still work.

## Choose a loading method

For a new project, start with the [project installer](INSTALLATION.md). The options below also cover personal copies, custom folders and assistants with their own installers. To replace an existing project copy, follow the [upgrade steps](INSTALLATION.md#update-a-project-copy).

| Assistant | Where to install | How to start | What to check |
| --- | --- | --- | --- |
| Codex | Use `install-codex.mjs` with the full path to a Codex skill folder. | `Use $web-style-system for Phase 1 only.` | See the validation record for the Codex checks we ran. |
| Claude Code | Use `install-claude.mjs` with `.claude/skills/web-style-system` in your project or `~/.claude/skills/web-style-system` for a personal install. | `/web-style-system Phase 1 only.` | Confirm that the skill appears in your local session. |
| Cursor | The Skills CLI uses `.agents/skills/` in the project for `--agent cursor`. | Ask the agent to use `web-style-system` for Phase 1 only. | Check that Cursor finds the skill and can use the browser and document tools. |
| GitHub Copilot | The Skills CLI uses `.agents/skills/` in the project for `--agent github-copilot`. | Ask the coding agent to use `web-style-system` for Phase 1 only. | Copilot CLI supports shared skill folders. For an IDE or cloud session, check which folders it reads. [Copilot CLI guide](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |
| Gemini CLI | The Skills CLI uses `.agents/skills/` in the project for `--agent gemini-cli`. | Run `/skills list`, then ask to use `web-style-system` for Phase 1 only. | Gemini CLI recognizes this shared folder. The Gemini web app has a separate setup. [Gemini CLI guide](https://geminicli.com/docs/cli/skills/) |
| Another assistant with a skill loader | Use `install-skill.mjs` to copy the folder to a location the assistant supports. | Use the assistant’s skill command. | Confirm that the assistant finds the skill and has the tools for your task. |
| An assistant without a skill loader | Give it access to `SKILL.md`, the references, templates and helpers. | Use the prompt below. | Check which tools it has permission to use for browsing, editing files and making PDFs. |

Claude Code supports personal and project skills in local sessions. You invoke them with `/skill-name`. Claude.ai, Cowork and cloud sessions have their own setup requirements. We haven’t tested those options. [Claude Code skills guide](https://code.claude.com/docs/en/skills)

## Install without replacing an existing skill

You’ll need Node.js 22+ for the bundled installers. From the root of your Web Style System checkout on `main`, choose the command for your assistant and replace the example destination with a full path.

```sh
# Codex
node skills/web-style-system/scripts/install-codex.mjs --dest /YOUR/CODEX/SKILLS/web-style-system --dry-run

# Claude Code, project install
node skills/web-style-system/scripts/install-claude.mjs --dest /YOUR/PROJECT/.claude/skills/web-style-system --dry-run

# Any deliberately selected skill directory
node skills/web-style-system/scripts/install-skill.mjs --dest /YOUR/ASSISTANT/SKILLS/web-style-system --dry-run
```

The destination must end in `web-style-system`. The installer stops if the folder already exists. Review the dry run, then repeat the command without `--dry-run`. Keep any previous copy until you’ve compared the versions and decided how to update.

A personal Claude Code installation can serve multiple projects. Expand `~/.claude/skills/web-style-system` to a full path such as `C:/Users/YOUR-NAME/.claude/skills/web-style-system` on Windows or `/Users/YOUR-NAME/.claude/skills/web-style-system` on macOS. Replace `YOUR-NAME` with your username. The Node installer takes `~` literally.

The installers copy the skill files. `SKILL.md` and its references define the shared workflow. `agents/openai.yaml` controls how Codex displays the skill. Installation leaves your model, access permissions, connectors, hosting and application files alone. The assistant checks `AGENTS.md` or `CLAUDE.md` for the Verify setting when you start Phase 1.

If the skill doesn’t appear, open a fresh session. In Claude Code, check that `web-style-system` is listed before you invoke `/web-style-system`. If your administrator restricts local skills, follow the approved setup process.

## Install through the Skills CLI

For your first install, use the bundled installer above. If you already use Skills CLI 1.9.1, you'll need Node.js 22.20+ and `main` as the skill source. The `ThoseGormans/web-style-system@v0.3.1` commands in the [installation history](INSTALLATION.md#earlier-installation-tests) are a record of tests on an earlier release. [CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

Run the CLI from your project. Use `--agent` to choose the assistant and `--copy` to make an independent copy. Check the destination before you confirm. The CLI can replace a skill with the same name. If you already have a copy, review the differences first or use the bundled installers with `--dry-run`.

The CLI installs to the current project by default. Several assistants may share that folder. Use `--global` for a personal installation. You’ll still need the assistant and any browser, terminal or PDF tools your review calls for. [Supported agents and paths](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) · [CLI usage metrics and opt-out](https://www.skills.sh/docs/cli)

## Assistants without a skill loader

Give the assistant access to the complete [`skills/web-style-system`](../skills/web-style-system) folder in the workspace or through an approved attachment method. `SKILL.md` refers to other files the assistant will need.

Replace the folder path and website URL in this request.

```text
Read <full skill folder>/SKILL.md and the supporting references it selects.
Use Web Style System for Phase 1 only on <authorized website URL>.
First read this project's instructions and report which permitted tools you
have for files, browser inspection, local commands and PDF rendering.
Follow the shared workflow using your own available tools. Do not assume
Codex-specific or Claude-specific APIs exist, install tools or gain access.
Preserve content, icons, meaningful fills, data and workflows. Keep this
initial review read-only and distinguish observed, proposed and approved styles.
Show the interactive design guide and an offline PDF with matching current
and proposed pages. Offer one approval or specific adjustments. Keep the CSS,
versioned decisions and AI-AUDIT-PROMPT.md. Record anything your tools cannot
inspect or produce. Never invent an observation or PDF link.
Stop after Phase 1 for owner review.
```

Without browser access, the assistant can draft a standard from supplied material. It should label the work **source/evidence review** and mark the live pages unverified. If it can’t generate or inspect a PDF, ask it to record the missing step for someone with the right tools. Changing an HTML file’s extension to `.pdf` won’t produce a PDF.

<a id="check-capabilities-before-each-stage"></a>

## Check capabilities before each phase

| Task | What the assistant needs | If it’s missing |
| --- | --- | --- |
| Load the workflow | Access to the skill and the files for this phase. | Ask for the missing files through an approved channel. |
| Inspect pages | Browser access with the right account, role, viewport, page state and scroll position. Exact CSS measurements also require access to computed styles. | List the pages and checks that were blocked. A screenshot alone can’t identify the CSS rules in use. |
| Run helpers | Node.js 22+ for the bundled scripts. The optional PDF tools require Python and the dependencies listed for each renderer. | Use another permitted document tool or report the missing output. Helpers can’t browse the site or grant approval. |
| Verify visuals | Comparable captures of the reference and the rendered page. Each final PDF page must also be rendered and inspected. | Mark the comparison or PDF inspection as pending. |
| Apply fixes | Permission to edit the project locally and run the relevant checks. | Record what remains to be done in the handoff. |
| Release | Separate authorization and a way to verify the delivered version. | Keep the changes queued. |

Follow the project’s sign-in process in each assistant. Keep passwords, cookies and session data out of handoffs. [Access and sign-in options](BEGINNERS-GUIDE.md#1-prepare-your-project-and-access)

## Continue with a different assistant

These filenames describe earlier four-phase reviews. For V12, continue from the saved review. The release file stays a draft while the independent visual check is pending. Changing assistants keeps that requirement in place. [V12 assistant compatibility](../skills/web-style-system/references/assistant-compatibility.md)

In a guided run, the assistant uses the handoff after you approve the transition. If you switch assistants, point the new one to the handoff for the phase you just finished. It can read either filename.

| Completed phase | Handoff for the next phase | Accepted earlier name |
| --- | --- | --- |
| 1 · Define | `AI-AUDIT-PROMPT.md` | `CODEX-AUDIT-PROMPT.md` |
| 2 · Audit | `AI-HANDOFF.md` | `CODEX-HANDOFF.md` |
| 3 · Implement | `AI-RELEASE-PROMPT.md` | `CODEX-RELEASE-PROMPT.md` |
| 4 · Release | `AI-CONTINUATION-PROMPT.md` | `CODEX-CONTINUATION-PROMPT.md` |

The page-audit helper writes the same handoff to `AI-HANDOFF.md` and `CODEX-HANDOFF.md`. Any assistant that can read the files can use the earlier Codex examples and reviewed PDFs. Keep one decision record across assistants. On resume, confirm the current phase, last decision and next allowed action.

Pass on the selected style version, rule decisions, finding IDs, paths to source and evidence, coverage gaps, test results, and branch and release instructions. The next assistant checks its access and tools and continues only within the recorded approvals. A draft handoff grants no permission to proceed.

## What is and is not verified

On December 1, 2026, we tested Skills CLI 1.9.1 with `ThoseGormans/web-style-system@v0.3.1` in fresh project folders for `codex`, `claude-code`, `cursor`, `github-copilot` and `gemini-cli`. We used `--copy` and disabled telemetry. All five installations passed.

In each installation, all 35 files, including the supporting resources and license, matched commit `8b531e20823e6f1f222ddbe5e6b5742e0fffbf0f` byte for byte. The installed validator accepted the reviewed demo, and the report helper displayed its help. Existing global installations and the global Skills lock were unchanged. [Detailed test results](../VALIDATION.md)

These tests ran without launching an assistant or model. Check the validation record for any tests of skill discovery or a full audit inside a particular client. Web Style System itself requires no particular model, model switch or subscription. What the assistant can verify depends on the tools and evidence available in your session.
