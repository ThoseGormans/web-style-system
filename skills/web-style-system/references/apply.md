# Build, align, and verify

Apply [Button Alignment and Padding](button-alignment.md) to every action. Verify the rendered content before owner review.

For a read-only check of one edited page after Phase 1 approval, use [Verify mode](verify.md). It does not require a full page audit or authorize source changes. This document governs implementation and any expressly authorized corrections requested with `verify and fix`. That focused mode uses the implementation/check requirements below but retains Verify's report outputs; it does not automatically produce the full Phase 3 package or release prompt.

## Required field handoff

For each form finding carry the [required-field record](../templates/COMPONENT-DECISIONS.md#required-field-record) into the implementation plan and `AI-HANDOFF.md`. Include the finding and RF IDs, affected consumers, states and conditions, approved changes with exact files and CSS properties, prohibited changes, prior decisions, owner of each behavior gap and reproducible [acceptance cases](required-fields.md#acceptance-cases). Record pending and denied permissions explicitly.

Keep copy, markup, semantics, focus, event handlers, validation, server and queue behavior outside CSS-only repairs. Preserve draft handling, selections, attachment state, native semantics, validation and server enforcement. Flag blocked or impossible rules for the application owner. Do not automatically retry uncertain submissions.

## Preconditions

Read the target project's instructions, approved style pack, actual components, and page recipe. Check the recorded decisions with `validate-pack.mjs --for-apply`; inspect the approval evidence yourself. Schema validity is not a substitute for approval or repository authorization.

For an existing-page format task, the [CSS format contract](design.md#css-format-contract) governs. An approved typography/color allowlist does not authorize markup, composition, copy, icons, meaningful fills, spacing or geometry changes. For explicitly approved component alignment, use the exact accepted [consistency contract](consistency.md): named table/card/header/footer variants, symmetry groups, properties, responsive rules and tolerances. Preserve unrelated geometry and all workflows. Keep Recommendations separate unless already authorized.

Before application edits, establish a concrete plan: decisions to apply, files/components affected, expected visual changes, behavior to preserve, checks, and comparison views. Obtain approval of the intended direction and plan where it has not already been provided. Do not request approval again for work already authorized in the session.

Inspect existing work and record an appropriate local baseline. Preserve staged, unstaged, and untracked work. Do not reset, clean, stash, or overwrite it to manufacture a clean tree. If changes overlap ambiguously, resolve that overlap before touching those lines while continuing independent work.

Use the current designated branch. Obtain explicit owner approval under the project's branch policy before creating any local or remote branch. Follow the project's rules for commits, pushes, PRs, Actions, and deployments. This skill grants none of those permissions by itself. Do not add an automatic publication side effect to a code push.

## Build a new page

Use the approved page recipe, components, tokens, content, and required behavior. Reuse the real framework components rather than copying an HTML demo into a new parallel component system. Preserve the application's routing and feature boundaries.

If a required component or recipe is missing, propose the smallest addition and seek approval before applying a new visual variant. Continue independent approved work when possible. Do not treat every unfamiliar component as permission to redesign the system.

## Align an existing page

Implement only approved selector/component/state/property changes in small steps. Use the actual renderer and shared style/component implementation. Preserve content/copy, assets and colored icons, meaningful fills, compact metadata representation, routes, event handling, field/action order, requirements, validation, permissions, logic and data. Format-only work also preserves markup/composition, spacing, equal boxes and dimensions. Alignment work changes only its specifically accepted geometry/component properties and responsive variants.

A CSS format review does not authorize adding classes, labels, groups, cards, wrappers, placeholders, recreated icons or reflowed metadata. Component alignment may include named markup/class changes only when explicitly scoped, necessary and checked for behavioral impact. Copy is unchanged; a verified typo is a separate correction. Do not change generated/vendor files without an appropriate project decision. Crawl results and a text search cannot prove CSS is unused; flag uncertain deletion for review.

For format-only work retain original inline styles, presentation attributes and SVG markup byte-for-byte. Use shared accepted styles rather than new per-page/inline forks. Component alignment records any necessary approved difference explicitly. Keep original icon colors even when an ancestor text color changes through `currentColor` inheritance.

When a step causes a failure, diagnose it. Reverse only that step's changes if necessary while preserving earlier and preexisting work. Never use destructive global rollback commands. Record unresolved failures and do not describe the result as verified.

For changed controls, run the applicable [component and value acceptance cases](component-standard.md) against disposable local fixtures. Check a second affected consumer when available. Include positive, invalid, boundary and recovery cases and count effects at the layer under test. Give storage, validation or duplicate-write defects their own engineering findings and authorized scope.

## Functional and visual checks

Run the target project's build and relevant tests locally and compare with the baseline. Record preexisting failures separately. Choose checks that verify behavior or meaningful invariants; do not create tests that simply mirror changed values.

Render baseline and proposal with the same renderer, authorized fixture, assets, viewport/state and scroll. Assert exact static strings and fixture/table values, image/SVG/icon identities and colors, meaningful fills, ordering and locked computed properties. For format-only scope verify unchanged structure and inline/presentation attributes. For alignment scope verify only accepted structure/geometry differences and named symmetry/table/header/footer variants. Measure actual edge/gap/alignment tolerances, responsive fit and fixed-frame clearance. Keep private content out; do not compensate for wrapping by altering locked layout. Optional advice must not bypass these checks.

Inspect the rendered local implementation at comparable desktop/mobile widths and the same roles, themes, states, and scroll positions as the reference. Revisit affected page types and shared components. Check keyboard focus, selected states, form/error appearance, table behavior, image treatment, overflow, and relevant transitions. Do not mutate real data to force a state; use authorized fixtures or record the missing coverage.

Verify the text leaf's computed style, not only its container: explicit descendant declarations can retain an old size. Follow portal/dialog roots and navigation-entry variants identified by the audit, and revisit late-loaded text before claiming their scope passed. Retain a separate disposition for role candidates, preserved artwork/accessibility text, numerical conformance and readable fit.

Distinguish unresolved field meaning from failed reads. A complete source can contain an unknown applicability/choice; it must not become a generic load failure or a fabricated complete count. Preserve known counts and withheld uncertainty. Keep genuine failed/incomplete/offline/denied reads and stale post-save refresh recoverable. Reusing an unchanged proven snapshot is not itself a broken retry. Functional data defects discovered during a presentation audit need explicit classification and scope; do not silently bundle workflow repairs into visual alignment.

If a native fixture cannot load its data, compare its initialization, identity/source context and dependencies with the real application before calling it a presentation regression. Do not bypass authorization to obtain a screenshot. A read-only fixture boundary should use reviewed operation semantics; some reads use POST, while unknown operations and business submissions remain blocked. Keep source binding, actual rendered verification and owner acceptance distinct in the finding ledger.

Compare the supplied reference, or latest approved reference, with the actual implementation. Check layout, size, spacing, typography, colors, imagery, selected states, and relevant interactions. For motion inspect transition and settled states. Fix observable mismatches within the authorized implementation scope, recapture, and compare again before declaring visual work complete. A read-only verification records Adjust and a fix handoff instead of making application edits.

Show the project owner or designated design approver both reference and implementation together, clearly labeled, preferably side by side. Explain legitimate differences in dynamic data or browser rendering. If either is unavailable, explicitly state the limitation and do not claim a match. The owner retains final visual and usability acceptance even when automated checks pass.

For button-specimen sheets, provide paired actual button crops/style details without surrounding headers, footers or forms. Separately show real page-context annotations, including approved frame/table/symmetry examples. Use `IMPLEMENTATION-REVIEW.pdf` for this stage; CSS Format Review remains the default Phase 1 title. Recommendations stay visibly separate from applied rules.

## Report and handoff

At the close of Phase 3, confirm [Verify after page edits](verify.md#turn-on-verify-after-edits) in the project instruction file the assistant reads. Reuse the Phase 1 file when applicable. When instruction writes are permitted, run `node scripts/project-verify.mjs activate --project PROJECT --file INSTRUCTIONS.md` from the installed skill folder with the actual paths. This saves a missing rule once and honors a saved opt-out. Respect instructions requiring manual checks or limiting writes. Make any instruction update before sealing the final source checkpoint. At handoff, name the file and report whether Verify is on, off, or could not be set up. Report the actual Phase 3 visual results separately. This step is specific to a Phase 3 handoff.

Use the [implementation evidence contract](implementation-evidence.md) to bind the final source checkpoint, current measured selector, approved rule, test artifacts and actual capture to each reported result. Identify an earlier locator as historical. Recheck changed source, captions and evidence before sealing the final PDF and release handoff. When project instructions require ordered implementation, visual and QA specialist reviews, use the [reviewer sequence](roles.md). Correct in-scope issues and repeat affected checks before presenting the result.

In `IMPLEMENTATION-REVIEW.pdf` and the ledger, report separate counts for approved correction groups implemented, application pages/consumers/states verified, automated tests passed, PDF pages inspected, and the owner's visual acceptance. Name each denominator and any unknown totals. Keep blocked, deferred, excluded and uninspected checks visible, including other consumers of a shared component.

Report whether changes are local, committed, pushed, or deployed based on observed facts. Do not move to a later stage solely because the checks pass. Keep private screenshots and run artifacts local unless sharing is explicitly authorized.

Provide `AI-RELEASE-PROMPT.md` using [the release template](../templates/START-RELEASE.md), tied to the tested version, proposed testing environment, complete queued release scope, exclusions and project rules. Present the inspected PDF and direct links to the finding ledger, test evidence and release prompt. In a [guided run](guided.md), check the target project QA rules. If blocked, show the missing evidence and next corrective step first. Keep the report available. Only when eligible, show the exact version, release scope and QA environment. Check for separate authorization of this exact delivery. Ask only if missing and include the [owner handoff](workflow.md#owner-handoff). Producing the prompt grants no release authority. Follow [release.md](release.md) only when the owner separately authorizes delivery.
