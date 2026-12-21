# Web Style System

**Stop fixing the same button on every page.** This skill helps Codex, Claude Code and [other AI assistants](docs/AI-COMPATIBILITY.md) turn your approved design into a shared stylesheet and check the results in a browser.

**[Install the skill →](docs/INSTALLATION.md)** · [Watch the 60-second demo](docs/EXAMPLES.md#watch-the-process-in-60-seconds) · [Try it locally](#try-it-on-cedar-studio) · [☕ Send me a coffee or tea](#support-the-work)

[![Change it once. Check each page. One shared color updates Send order and Save return. Both Cancel buttons keep their blue outline.](docs/assets/shared-action.svg)](docs/v11-2/chrome-158/README.md#shared-color)

On a test site, we changed **one shared color** from blue to plum. **Send order** and **Save return** picked up the change at 320, 768 and 1280 px. Both **Cancel** buttons kept their blue outlines. [Compare all six views](docs/v11-2/chrome-158/README.md).

In a separate test, Web Style System caught an unintended change to **Cancel** and [restored the original stylesheet](docs/v11-2/chrome-158/README.md#rollback-and-dashboard).

## Why install it?

**See what changed.** Every four-phase review now ends with [Final results](docs/FINAL-RESULTS.md). Get a one-page overview, the detailed PDF and a private dashboard automatically. One Save button checked on three screen sizes counts once. Missing evidence stays visible.

**Choose once.** If three forms use three different Save buttons, which one should your assistant copy? Pick the example you like from your own app and use it as the standard for the next page.

**Catch the one that slipped through.** A page can load the right stylesheet and still override a single button. On this sample order form, **Save copy** and **Cancel** both look small. Only one needs a fix.

| Button | Target | Actual |
| --- | --- | --- |
| Save | 16 px | 16 px |
| **Save copy** | **16 px** | **14 px** |
| Cancel | 14 px | 14 px |

**Keep intentional differences.** Your assistant flags the local rule on **Save copy** and leaves **Cancel** at the size you chose. A [private worksheet](docs/OBJECT-WORKSHEET.md) carries your decisions into the next review, even if you switch assistants.

## See the difference on desktop and mobile

Phase 1 now includes a [Visual Design Standards Guide](skills/web-style-system/references/design-guide.md). Open it in a browser or download the PDF. See each style in use, compare whole pages on phones, tablets and desktops, and approve the package once or name an adjustment. The approved examples stay with the stylesheet for the local implementation review and final report.

These screenshots show **Cedar Studio**, a fictional project management app. Select a screenshot to see it at full size.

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

1. **[A style guide](docs/examples/cedar-studio/01-STYLE-STANDARD.pdf).** Choose examples from your running site. Approve the colors, typography, buttons, tables and exceptions you want to reuse.
2. **[A page audit](docs/examples/cedar-studio/02-PAGE-AUDIT.pdf).** Your assistant reviews the pages and states it can access. You get one summary of differences and gaps. The audit leaves your app unchanged.
3. **[A side-by-side review](docs/examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf).** Approve the fixes you want your assistant to apply locally. Compare the result with your reference at the same screen size, state and scroll position.
4. **[A release handoff](docs/examples/cedar-studio/04-RELEASE-HANDOFF.pdf).** See what passed and what remains open. A [private dashboard](docs/process/04-release.md) tracks recurring issues. Any release needs separate permission.

Open the four Cedar Studio PDFs below to follow the review through a simulated release.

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
- **[Check one edit](docs/PAGE-VERIFICATION.md).** “Compare this page with my approved design. Show me any buttons that clip on a phone.”

## Support the work

> I'd get the Save button right on one form, then find a smaller label on the next. I wanted Codex to remember what I'd already approved and show me when something changed.<br>
> — [David Gorman, creator of Web Style System](docs/PROJECT.md#why-i-built-it)

If this skill saved you a few rounds of edits, **[send me a coffee or tea on Venmo](https://venmo.com/u/BeastISNT)**. Thank you!

<a href="https://venmo.com/u/BeastISNT"><img src="docs/assets/venmo-tea.jpg" alt="Scan to send David Gorman a coffee or tea on Venmo" width="220"></a>

---

[Owner guide](docs/BEGINNERS-GUIDE.md) · [All examples](docs/EXAMPLES.md) · [Process guide](docs/README.md) · [Developer guide](docs/PROJECT.md) · [MIT license](LICENSE)
