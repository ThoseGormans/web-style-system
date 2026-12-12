# Tables and pagination

Treat a table and its paginator as one component for owner review. A person moving from Orders to Inventory should recognize the grid, row rhythm and paging controls even when every column and value changes. An interactive data table and a printed report can have different requirements. Give each deliberate variant a name, a reason and a list of consumers. Reuse the site's existing component and rules where they apply. [Component and symmetry scope](consistency.md)

<a id="step-1-owner-decision"></a>

## Phase 1 owner decision

Choose a representative rendered table with the owner. Show the current and proposed versions of the **same** table, using the same fixture, viewport, state and scroll position. Capture from the column headers through the paginator. For long tables use a sequence of labeled captures with a readable header, typical rows, final row and pager. Include a second page that uses the same family, with its own data. Compare corresponding parts at matching theme and width. If only one consumer exists, identify the intended reuse and leave cross-page comparison pending.

For each variant, put its actual component, selectors, tokens, resolved values and approved exceptions in the site's versioned style pack. Annotate the rendered specimens in the Phase 1 PDF. A useful callout ties a visible edge to a measurable expectation, for example “Header divider · `TableHead` · `border-block-end` · 1 CSS px solid · resolved theme border color.” That example illustrates the level of detail. Choose thicknesses, values and names from the site's proposal. Have the owner select the visual variant and paging behavior separately and record where each applies.

| Part | Decisions to illustrate and record |
| --- | --- |
| Frame | Outer border on each edge, line width/style/color, corner radii, outer surface, collapsed or separated borders, spacing and placement within the page. Inspect the visible edge where wrapper and cell borders meet. |
| Header | Header fill and divider, text role, weight, capitalization, padding, vertical and horizontal alignment, wrapping, sort indicator placement/direction, sticky behavior and overlap with the page header. |
| Rows and cells | Row dividers and vertical rules, plain/striped fills, cell padding and density, minimum single-line row height, multiline expansion, cell alignment, row header and totals treatment. Show selected, hovered and focused rows where supported. |
| Content roles | Link and action cells, icons and accessible names, text and identifiers, numbers, signed amounts, currencies, dates, and missing values. Align the header with its column. Record how columns handle long localized values and the approved horizontal scrolling or responsive variant. |
| Paginator | Position relative to the grid, divider, surface, gaps, label and control sizes, order, labels/icons, active page, focus and unavailable directions. Record the exact page-size choices and default, count/range wording, number window/ellipsis if used, and layout at narrow widths. |
| States and behavior | Empty, one page, first/middle/last page, loading, filtered-empty and failure/retry. Define current page and selection after changing sort, filter or page size. Record persistence across navigation if promised. Where total count is unknown, approve the available range/next-page treatment. |

Show each supported theme and responsive transition at a size where it changes the result. Record missing evidence beside its rule. Keep dates, numeric alignment and currencies linked to the site's formatter and domain rules. For example, compare the same money column on two pages at the same locale, currency and viewport. [Value formatting](value-formatting.md)

## Check appearance and accessible use

At each sampled consumer, bind the approved rule to the rendered frame, first and last cell, text leaf, divider and real paging controls. Compare computed styles and visible results against the selected specimen. Measure edges, padding and row height in CSS pixels. Record any agreed geometry tolerance. Compare a one-line row with a one-line row, then check a long label can grow and remain readable. Inspect a narrow view scrolled to the last column and the final row above fixed page controls.

### Compare text placement in a tall row

Use the same synthetic row in two consumers of the approved table variant. Let a description wrap to several lines beside a one-line label and an amount. Measure the first line in each cell from the cell's inner top edge in a horizontal writing mode. Check its inline inset from the edge chosen for that column, including the trailing edge for an end-aligned amount. Repeat for column headers, including a wrapped heading beside a short one. Compare row headers, body cells and totals against their respective approved roles.

A short label can keep its approved left inset yet move halfway down the row on the second page. Record that as a vertical alignment finding when the approved label is top-aligned. An amount can still align to the trailing edge on both pages. Preserve an approved middle or baseline alignment where the variant calls for it. Different data can change row height. Judge the text against its cell and the matching specimen at the tested width.

