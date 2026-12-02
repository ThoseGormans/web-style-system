# Verify a page after editing

Use this focused check while building or reworking a page, after the owner has approved Step 1's style pack. It compares the updated page with that exact standard. You do not need a completed Stage 2 website audit to use it, and it does not replace that audit's wider coverage.

## The short request

In Codex, paste:

```text
$web-style-system verify
```

The assistant should use the current task's page and the project's recorded approval. If those cannot be identified reliably, it should ask for the missing page or approved style record before making a conformance claim.

In Claude Code, use `/web-style-system verify …` with the same request. For another assistant, [load the complete skill](AI-COMPATIBILITY.md#assistants-without-a-skill-loader), then request its verify mode. This is natural-language routing within the existing skill; there is no `verify` terminal command or additional subskill to install. An existing installation needs the updated skill files before it has this guidance; preserve its previous version when updating.

## A request with explicit inputs

Replace the bracketed values with your actual project paths and URLs:

```text
$web-style-system verify [local URL/route] after my latest changes.

Use the approved Step 1 style pack at [path], version [version],
with approval decisions [path or IDs] and reference [path].
Read the project's current instructions and actual shared components.
Inspect [desktop/mobile viewports] and [relevant safe states], including
the page's full scroll range and any relevant dialogs or late-loaded text.

Keep this review read-only. Compare approved reference and actual output
at matching viewport, theme, state and scroll positions. Check typography,
colors, button roles, recognizable links, tables, forms and all applicable
approved components. Preserve copy, icons, meaningful fills, data and workflows.

Create PAGE-VERIFICATION.md, PAGE-VERIFICATION.pdf, page-verification.json
and comparison evidence in a fresh run folder following project privacy rules.
If fixes are needed, include AI-FIX-PROMPT.md with exact rule/object mappings.
Report matches, required adjustments, inaccessible states and missing rules.
Do not edit application source, commit, push or deploy.
```

Use the existing project access process or a browser sign-in handoff. Keep passwords and session material out of prompts and reports. Raw evidence belongs in ignored working storage; only reviewed, sanitized documents belong in the project's documentation folder.

## What the check means

The assistant uses permitted browser tools to inspect the real rendered page and computed styles, including text leaves rather than only their containers. Source inspection supports those observations; it cannot prove a rendered match by itself. This mode is agent-operated, not an autonomous authenticated crawler.

| The report records | What to look for |
| --- | --- |
| Standard and approval | The exact style version, stylesheet/component bindings, accepted rules and named exceptions. |
| Each object and role | Page title versus H2/H3/body, primary versus secondary action, table variant, link or another defined component. |
| Observed and expected | Actual font, size, weight, color, token/class or applicable component properties beside the approved values. |
| Disposition | A match, an adjustment needed, or an unverified/blocked area with its reason and evidence. |
| Visual comparison | Approved reference and actual page together under comparable conditions, with object callouts where helpful. |
| Tables and pagination | Header-to-paginator comparison, per-variant visual differences, available page sizes and safe navigation results under the same filter and sort. |
| Dates and money | Known fixture values, effective locale, time zone and currency, displayed results and evidence for UTC persistence. An invoice due date keeps its calendar day. |
| Interaction evidence | Keyboard focus, validation feedback and recovery. Cite current local test results for effects such as duplicate saves. Record missing evidence as Unverified. |
| Coverage and impact | Viewports, states, scroll range, shared components/consumers affected and checks that were not performed. |

For example, a Cancel button is an enabled secondary action. It should be compared with the approved secondary-button rule, not required to look like the primary Save button. A correct font size also does not excuse clipped text. Brand conformance, readable fit, accessibility and owner acceptance remain separate findings.

An invoice list and invoice detail can both display a correctly styled amount while one uses the wrong currency. Include the expected currency from the test record and the displayed amount from both views. For a read-only page check, use existing authorized evidence for saved values and run new submissions only during a separately authorized local build with disposable data. [Owner guide](../skills/web-style-system/references/component-standard.md)

The PDF is the human review copy; Markdown and JSON retain the detailed results for the next assistant task. `AI-FIX-PROMPT.md` describes the remaining corrections but grants no permission to apply them. A missing approved rule is a decision to resolve, not permission to invent a new style. Without approved reference material or actual rendering, the report states the limit and does not claim a visual match.

## Review, correct and check again

1. Open the PDF and inspect the labeled reference/current comparisons. Review adjustments and coverage gaps rather than treating a passing build as visual acceptance.
2. If you want corrections, authorize their exact scope. For example: “Use `$web-style-system verify and fix` for the reported heading/body font and button-color mismatches on this page, using approved rules [actual IDs]. Preserve layout, copy, icons and workflows. Keep other recommendations pending. Test locally and rerun verification.”
3. Review the refreshed captures and results from the updated local page. Previous evidence is not proof that the latest edit passed. Shared-style changes require checking their affected consumers or explicitly recording the coverage gap.

Keep each run identifiable so the result is bound to the source state actually inspected. The owner retains final visual and usability acceptance. This check never grants branch creation, commit, push, Actions or deployment permission; those follow the project's separate authorization rules.

For execution details, read the skill's [verification procedure](../skills/web-style-system/references/verify.md) and [page-verification prompt template](../skills/web-style-system/templates/VERIFY-PAGE.md). To inspect the wider application instead, continue with [Stage 2](process/02-audit.md).
