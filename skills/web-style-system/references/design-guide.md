# The Phase 1 Visual Design Standards Guide

Generate this guide for every application before the final design decision. Work privately from application layouts, components, brand assets and representative synthetic records. Leave the application untouched. The owner should see the design, understand the exceptions and be able to decide once.

## What belongs in the guide

1. **Brand and styles.** Link every approved or proposed rule to its rendered appearance and a sentence explaining when to use it. Record the palette, typography, sizes and weights, headings and text, icons, primary, secondary, destructive and icon actions, navigation, tabs, breadcrumbs, selection controls, fields, forms, tables, headers, pagination, page sizes, cards, panels, dialogs, confirmations, alerts and notifications. Include borders, spacing, padding, alignment, responsive variants, focus, hover, selected and disabled states. Preserve intentional exceptions and meaningful colors. Use the real measured state and capture for each variant. For styles absent from the sample pages supply a dedicated worksheet specimen.
2. **Complete examples.** Include representative home, dashboard, menu, list, search, table, add, edit, detail, settings and confirmation views as applicable. Cover report and document layouts, emails, PDFs and print outputs in their actual renderers. Show the whole composition. Never promote an isolated crop to a page. Verify overflow regions separately. Include all page and view inventory entries in the appendix, including unseen states.
3. **Current and proposed.** Compare the same data, role, state, theme, viewport, engine and scroll position side by side on desktop, tablet and mobile. Provide short numbered observations about meaningful differences. Verify actions, navigation, icons, wording, wrapping, alignment, focus and behavior against the actual reference. Preserve explicit decisions. Label simulations and blocked interactions honestly.
4. **Coverage.** Use the linked coverage register to visit each style, specimen and applicable sample. Check for missing or conflicting rules, unresolved views, approved exceptions and unrepresented page families. Capture extra examples until every selected style is shown. Keep outstanding decisions and inaccessible checks visible. Never count sample pages as inspected application objects.

## Visual details

New guided worksheets use `worksheet.standardVersion` set to `visual-standards/1`. Follow the [visual standards](visual-standards.md) to record each rule’s `visualStandards` entries. Preserve earlier guides, approvals and checkpoints in their original format. Never fill a missing target or tolerance from a screenshot, a common pattern or an unrelated project.

Show **Current** and **Proposed** side by side at the same scale for both the page and its relevant details. Include both objects when explaining their spacing or alignment. Name the view, screen size and state. Explain what changes and why it matters. Keep unavailable comparisons and unverified details visible and outside the approval.

## Build automatically

The assistant does this with the [worksheet procedure](phase-one-source-and-visual.md) and [capture instructions](design-capture.md). Use a fresh, ignored review directory and the existing authorized tools. Keep every earlier version. Never send screenshots, files or application data to external services. Review every snapshot for private data. Copy only synthetic content into the isolated renderer.

For browser layouts, prepare a private plan in WORK/snapshot/plan.json. The build helper writes the worksheet's exact candidate CSS beside the plan if absent, renders both sides offline, binds the resulting receipts into a fresh worksheet and builds both guides. Use the printed worksheet path for all further actions. Use the existing browser channel. In the example the version is v1.

```sh
python scripts/stage1.py build WORK/worksheet.json --guide-plan snapshot/plan.json --channel chrome --packs PACKS
python scripts/stage1.py render-pages WORK/previews-v1.json --packs PACKS --out WORK/atlas-check
python scripts/stage1.py render-guide WORK/previews-v1.json --packs PACKS --out WORK/guide-check
```

For native outputs, dynamic states or mixed projects use the matching authorized local renderer. Combine the checked records in one private preview.json with relative paths under its directory. Add `worksheet.designPreviews` with `path` relative to the worksheet and `sha256` of that file. Run the same build without the plan flag, then both inspections with that worksheet. Never load application scripts into the static renderer. Use disposable authorized application flows for interactions. Record inaccessible presentations as gaps. Do not present unverified samples as complete.

