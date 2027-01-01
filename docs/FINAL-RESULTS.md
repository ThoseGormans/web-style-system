# What changed in my application?

In V12.2, Phase 5 follows the independent check. Your assistant gives you a summary, a one-page PDF, a detailed PDF and the private dashboard. Earlier four-phase reviews deliver these in Phase 4. The report explains what changed, how much was verified and what needs attention.

**See a sample from Cedar Studio.** Open the [one-page overview](examples/cedar-studio/showcase/overview.pdf), [full report](examples/cedar-studio/showcase/final-report.pdf) or [interactive dashboard](examples/cedar-studio/README.md#explore-the-design-guide-and-results). The original review found 58 of 61 changes matched. Page 6 shows how to hand off the three remaining differences. Page 7 shows the independent check in a separate booking test.

**One button is one object.** Changing its color and text size and checking it on a phone and a computer counts as one update. If two pages use the same Save button, you can see both changed objects and the single shared definition behind them.

**Open Final results on the dashboard** to see before and after comparisons, explore categories, compare earlier reviews and open the PDFs. Coverage means the share of recorded objects that passed verification. Compliance compares the same objects checked both times. A high score can coexist with coverage gaps. Look for any missing checks before deciding what to do next.

In V12, final results belong to Phase 5. A review waiting for an independent check stays open. Historical reports keep their original numbers and evidence. [Five V12 review phases](README.md#the-five-v12-review-phases)

**Unknown means the evidence is missing.** Older reviews may tell you what you approved without showing how many objects actually changed. Your approvals stay in place. A blocked release still gets a report explaining the limit.

The private dashboard lives in `.local/web-style-system/v2/dashboard.html` inside the reviewed project. Keep the nearby `final-results` folder with it. A completed outcome or follow-up check refreshes the dashboard. Later edits use the existing verification settings. A report does not turn on background checks or authorize a release.

[How measurements work](../skills/web-style-system/references/final-results.md) · [Source counting](../skills/web-style-system/references/results-styles.md) · [Owner message](../skills/web-style-system/templates/FINAL-RESULTS.md)

## Validation

Use synthetic projects and the existing Python PDF tools. From the repository root run:

```text
python -B -m unittest discover -s tests -p "results*_test.py"
python -B -m unittest discover -s tests -p "phase4*_test.py"
python -B -m unittest discover -s tests -p "guided*_test.py"
node --test tests/results_dashboard.test.mjs
```

1. Check the complete four-phase flow. Confirm that multiple widths, properties and appearances keep one identity and different pages retain separate identities. Test a dialog, output and repeated shared definition.
2. Check blocked access, partial evidence, pre-tracking approvals, missing PDF support, altered images and interrupted publication. A local retry must preserve earlier evidence and never deliver again.
3. Inspect both PDFs at normal scale. Compare the single overview to page one of the detailed version. Check charts, labels, time units, page breaks, image pairs, missing counts and the status of delivery and protection.
4. Open the dashboard offline on phone and desktop. Compare to the previous version at the same width, keyboard through the controls, test the links and preserve edit filters. Changes to history must stay within the same project and data mode.
5. Run the complete Python and Node regression suites before distribution. Report unavailable tools and skipped checks separately.
