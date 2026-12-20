[Process home](../README.md) / **01 Define** / [Next: audit](02-audit.md)

# 01 - Define the visual standard

Choose **Approve** or **Keep current** for a displayed style.
Your assistant records each occurrence in a [private worksheet](../OBJECT-WORKSHEET.md).
It checks each original value before saving your choice. Ask **“Show my style worksheet”** to see the page, object and style IDs.

In Phase 1, you decide how your site should look and where each style belongs. You work from examples on your own pages. An annotation might point to a table header, show its font and alignment, and name the CSS rule that controls its appearance.

![Preview of the human style standard](../assets/sample01-preview.png)

Your assistant starts with the project instructions and any branding you've approved. If the project allows instruction updates, the assistant sets up Verify after page edits and tells you where it saved the setting. An earlier choice to turn Verify off still applies. Checks begin once you've approved the styles for the page.

For a full review, the assistant traces routes, nested views, shared components, local overrides and responsive styles through the source to the running application. It reviews public pages, sign-in, signed-in pages, email, browser print and generated PDFs separately. Sampling is available only if you explicitly limit the review or provide URL-only access. With only a URL, the assistant marks the source unavailable. The assistant lists what it saw and which source or visual checks remain open. [Full Phase 1 procedure](../../skills/web-style-system/references/phase-one-source-and-visual.md)

The assistant visits each page and subpage in scope, checks the relevant states and scrolls through long content at iPhone, narrow mobile and desktop widths. For actions that change data, it uses isolated local test records. The coverage matrix links each page, component and state to its source and visual evidence. It gives a reason for each blocked, deferred or excluded check and identifies gaps that prevent approval for the whole site.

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

The visual guide shows your brand colors and real examples of controls and page layouts. Each callout identifies the element's role, its current and proposed values, the CSS selector or component, and whether you've approved it. The PDF includes a short list of decisions and readable CSS or a link to the CSS appendix.

For a fair comparison, the assistant renders both versions in the application with the same test data, screen size, state and scroll position. Button examples use close-ups of the actual controls. Separate page views show where they appear.

| Deliverable | Purpose |
| --- | --- |
| `STYLE-STANDARD.pdf` | Dated visual guide with the version, proposed values, exceptions, comparisons, coverage, open decisions and approval status |
| `STYLE-STANDARD.md` / HTML | A searchable copy of the specification |
| `proposed.css` and versioned style record | The same rules, values, exceptions and component references as the PDF, with the source of each decision |
| `AI-AUDIT-PROMPT.md` | A draft of your project's Phase 2 handoff until approval. Existing `CODEX-AUDIT-PROMPT.md` files are also accepted. |

When reviewing a table, try comparing two pages with different records. Do the borders, headings, rows and page controls line up? For amounts, look at the same invoice in two locales. Your project keeps the examples, field meanings, component and formatting rules, and approved exceptions alongside the stylesheet for future checks. [Owner guide](../../skills/web-style-system/references/component-standard.md) · [Cedar Studio decisions PDF](../examples/cedar-studio/COMPONENT-DECISIONS.pdf)

The project's designated specialists review the source, rendered pages and coverage one at a time. The assistant explains any disagreements, missing reviews or open questions. It checks that the PDF and stylesheet agree and inspects every rendered PDF page for readability, clipping and missing evidence.

You receive direct links to both files, labeled “Proposed — awaiting [owner]’s approval” with your name. You can approve typography and leave table fit open, for example. The assistant saves each revision in a fresh folder and records exactly which version, PDF, stylesheet, rules and scope you approve.

A Phase 1-only request ends with the standard ready for your review. In a guided review, you consider one choice at a time by default and receive the revised package. If you approve that version and scope and authorize Phase 2, the assistant begins the audit. [Guided review](../../skills/web-style-system/references/guided.md)

## Cedar Studio sample

- [Open the sample style PDF](../examples/cedar-studio/01-STYLE-STANDARD.pdf).
- [Read the sample Codex audit prompt](../examples/cedar-studio/01-CODEX-AUDIT-PROMPT.md).
- [See the fictional example and disclosure](../examples/cedar-studio/README.md).

Cedar Studio uses pine, warm neutrals and a clay accent. Its heading sizes are 28, 22 and 18 px, with 16 px body text. These choices and the illustrative approval apply only to the fictional sample. You choose the values and authorize changes for your own site.
