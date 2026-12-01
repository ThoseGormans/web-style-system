# Web Style System requirements

Status: Shared Agent Skills workflow for Codex, Claude Code and other capable AI assistants, with a four-stage, illustrated documentation process. The examples use an independently fictional application; the owner's real application and design remain withheld while in development.

## Purpose

Define a website's brand/theme and component standards, audit every in-scope page against the selected version, implement explicitly accepted presentation changes, and document separately authorized release evidence. Support new pages that reuse the same approved style pack. The owner receives a readable illustrated PDF at every stage; the chosen assistant receives a prompt and structured records for the next stage.

The default format review changes only an explicit typography/text/control-color allowlist. Broader component alignment may include named approved table, card, header/footer, symmetry, spacing/alignment and responsive rules. Proposed geometry remains a recommendation until accepted. Workflow redesign is outside scope: preserve exact copy, icons/assets, meaningful state semantics, routes, navigation destinations, action/task/field order, requirements, validation, permissions, business logic and data. Flag presentation proposals that would affect them.

## Delivery scope

| Capability | Required package behavior |
| --- | --- |
| Assistant discovery and mode routing | One self-contained skill with Codex/Claude Code loading instructions and a manual loading path; define/audit/implement/authorized-release routing and supporting audit, propose, build, align and verify modes |
| Human instructions | Illustrated README and `docs/` process guides, fictional examples, approval responsibilities and troubleshooting |
| Site inspection | Agent-operated through permitted browser/repository tools; explicit coverage records |
| Structured records | Versioned inventory and validation helper |
| Reports | Stage-specific human PDFs, Markdown/HTML and next-assistant prompts, with machine-readable records where supported |
| Visual demonstration | Independently fictional local HTML pages, annotated brand/style examples, before/after comparisons and downloadable sample PDFs |
| Consistency | Named typography, color/theme, button/link, table/chart/form/card, shared frame and responsive/symmetry rules with exact usage and exceptions |
| Implementation | Guided presentation changes after decision/scope approval, shared-consumer impact and real local verification |
| Release | Separately authorized delivery evidence; examples explicitly simulated, never automatic hosting or invented production checks |
| Installation | Shared generic installer with Codex and Claude Code entry points, explicit destination and no overwrites or project-instruction edits; no application installation during publication |

The package must not claim that initialized data is a completed audit, a fictional sample is an owner's approved private branding, a generated preview verifies the real application, or an automated check substitutes for owner acceptance. Publication does not install the skill into another environment or release any application.

## Four-stage outputs

| Stage | Human owner | Assistant and records |
| --- | --- | --- |
| 1. Define the visual standard | `STYLE-STANDARD.pdf` with brand/color usage, typography/CSS callouts, table/frame/component variants and annotated page examples | Shared stylesheet/tokens, version/decisions, Markdown/HTML, `AI-AUDIT-PROMPT.md` |
| 2. Audit every in-scope page | `PAGE-AUDIT.pdf` with page/role/state dispositions, expected-versus-current objects, priorities and coverage gaps | `page-audit.json`, `AFFECTED-PAGES.md`/HTML, `AI-HANDOFF.md` |
| 3. Implement and verify locally | `IMPLEMENTATION-REVIEW.pdf` with actual matched before/after pages, applied findings, tests, fit and open decisions | Implementation plan, finding-status ledger, local evidence, `AI-RELEASE-PROMPT.md` |
| 4. Report authorized release | `RELEASE-HANDOFF.pdf` with actual delivery identity/checks, destination, exclusions, known issues and acceptance | Release identity/check record and `AI-CONTINUATION-PROMPT.md` |

Each stage completes only its requested operation. A next-stage prompt does not execute or authorize that operation. Every PDF embeds media/fonts for offline use, uses readable normal paper sizes, and must be rendered and visually inspected. Paper size is independent of browser viewport. A fictional release sample says **Simulated - not deployed** and invents no deployment ID, source version or production result.

Existing `CODEX-*` handoff names remain accepted aliases. The page-audit helper writes both `AI-HANDOFF.md` and its identical `CODEX-HANDOFF.md` alias. Historical example PDFs and Codex-named prompts remain usable without renaming their decision or evidence ledgers.

## Audit requirements

