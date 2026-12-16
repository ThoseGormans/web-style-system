# One choice for the owner

For forms, skip the pattern choice and use this record to identify a remaining scope question. With no open question, carry the recorded decision forward.

Use one [form record](../references/required-fields.md#rule-sources) per condition. Option 2 is selected. Ask only about unresolved permissions. Keep each category tied to its own scope, approval ID and decision history.

| Record section | Values to enter |
| --- | --- |
| Identity | Decision ID and version … · component … · route … · role … · form state … · rule source … |
| Applicability | Required condition … · optional behavior … · group minimum … · picker focus target … |
| Pattern | Inline “(required)” beside label or legend, selected · approved token sources … · computed values by breakpoint … |
| Associations | Label … · marker … · control … · help IDs … · error ID … · border … · focus indicator … |
| Feedback | Missing instruction … · format instruction … · server rejection … · service failure … |
| Permissions | Presentation … · copy … · markup and accessibility … · behavior, including focus, validation, server and queue … |
| Limits and acceptance | Authorized files and properties … · exclusions … · prior approval ID … · owner acceptance status … |

## Phase 1 opening

For multiple choices, begin the first decision message with these two lines, filling the count and actual IDs from the register. Use “so far” for incomplete discovery. Omit the pace question if already selected.

> I’ll ask you a few questions about the styles in your app. For each one, I’ll show you how it looks now, what needs fixing and a preview of the fix.
>
> I have <count> style decisions for your approval <so far if needed> (<IDs>). Would you like to review one at a time or five at a time?

**<ID> · <plain name>**
**Current** <matched image> | **Proposed** <matched image>
<Problem and exact change in one or two sentences.>
<Linked PDF, printed page and what to compare, when supplied.>
**Reply here** — <approve ID and value> / <keep current value> / <suggest an alternative>.

Include this first card and package in the same message. Allow both answers together. One choice goes straight to the card. Zero goes straight to the outcome and next step. See [worked examples](../examples/review-pace.md). Use the details below in the linked package to keep chat brief.

## Decision card

Link the full report in this response. Use the saved ID, terms and scope. Show the current phase, version and gaps.

**<Stable ID> · <What the person will see or do>**

<Show one labeled visual inline. Offer a direct image link and the full linked PDF with printed page number. For an audit group, name its finding IDs and affected pages/states.>

**Today** — <Describe the current experience in one sentence.>

**Proposed** — <Describe what will change, on which pages, and what the person can still do.>

**My recommendation** — <Choose an option and give its practical tradeoff.>

**Impact** — <Explain how this helps the person complete the task.>

**Details** — <Exact values, roles, selector/token, source, viewport/state and evidence limits. Name any affected earlier decision.>

**Your choice** — <Ask whether to approve, adjust or defer. When there is an existing approved exception, also offer to keep it.>

In Phase 2, offer selection, revision or deferral. Keep implementation approval separate.

Use one card by default. If the owner requests a batch, show a card and working visual link for each independent choice and identify which IDs their answer covers. Record each outcome, scope and any amendments separately. Questions and omitted choices stay open. Follow the [package approval procedure](../references/guided.md#reconcile-the-package-and-advance) after all choices are resolved.
