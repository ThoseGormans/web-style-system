[Previous: audit](02-audit.md) / **03 Implement** / [Next: protect](04-release.md)

# 03 - Implement and compare locally

**Phase 3 stays local.** Your assistant applies only the fixes you authorized in Phase 2. It works in the existing checkout on the designated branch. It makes no commits, pushes, merges or deployments.

Before editing, the assistant checks your project instructions, work in progress, approved guide, selected findings and exceptions. It reproduces each issue and identifies every page and output that uses the affected style.

## Fix the system, then its consumers

If several pages use the same table header, the assistant fixes the shared rule within the approved scope and checks each page that uses it. It rechecks every affected [recorded object](../OBJECT-WORKSHEET.md), including repeated buttons, kept values and exceptions. A clipped icon or missing button stays open even when the text size matches.

| Area | What the assistant checks locally |
| --- | --- |
| Typography and color | Compare the visible text, including nested labels, with the approved values for each role and state. Check body and button sizes and legibility. |
| Tables | Compare the frame, borders, headers, rows and page controls on the edited page and another page using the same table design, if available. Use known records to test sorting, changes in page size, record ranges and the last partial page. |
| Dates and money | Trace a UTC instant to the time shown locally. Check that a calendar date keeps its day and that a known amount and currency agree in list and detail views. Read the saved value back before claiming it was stored correctly. |
| Cards and controls | Check spacing, padding and alignment within each group, using short and long content. |
| Headers and footers | Check shared layouts, selected navigation and report exceptions at different widths. Confirm that fixed elements leave room for the content. |
| Forms and feedback | Use disposable local records. Submit valid values, trigger an error, correct it and retry. Try the keyboard and rapid taps while Save is pending. Count how many times the application saves and check that input survives an error. |

Suppose a request succeeds but one item has no recorded price. A presentation change should keep the known amounts visible and flag the uncertain total. If the request itself fails, the page should show the failure and offer the existing way to retry. The fix must preserve those distinctions and the underlying business rules.

## Compare under equivalent conditions

The assistant compares **every approved guide page** with a fresh full-page capture from the running local app. It checks reports, emails and PDFs in their own formats. Each comparison uses the same test data, role, theme, screen size, state, scale and scroll position. The assistant explains differences due to dynamic data or browser rendering. If either view is missing, the comparison stays unverified.

The review covers layout, text, spacing, colors, icons, images, selected states, keyboard focus, overflow and motion where relevant. For any mismatch within the approved scope, the assistant corrects it, captures the page again and repeats the check. If the font is the right size but the label still clips, the fit issue stays open.

The assistant also checks each finding against every original condition. A shared component may pass on one page and fail on another. The fix counts as verified only when all those checks pass.

## The handoff

You receive one [short summary](../../skills/web-style-system/references/phase3-summary.md) with test results, remaining concerns and up to two labeled **Approved** and **Implemented** pairs side by side. You can request the full comparisons. If you ask for a correction, the assistant retests the approved scope and shows the corrected items and any new concerns.

The assistant checks the project's Verify setting for future edits and respects any opt-out. It keeps the detailed files private unless you request them.

| Deliverable | Purpose |
| --- | --- |
| `IMPLEMENTATION-PLAN.md` | The approved groups of fixes, affected components, branch and regression checks |
| `IMPLEMENTATION-REVIEW.pdf` | Annotated comparisons of the reference and local result, with an explanation of what passed or still needs work |
| Updated finding ledger and local evidence | The exact source version, measurements, failures and outstanding checks |
| `AI-RELEASE-PROMPT.md` | Proposed release scope, destination and verification steps. Existing `CODEX-RELEASE-PROMPT.md` files are also accepted. |

The assistant runs the local build, accessibility and regression tests and permitted security checks. It distinguishes new failures from pre-existing failures, blocked checks and skipped tests. Raw evidence stays in a private working folder.

## Check readiness for QA

The report stays available even when work cannot move to quality assurance (QA). Check the missing evidence and corrective step first.

> **QA blocked · 0 of 1 selected fixes verified**
>
> The approved example for keyboard focus is missing. The link stays open until I can compare its focused state with that reference.

In V12, accepting the local result saves your work for an independent visual check. Release stays on hold until the required checks pass. [V12 owner workflow](../README.md#the-five-v12-review-phases)

In four-phase reviews, when you accept the local result, you receive the private dashboard link and a Phase 4 request tailored to your tested version and scope. If delivery is unavailable, the request covers preparation only. Local acceptance grants no release permission.

## Cedar Studio sample

- [See the current showcase results](../examples/cedar-studio/showcase/final-report.pdf).
- Open the historical [implementation PDF](../examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf) and [release-preparation prompt](../examples/cedar-studio/03-CODEX-RELEASE-PROMPT.md).
- [Inspect the aligned demonstration](../../examples/cedar-studio/after/overview.html).

The two fictional versions of Cedar Studio use the same content and navigation. Compare them to see how presentation changed. Your own application needs a separate comparison in its renderer. The sample release prompt is simulated and gives no permission to push or deploy.