The guide uses the checked canonical CSS, measured boxes and actual pixels. The offline HTML embeds its images. Keep the PDF alongside it for download. DESIGN-COVERAGE.json records the source of each specimen, its bounds, links, inventories, decisions, sample conditions and image hashes. The original detailed STYLE-STANDARD.pdf and decision register remain available for focused adjustments.

## Inspect and present

- Inspect every raster in both inspection folders. In each inspection.json identify the reviewer and set each page's readability, clipping and imagesAndAnnotations to pass only after checking that page. Confirm that page splits preserve text and that captions and links are legible.
- Open the HTML locally. Check layout and the embedded screenshots against the sources at 100%, desktop, tablet and mobile. Check filters, zoom, keyboard navigation, focus, links and the PDF download. Test the actual application interactions separately in an authorized isolated environment. Record limitations in the evidence.
- When present, open **Visual details** (`#standards`) and check the corresponding PDF pages. Verify that the crops identify the right objects and that both sets of values, units, directions and any allowed variation agree with the underlying evidence. Repeat the page and detail checks after a revision.
- In the guide inspection set only observed passes to true for html, accuracy, responsive, overflow, wrapping, alignment, preservation and pdfReadable. Keep the generated hashes and page IDs intact. Correct issues and repeat affected checks before presentation.

```sh
python scripts/stage1.py verify WORK/previews-v1.json --packs PACKS --inspection WORK/atlas-check/inspection.json --guide-inspection WORK/guide-check/inspection.json
```

Add `guideInspection` to the Phase 1 bundle descriptor alongside `manifest`, `folder` and `inspection`. All are project-relative. Use the [guided records](guided-records.md) and [owner message](../templates/DESIGN-GUIDE.md). Once `present` has verified the complete package, run `guided.py next` and `guided.py owner`. Give the summary, links, real comparison, exceptions, outstanding decisions and coverage limits in one response. No extra approval per page, example or breakpoint.

For an untouched proposal, record `approve-guide` with the current revision, actual reply, messageRef and advance. The command binds the exact delivered package, uses only the displayed scopes and accepts no narrower selection. “Approved” alone freezes the package and waits. Advance only on an explicit request to start Phase 2. Always respect an audit-only limit. If the owner wants individual adjustments, use the normal grouped decisions, reopening only affected choices. Reconcile decisions into a new version, refresh affected previews, check all artifacts and use the existing `final` and `approve` events. A narrower selection needs a rebuilt guide and stylesheet. Never change the frozen files to update their labels. The approval record makes the reviewed proposal official.

The owner message links to **Where the styles apply**. This private record lists decision terms, scopes and reviewed uses, including pages beyond the samples. An approval of the original or revised guide requires delivery of that exact version. Never add IDs, alternative choices or scope overrides to `approve-guide`. After adjustments, present the revised scope with the guide once. Keep the earlier approval and its exceptions. Show exactly which uses the amendment would change. Give one copyable reply when a decision is needed.

## Use the approved baseline

Phase 2 receives the frozen page references with the approved rules. Verify every hash and every applicable occurrence. A sample is never authority to edit an unrelated page. Historical approvals without these files retain their original scope. Disclose any absent evidence. Never reconstruct or silently replace an old baseline.

For Phase 3 compare every approved page, including outputs, with an independent measured local implementation under the identical context. The seed's `approvedPages` lists the IDs, contexts, expected full bounds and proposed receipts. Supply one `guideComparisons` row per ID in the implementation ledger, separate from the finding-level checks.

```json
{"id":"billing-open-mobile","measurement":"review/actual/mobile.json","accuracy":true,"overflow":true,"wrapping":true,"alignment":true,"preservation":true}
```

Each measurement follows the existing implementation evidence contract. Bind the actual image to the current source checkpoint, exact context, viewport, scroll and full imageBounds at rasterScale 1. Attach its project-relative path to visualEvidence. Inspect pixels and operations. Only genuine browser-rendering or dynamic-data variations may have a corresponding `reason` and plain-language `differences`. Correct other differences and recapture. Never reuse a Phase 1 file as a local implementation. Report blockers if a required view cannot be verified.

Show approved and implemented pages together during local review. At release include representative pairs by device in [Final results](final-results.md), separately from original versus updated comparisons. Keep the source history private and intact.
