# Show the page change in chat

Use the existing [Verify evidence ledger](verify.md#reports-for-this-iteration) and its illustrated report. Give the owner a visual for each edited page in the current iteration. A comparison between two versions answers a different question from a comparison with the approved style.

| Owner’s question | Left panel | Right panel |
| --- | --- | --- |
| Does this page follow our style? | **Approved reference** with its version and approved page or component scope | **After this edit** from the final local candidate |
| What changed in this iteration? | **Before this edit** from the immediately preceding local candidate, when available | **After this edit** from the same final candidate as above |

Before editing, capture the current page when feasible. For a new page or a change already underway, identify any missing baseline. Show the approved/actual comparison even when there is no before image. A before image can serve both purposes only if its identity and scope match the approved reference.

1. Use sanitized captures. Bind the final capture to its source checkpoint and the reference to the applicable Phase 1 approval. Record each image’s SHA-256 and actual engine, viewport, scale, fixture, role, theme, state and scroll context. For component crops, compare the same object and capture region, including its complete label. Check the evidence and measurements before choosing comparable panels.
2. In the [existing atlas manifest](workflow.md#annotated-visual-atlas-pdf-helper), use a sheet for each available pair. Set `sheet.image` to the actual after-edit capture, `sheet.status` to `After this edit`, and `sheet.reference.image` to the left-hand capture. Set `sheet.reference.label` to `Approved reference · <version>` or `Before this edit`. Use distinct sheet IDs and informative titles. Put capture conditions, discrepancies and coverage limits in the notes or captions. Record rule outcomes in the report. The renderer arranges the images at a common coordinate scale. The assistant verifies their provenance and comparability.
3. Generate the report and its page images using fresh output paths. Run these commands from the skill directory with paths to the project’s private working folder:

   ```sh
   python scripts/render-visual-atlas.py RUN/atlas.json --out RUN/PAGE-VERIFICATION.pdf
   python scripts/guided_packages.py render-inspection RUN/PAGE-VERIFICATION.pdf --out RUN/inspection
   ```

4. Open the final page images at readable size. Locate the page with the two labeled screenshots and check its panel order, text, crop and scale. The first page is usually the cover. Use the actual `inspection/page-N.png` for the comparison; `N` is its one-based page number. Record the inspection of every report page and use the hashes in `inspection/inspection.json` to identify the final PDF and page image. The PNG is a presentation of the original captures and counts only as a report page.
5. Display the comparison inline in the user’s client. Add one sentence about the visible change, the scoped result and direct links to the full-size image and PDF. For multiple edited pages, identify each page and its visual. If an inline image fails, use a viewable attachment or working image link. Keep any shared copy within the project’s privacy rules.

If images differ in fixture, crop, viewport or state, recapture when possible. Otherwise label the difference, show available views separately when useful and mark the unsupported comparison **Unverified**. If the PDF tooling is unavailable, show the permitted original screenshots together with their labels and links, and record the pending PDF inspection. If no actual render is available, describe the visual gap and its cause. A mockup or an earlier report page cannot establish the appearance of this edit.
