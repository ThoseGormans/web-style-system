# Changelog

## V12.2

- Ask **“What changed since the last check?”** to see what now matches, what’s new and what still differs. The dashboard, checklist and session handoff use the same comparison.
- If you recheck only part of a shared issue, the summary names earlier differences that still need a visit. Missing evidence stays open.
- Confirmed accessibility problems appear first, followed by differences affecting more views. The handoff suggests one next step.

## V12.1.1

- **Check my changes** shows the latest page measurements even when a guided review is saved. Pauses and independent reviews still take priority.
- The dashboard and session handoff name affected pages, show which screen sizes still need a check and keep approved exceptions visible.
- Repeated differences share one explanation. Separate font, alignment and accessibility issues stay visible, with precise values and units.
- Checking an empty folder leaves it untouched and explains how to find the right project.

## V12.1 · December 31, 2026

- Quick Design Check groups measured differences, separates horizontal and vertical spacing and highlights missing checks.
- Automatic Session Handoff refreshes the private checklist and next step with the dashboard. Existing approvals, exceptions, manual preferences and independent review stay in effect.

## Published on main since the last version tag

- [Cedar Studio](README.md#see-what-you-get) now includes a downloadable guide, a one-page summary, the full results report and a dashboard that works offline. The original four-phase walkthrough is still available.

- Phase 1 now gives owners an [interactive design guide and a printable PDF](skills/web-style-system/references/design-guide.md). Both show approved styles and full-page comparisons. The approved guide and stylesheet become the reference for implementation.
- The audit tracks individual objects across all four phases. Owners can review a repeated issue once and still see how many objects it affects. Missing evidence stays visible.
- Phase 4 now produces a [one-page overview, detailed PDF and updated dashboard](docs/FINAL-RESULTS.md) with measured results and any remaining gaps.

- The optional video tools now resolve vulnerable semver 7 copies to 7.8.6, addressing [GHSA-rfgr-cjwv-66j6](https://github.com/advisories/GHSA-rfgr-cjwv-66j6). The existing ws fix and semver 6 consumers stay in place.
- The installation and capability guides added V11.4 setup instructions and explain which CSS corrections need explicit approval.

- The worksheet and button audit now flag conflicting width or height readings. [Verification results](docs/V11-4-VALIDATION.md)

- V11.4 uses the [Phase 1 worksheet](docs/OBJECT-WORKSHEET.md) in all 4 phases. Filter open rows by selecting **Show only open rows**.
- Audits now catch missing repairs, conflicting measurements and overlapping decisions. Approved exceptions stay in place.
- Checks include button fit and objects beyond the preview. Dashboard rechecks refresh counts without adding edits. [Tests and limits](docs/V11-4-VALIDATION.md)

- V11.3 adds [project setup and recovery](docs/INSTALLATION.md), source discovery and [one guided review](docs/BEGINNERS-GUIDE.md).
- Phase 4 groups instruction conflicts, keeps prior decisions and separates automatic coverage from attempts.
- Scoped repairs check opt-outs again. Shared inputs need less repeated work. [Evidence and limits](docs/V11-3-VALIDATION.md)

- V11.2 adds [central style management](skills/web-style-system/references/central-styles.md), dependency tracing, protected comparisons and selected CSS changes.
- [Style Health](docs/V11-2-KPI.md) reports source coverage, exceptions, changes, rollback results and timing. [Review the trial limits](docs/V11-2-VALIDATION.md).

- Step 1 records whole-table and paginator decisions, locale and currency examples, UTC instant storage and local display, and control acceptance cases. Later stages and single-page verification reuse these rules and document the evidence behind each result.

- Focused `verify` mode checks an edited page against approved Step 1 styles during development, without repeating style definition or requiring the full Stage 2 audit.
- Page verification guidance, a portable request template and beginner examples provide per-object evidence, paired comparisons, an illustrated owner PDF and an AI fix handoff. Verification is read-only unless concrete corrections are authorized; publication remains separate.

## 0.3.1 - December 1, 2026

- Security policy, contribution guidance and a pull request template covering AI instructions, privacy, compatibility and honest local validation.
- Installation instructions pin the reviewed version; release packages include the complete skill and a checksum manifest.
- Publication preparation retains the maintainer's existing authorization boundaries and keeps deployment automation disabled. No CODEOWNERS file or additional maintainer is introduced.

## 0.3.0 - December 1, 2026

- One shared Agent Skills workflow for Codex and Claude Code, with explicit file loading for other capable AI assistants.
- Generic installer and Claude Code entry point; existing Codex installer and API remain compatible. Every entry point preserves existing installations and project instructions.
- Assistant-neutral stage templates, capability checks and handoff continuity; the page-audit renderer writes both `AI-HANDOFF.md` and the identical legacy `CODEX-HANDOFF.md` alias.
- Setup and beginner guides explain native invocation, manual loading and actual tool requirements. Documented Claude Code loading support is distinct from a live Claude audit; no universal client execution claim is made.

## 0.2.1 - December 1, 2026

- MIT license selected by the project owner, included at repository and installable-skill level.
- Project-owned `CITATION.cff` with author, repository, version and license metadata.
- Beginner walkthrough with a copyable Stage 1 prompt, safe sign-in choices, PDF review steps and handoffs through all four stages.
- README table of contents and plain-language license review. Repository access remains private.

## 0.2.0 - December 1, 2026

- Four-stage Define → Audit → Implement → Release workflow, with an owner PDF and Codex handoff at each stage.
- Explicit brand/theme, typography, button/link, table-family, shared-frame and responsive symmetry rules, with scoped approval and preservation requirements.
- Fictional Cedar Studio before/after site, measured browser evidence, illustrated process documentation and four offline sample PDFs.
- Recovery guidance distinguishes unresolved information from failed reads and protects genuine retry and stale-refresh controls.
- Current-package private-project cleanup. Repository visibility stays private; release examples are simulated.
