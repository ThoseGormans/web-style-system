[Previous: audit](02-audit.md) / **03 Implement** / [Next: release](04-release.md)

# 03 - Implement and compare locally

The assistant checks every [recorded object](../OBJECT-WORKSHEET.md), including repeated buttons.
Each button needs the approved style, enough space and correct alignment.
A clipped icon or missing button stays open even when the text size matches.
The assistant checks kept values and exceptions again. It leaves unapproved changes on hold.

Your assistant makes the fixes you selected. You see each updated page beside the approved reference, with an explanation of what changed and what still needs attention.

![Preview of the human implementation review](../assets/sample03-preview.png)

Before editing, the assistant reads your project instructions and checks for work already in progress. It uses the approved Phase 1 styles and Phase 2 findings to plan the changes and identify which pages they affect. Work stays on the designated branch unless you authorize a new one.

## Fix the system, then its consumers

If several pages use the same table header, the assistant fixes the shared rule and checks each page that uses it. Separate overrides on every page make it easy for the headers to drift apart again.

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

The assistant renders the local page and compares it with the supplied reference or the latest approved design. It uses the same test data, screen size, state and scroll position, then checks the full page and relevant interactions. It explains differences due to live data or browser rendering. If either view is missing, the comparison stays unverified.

The review covers layout, text, spacing, colors, icons, images, selected states, keyboard focus, overflow and motion where relevant. For any mismatch within the approved scope, the assistant corrects it, captures the page again and repeats the check. If the font is the right size but the label still clips, the fit issue stays open.

Each finding keeps its original ID. You can see whether the fix was applied, verified for a particular page and state, blocked, awaiting a decision or still unverified. A shared component may pass on one page while another page still needs review. You decide whether to accept the result.

## The handoff

At the end of Phase 3, the assistant checks the project's Verify setting for future edits. If the rule is missing and instruction updates are allowed, it saves the rule once. If you turned it off, it stays off. The assistant confirms the setting or explains why it couldn't save it.

| Deliverable | Purpose |
| --- | --- |
| `IMPLEMENTATION-PLAN.md` | The approved groups of fixes, affected components, branch and regression checks |
| `IMPLEMENTATION-REVIEW.pdf` | Annotated comparisons of the reference and local result, with an explanation of what passed or still needs work |
| Updated finding ledger and local evidence | The exact source version, measurements, failures and outstanding checks |
| `AI-RELEASE-PROMPT.md` | Proposed release scope, destination and verification steps. Existing `CODEX-RELEASE-PROMPT.md` files are also accepted. |

The assistant runs the build and checks relevant to the changes, distinguishing new failures from pre-existing failures and skipped checks. Raw evidence stays in an ignored working folder. Project documentation includes only reviewed, sanitized material.

## Check readiness for QA

The report stays available even when work cannot move to quality assurance (QA). Check the missing evidence and corrective step first.

> **QA blocked · 0 of 1 selected fixes verified**
>
> The updated link has no keyboard focus capture. Record the focused link locally and compare it with the approved reference.

The assistant checks the project’s QA rules and reports any remaining gaps. When the work qualifies, it shows the exact version, full scope and named QA environment. In a guided review, it then asks separately for deployment approval.

Work stays local until you authorize release under your project’s rules. Your visual acceptance remains a separate decision.

## Cedar Studio sample

- [Open the sample implementation PDF](../examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf).
- [Read the sample release-preparation prompt](../examples/cedar-studio/03-CODEX-RELEASE-PROMPT.md).
- [Inspect the aligned demonstration](../../examples/cedar-studio/after/overview.html).

The two fictional versions of Cedar Studio use the same content and navigation. Compare them to see how presentation changed. Your own application needs a separate comparison in its renderer. The sample release prompt is simulated and gives no permission to push or deploy.
