# Use Web Style System with your AI assistant

[Repository home](../README.md) · [Beginner guide](BEGINNERS-GUIDE.md) · [Process guide](README.md) · [Validation](../VALIDATION.md)

Web Style System has one shared workflow and one installable folder. The [README installation table](../README.md#install-for-your-ai-assistant) provides pinned Skills CLI commands for Codex, Claude Code, Cursor, GitHub Copilot and Gemini CLI. Assistants can also load the same instructions manually if they can access the files. The model name does not determine whether an audit is complete; the tools, evidence and recorded coverage do.

## Choose a loading method

| Assistant | How to load it | How to start | Support boundary |
| --- | --- | --- | --- |
| Codex | Copy the full folder to a deliberately selected Codex skills location with `install-codex.mjs`. | `Use $web-style-system for Stage 1 only.` | Existing Codex workflow; see the validation record for checks actually run. |
| Claude Code | Copy the same folder to the project's `.claude/skills/web-style-system` or your personal `~/.claude/skills/web-style-system` with `install-claude.mjs`. | `/web-style-system Stage 1 only.` | Native folder and invocation follow Claude Code's documentation. Package/install checks do not establish a live Claude Code audit. |
| Cursor | Use the README's `--agent cursor` command; the current Skills CLI uses the shared project `.agents/skills/` directory. | Ask the agent to use `web-style-system` for Stage 1 only. | Confirm discovery and permitted browser/document tools in the installed client. No live Cursor audit is claimed. |
| GitHub Copilot | Use the README's `--agent github-copilot` command; the current Skills CLI uses the shared project `.agents/skills/` directory. | Ask the coding agent to use `web-style-system` for Stage 1 only. | [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) supports shared project skill folders. IDE/cloud availability must be checked for the specific Copilot surface. |
| Gemini CLI | Use the README's `--agent gemini-cli` command; the current Skills CLI uses the shared project `.agents/skills/` directory. | Confirm `/skills list`, then ask to use `web-style-system` for Stage 1 only. | [Gemini CLI](https://geminicli.com/docs/cli/skills/) recognizes the shared project alias. This does not configure the Gemini web app. |
| Another assistant with a skill loader | Use its documented skill directory and `install-skill.mjs`, preserving the full folder. | Use that client's invocation syntax. | Discovery and runtime tools must be checked in that client; the package does not configure them. |
| An assistant without a skill loader | Give it access to `SKILL.md`, references, templates and required helpers, then use the loading prompt below. | Ask it to read the shared skill before the requested stage. | Manual instruction loading; browser inspection, code changes and PDF generation require corresponding permitted tools. |

Claude Code's [official skills guide](https://code.claude.com/docs/en/skills) documents personal and project locations and `/skill-name` invocation. These instructions cover **local Claude Code sessions**. A local personal install does not by itself configure Claude.ai, Cowork or a cloud session; follow that product's current loading instructions separately. This release does not claim those distribution paths were tested.

## Install through the Skills CLI

The README commands use the published **Skills CLI 1.9.1**, whose npm package requires **Node.js 22.20+**. The bundled Node helpers require Node.js 22+. The source `ThoseGormans/web-style-system@v0.3.1` selects the reviewed release rather than following `main`; `--agent` selects the client and `--copy` preserves a complete independent folder. Project scope is the default. [CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

Choose one agent, run the command in the intended project and review the destination before confirming. The CLI may replace an existing same-name skill. For preservation guarantees, use the bundled `--dry-run` and refusing installers below. Do not use a non-interactive install or update over an existing skill without reviewing its differences. Installing multiple clients into the shared project directory can make the same skill visible to more than one assistant.

The [official agent list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) describes other targets and personal paths. A personal installation is a separate choice using the CLI's `--global` flag; the README examples deliberately use project scope. Installing files neither installs the AI client nor provides its required browser, terminal or PDF tools. The CLI's [telemetry documentation](https://www.skills.sh/docs/cli#telemetry) describes its discovery metrics and opt-out.

## Install without replacing an existing skill

From the Web Style System checkout, select the wrapper for your client and an explicit destination:

```sh
# Codex
node skills/web-style-system/scripts/install-codex.mjs --dest /YOUR/CODEX/SKILLS/web-style-system --dry-run

# Claude Code, project install
node skills/web-style-system/scripts/install-claude.mjs --dest /YOUR/PROJECT/.claude/skills/web-style-system --dry-run

# Any deliberately selected skill directory
node skills/web-style-system/scripts/install-skill.mjs --dest /YOUR/ASSISTANT/SKILLS/web-style-system --dry-run
```

Replace the placeholders with real paths. After reviewing the dry run, repeat your chosen command without `--dry-run`. The destination must end in `web-style-system` and must not already exist. Keep an existing installation until you have reviewed the differences and chosen an update plan; these installers do not overwrite it.

For a **personal Claude Code install**, use the full path corresponding to `~/.claude/skills/web-style-system`, such as `C:/Users/YOUR-NAME/.claude/skills/web-style-system` on Windows or `/Users/YOUR-NAME/.claude/skills/web-style-system` on macOS. Replace `YOUR-NAME`; do not pass a literal `~` to the Node installer and assume it expands your home directory. Project installs are scoped to that repository; personal installs can be available across projects.

The commands copy instructions and resources only. They do not replace `AGENTS.md` or `CLAUDE.md`, change a model, install browser connectors, grant access, configure hosting or edit application source. `agents/openai.yaml` is Codex display metadata; the shared workflow remains in `SKILL.md` and its references.

Open a new session if a newly installed skill is not listed. In Claude Code, confirm that the expected `web-style-system` skill is available before using `/web-style-system`. If an administrator or client setting prevents local skills from loading, use the environment's approved process; do not bypass that restriction.

## Assistants without a skill loader

Keep the full [`skills/web-style-system`](../skills/web-style-system) folder accessible in the current workspace, or supply its files through the assistant's approved attachment mechanism. Do not paste only the frontmatter or omit the references needed for the requested stage. A single copy of `SKILL.md` is not the complete package.

Replace the path and site URL before using this prompt:

```text
Read <full skill folder>/SKILL.md and the supporting references it selects.
Use Web Style System for Stage 1 only on <authorized website URL>.
First read this project's instructions and report which permitted tools you
have for files, browser inspection, local commands and PDF rendering.
Follow the shared workflow using your own available tools. Do not assume
Codex-specific or Claude-specific APIs exist, install tools or gain access.
Preserve content, icons, meaningful fills, data and workflows. Keep this
initial review read-only and distinguish observed, proposed and approved styles.
Produce the Stage 1 style documents, illustrated offline PDF, readable CSS,
versioned decisions and AI-AUDIT-PROMPT.md. Record anything your tools cannot
inspect or produce; do not substitute an invented observation or PDF link.
Stop after Stage 1 for owner review.
```

If the assistant can read documents but cannot browse, it can help review supplied evidence and draft a standard. It must label that work **source/evidence review**, leave live rendering unverified and avoid calling it a completed browser audit. If it cannot create or render a PDF, it should report that missing output and provide a handoff to a capable environment. Renaming an HTML file to `.pdf` is not PDF generation.

## Check capabilities before each stage

| Work | Needed capability | If unavailable |
| --- | --- | --- |
| Load the workflow | Read the shared skill and stage-specific resources. | Request the missing authorized resources; do not invent their contents. |
| Inspect live pages | A permitted browser with the required account/role, viewport, state and scroll access; computed-style inspection for measured CSS claims. | Record the blocked pages/checks and evidence limits. A screenshot alone does not reveal exact CSS bindings. |
| Use package helpers | Node.js 22+; Python and the renderer's documented dependencies for optional PDF helpers. | Use another permitted document tool when appropriate, or record the missing output. Helpers do not browse or grant approvals. |
| Verify visual output | Actual rendered application/reference captures and completed PDF page rendering. | Keep visual/PDF verification pending; source inspection or file existence is insufficient. |
| Implement approved changes | Authorized repository access, local editing and relevant project checks. | Produce a precise handoff; do not claim a fix was applied. |
| Release | Separate project authorization and permitted delivery/version checks. | Keep the candidate queued. A skill invocation or passing test does not authorize publication. |

Use the active environment's permitted tools and authentication process. Do not move credentials, cookies or session material between assistants in a handoff. The [beginner guide](BEGINNERS-GUIDE.md#1-prepare-your-project-and-access) explains safe access choices.

## Continue with a different assistant

New runs use these assistant-neutral handoff names:

| Stage just completed | Next-stage handoff | Accepted earlier name |
| --- | --- | --- |
| 1 · Define | `AI-AUDIT-PROMPT.md` | `CODEX-AUDIT-PROMPT.md` |
| 2 · Audit | `AI-HANDOFF.md` | `CODEX-HANDOFF.md` |
| 3 · Implement | `AI-RELEASE-PROMPT.md` | `CODEX-RELEASE-PROMPT.md` |
| 4 · Release | `AI-CONTINUATION-PROMPT.md` | `CODEX-CONTINUATION-PROMPT.md` |

The page-audit helper also writes `CODEX-HANDOFF.md` as a compatibility alias for `AI-HANDOFF.md`. Existing Codex-named sample documents and reviewed PDFs are retained; their names do not restrict which assistant may read the underlying records. Do not create competing decision ledgers merely to change a filename.

Carry over the actual selected style version, rule decisions, finding IDs, source/evidence paths, coverage gaps, test results and current branch/release instructions. The next assistant must read those records and verify its own access and tools. It must not infer approval from the previous assistant's name or treat a draft handoff as permission to act.

## What is and is not verified

On December 1, 2026, actual project-local Skills CLI 1.9.1 installs of `ThoseGormans/web-style-system@v0.3.1` passed for `codex`, `claude-code`, `cursor`, `github-copilot` and `gemini-cli`, using `--copy` in fresh folders. All 35 delivered files, supporting resources and the license matched reviewed release commit `8b531e20823e6f1f222ddbe5e6b5742e0fffbf0f` byte for byte. The installed validator accepted the reviewed demo, and the installed report helper's help command worked. Relevant existing global installation directories and the global Skills lock were unchanged. Telemetry was disabled for these checks. No assistant application or model session was launched.

See [VALIDATION.md](../VALIDATION.md) for the exact package and behavioral checks. The portable instructions, installer wrappers and helper outputs can be checked locally without running another model. Those checks do **not** prove the skill has completed an audit inside every assistant.

Claude Code's native integration is documented against its official skill format. A live Claude Code end-to-end audit and other clients' discovery/runtime behavior remain separate trials unless the validation record explicitly reports them. No model subscription, model switch or particular model is required by the workflow itself; use a model and tool environment capable of the requested stage.