### Header associations and paging

Confirm data cells have the intended row and column header associations. On sortable headers, exercise keyboard activation and inspect the indicated direction and ordered data. Check that the sort indicator and keyboard focus are visible under the approved themes. [W3C tables tutorial](https://www.w3.org/WAI/tutorials/tables/) and [sortable table example](https://www.w3.org/WAI/ARIA/apg/patterns/table/examples/sortable-table/)

Exercise the pager with keyboard and pointer. Verify its current page and unavailable directions are discernible, names identify the correct table if several pagers are present, and focus stays useful after results load. Follow the approved convention for announcing the updated range. Check repeated intentional Next activations and verify that a slow earlier response cannot replace the latest requested results. [W3C pagination example](https://design-system.w3.org/components/pagination.html)

## Worked local QA fixture

For a selectable table, specify whether Select all means the visible page or all filtered records, how the mixed checkbox state is shown, which rows are ineligible, and whether selection survives a page, filter or sort change. Display the selected count and scope before a consequential action. In a disposable build fixture, assert the exact IDs affected. For example, with stable ascending IDs and a page size of 10, if only `R03` is ineligible and Select all applies to page one, expect nine effects on `R01, R02, R04–R10`. Verify zero effects on `R03` and every other page. In read-only Verify, inspect the cues and use existing test evidence for the effects.

For an illustrative numbered pager, seed **21 synthetic rows**, `R01` through `R21`, initially ordered by ascending ID. Even IDs have USD 2.00 and odd IDs have USD 10.00. The test variant offers 10 or 20 rows per page, defaults to 10, returns to page one after filter, sort or size changes, and breaks equal-price ties by ascending ID. Substitute the site's approved options, ordering and reset policy when testing an application.

| Operation | Expected result in this fixture |
| --- | --- |
| Open, Next, Next | `R01`–`R10` (1–10 of 21), `R11`–`R20` (11–20 of 21), then `R21` (21–21 of 21). Each of the 21 IDs appears exactly once across the traversal. Previous is unavailable at the first page, Next at the last. |
| Previous from the last page | The original ordered `R11`–`R20` set returns. Indicator, range and rows all identify page two. |
| Choose size 20 while on page two | Page one shows `R01`–`R20`. Next shows only `R21`. Compare both dropdowns if the design repeats the pager above and below the table. |
| With size 10, filter on even IDs from page three | Page one shows `R02, R04, …, R20`, exactly 10 results. No extra empty page. Filter to one ID, then zero, and check the approved one-page and empty treatments. |
| Clear the filter and sort by ascending price at size 10 | Page one contains the 10 even IDs at USD 2.00, page two the first 10 odd IDs at USD 10.00, page three `R21`. Confirm stable ordering across page boundaries. |

For other typed columns, use dates that cross a month or year, negative and missing numbers, and strings with an actual locale ordering decision. Assert row IDs against the approved typed sort of the **entire filtered dataset**. Record the rule for missing values and mixed currencies. For cursor-based or virtualized tables, test forward traversal, return navigation where available, and end-of-data with a stable fixture. Record the IDs or ranges actually inspected. A total, last-page number or exact last row needs an authoritative count or terminal response.

## Evidence through audit, build and verify

During Phase 2 or `$web-style-system verify`, use permitted read-only navigation and report coverage per page, state and viewport. During the authorized local build, use disposable records or a controlled service to test slow/error responses and known sequences. Record whether the evidence exercises a mock, real query or local persistence. A captured grid can establish border and typography findings. Return separate outcomes for order, completeness, keyboard use and query behavior based on the evidence available. Mark a relevant, unobserved check **Unverified** and state what would resolve it.

In the human report, show the approved table beside the current table from header to paginator, mark the visible discrepancies, then give one expected/actual data example per behavioral failure. Bind rule IDs to the shared implementation and each affected page in the assistant handoff. Recheck the changed consumer and a representative sibling when shared code changes. Carry uninspected pages and unresolved owner decisions into subsequent reports.
