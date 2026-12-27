# Web Style System requirements

[Owner workflow](#owner-outputs) · [V12 implementation progress](V12-PROGRESS.md) · [Shared skill instructions](skills/web-style-system/SKILL.md)

New V12 reviews use the [five-phase private dashboard](skills/web-style-system/references/owner-dashboard.md) and require [independent cross-validation](skills/web-style-system/references/independent-cross-validation.md) before release and protection. Earlier reviews keep their original four phases. Use the saved version in every assistant. Preserve decisions, evidence, permissions and opt-outs across recovery.

## How earlier requirements fit together

[V11.4](docs/V11-4-VALIDATION.md) uses the [same worksheet](docs/OBJECT-WORKSHEET.md) for all 4 phases.
Bind each original measurement to its page, state, object and style. Preserve approved versions and exceptions.
Check every recorded occurrence before selecting fixes. Require explicit approval for eligible changes.
Recheck all affected styles, button geometry and neighboring objects. Record new or incomplete measurements separately.
Show all open results. Count rechecks separately from edits.

[V11.3](docs/V11-3-VALIDATION.md) keeps 4 phases. Start or return to the same project and owner.
Review proposed sources and grouped conflicts before changing a rule. Preserve previous decisions, exceptions, opt-outs and approvals.
Verify the active package and back up recognized copies before updates. Stop on unexpected local changes.
Verify all affected consumers. Record missing measurements and recheck each authorized correction.
Require new automatic evidence after setup or restart. Show checks, coverage, corrections and restoration results separately.

[V11.2](skills/web-style-system/references/central-styles.md) requires 1 reviewed CSS entry per application.
Trace each approved definition to its consumers before editing.
Preserve original approvals, images and measurements for each affected condition.

Require the exact reviewed change and separate write permissions.
Check all affected pages again after each change. Restore the original files if checks detect unexpected differences.
Keep missing evidence visible in [Style Health](docs/V11-2-KPI.md). See [verification limits](docs/V11-2-VALIDATION.md).

[V6](docs/V6-CORRECTIONS.md) requires separate project, rule and file permission, an unambiguous measured source, original evidence and a fresh affected-scope review before retaining a patch. Failed reviews require safe recovery. Read-only verification remains available independently.

[V5 continuous design governance](docs/V5-GOVERNANCE.md) remains an explicit project choice within the saved workflow. Reuse scoped decisions after page edits, preserve raw results and keep developer corrections separate from owner choices. See the [disposable exercise](examples/verify-v5/README.md) and [verification record](VALIDATION.md).

For [declared action pairs](examples/verify-v4/README.md), Verify must
evaluate the settled group independently of either control. Report an
avoidable stack even when both labels fit. Honor intentional stacking,
RTL, measured space and focus clearance. Missing evidence cannot produce
a pass. Keep the approved reference, earlier render and edited page distinct.
Verify remains read-only. Preserve opt-outs and all owner decisions.

For [V4 verification](docs/V4-VERIFICATION.md), apply only the approved
image budgets and requested accessibility checks. Preserve differences
when evidence is missing elsewhere. Keep per-condition history, evidence
hashes, producer identity, measurement gaps and human decisions distinct.

Codex, Claude Code and other capable AI assistants share the same versioned workflow. The examples use a fictional application. The owner's real application and design remain private during development.

## Purpose

Define a website's brand/theme and component standards, audit every in-scope page against the selected version, implement explicitly accepted presentation changes, and document separately authorized release evidence. Support new pages that reuse the same approved style pack. Keep an illustrated report available for each phase. Present the short owner message and preserve the detailed records separately.

The default format review covers only selected typography, text colors and action control colors. Specify each action control, state and color property. A generic forms topic cannot authorize a panel fill.

Omit unrelated variables from new and revised stylesheets. Preserve approved files, hashes, decisions and exceptions.

Broader component alignment may include named approved table, card, header/footer, symmetry, spacing/alignment and responsive rules. Proposed geometry remains a recommendation until accepted. Workflow redesign is outside scope: preserve exact copy, icons/assets, meaningful state semantics, routes, navigation destinations, action/task/field order, requirements, validation, permissions, business logic and data. Flag presentation proposals that would affect them.

## Delivery scope

| Capability | Required package behavior |
| --- | --- |
| Assistant discovery and mode routing | One self-contained skill with Codex/Claude Code loading instructions and a manual loading path; define/audit/implement/authorized-release routing and supporting audit, propose, build, align and verify modes |
| Human instructions | Illustrated README and `docs/` process guides, fictional examples, approval responsibilities and troubleshooting |
| Site inspection | Agent-operated through permitted browser/repository tools; explicit coverage records |
| Structured records | Versioned inventory and validation helper |
| Reports | Present the Phase 1 guide and final results automatically at their respective handoffs. Keep technical records and detailed reports private unless requested. |
| Visual demonstration | Independently fictional local HTML pages, annotated brand/style examples, before/after comparisons and downloadable sample PDFs |
| Consistency | Named typography, color/theme, button/link, table/chart/form/card, shared frame and responsive/symmetry rules with exact usage and exceptions |
| Implementation | Guided presentation changes after decision/scope approval, shared-consumer impact and real local verification |
| Release | Separately authorized delivery evidence; examples explicitly simulated, never automatic hosting or invented production checks |
| Installation | Detect the project host or ask for a choice. Fresh installs refuse overwrites. An explicit upgrade backs up and verifies a recognized installation. Publishing never installs into another project. |

The package must not claim that initialized data is a completed audit, a fictional sample is an owner's approved private branding, a generated preview verifies the real application, or an automated check substitutes for owner acceptance. Publication does not install the skill into another environment or release any application.

<a id="four-stage-outputs"></a>

<a id="outputs-for-the-4-phases"></a>

## Owner outputs

| Phase | Human owner | Assistant and records |
| --- | --- | --- |
| 1. Define Visual Standards | [Visual Design Standards Guide](skills/web-style-system/references/design-guide.md) in HTML and PDF. Show current and proposed pages and individual objects side by side, with spacing, alignment, responsive and state comparisons where applicable. Explain exceptions and gaps. Offer one approval or specific adjustments. | Preserve the approved guide, shared stylesheet, version, decisions, object inventory, `STYLE-STANDARD.pdf` and `AI-AUDIT-PROMPT.md`. |
| 2. Audit Application | One read-only summary of all in-scope pages with approved standards, verification limits and a decision only for eligible work | Private `PAGE-AUDIT.pdf`, `page-audit.json`, `AFFECTED-PAGES.md`/HTML and `AI-HANDOFF.md` |
| 3. Implement and Verify | One summary with measured changes, approved versus implemented images and local acceptance prompt | Private `IMPLEMENTATION-REVIEW.pdf`, plan, ledger, tests, security results and `AI-RELEASE-PROMPT.md` |
| 4. Independent Cross-Validation (V12 only) | Show the separate visual check, differences and remaining limits. Carry local acceptance forward for the same candidate. | Keep the blind assignment, sealed observations, approved references and replayed reconciliation private. |
| 5. Release and Protect (legacy Phase 4) | Automatically show the overview, both PDFs and private dashboard, including local or blocked outcomes. Give a verified application link only after authorized delivery. | Private `RELEASE-HANDOFF.pdf`, actual destination when applicable, checks, exclusions and acceptance |

Each phase completes only its requested operation. A handoff alone gives no permission to start the next phase. Every PDF embeds media/fonts for offline use, uses readable normal paper sizes, and must be rendered and visually inspected. Paper size is independent of browser viewport. A fictional release sample says **Simulated - not deployed** and invents no deployment ID, source version or production result.

Existing `CODEX-*` handoff names remain accepted aliases. The page-audit helper writes both `AI-HANDOFF.md` and its identical `CODEX-HANDOFF.md` alias. Historical example PDFs and Codex-named prompts remain usable without renaming their decision or evidence ledgers.

## Audit requirements

1. Identify allowed origins/paths, finite page/template/record scope, roles, reference version and required viewport/theme/state coverage before browsing. Reconcile source/router, navigation and rendered discovery for an every-page request; do not silently retain a prior page cap or DOM sampler limit.
2. Use a real rendered browser for claims about computed styles, interactions, motion, or actual visual presentation. Mark unavailable inspection as unknown.
3. For full Phase 1 reviews, trace the presentation source and inspect every page, subview and relevant state in scope. Use representative samples only for explicitly limited or URL-only reviews. Record missing access, source or rendering as gaps in the original scope.
   - Track browser views, email, print and generated documents separately.
   - In Phase 2, check each page family, consumer, role, state, viewport and scroll range against the selected standard.
   - Inspect headings, colors, navigation, actions, tables, charts, forms, cards, media, feedback, headers, footers, symmetry and accessibility.
4. Separate sessions or contexts by role. Follow the project's approved authentication process. Never put credentials or session material into reports.
5. Navigate conservatively. Do not submit application forms or trigger business actions. A danger-word list alone is not proof of read-only behavior.
6. Record observed variants, purpose, location, state, evidence, and gaps. Distinguish a cosmetic variant from a valid purpose/state difference.
7. Sanitize all captured fields, not only screenshots. Avoid raw form values and private text/HTML by default.
8. Report claims only within recorded coverage. Missing pages and states remain unverified.
9. Compare intended equal edges/heights, gutters, padding, alignment, dimensions and responsive rules within named groups and tolerances. Intentional variants are not drift. Correct font size does not pass clipped text, split words, overlap, hidden focus or obstructed controls.
10. Distinguish unresolved field meaning from a failed read. Preserve known counts, withheld uncertainty and genuine retry/post-save refresh recovery; never change data rules or hide real errors for visual uniformity.

## Owner decisions and progress

- Explain each result in everyday language. Name what changed, what to check and what happens next.
- Preserve prior approvals and exceptions. Give one exact prompt only when a decision or action is necessary.
- Show an application link only after confirming the agreed address and the approved changes there.
- Require all checks before a ready message. Report unknowns and customer impact truthfully. Suppress follow-up prompts when done.
- Keep private dashboard counts for confirmed availability, open checks, owner decisions and any alerts. Count a result once per approved change set.
- Offer the complete Phase 1 guide first. For individual review, group up to 100 distinct decisions or 25 page comparisons at a time unless the owner chooses another size. Tie approval evidence to the version and scope.
- Run Phase 2 read-only. Run Phase 3 locally. Finish independent work before grouping outstanding questions.
- Keep detailed records private. Preserve every consumer, coverage gap, image, test result and decision.
- Count each page, role, state and viewport combination once for coverage. Keep finding IDs linked to each cited check.
- Count each changed object once across properties, states and screen sizes. Count affected instances separately from shared definitions. Never substitute approval, selector or screenshot counts for measured changes. Keep estimates, unknowns and blocked checks distinct.
- Preserve measured coverage, unknown totals, exclusions, partial checks and blocked work across formats.
- Keep test results, verified fixes, PDF inspection and human acceptance separate. Verify stale evidence on resume.
- Follow the project's QA rules. Explain unresolved blockers before any release decision.
- Apply only the authorized selection. Compare actual views to approved references. Correct discrepancies and repeat the affected checks.
- Run regression and security checks for the final local version. Never commit, push, merge or deploy during Phase 3.
- Show the verified local result once. After corrections, show only affected items. Require separate visual acceptance.
- Explain Phase 4 immediately after local acceptance. Only separate authorization can permit release to the specified destination.

<a id="phase-4-design-protection"></a>

## Release and protection

- Create the private results dashboard at the eligible release handoff. V12 requires completed independent cross-validation first. Keep the application home page unchanged.
- Protect every new and updated page, component, report, PDF, email and template through approved project instructions.
- Show the current and proposed instructions. Require specific consent before replacing an existing style rule.
- Preserve opt-outs, approvals and unrelated rules. Recheck the files before writing. Prevent duplicate instructions.
- Show the approved and current views together. Explain the affected item, visible difference, impact and proposed correction.
- Count distinct edits, affected views, coverage, manual and automatic checks, differences, unverified results, fixes and repeat findings.
- Count output reviews, instructions and delivery checks separately. Never infer compliance or release from an empty dashboard.

## Design and approval requirements

1. Use supplied approved branding when available. Otherwise clearly label a proposed direction derived from observed branding.
2. Consider coverage, accessibility, existing design values, real components, and brand fit when recommending a standard. Frequency alone does not make a style correct.
3. Record observed, proposed, and approved material separately. Give each decision a stable identifier, rationale, and evidence.
4. Record explicit approvals and deferrals, including who and when. Do not manufacture approval from a renderer or successful validation.
5. Provide component rules and state behavior plus representative page composition. Refer to the framework's real components.
   Define site-chosen H1/H2/H3/body roles. Ordinary body/table/chart/form/help/status/navigation/button labels share one body-size token unless the owner accepts a named exception. Table density, semantic emphasis and geometry are separate from font size. Record approved standard/report/compact table variants and shared header/footer consumers rather than per-page style forks.
6. Preserve the site's existing workflow and action order in any full-page demonstration.
7. Render proposed styles locally for review. Apply only authorized approved decisions to application source.
8. For new guided worksheets, follow the [visual standards](skills/web-style-system/references/visual-standards.md). Bind each applicable measurement to the object or relationship, view, screen size, state, rule version and evidence. Specify horizontal and vertical spacing, dimensions, position and alignment with units and any documented tolerance. Leave unsupported details unverified.
9. Apply the [measured audit](skills/web-style-system/references/visual-audit.md) to those standards during owner Phase 2. Reconcile independent discovery inputs, save real evidence per condition, distinguish repeated objects and trace shared effects. Preserve unknown totals and prior decisions. Only a separate, explicit owner decision can authorize the listed local changes.
10. During owner Phase 3, [verify the actual implementation](skills/web-style-system/references/implementation-visual.md) against the approved references and the frozen audit. Preserve selected properties, consumers, context and scope at every retry. Block acceptance for affected gaps, regressions and stale evidence. Keep the owner's decision separate from automated checks and any later independent review or release.
10. Explain which uses each grouped decision affects. Amend an approved standard only by explicit decision for the changed scope. Preserve earlier versions, evidence, exceptions, unaffected approvals and guides without the extension. Keep the owner's final visual and usability acceptance separate.

## Verification requirements

[Verify](skills/web-style-system/references/verify-runtime.md) tracks the preference, trigger, current evidence and owner acceptance separately.
Reconcile the independent edit inventory with checksummed receipts. Missing or stale results cannot count as success.
Track observed edits, automatic coverage, consumers, exclusions, recurring differences, approval gaps, inspections, time and reuse.
Report costs and token use only with reliable measurements. Target zero silent omissions, stale passes and unnecessary repeat decisions.
The targets for unchanged work are 80% less review time and 60% fewer tokens. Measure them independently.
The optional [local result lookup](docs/PAGE-VERIFICATION.md#check-a-result-without-another-model-turn)
reads the latest scoped receipt without creating an observation or starting a model.
Withhold stale or ambiguous results. A lookup counts toward neither automatic delivery
nor a new review, browser measurement, token sample or owner decision.

The [V3 dashboard](docs/PAGE-VERIFICATION.md#open-the-v3-dashboard) extends the V2 journal and local commands without advancing the saved review.
Keep HTML and `dashboard/3` JSON in agreement. Show the active plan, including exclusions and never-reviewed contexts.
Make each of the last ten eligible edits selectable. Preserve dated history, approval boundaries and access to older evidence.
Count each required check, including missed measurements. Target 100% delivery, browser coverage and Match within approved scope, with zero silent misses and duplicates.
Keep native and watcher results separate. A delivered Incomplete can satisfy delivery while failing both evidence and design targets.
Show unknown values when scope or reliable measurements are missing. Rebuilds, filters and inspection records cannot approve or verify a page.
Preserve readable reports if edit sequence numbers restart. Show Unknown rates when the journal is incomplete.
Keep measured timings independent of optional client usage and pricing. Reject redirected source folders.
Keep private data local. Require same-scale comparisons, keyboard and touch access, offline operation and testing at 320, 390 and 1280 px.


Set up Verify after page edits at Phase 1 startup only when the project permits instruction changes. Respect a saved opt-out on restart and at the Phase 3 handoff. A URL-only review or one-time Verify leaves the setting unchanged.

Verify is read-only. Compare the edited page and affected consumers with their approved references. Keep missing evidence visible and require explicit scope for corrections.

1. Capture a local baseline before implementing changes and preserve preexisting work.
2. Run the build and relevant checks appropriate to the target project. Record failures, skipped checks, and preexisting failures distinctly.
3. Compare the supplied reference, or latest approved reference, with the actual rendered implementation at comparable viewport, state, and scroll conditions.
4. Inspect typography, sizes, spacing, colors, imagery, selected states, and relevant interactions; inspect motion in transition and settled states.
5. During authorized implementation, fix observable mismatches in scope, recapture and compare before reporting the visual work complete.
6. Show clearly labeled reference and implementation views together. Record legitimate dynamic-data or rendering differences. Never claim a match if either view is unavailable.
7. Leave final visual and usability acceptance to the project owner or designated approver. Report accessibility findings and untested checks without asserting full conformance from automation alone.

## Repository and release requirements

Project instructions govern branches, commits, pushes, PRs, and deployment. The skill does not grant those permissions or automatically create branches. Obtain explicit owner approval before creating any new branch; David's approval is required for his repositories. Preserve existing instructions when adding AI style guidance.

Read each target project's actual branch, authentication, check-in and release rules instead of shipping its private operational instructions in the reusable skill. A Git-only push does not authorize hosting. Verify an authorized release's remote source and intended deployment identity agree; basic availability is not version proof. No extra hosted verification deployment, environment migration or permission change is implied.

Repository visibility changes require explicit owner authorization. Reusable documentation and fictional examples do not authorize publishing a real application's design. Review the complete publication surface and source history before a public release; do not silently rewrite history or treat a clean current tree as clearance for older commits. Contributions follow `CONTRIBUTING.md`; vulnerabilities use the private reporting process in `SECURITY.md`.

## Deferred capabilities

The package does not claim an unattended whole-site crawler, arbitrary automated login, persistent browser sessions, automatic DOM migration, automatic dead-CSS removal, a universal style linter across frameworks, automatic code alignment/deployment, universal AI-client execution or benchmarked coverage of 500 pages in 30 minutes. Existing Node record/report helpers and optional Python PDF helpers have specific documented contracts; they do not browse, establish approval or prove a rendered match. Phases 3 and 4 use the available document tools to prepare PDFs. The skill cannot release an application automatically.

Claude Code's documented skill format and invocation are supported by the shared package and installer. Local package/helper checks do not establish a live Claude Code audit. Other clients must load the complete skill and have the permitted capabilities required by the requested phase; a text-only assistant can review supplied evidence but cannot verify live rendering or create a real PDF without corresponding tools. No client adapter may override the target project's authorization rules. See the [compatibility guide](docs/AI-COMPATIBILITY.md) and [current validation](VALIDATION.md).
