# Examples and sample reports

[Web Style System](../README.md) · [Owner guide](BEGINNERS-GUIDE.md) · [5 phases](README.md) · [Installation](INSTALLATION.md) · [Technical guide](PROJECT.md)

**[Quick Design Check and Automatic Session Handoff (PDF)](../examples/quick-check/quick-check.pdf)** · See one spacing fix across two pages, then see what happens when you recheck just one. [Read the example online](../examples/quick-check/README.md).

[Video](#watch-the-process-in-60-seconds) · [Sample reports](#see-the-owner-facing-documents) · [Local demo](#try-the-fictional-site-locally) · [What gets checked](#what-consistency-includes)

## Start with Cedar Studio

The interactive examples preserve a fictional four-phase review. The V12.2 PDFs explain today’s five phases and show the independent check in a separate booking test.

**Before you approve**, open the [Visual Design Standards Guide](examples/cedar-studio/showcase/visual-guide.pdf). Its six previews show two pages, Invoices and Settings, on a phone, tablet and computer.

**After the changes**, open the [one-page summary](examples/cedar-studio/showcase/overview.pdf) or [Final Results Report](examples/cedar-studio/showcase/final-report.pdf). In this fictional review, 58 of 61 changes matched the design. Two page titles and one dashboard card still need attention.

[Download the interactive guide and dashboard](examples/cedar-studio/showcase/cedar-studio.zip). Unzip the folder and open `guide.html` or `dashboard.html`. Choose **Issues** to see the three differences or **Final results** for the counts and PDFs.

## 1 change, 6 views

We changed 1 shared color on a test site. **Send order** and **Save return** changed at 320, 768 and 1280 pixels.
Both **Cancel** buttons kept their original style.

In a separate test, we changed Cancel outside the approved scope.
Web Style System caught the difference and restored the previous stylesheet.

[Compare all 6 views](v11-2/chrome-158/README.md) · [Inspect the rollback test](V11-2-VALIDATION.md) · [See the test dashboard](v11-2/chrome-158/dashboard-1500.png)

## See a change before you approve it

[Compare the approved 26px heading with a 14px version](process/04-release.md#see-the-exact-difference).
The review explains how smaller text affects readability and recommends a shared fix.


Open the [Cedar Studio link comparison](examples/cedar-studio/owner-review/README.md).
The first project name looks like ordinary text. The proposed underline shows readers where to open the project.
The label stays at 16 pixels. The destination stays the same.

Choose the change, request a revision or leave the link as it is.
The assistant needs your permission before it can apply the change.

## Follow a review from start to finish

1. **Define.** Approve the complete guide and stylesheet or name the changes you want.
2. **Audit.** Your assistant checks all accessible pages without editing them. You get one summary of differences and limits.
3. **Implement.** Compare the approved design with the local changes. Your assistant rechecks anything you ask it to fix.
4. **Check independently.** A second reviewer checks the accepted version without seeing the first reviewer’s conclusions.
5. **Release and protect.** Review the [results and dashboard](FINAL-RESULTS.md). Decide whether to publish and how to keep future changes consistent.

Each report separates observations, proposals, approvals and verified results. You have the final say on how the pages look and work.

The handoff records your decisions for the next phase. New files use `AI-…` names. The `CODEX-…` names in the older examples still work. If you switch assistants, the same approved version, decisions and permissions apply.

## Watch the process in 60 seconds

[![Watch the Web Style System explainer](video/preview.png)](video/web-style-system-linkedin-60s.mp4)

The 1080p video follows Cedar Studio through the original four phases and opens a sample review PDF. It includes synthetic narration, original instrumental music and on-screen explanations. [Watch or download the LinkedIn MP4](video/web-style-system-linkedin-60s.mp4)

[Spoken-word captions](video/web-style-system-linkedin-60s.srt) · [Narration script](video/NARRATION.md) · [Silent version](video/web-style-system-60s.mp4) · [Editable source and build instructions](../tools/video/VIDEO-BUILD.md)

## See the owner-facing documents

The original walkthrough below shows the finished card layout. The newer [dashboard example](#start-with-cedar-studio) deliberately leaves that card open for review.

| Original example | Sample instructions |
| --- | --- |
| [Style Standard PDF](examples/cedar-studio/01-STYLE-STANDARD.pdf) | [Audit prompt](examples/cedar-studio/01-CODEX-AUDIT-PROMPT.md) |
| [Page Audit PDF](examples/cedar-studio/02-PAGE-AUDIT.pdf) | [Implementation prompt](examples/cedar-studio/02-CODEX-IMPLEMENTATION-PROMPT.md) |
| [Implementation Review PDF](examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf) | [Release prompt](examples/cedar-studio/03-CODEX-RELEASE-PROMPT.md) |
| [Release Handoff PDF](examples/cedar-studio/04-RELEASE-HANDOFF.pdf) | [Continuation prompt](examples/cedar-studio/04-CODEX-CONTINUATION-PROMPT.md) |

The [4 illustrated sample reports](README.md#see-the-complete-fictional-example) use the original Codex filenames from release 0.3.1.
You can open the PDFs offline. The sample covers a fictional project and a simulated release.
Its approvals apply only to Cedar Studio. It does not establish live Claude Code execution.

## Try the fictional site locally

Start the demo from the root of your Web Style System checkout.

```sh
npm run demo:site
```

Choose Overview, Projects, Project details, Invoices or Studio settings. The matching pages in `before/` and `after/` use the same content and interactions. Try comparing the Invoices table in both versions. [Open Cedar Studio locally](http://127.0.0.1:4369/examples/cedar-studio/after/overview.html)

The original pages have deliberate inconsistencies. The demo runs without a backend or real accounts. It saves no changes and processes no payments. The walkthrough links each phase to its style version, PDF and prompt. [Cedar Studio walkthrough](examples/cedar-studio/README.md)

## What consistency includes

| Element | What you approve | What the assistant checks |
| --- | --- | --- |
| Brand and theme | Colors for backgrounds, accents and status messages. Contrast requirements for each theme. | Does each color serve its intended purpose? |
| Typography | Heading levels H1, H2 and H3. Font, weight, line height and one body size for ordinary text, including table, chart, form and button labels. You can name exceptions. | Does a heading introduce a section? Is the rendered text the right size, legible and free of clipping? |
| Controls and links | Primary, secondary and destructive actions. Selected, disabled and focus states. | Can you recognize a link, tell which buttons are available and see that Cancel is an enabled secondary action? |
| Tables and pagination | Borders, headers, rows, totals and alignment for each table type. Default page size, size choices and navigation states. | Do two pages using the same table style match? With known records, are the ranges, row order and page boundaries correct? |
| Text, dates and money | Formats for each field. Store event times in UTC and display them in the chosen time zone. Keep calendar dates on the same day and format each amount in its own currency for the approved locale. | Does a known value agree across a list, detail view and report? What evidence supports how it's stored or calculated? |
| Spacing and alignment | Which cards or fields should line up and how widths and gaps change across screen sizes. | Do related elements align and fit at the approved text size? |
| Headers and footers | Logo, icons and navigation for each layout and screen size. | Does a repeated header or footer keep the same placement across pages? |
| Forms, charts and feedback | Labels, help text, errors, legends, images, icons and dialogs. Loading, empty and recovery states. | Does each state fit? Can you tell when a value is unknown or a request has failed? |

Two pages that use the same table should look and behave alike. A financial report can still have its own table design. You decide which elements should match and which differences serve a purpose.

On an existing page, the default *format review* preserves the layout. To change spacing, dimensions, table structure or the page frame, approve the specific *component alignment* rules first. Both modes protect your content, icons, meaningful background colors, routes, validation, permissions and workflows. [Scope and consistency rules](../skills/web-style-system/references/consistency.md)

For examples of the decisions you'll make in Phase 1, see the [component guide](../skills/web-style-system/references/component-standard.md) and [illustrated Cedar Studio worksheet (PDF)](examples/cedar-studio/COMPONENT-DECISIONS.pdf).
