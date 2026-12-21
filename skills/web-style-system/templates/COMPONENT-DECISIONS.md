# Component and formatting decisions

## Required field record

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

## Component register

Copy the relevant sections into the target application's Phase 1 standard. Record the selected version and the project-relative paths to its CSS, references and decisions in the documentation index. Use sanitized fixtures.

| Rule ID and version | Component, field or behavior | Pages / variant | Owner decision, date and evidence | Named exception and reason |
| --- | --- | --- | --- | --- |
| … | … | … | Proposed / approved / deferred / rejected | … |

Give appearance, paging/selection behavior, value formatting and UTC persistence separate IDs when the owner can accept one and defer another. A proposed rule or an unresolved field meaning remains Unverified in conformance checks. Record who selected the version, each decision's date and the revision it supersedes.

For the [guided conversation](../references/guided.md), use each rule ID to find its component in the PDF and image evidence. Offer one approval for the complete guide. For individual review, explain each requested choice in plain language. Keep measurements and sources in the supporting records. Use the guided decision register to retain revised choices and dependencies.

### Visual reference

| Reference and real component/CSS binding | State, viewport and theme | Properties or usage under review | Expected values and allowed tolerance | Other consumer for comparison |
| --- | --- | --- | --- | --- |
| … | … | … | … | … |

For a repeated detail summary or table variant, fill one row per distinct text role below. Choose the reference page and list every consumer to audit. Include a tall neighboring image or multiline cell, and record the width, state, direction and named responsive exceptions with the specimen.

| Rule / text role | Reference page and other consumers | Measuring edges and text anchor | Approved block / inline placement, insets and tolerance (CSS px) | Wrapped-line placement |
| --- | --- | --- | --- | --- |
| … | … | Container inner edge to first rendered line | … | … |

Show each applicable table from the top border through the paginator. Annotate the frame, headers, row and cell styles, column alignment, selection and paging controls. Record allowed and initial page sizes, range labels, empty and final pages, and the active page after sorting, filtering or changing page size. For bulk selection, name the target set and treatment of ineligible rows. Include keyboard and narrow-width examples.

### Value examples

| Field / typed input | Storage meaning and unit | Display context and precedence | Expected list / detail / report output | Shared formatter or binding |
| --- | --- | --- | --- | --- |
| … | UTC instant / calendar date / scheduled local time / amount + currency / other | Locale, zone, currency source, precision, fallback | … | … |

### Acceptance examples

| Rule / page / state | Starting fixture | User action or setting | Expected visible result | Expected underlying result and evidence needed |
| --- | --- | --- | --- | --- |
| … | … | … | … | … |

Keep Phase 1 expectations separate from actual runs. During the audit, build or Verify run, add the inspected candidate, observed value, evidence layer (render, mock, API or persistence), outcome and reason to the existing report. Carry the rule IDs, version and remaining gaps to the next handoff.
