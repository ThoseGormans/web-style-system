# Project and technical guide

[Web Style System](../README.md) · [Owner guide](BEGINNERS-GUIDE.md) · [Review phases](README.md) · [Examples](EXAMPLES.md) · [Installation](INSTALLATION.md)

[Features](#features-and-evidence) · [Testing](#develop-and-validate) · [Security](#contributing-and-security) · [Credits](#inspiration-and-credits) · [License](#license-and-citation)

## Why I built it

I built this because I kept fixing the same details on different pages. I'd get the Save button right on one form, then find a smaller label on the next. I wanted Codex to remember what I'd already approved and show me when something changed. [David Gorman](https://www.linkedin.com/in/davidlgorman/)

## Features and evidence

Use [main](https://github.com/ThoseGormans/web-style-system/tree/main) for installation. Development features can differ from the published version.
Check the [validation record](../VALIDATION.md) for the scope of each result.

V12 adds a separate visual review in Phase 4 and moves release and protection to Phase 5. Fresh captures can reveal issues the first pass missed. The assistant repairs and rechecks issues covered by the owner’s existing approval in the same review. The private dashboard shows the next action and keeps release permission separate. Earlier reviews keep their original steps. [V12 owner workflow](README.md#the-five-v12-review-phases) · [Validation record](../V12-PROGRESS.md)

In earlier reviews [Phase 4 design protection](../skills/web-style-system/references/phase4-protection.md) starts a private dashboard, reviews existing project rules and records authorized choices.
[See an example](process/04-release.md#see-the-exact-difference) of a visible heading difference.

Say “Start Web Style System” to resume the selected project. The [design guide](../skills/web-style-system/references/design-guide.md) records the approved design. [Final results](FINAL-RESULTS.md) compare it with the local implementation, including any gaps. See [downloadable examples](../README.md#see-what-you-get).

### Earlier versions and optional features

[Check installation](../skills/web-style-system/references/installation.md) · [Find sources and routes](../skills/web-style-system/references/project-discovery.md) · [Resume the workflow](../skills/web-style-system/references/owner-flow.md) · [Test results and limits](V11-4-VALIDATION.md)

For each authorized update, review the approved component, shared stylesheet and active exceptions.
Check affected consumers and keep incomplete measurements visible. [Shared style guidance](../skills/web-style-system/references/central-styles.md)
The assistant first shows the proposed standard, affected pages and open decisions.
[Owner guide](BEGINNERS-GUIDE.md) · [Style Health](V11-2-KPI.md) · [Results and comparisons](V11-2-VALIDATION.md)

[V10 enterprise governance](../skills/web-style-system/references/enterprise.md) adds optional local policy reviews, separate application decisions, an executive dashboard and scoped offline exports. See [policy operations](V10-POLICY.md), [measures](V10-KPI.md) and [timing results](V10-SCALE.md). Verified enterprise identity is unavailable. Fictional exercises grant no real authority.

[V9 local application management](../skills/web-style-system/references/portfolio.md) adds optional registration, isolated evidence summaries and a read-only portfolio. [Try three fictional applications](../examples/verify-v9/README.md), [preview shared standards](V9-STANDARDS.md) or [inspect acceptance evidence](V9-ACCEPTANCE.md). Standalone workflows remain available without registration.

[V8 cross-platform review](../skills/web-style-system/references/platforms.md) maps one task across web, iOS and Android. [Run the fictional exercise](../examples/verify-v8/README.md) to inspect evidence gaps, compare outcomes and prepare separate native handoffs. [V8 functional acceptance](V8-CLOSURE-ASSESSMENT.md) preserves deferred native verification and the outstanding performance and browser risks.

[V7 usability review](V7-USABILITY.md) adds optional task guidance, measured recommendations and owner decisions to the offline dashboard. Ask “Can these two lines safely fit on one?” or “Show the three most useful improvements.” [Enable the review on a disposable copy](../skills/web-style-system/references/usability.md) or [replay the fictional study](../examples/verify-v7/README.md). Suggestions never grant permission to change an application.

[V6 correction trials](V6-CORRECTIONS.md) add scoped preview and automatic CSS repair. Installation leaves source writes off. See [correction metrics](V6-METRICS.md).

[V5 continuous design governance](V5-GOVERNANCE.md) is an explicit project choice within the saved workflow. Reuse scoped decisions after page edits, preserve raw results and keep developer corrections separate from owner choices. See the [disposable exercise](../examples/verify-v5/README.md) and [verification record](../VALIDATION.md).

[V4 verification](V4-VERIFICATION.md) adds approved action pairs,
highlighted image differences and scoped accessibility observations.

[Verify after page edits](INSTALLATION.md#verify-a-page-after-editing) covers the earlier verification tools.
Use the [page verification guide](PAGE-VERIFICATION.md) for setup and the [technical reference](../skills/web-style-system/references/verify-runtime.md) for diagnostics.

## Evidence and capability limits

To say a page matches, the assistant needs both the approved reference and the rendered page. A font size in the source can be overridden in the browser. And a shared header can look right on one page and wrap on another. The report lists pages, roles and states the assistant couldn't inspect. [Tested environments and access requirements](AI-COMPATIBILITY.md)

The assistant needs permission and tools to inspect the repository and navigate the site. Bundled scripts organize the inventory, validate records and generate HTML, Markdown and optional PDF reports. Audits and Verify are read-only. With explicit permission for the selected scope, [correction helpers](V6-CORRECTIONS.md) can update approved CSS properties and recheck affected views. The helpers don't sign in, store credentials, crawl private pages or deploy applications.

The assistant records any advice from specialists or plugins. Your project's permissions still govern tool installation, uploads, workflow changes, branches, commits and releases. You decide whether to accept the result.

## Develop and validate

Run both test suites in an isolated copy from the repository root. See the [test setup](../CONTRIBUTING.md#validate-locally) for prerequisites.

```sh
node --test
python -m unittest discover -s tests -p "*_test.py"
```

To rebuild the original Cedar Studio site and four historical reports, use the same isolated copy. These commands do not regenerate the separate interactive showcase.

```sh
npm run demo:build
python tools/build-demo-docs.py
```

The PDF build requires the optional Python packages and reviewed demo screenshots. If evidence is missing, the build stops. [Build instructions](README.md) · [Test results and limitations](../VALIDATION.md) · [Project requirements](../REQUIREMENTS.md)

## Contributing and security

Test your changes locally before opening a pull request. The maintainer reviews skill instructions and Markdown as closely as executable code because they guide what an assistant does. [Contribution guide](../CONTRIBUTING.md)

Report vulnerabilities privately. If you download a release asset, check it against the published checksum. The repository uses CodeQL, dependency checks, secret scans and ClamAV. Managed CodeQL excludes pull requests from forks. Automatic deployment stays off. [Security policy](../SECURITY.md) · [Repository security checks](REPOSITORY-SECURITY.md)

## Join the discussion

I'd like to hear which inconsistencies the review caught and which ones you spotted yourself. If you can share a fictional or sanitized example, include the assistant you used and what you expected to see. [GitHub Discussions](https://github.com/ThoseGormans/web-style-system/discussions) · [Introduce yourself](https://github.com/ThoseGormans/web-style-system/discussions/1)

Choose Q&A for help, Ideas for suggestions, Show and tell for examples or General for conversation. The repository's access settings also apply to Discussions.

## Inspiration and credits

[David Gorman](https://www.linkedin.com/in/davidlgorman/) designed and developed Web Style System.

My work on consistency across pages took inspiration from [Damir Sokolovsky](https://x.com/heydamir) and his [unslop project](https://github.com/heydamir/unslop) for improving AI-generated interfaces. [Unslop README](https://github.com/heydamir/unslop/blob/main/README.md) · [CC BY 4.0 license](https://github.com/heydamir/unslop/blob/main/LICENSE)

Web Style System is independent of Damir Sokolovsky and unslop. Neither is affiliated with or endorses this project. The licensing review compared their terms without importing unslop's code, skill instructions or examples.

Unslop's CC BY 4.0 terms apply to its own work. If you reuse or adapt third-party material, keep the required credit, license and notices of changes.

## License and citation

Web Style System is copyright 2026 David Gorman. You can use, modify and redistribute it, including commercially, under the MIT License. Keep the copyright and license notices with the work. The skill includes a copy of the license. Third-party components and embedded fonts have their own terms. [MIT License](../LICENSE) · [License review and comparison with CC BY 4.0](LICENSING.md)

GitHub settings control access to a repository. Publishing the skill leaves your own application's visibility and permissions up to you.

If you'd like to credit the project, GitHub's **Cite this repository** option includes the author, version and repository. Citation is optional under MIT. [CITATION.cff](../CITATION.cff)

## Buy me a tea

If Web Style System saved you a few rounds of edits, you can [buy me a tea on Venmo](https://venmo.com/u/BeastISNT) at **@BeastISNT**. Thank you for supporting the project.

<a href="https://venmo.com/u/BeastISNT"><img src="assets/venmo-tea.jpg" alt="Venmo QR code for David Gorman, @BeastISNT" width="240"></a>
