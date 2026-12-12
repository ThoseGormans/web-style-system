# F-06 · Can readers tell that “Botanical identity” opens a project?

**Decision pending** · Cedar Studio · Phase 2 · LINK-01 · Style 1.0.0

**Scope** · Projects / first project link / default view

The name looks like plain text. An underline helps readers see which name opens the project.

**Recommendation** · Underline the link and use the existing green. Keep the 16 px label and its project.html destination.

| Current · no underline | Reference · green underline |
| --- | --- |
| [![Botanical identity appears as plain text in the first row](before-projects-mobile.jpg)](before-projects-mobile.jpg) | [![Botanical identity has a visible underline in the first row](after-projects-mobile.jpg)](after-projects-mobile.jpg) |

**Your choice** · Select F-06, request a revision or defer it. This choice covers only the first link. Implementation requires separate approval.

## What the evidence covers

The archived views use the same 390 × 844 viewport and scroll position. Both JPEGs measure 375 × 811 pixels. Compare the first row at the same scale.

This fictional example covers **1 of 6 links**. The remaining 5 links, lower page content, keyboard use and touch behavior still need checks. The audit remains partial, with no owner acceptance or implementation approval.

The [current record](page-audit.json) uses `page-audit/1.0`. The [historical walkthrough](../README.md) and [original ledger](../../../../examples/cedar-studio/page-audit.json) remain unchanged.

## Build the review locally

Use Node.js 22+, Python 3.11+ and the [PDF tools](../../../README.md#rebuild-the-example-documents). Run these commands in a POSIX shell from the repository root. Each run copies the evidence into a fresh temporary folder.

```sh
(
  set -eu
  sample=docs/examples/cedar-studio/owner-review
  scripts=skills/web-style-system/scripts
  out=$(mktemp -d)
  cp "$sample"/page-audit.json "$sample"/*.jpg "$out/"
  record="$out/page-audit.json"
  node "$scripts/page-audit.mjs" validate "$record"
  node "$scripts/page-audit.mjs" summary "$record"
  node "$scripts/page-audit.mjs" render "$record" --out "$out"
  python "$scripts/render-page-audit-pdf.py" "$record" --out "$out/PAGE-AUDIT.pdf"
  printf 'Review folder %s\n' "$out"
)
```

Open `PAGE-AUDIT.pdf` or `AFFECTED-PAGES.html` in the printed folder to review the full example.
