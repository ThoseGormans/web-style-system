# Cedar Studio - Stage 2 to Stage 3 handoff

[Example home](README.md) · [Human page audit](02-PAGE-AUDIT.pdf) · [Stage 3 guide](../../process/03-implement.md)

This prompt reproduces the fictional exercise in a throwaway local copy. The versioned sample audit illustrates a finding report; a new execution must retain its own actual ledger and evidence.

```text
Use $web-style-system for Stage 3: implement the Cedar Studio example standard
in a new local demonstration copy.

Read this repository's current AGENTS.md, docs/process/03-implement.md, the
example style PDF 01-STYLE-STANDARD.pdf and page-audit PDF 02-PAGE-AUDIT.pdf
under docs/examples/cedar-studio/. The exact selected example manifest is
examples/cedar-studio/style-standard.json, version 1.0.0, bound by SHA-256 to
examples/cedar-studio/styles.css. Verify the actual CSS against the manifest's
recorded hash. The aligned pages under examples/cedar-studio/after/ demonstrate
those same shared styles. Keep approvals labeled illustrative.

INPUT AND AUTHORIZATION
Use the actual page-audit.json and CODEX-HANDOFF.md from the Stage 2 run being
continued. Resolve their source/version and preserve all original finding IDs.
The seeded example ledger is examples/cedar-studio/page-audit.json. It may define
the fictional reproduction exercise, but is not proof that a new audit ran.
If using that sample ledger, reverify every target object/binding on the actual
baseline before editing and record the newly observed evidence. If bindings or
the selected version cannot be established, prepare the plan and report the gap.

This invocation authorizes only presentation edits in a fresh ignored folder
under .local/cedar-studio-implementation/. Copy the five pages in
examples/cedar-studio/before/ into a before/ subfolder there. Copy styles.css,
before.css and demo.js from examples/cedar-studio/ into the parent of that
subfolder so the relative links still work. Leave both original versions
unchanged. The baseline before.css introduces the intentional defects.
Reuse the verified shared stylesheet and approved bindings in the new copy.
No change to a private
application, source branch, account, production data or external service is
authorized. Use the current designated branch; do not create a branch.

PLAN
Create IMPLEMENTATION-PLAN.md: finding IDs, selected rules, exact allowed
properties, owning shared styles/components, affected consumers, change batches,
regression checks, safe recovery and remaining decisions. Keep unresolved
layout/context choices separate. A format-only rule does not authorize geometry;
apply alignment/layout only within the explicitly selected example scope.

IMPLEMENT
Reuse the selected tokens and named variants. Align the ordinary body/button
size and H1/H2/H3 roles; correct approved color and state usage; apply the named
data/report table variants, shared header/footer and symmetry groups.
Preserve copy, values, icons/images, meaningful fills, routes, action order,
field requirements, validation, permissions and behavior. Do not rewrite text
or create a one-off override per page. Correct the owning shared component and
inspect each consumer. Keep verified typo corrections separate.

VERIFY
Compare the selected aligned reference and the actual local implementation at
matching fixture, 1280 x 900 / 390 x 844 CSS viewport, state and scroll conditions.
Inspect full scroll ranges, text leaves, component states, tables and responsive
fit. Include safe dialogs/portals and late-populated text where reachable.
Keep known data visible, unresolved requirements unconfirmed and genuine retry
recovery usable. A correct token does not excuse clipping or broken wrapping.
Fix observable in-scope mismatches, recapture and show both views together.
Do not claim a match when a reference or actual rendered result is unavailable.

OUTPUT
Produce IMPLEMENTATION-REVIEW.pdf, reference/result captures, updated findings,
test evidence and CODEX-RELEASE-PROMPT.md in the fresh run folder. Distinguish
applied, verified-for-recorded-context, blocked, decision-needed and uninspected
states. Report exactly what was tested; do not claim full accessibility, native
Safari, all dynamic records or real owner acceptance from the example.
Embed images/fonts, render and inspect every PDF page, and provide the PDF link.

Stop with local results. Do not commit, push, run Actions, deploy or overwrite
the versioned sample package. Prepare the next handoff without executing it.
```

For a real implementation, the owner must authorize that project's source edits and scope. Replace the throwaway-copy instruction with the project's designated branch and worktree rules; preserve existing work and follow its release boundary.
