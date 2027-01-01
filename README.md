# Web Style System

**Fix shared styles once. Catch visual mistakes before release.** Web Style System helps Codex, Claude Code and other assistants reuse your approved styles, check the rendered result and remember your decisions.

**[See the independent audit](#what-v12-adds)** · [Install the skill](docs/INSTALLATION.md) · [Watch the 60-second demo](docs/EXAMPLES.md#watch-the-process-in-60-seconds)

<picture>
  <source media="(max-width: 600px)" srcset="docs/assets/v12-visual-review-mobile.webp">
  <img src="docs/assets/v12-visual-review.webp" alt="Web Style System V12. The fictional Cedar Workshop dashboard shows all five owner phases, the next action and whether release is eligible or permitted.">
</picture>

**New in V12.** Independent Cross-Validation gives new reviews a second visual audit in Phase 4. In Phase 5, you decide whether to release. Earlier reviews keep their original four-phase workflow. [V12 owner guide](docs/README.md#the-five-v12-review-phases)

## What V12 adds

**A second review starts from your approved design.** A separate reviewer opens the version you accepted locally and records fresh browser evidence before reading the first review’s conclusions. That can uncover a cramped mobile layout or a page state the first reviewer missed. [Independent audit procedure](skills/web-style-system/references/independent-cross-validation.md)

### See what the first check missed

<a href="docs/assets/v12-independent-audit.webp">
  <picture>
    <source media="(max-width: 600px)" srcset="docs/assets/v12-independent-audit-mobile.webp">
    <img src="docs/assets/v12-independent-audit.webp" alt="Open the full-size comparison. Synthetic Cedar Studio booking form: 16 pixels between buttons in the approved reference, 10 in the independent capture, and 16 after repair and recheck.">
  </picture>
</a>

In this synthetic booking test, a simulated first check reported a match. The independent browser capture found **10 px** between the buttons where the approved design called for **16 px**. After the repair, the fresh capture matched the approved screenshot. All three views used the same 480 × 640 viewport, form state and scroll position. [Validation record](V12-PROGRESS.md#implementation-6-validation--december-27-2026)

### Spend less time chasing fixes

- **Fewer approval interruptions.** Your assistant fixes and rechecks issues you’ve already approved. It asks before a repair that needs a new decision or goes beyond the agreed scope. You accept a changed result before its fresh independent check.
- **Fewer pages to open yourself.** Compare the approved design, implementation and independent evidence in one review. The private dashboard shows what passed, what is open and what to do next.
- **Less work to pick up where you left off.** Saved decisions, exceptions and valid checks carry forward when you resume. Once the required independent checks pass, you decide separately whether to release.

## Three shortcuts for everyday edits

**“Check my changes.”** In V12.2, Quick Design Check shows the latest changes to text, cards, buttons and spacing, even if you have a saved review. One repeated issue gets one explanation, with links to the evidence.

For example, if two pages use a 10 px gap where you approved 16 px, you see one shared issue and both page names. You can also see which screen sizes still need checking and which design choices to keep.

After a fix, ask **“What changed since the last check?”** The dashboard and handoff show what now matches, what’s new and what still differs. If you rechecked only one of those two pages, the other stays on your list. Confirmed accessibility problems appear first.

**“Where did we leave off?”** Automatic Session Handoff saves the checked pages, choices to keep, missing checks and next step alongside your private dashboard. The separate reviewer still starts fresh.

**[Open the two-page Quick Design Check and Automatic Session Handoff (PDF)](examples/quick-check/quick-check.pdf)** · [Read the example online](examples/quick-check/README.md) · [How this fits into a review](skills/web-style-system/references/quick-check.md)

## What you get at each step

1. **Define Visual Standards.** Choose how shared components should look and save your exceptions.
2. **Audit Application.** See where the app differs from your design and choose which fixes to authorize.
3. **Implement and Verify.** Compare the authorized changes with your design and accept the local result.
4. **Independent Cross-Validation.** Get fresh visual evidence and repairs within your approved scope.
5. **Release and Protect.** Review the private results and decide whether to release or update project instructions.

[Explore the five owner phases](docs/README.md#the-five-v12-review-phases) · [See the six-phase development record](V12-PROGRESS.md)

## See what you get

In **Cedar Studio**, a fictional project management app, 58 of 61 changes matched the approved design. See the three that still need work and what the next assistant should check.

The PDFs preserve the original four-phase results. The V12.2 guide and full report also show how an independent reviewer caught a spacing issue in a separate booking test.

<p align="center">
  <a href="docs/examples/cedar-studio/showcase/visual-guide.pdf"><img src="docs/assets/cedar-guide.png" width="368" alt="Open the Visual Design Standards Guide PDF. See 16 styles and six page comparisons."></a>
  <a href="docs/examples/cedar-studio/showcase/final-report.pdf"><img src="docs/assets/cedar-results.png" width="368" alt="Open the Final Results Report PDF. See the three remaining differences and the sample handoff."></a>
</p>

<p align="center">
  <a href="docs/examples/cedar-studio/showcase/visual-guide.pdf">Guide PDF</a> ·
  <a href="docs/examples/cedar-studio/showcase/overview.pdf"><strong>One-page summary</strong></a> ·
  <a href="docs/examples/cedar-studio/showcase/final-report.pdf">Full report</a>
</p>

<p align="center">
  <a href="docs/examples/cedar-studio/showcase/cedar-studio.zip">
    <picture>
      <source media="(max-width: 767px)" srcset="docs/assets/cedar-dashboard-mobile.png">
      <img src="docs/assets/cedar-dashboard.png" width="740" alt="Download the Cedar Studio dashboard, interactive guide and four example PDFs in one ZIP.">
    </picture>
  </a>
</p>

**[Get all four PDFs and the interactive examples (ZIP)](docs/examples/cedar-studio/showcase/cedar-studio.zip)** · Download the file, unzip the folder and open `START-HERE.txt`. No account or installation needed.

- **`guide.html`** — Switch between mobile and desktop to see how the invoice table and settings form fit each screen.
- **`dashboard.html`** — Open **Issues** for the three remaining differences or **Final results** for the counts and PDFs.

## Why install it?

[![Change it once. Check each page. One shared color updates Send order and Save return. Both Cancel buttons keep their blue outline.](docs/assets/shared-action.svg)](docs/v11-2/chrome-158/README.md#shared-color)

On a test site, we changed **one shared color** from blue to plum. **Send order** and **Save return** picked up the change at 320, 768 and 1280 px. Both **Cancel** buttons kept their blue outlines. [Compare all six views](docs/v11-2/chrome-158/README.md).

In a separate test, Web Style System caught an unintended change to **Cancel** and [restored the original stylesheet](docs/v11-2/chrome-158/README.md#rollback-and-dashboard).

Choose the design once, then keep the differences you intended. A private worksheet saves your style decisions, and the final report counts an updated button once across multiple screen sizes while keeping coverage gaps visible. [Style worksheet](docs/OBJECT-WORKSHEET.md) · [Final results](docs/FINAL-RESULTS.md)

## See the difference on desktop and mobile

The dashboard sample leaves three issues open. The original Cedar Studio walkthrough below shows the finished layout, including the fix for **Due this week**. Select a screenshot to see it at full size.

### Line up the dashboard cards

The **Due this week** card sits 13 px below its neighbors. The [shared stylesheet](examples/cedar-studio/styles.css) lines up all three cards and increases the caption size from 13 to 16 px. The figures stay the same.

| Before · Dashboard | After · Dashboard |
| :---: | :---: |
| [![The Due this week card sits lower than Active projects and Awaiting payment.](docs/assets/screenshots/before-overview-desktop.jpg)](docs/assets/screenshots/before-overview-desktop.jpg) | [![All three cards align, with larger captions below the same figures.](docs/assets/screenshots/after-overview-desktop.jpg)](docs/assets/screenshots/after-overview-desktop.jpg) |

### Make a form easier to read on a phone

At 390 px wide, **Studio name** and **Owner name** share a cramped row. With an approved layout change, each field gets its own row and the labels grow from 14 to 16 px. The values, required fields and tab order stay the same.

| Before · Mobile form | After · Mobile form |
| :---: | :---: |
| [<img src="docs/assets/screenshots/before-settings-mobile.jpg" width="260" alt="Studio name and Owner name sit side by side above small help text.">](docs/assets/screenshots/before-settings-mobile.jpg) | [<img src="docs/assets/screenshots/after-settings-mobile.jpg" width="260" alt="Studio name and Owner name stack vertically, with more room for labels and help text.">](docs/assets/screenshots/after-settings-mobile.jpg) |

[See how an underline reveals a link](docs/examples/cedar-studio/owner-review/README.md) · [Compare a 26 px heading with a 14 px version](docs/process/04-release.md#see-the-exact-difference)

### Try it on Cedar Studio

Run the sample site from the repository root with Node.js 22 or later. You can explore all five pages without an account.

```sh
npm run demo:site
```

Open the [original dashboard](http://127.0.0.1:4369/examples/cedar-studio/before/overview.html) and the [updated dashboard](http://127.0.0.1:4369/examples/cedar-studio/after/overview.html). Visit **Settings** on both and narrow the browser to phone width.

[Read the original four-phase Cedar Studio walkthrough](docs/examples/cedar-studio/README.md), including the simulated release.

## Start with your own site

[Install Web Style System](docs/INSTALLATION.md) and open a fresh assistant session in your project. Start with a review in your own words or use this prompt.

> Start Web Style System. Show me where my pages differ. Ask before changing my design.

Once you've approved a style guide, try these requests.

- **Build a new page.** “Use our Orders table style for Returns. Keep the filters and row actions we agreed on.”
- **Compare formats.** “Show me the same invoice in the PDF and the email. Do the total and due date match?”
- **[Check one edit](docs/PAGE-VERIFICATION.md#the-short-request).** “Compare this page with my approved design. Show me any buttons that clip on a phone.”

## Support the work

> I'd get the Save button right on one form, then find a smaller label on the next. I wanted Codex to remember what I'd already approved and show me when something changed.<br>
> — [David Gorman, creator of Web Style System](docs/PROJECT.md#why-i-built-it)

If this skill saved you a few rounds of edits, **[send me a coffee or tea on Venmo](https://venmo.com/u/BeastISNT)**. Thank you!

<a href="https://venmo.com/u/BeastISNT"><img src="docs/assets/venmo-tea.jpg" alt="Scan to send David Gorman a coffee or tea on Venmo" width="220"></a>

---

[Owner guide](docs/BEGINNERS-GUIDE.md) · [Supported assistants](docs/AI-COMPATIBILITY.md) · [All examples](docs/EXAMPLES.md) · [Process guide](docs/README.md) · [Developer guide](docs/PROJECT.md) · [MIT license](LICENSE)