1. Identify allowed origins/paths, finite page/template/record scope, roles, reference version and required viewport/theme/state coverage before browsing. Reconcile source/router, navigation and rendered discovery for an every-page request; do not silently retain a prior page cap or DOM sampler limit.
2. Use a real rendered browser for claims about computed styles, interactions, motion, or actual visual presentation. Mark unavailable inspection as unknown.
3. Use representative reconnaissance to define the style in Stage 1; Stage 2 accounts for every declared in-scope page family, consumer, role, state and scroll range. Inspect titles/headings, semantic color usage, navigation/actions, table variants, charts, forms, cards, media, feedback, headers/footers, named symmetry groups and accessibility-relevant appearance.
4. Separate sessions or contexts by role. Follow the project's approved authentication process. Never put credentials or session material into reports.
5. Navigate conservatively. Do not submit application forms or trigger business actions. A danger-word list alone is not proof of read-only behavior.
6. Record observed variants, purpose, location, state, evidence, and gaps. Distinguish a cosmetic variant from a valid purpose/state difference.
7. Sanitize all captured fields, not only screenshots. Avoid raw form values and private text/HTML by default.
8. Report claims only within recorded coverage. Missing pages and states remain unverified.
9. Compare intended equal edges/heights, gutters, padding, alignment, dimensions and responsive rules within named groups and tolerances. Intentional variants are not drift. Correct font size does not pass clipped text, split words, overlap, hidden focus or obstructed controls.
10. Distinguish unresolved field meaning from a failed read. Preserve known counts, withheld uncertainty and genuine retry/post-save refresh recovery; never change data rules or hide real errors for visual uniformity.

## Design and approval requirements

1. Use supplied approved branding when available. Otherwise clearly label a proposed direction derived from observed branding.
2. Consider coverage, accessibility, existing design values, real components, and brand fit when recommending a standard. Frequency alone does not make a style correct.
3. Record observed, proposed, and approved material separately. Give each decision a stable identifier, rationale, and evidence.
4. Record explicit approvals and deferrals, including who and when. Do not manufacture approval from a renderer or successful validation.
5. Provide component rules and state behavior plus representative page composition. Refer to the framework's real components.
   Define site-chosen H1/H2/H3/body roles. Ordinary body/table/chart/form/help/status/navigation/button labels share one body-size token unless the owner accepts a named exception. Table density, semantic emphasis and geometry are separate from font size. Record approved standard/report/compact table variants and shared header/footer consumers rather than per-page style forks.
6. Preserve the site's existing workflow and action order in any full-page demonstration.
7. Render proposed styles locally for review. Apply only authorized approved decisions to application source.

## Verification requirements

1. Capture a local baseline before implementing changes and preserve preexisting work.
2. Run the build and relevant checks appropriate to the target project. Record failures, skipped checks, and preexisting failures distinctly.
3. Compare the supplied reference, or latest approved reference, with the actual rendered implementation at comparable viewport, state, and scroll conditions.
4. Inspect typography, sizes, spacing, colors, imagery, selected states, and relevant interactions; inspect motion in transition and settled states.
5. Fix observable mismatches, recapture, and compare before reporting the visual work complete.
6. Show clearly labeled reference and implementation views together. Record legitimate dynamic-data or rendering differences. Never claim a match if either view is unavailable.
7. Leave final visual and usability acceptance to the project owner or designated approver. Report accessibility findings and untested checks without asserting full conformance from automation alone.

## Repository and release requirements

Project instructions govern branches, commits, pushes, PRs, and deployment. The skill does not grant those permissions or automatically create branches. Obtain explicit owner approval before creating any new branch; David's approval is required for his repositories. Preserve existing instructions when adding AI style guidance.

Read each target project's actual branch, authentication, check-in and release rules instead of shipping its private operational instructions in the reusable skill. A Git-only push does not authorize hosting. Verify an authorized release's remote source and intended deployment identity agree; basic availability is not version proof. No extra hosted verification deployment, environment migration or permission change is implied.

Repository visibility changes require explicit owner authorization. Reusable documentation and fictional examples do not authorize publishing a real application's design. Review the complete publication surface and source history before a public release; do not silently rewrite history or treat a clean current tree as clearance for older commits. Contributions follow `CONTRIBUTING.md`; vulnerabilities use the private reporting process in `SECURITY.md`.

## Deferred capabilities

The package does not claim an unattended whole-site crawler, arbitrary automated login, persistent browser sessions, automatic DOM migration, automatic dead-CSS removal, a universal style linter across frameworks, automatic code alignment/deployment, universal AI-client execution or benchmarked coverage of 500 pages in 30 minutes. Existing Node record/report helpers and optional Python PDF helpers have specific documented contracts; they do not browse, establish approval or prove a rendered match. Stage 3/4 PDF composition uses available document tooling rather than a claimed automatic release engine.

Claude Code's documented skill format and invocation are supported by the shared package and installer. Local package/helper checks do not establish a live Claude Code audit. Other clients must load the complete skill and have the permitted capabilities required by the requested stage; a text-only assistant can review supplied evidence but cannot verify live rendering or create a real PDF without corresponding tools. No client adapter may override the target project's authorization rules. See the [compatibility guide](docs/AI-COMPATIBILITY.md) and [current validation](VALIDATION.md).
