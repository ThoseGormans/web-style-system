# Assistant compatibility and portable handoffs

Use one shared skill, stylesheet, approval record and evidence ledger across assistants. Compatibility means the assistant can load these instructions and use permitted tools; it does not guarantee that every AI product can browse a private application, run helpers or verify a PDF.

## Load the complete skill

| Environment | How to start |
| --- | --- |
| Codex | Install the complete skill folder in the selected Codex skills location, then invoke `$web-style-system`. `agents/openai.yaml` is Codex-specific UI metadata, not a required runtime dependency. |
| Claude Code | Install the same folder as `.claude/skills/web-style-system` in the project or `~/.claude/skills/web-style-system` for personal use, then invoke `/web-style-system`. Keep its referenced resources beside `SKILL.md`. |
| Other Agent Skills clients | Use the client's documented skill location and invocation. Check that it can resolve this skill's supporting files and execute permitted helpers; do not assume another client's command syntax. |
| Assistants without native skills | Ask the assistant to read the complete `SKILL.md` at its actual accessible path, then the references/templates needed for the selected stage. Keep the rest of the folder available. A pasted short prompt alone is not the full skill. |

The folder uses the [Agent Skills format](https://agentskills.io/specification). Claude Code documents native folder loading, slash invocation and supporting resources in its [skills guide](https://code.claude.com/docs/en/skills). These format and loading conventions do not establish an end-to-end run in every client.

For a complete process, ask the assistant to load the [guided workflow](guided.md) and the current checkpoint. The assistant opens each internal handoff after the corresponding combined approval. On a client switch, recover decisions and authorization from the checkpoint and verify the linked local artifacts. For manual loading of one stage, fill the paths and stage before sending:

```text
Read <ACTUAL_SKILL_FOLDER>/SKILL.md and its assistant-compatibility reference.
Use Web Style System for Stage <1_2_3_OR_4> in <PROJECT_PATH>.
Load the relevant references and stage template from that folder.
Read this project's current instructions and record available tools first.
Use <SELECTED_STYLE_AND_APPROVAL_PATHS> when this stage requires them.
Preserve the defined scope and workflows. Complete only this stage.
Report unavailable capabilities and unverified results honestly.
```

In a chat-only client, provide the needed files or sanitized material through an approved attachment mechanism. Do not assume repository, browser or helper access. Supplying private material to a different provider needs the user's authorization; switching assistants is not permission to upload an application, captures or credentials.

## Check capabilities before the stage

Record the actual assistant/client and available version, loaded skill path/version, requested stage, project instructions, selected style version, approval scope and relevant tool limits. Use available context; ask only for missing access or decisions that affect the current stage.

| Capability | What it enables | If unavailable |
| --- | --- | --- |
| Read project and skill files | Current instructions, shared components, rules, templates and source bindings | Request the needed approved material; do not claim to have read inaccessible files. |
| Permitted rendered-browser inspection and capture | Computed styles, actual layout, states, scroll coverage and reference comparison | Source or supplied-image review can continue within its limits. Rendered checks, inaccessible pages and interactions stay unverified. |
| Approved authentication or supported user sign-in handoff | Inspection of permitted authenticated roles/states | Follow the environment's real sign-in process or request user assistance. Never invent an API, extract sessions or store passwords in artifacts. |
| Local command execution | The bundled Node.js 22+ record/report helpers and the project's local checks | Prepare a precise handoff with commands and inputs. Do not claim helpers or checks ran. |
| PDF creation plus PDF rendering/inspection | The required illustrated, offline owner document and all-page quality review | Use another already-permitted document tool if suitable. Otherwise provide the editable report and name the missing PDF/inspection step; the stage's PDF gate remains unfinished. |
| Source editing and local application runtime | Authorized Phase 3 implementation and verification | Finish independent planning/evidence work; do not report changes implemented or verified. |
| Authorized delivery tools | Separately authorized Phase 4 release and identity checks | Produce a truthful preparation/blocked report. Never call it deployed. |

Use whichever browser, document and delegation tools the active environment permits. The skill provides no model API, account, browser connector or tool permission. Do not install a plugin, weaken a sandbox, expand access or change models merely to make a capability available. A single assistant can perform role passes; it must not claim those passes were independent agents.

## Handoff filenames and continuity

New runs use assistant-neutral filenames:

| Stage completed | Prompt for the next task | Legacy equivalent accepted |
| --- | --- | --- |
| 1 · Define | `AI-AUDIT-PROMPT.md` | `CODEX-AUDIT-PROMPT.md` |
| 2 · Audit | `AI-HANDOFF.md` | `CODEX-HANDOFF.md` |
| 3 · Implement | `AI-RELEASE-PROMPT.md` | `CODEX-RELEASE-PROMPT.md` |
| 4 · Release | `AI-CONTINUATION-PROMPT.md` only for requested follow-up work | `CODEX-CONTINUATION-PROMPT.md` |

Existing `CODEX-*` artifacts remain usable. Do not rewrite historical PDFs or break their links simply to rename a handoff. The page-audit renderer writes both `AI-HANDOFF.md` and a byte-identical `CODEX-HANDOFF.md` compatibility copy; its existing CLI remains valid. If a project keeps another pair of aliases, generate them from one authoritative prompt and keep them identical.

Bind the handoff to the actual project/branch and source baseline, selected style version and CSS, rule/finding/decision IDs, approval provenance, affected consumers, evidence paths and capture conditions, actual checks, gaps, output paths and requested next stage. Record the destination assistant and its known tool limits when relevant. Use the destination's invocation or explicit file loading in the prompt; a legacy filename is not a requirement to use Codex.

The receiving assistant reads the current project instructions and linked records before acting. Carry recorded decisions forward without broadening their scope. A prior assistant's proposed rule, passing test, generated prompt or claimed completion is not owner approval or permission to edit, create a branch, push or deploy. Verify the evidence needed for the current action and keep source-only, rendered, proposed, approved and verified material distinct.
