[Process home](../README.md) / **01 Define** / [Next: audit](02-audit.md)

# 01 - Define the visual standard

Start with the complete **Visual Design Standards Guide** in HTML and PDF. Compare your current pages with the proposed design. You can approve the whole package once or name anything you want to change. Your app stays unchanged.

[![Open the fictional Cedar Studio design guide PDF with 16 styles and six page comparisons](../assets/cedar-guide.png)](../examples/cedar-studio/showcase/visual-guide.pdf)

Your assistant checks each original value and records every use of a style in a [private worksheet](../OBJECT-WORKSHEET.md).
Ask **“Show my style worksheet”** to see the page, object and style IDs. One shared button design can cover many separate buttons. Each still needs a check.

The assistant reads your project instructions and approved branding first. If instruction updates are allowed, it saves your preference for [Verify after page edits](../PAGE-VERIFICATION.md) and tells you where. An earlier choice to turn Verify off still applies. Automatic checks need approved styles and a working trigger.

For a full review, the assistant traces routes, nested views, shared components, local overrides and responsive styles through the source to the running application. It reviews public pages, sign-in, signed-in pages, email, browser print and generated PDFs separately. Sampling is available only if you explicitly limit the review or provide URL-only access. With only a URL, the assistant marks the source unavailable. The assistant lists what it saw and which source or visual checks remain open. [Full Phase 1 procedure](../../skills/web-style-system/references/phase-one-source-and-visual.md)

The assistant visits each accessible page and subpage in scope, checks the relevant states and scrolls through long content on desktop, tablet and mobile. It tests actions that change data only with permission and isolated local records. It links each check to the source and visual evidence and explains blocked, deferred or excluded checks. A few examples in a guide cannot establish that the whole site passed.

## Turn observations into named rules

| Area | What to decide |
| --- | --- |
| Brand and theme | Name each color and its exact value. Show where it belongs, how much contrast it provides and which light or dark themes you accept. |
| Typography | Specify when to use H1, H2, H3 or body text. Give the font family, size, weight, line height and any exceptions. |
| Actions and links | Show how people can recognize a button or link. Include primary, secondary and destructive actions, plus selected, disabled and keyboard focus states. |
| Tables and pagination | For each table design, show the outer border, headers, rows, dividers, fills, spacing and totals. Include page sizes, counts, navigation and controls on the first and last pages. |
| Values across views | Define text styles, number alignment, the currency of the original amount, locale and rounding. Show the same UTC instant in two time zones and a calendar date that keeps the same day. |
| Headers and navigation | Show the site header, navigation, breadcrumbs, selected items and footer. Identify any differences in report headers and footers. |
| Repeated layout | Name the cards and controls that belong together. Show which edges align, how much space separates them, when to use equal sizes and how they stack on smaller screens. |
| Other elements | Include forms, field labels, help and error messages, badges, charts, images, icons, dialogs and feedback. |

Choose one body text size for ordinary text, including table and chart labels, form fields, help, navigation and button labels. A smaller size needs a named exception you approve, even in a narrow column or a `<small>` element. For headings, check what the text introduces. A section title and a paragraph can have the same font size and still need different roles.

## Keep scope visible

List the properties the assistant may propose changing. A format-only review covers selected typography and text colors. For action colors, name each control, state and color property.

For example, changing the Save button’s background in its default state leaves its disabled state unchanged. Selecting “forms” alone cannot change a form panel’s background.

A component-alignment review can also cover spacing, dimensions, borders, table layout and how the page adapts to different screen sizes. Before expanding the scope, identify the affected components and every page that uses them.

Keep the wording, data, icons and meaningful background colors. A new button color, for example, leaves a category icon or warning background alone. Preserve routes, action order, required fields, validation, permissions and the rest of the workflow. Any layout change that affects behavior needs a separate decision.

## What the owner receives

The guide shows where each style belongs. Look at a table header up close, then check the whole page. Do the headings, rows and page controls still line up on a phone? For amounts, compare the same invoice in two locales.

The assistant builds the proposal in isolation. It compares both versions with the same test data, user role, theme, screen size, state and scroll position. It checks the interactive HTML and inspects every PDF page for readability, clipping and missing images. It reports gaps in evidence and any required reviews that couldn't run.

| Deliverable | Purpose |
| --- | --- |
| `VISUAL-DESIGN-GUIDE.html` and `VISUAL-DESIGN-GUIDE.pdf` | Full-page comparisons, individual examples, exceptions, open decisions and coverage limits |
| `STYLE-STANDARD.pdf`, `.md` and `.html` | Detailed rules and values to check when you want an adjustment |
| `proposed.css` | The shared stylesheet used in the proposal |
| `AI-AUDIT-PROMPT.md` | Your assistant's private draft for Phase 2. Existing `CODEX-AUDIT-PROMPT.md` files also work. |

## Approve the package or adjust it

- **Approve the design package** saves that exact guide, stylesheet, worksheet, evidence and scope. The review stops there unless you also authorize Phase 2.
- **Request adjustments** by page or style. For example, “Keep the existing Cancel button and show me the new table spacing on mobile.” You can choose **Approve** or **Keep current** for a style, request a revision, reject it or defer it.

For individual review, the assistant groups equivalent choices once. The defaults are 100 distinct decisions per group and 25 page comparisons per set. You can change either number. After adjustments, you get a new, checked package for approval. Your previous versions and unaffected decisions remain intact.

To approve the displayed version and continue in a guided review, say **“Approve the design package and start Phase 2. Keep my application unchanged.”** A Phase 1-only request stops with the design review.

[Guide requirements](../../skills/web-style-system/references/design-guide.md) · [Guided review](../../skills/web-style-system/references/guided.md) · [Component decisions](../../skills/web-style-system/references/component-standard.md)

## Cedar Studio sample

- [Download the interactive showcase](../examples/cedar-studio/showcase/cedar-studio.zip). Unzip it and open `guide.html`.
- See the historical [style PDF](../examples/cedar-studio/01-STYLE-STANDARD.pdf), [component decisions](../examples/cedar-studio/COMPONENT-DECISIONS.pdf) and [Codex audit prompt](../examples/cedar-studio/01-CODEX-AUDIT-PROMPT.md).
- [See the fictional example and disclosure](../examples/cedar-studio/README.md).

Cedar Studio uses pine, warm neutrals and a clay accent. Its heading sizes are 28, 22 and 18 px, with 16 px body text. These choices and the illustrative approval apply only to the fictional sample. You choose the values and authorize changes for your own site.
