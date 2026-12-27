# Web Style System

**Fix shared styles once. Catch visual mistakes before release.** Web Style System helps Codex, Claude Code and other AI assistants turn your approved design into reusable styles and check how they actually look in a browser. Spend less time repeating the same fixes and more time choosing how your product should look. [Supported assistants](docs/AI-COMPATIBILITY.md)

**[Install the skill →](docs/INSTALLATION.md)** · [Watch the 60-second demo](docs/EXAMPLES.md#watch-the-process-in-60-seconds) · [Try it locally](#try-it-on-cedar-studio) · [☕ Send me a coffee or tea](#support-the-work)

> **V12 preview on `develop`.** New reviews add a second, independent visual audit and a private dashboard that shows what passed, what is open and who acts next. The install link and Cedar Studio examples cover the published four-phase workflow. [Explore the five V12 phases](docs/README.md#the-five-v12-review-phases)

## What V12 adds

**A fresh pair of eyes before release.** In Phase 4, a separate reviewer opens the version you accepted locally, starts with your approved design, and captures new evidence before seeing the first review’s findings. That gives the reviewer a chance to catch a cramped mobile form, a missed page state or a shared style that looks different on one screen. [How the independent audit works](skills/web-style-system/references/independent-cross-validation.md)

- **Fewer approval interruptions.** If the audit finds an issue already covered by your approval, your assistant repairs it and runs the affected checks again. You get a clear request when a fix needs a new decision or reaches beyond what you approved. You still review and accept a changed result before its new independent check.
- **Less time hunting for differences.** Compare the approved design, implemented page and fresh independent capture under the same conditions. The private dashboard groups findings and shows which checks remain open, including screens or states that could not be checked.
- **Less work to pick up where you left off.** Saved decisions, exceptions and valid evidence let you resume a review without starting over. Once the required independent checks pass, you decide separately whether to release.

In a synthetic test, a form matched the approved 8 px label spacing on desktop. The independent reviewer checked the phone layout and found the same gap had shrunk to 3 px. Catching that before release gives you a chance to fix it in the current review instead of reopening the work later. [See the test evidence](V12-PROGRESS.md#implementation-5-validation--december-27-2026)

## See what you get

Explore **Cedar Studio**, a fictional project management app. Compare designs before you approve them, then see which of 61 changes passed review across five pages.

<p align="center">
  <a href="docs/examples/cedar-studio/showcase/visual-guide.pdf"><img src="docs/assets/cedar-guide.png" width="368" alt="Phase 1 · Open the Visual Design Standards Guide PDF. See 16 styles and six page comparisons."></a>
  <a href="docs/examples/cedar-studio/showcase/final-report.pdf"><img src="docs/assets/cedar-results.png" width="368" alt="Phase 4 · Open the Final Results Report PDF. Compare the original design with the finished work."></a>
</p>

<p align="center">
  <a href="docs/examples/cedar-studio/showcase/visual-guide.pdf">Guide PDF</a> ·
  <a href="docs/examples/cedar-studio/showcase/overview.pdf"><strong>One-page summary</strong></a> ·
  <a href="docs/examples/cedar-studio/showcase/final-report.pdf">Full report</a>
</p>

<p align="center">
  <a href="https://github.com/ThoseGormans/web-style-system/raw/refs/heads/main/docs/examples/cedar-studio/showcase/cedar-studio.zip">
    <picture>
      <source media="(max-width: 767px)" srcset="docs/assets/cedar-dashboard-mobile.png">
      <img src="docs/assets/cedar-dashboard.png" width="740" alt="Download the interactive Cedar Studio dashboard, visual guide and all three PDFs in one ZIP.">
    </picture>
  </a>
</p>

**[Download the interactive examples (ZIP)](https://github.com/ThoseGormans/web-style-system/raw/refs/heads/main/docs/examples/cedar-studio/showcase/cedar-studio.zip)** · Unzip the folder and open either HTML file in your browser. No account or installation needed.

- **`guide.html`** — Switch between mobile and desktop to see how the invoice table and settings form fit each screen.
- **`dashboard.html`** — Open **Final results** to see why 58 fixes passed and three still need attention.

## Why install it?

[![Change it once. Check each page. One shared color updates Send order and Save return. Both Cancel buttons keep their blue outline.](docs/assets/shared-action.svg)](docs/v11-2/chrome-158/README.md#shared-color)

On a test site, we changed **one shared color** from blue to plum. **Send order** and **Save return** picked up the change at 320, 768 and 1280 px. Both **Cancel** buttons kept their blue outlines. [Compare all six views](docs/v11-2/chrome-158/README.md).

In a separate test, Web Style System caught an unintended change to **Cancel** and [restored the original stylesheet](docs/v11-2/chrome-158/README.md#rollback-and-dashboard).

**Get the results automatically.** The [final report](docs/FINAL-RESULTS.md) counts a Save button once, even if you check it at three screen sizes. It also shows what you couldn't verify.

**Choose once.** If three forms use three different Save buttons, which one should your assistant copy? Pick the example you like from your own app and use it as the standard for the next page.

**Catch the one that slipped through.** A page can load the right stylesheet and still override a single button. On this sample order form, **Save copy** and **Cancel** both look small. Only one needs a fix.

| Button | Target | Actual |
| --- | --- | --- |
| Save | 16 px | 16 px |
| **Save copy** | **16 px** | **14 px** |
| Cancel | 14 px | 14 px |

**Keep intentional differences.** Your assistant flags the local rule on **Save copy** and leaves **Cancel** at the size you chose. A [private worksheet](docs/OBJECT-WORKSHEET.md) carries your decisions into the next review, even if you switch assistants.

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

## What you get at each step

The published workflow and the Cedar Studio examples follow these four steps. [See the five-step V12 preview](docs/README.md#the-five-v12-review-phases).

1. **[Choose your design](docs/examples/cedar-studio/showcase/visual-guide.pdf).** See your pages side by side. Approve the guide and shared stylesheet or ask for changes.
2. **[Review the audit](docs/process/02-audit.md).** Get one summary of differences and gaps across all accessible pages. Your app stays unchanged.
3. **[Compare the changes](docs/process/03-implement.md).** See the approved design beside the local fixes at the same screen size. Check what still needs work.
4. **[See the results](docs/FINAL-RESULTS.md).** Get a one-page overview, full report and private dashboard automatically. Publishing requires separate permission.

The four original Cedar Studio PDFs follow the review through a simulated release. For the expanded examples, open the [Phase 1 Visual Design Standards Guide](docs/examples/cedar-studio/showcase/visual-guide.pdf) and the [Phase 4 Final Results Report](docs/examples/cedar-studio/showcase/final-report.pdf).

<p align="center">
  <a href="docs/examples/cedar-studio/01-STYLE-STANDARD.pdf"><img src="docs/assets/sample01-preview.png" width="23%" alt="Style standard PDF"></a>
  <a href="docs/examples/cedar-studio/02-PAGE-AUDIT.pdf"><img src="docs/assets/sample02-preview.png" width="23%" alt="Page audit PDF"></a>
  <a href="docs/examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf"><img src="docs/assets/sample03-preview.png" width="23%" alt="Implementation review PDF"></a>
  <a href="docs/examples/cedar-studio/04-RELEASE-HANDOFF.pdf"><img src="docs/assets/sample04-preview.png" width="23%" alt="Release handoff PDF"></a>
</p>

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

[Owner guide](docs/BEGINNERS-GUIDE.md) · [All examples](docs/EXAMPLES.md) · [Process guide](docs/README.md) · [Developer guide](docs/PROJECT.md) · [MIT license](LICENSE)
