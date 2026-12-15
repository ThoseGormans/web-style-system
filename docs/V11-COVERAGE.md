# V11 coverage and owner review

**Current result:** [Multiple-category scope](V11-MULTI-CATEGORY.md) records 173/179 on the new independent test. [Single-category validation](V11-DISCOVERY-VALIDATION.md) is historical. All historical denominators and failures below remain on record.

## What these numbers mean

The source inventory recognized **80 of 80 expected HTML candidates** across two fictional sets after corrections. This meets the 95% discovery target for these examples only. A tag can suggest where to look. It cannot prove how a control works, whether a user can reach it, or whether a design decision was approved.

The evidence has four distinct levels.

| Evidence | Result | Limit |
| --- | --- | --- |
| Source inventory | 32/32 packing candidates and 48/48 transit candidates | Static HTML only. No inference about inaccessible or generated views |
| Controlled record exercise | 30/30 state and display combinations | Scripted local save and simulated synchronization, no real backend |
| Two-project journey | Harbor and Papertrail each showed a matching state, an adjustment and recovery | Manual Chromium driver and simulated owner. No native editor or novice credit |
| Owner reports | Seven unit checks and three Chromium viewport runs passed | Rendered fictional examples. David retains visual and usability acceptance |

Do not combine counts from these levels into an overall pass rate. For example, a recognized date input contributes one source candidate. A date picker's keyboard behavior requires separate evidence.

## Inventory method and misses

[Structure inventory](../skills/web-style-system/scripts/preference_discovery.py) reads inert HTML. [Packing expectations](../tests/preference_inventory_test.py) enumerate the [fixture](../examples/verify-v11/inventory.html.txt) by family, tag and occurrence. The original inventory left one uncatalogued tab undetected. Its expected entry stayed in the denominator. The current read found all 32, including that tab. The test retains the original tolerance for that particular miss.

[Transit holdout](../tests/preference_holdout_test.py) gives each independent fragment a stable ID and a single expected family, tag and occurrence. Initial result **43/48 (89.58%)** with no wrong or duplicate classifications. The missing IDs were tickets (fieldset), warning (alert dialog), hint (popover), language (language without direction) and preview (print preview frame). The detector was extended. The unchanged holdout then returned **48/48** with no wrong or duplicate classifications. The file SHA-256 before and after was `b653d2da2b169b10f129f08f967e4a257d22a8f2e300847bcd702cff06ce61bc` on the test checkout. After the fix this is regression evidence, not an unseen sample of arbitrary websites.

## Family matrix

Columns P and T are correct candidates over expected candidates in packing and transit after correction. The last two columns separate fixture evidence or available checks from broader work that remains unverified. A listed script identifies a check's scope, not a blanket claim that every combination ran.

| Family | P | T | Example or executable check | Remaining boundary |
| --- | ---: | ---: | --- | --- |
| 01 Foundations | 3/3 | 4/4 | Headings. Record exercise checks body size and theme background | Full contrast, motion, spacing and token combinations |
| 02 Structure | 4/4 | 5/5 | Header, rail, navigation, main and footer. Exercise checks the Orders link target | Back stacks, safe areas and sticky obstruction on devices |
| 03 Content | 3/3 | 3/3 | Cards, sections and figures. Long heading and document width checked | Translated tables, truncation and every consumer |
| 04 Disclosure | 2/2 | 2/2 | Details and summary. Separate behavior tests and opposed project policies below | No general clearance for arbitrary scripts, virtualized content or inaccessible states |
| 05 Actions | 2/2 | 4/4 | Links and commands. Disabled save and sync, dialog action fit and keyboard order | No destructive business action or authorization to change it |
| 06 Collections | 2/2 | 3/3 | List and table tags. Selection of 10 items, range and remembered page size after reload | Selection, sorting, search and page transitions require their own list checks |
| 07 Forms | 4/4 | 7/7 | Inline (required), associated label, required state, missing recipient error and focus | Conditional, grouped and server errors need independent field cases |
| 08 Feedback | 3/3 | 5/5 | Meter, status and alert. Exact text through five lifecycle observations | Speech, server failure, permission denial and offline retries |
| 09 Overlays | 1/1 | 3/3 | Dialog entry, Tab, wrapped action clearance, Escape and focus return. Popover counted | Full background isolation, nested traps and native sheets |
| 10 Media | 1/1 | 3/3 | Image, audio, video. In-memory fictional file selection and clearing | Upload progress, remote failure and image fallback |
| 11 Data presentation | 2/2 | 2/2 | Time and data. Fixed German currency string checked in both directions | Locale conversion, missing values, units and time zones |
| 12 Adaptation | 1/1 | 2/2 | Language and direction. Enlarged text, RTL, dark mode and reduced-motion setting | No measured motion transition, physical touch, native platform or speech credit |
| 13 Output | 1/1 | 2/2 | Named print frames. Print media emulation hides navigation and retains heading | No actual paper, email, generated PDF or other export rendering from this exercise |
| 14 New patterns | 3/3 | 3/3 | Custom tag, tab, button-like or expanded-state candidates | Purpose, semantic clustering and whether an unknown requires a single choice need scoped review |

For collection and field depth retain the [existing list checks](../tests/list_controls_test.py), [required field cases](../tests/required_cases_test.py) and [action group tests](../tests/action_group_test.py). A V11 source count cannot substitute for those regressions.

## Behavior and state

The [two-project journey](../tests/preference_journey_browser.py) deliberately changes a fictional implementation. Harbor requires inline details. Always-visible details produced Needs adjustment. Papertrail uses the navigation variant. Introducing inline details produced Needs adjustment. Restoring each approved variant restored the recorded scope. The local journey log v11journey3 also records stale refusal and opt-out. This exercise did not change a real application.

The [controlled Chromium cases](../tests/preference_behavior_browser.py) distinguish accessible interactions, broken controls and unknown cases. The [route exercise](../tests/preference_behavior_routes.cjs) is separate from a fragment link. Evaluate required and prohibited violations separately. Check named alternatives independently of chevrons and expanded-state attributes. Missing behavior evidence cannot establish absence. A complete source inventory does not fill an unobserved behavioral denominator.

The [record exercise](../tests/preference_lifecycle_browser.cjs) runs the [local Harbor page](../tests/preference_lifecycle.html) in Chromium 151.0.7922.34. Each of 320, 390 and 1280 CSS pixels used 16 px light LTR and 20 px dark RTL, both with reduced motion enabled. These are two combined configurations, not a full permutation test. Each configuration has five observations.

| Stage | Expected visible state | Save | Sync |
| --- | --- | --- | --- |
| Before save | Draft after the invalid-input check and correction | Enabled | Disabled |
| After save | Saved locally | Disabled | Enabled |
| Awaiting synchronization | Pending sync | Disabled | Disabled |
| After simulated completion | Synced | Disabled | Disabled |
| After reload | Synced with fictional recipient and page size retained | Disabled | Disabled |

At each observation the exercise also checks dialog focus and dismissal, control fit, labels, amount, range, navigation target and overflow. File selection and removal run before the first observation. Print emulation runs after reload. Thirty local captures in v11life1 remain outside Git. These assertions describe fixture behavior. They do not grant correction rights.

## What the owner sees

[The private report](../skills/web-style-system/scripts/preference_view.py) separates a proposal from an edit result. The proposal shows scope, exceptions, prior and replacement choices, unverified items, current and proposed images and a source-off warning. Changing or deferring a choice invalidates the page's confirmation request. The button prepares a reply for the assistant. Opening the report or clicking it records no consent. A stale preview must be regenerated. Rollback and disabling use separate labels. The writer remains responsible for validating the actual reviewed version and authority.

The [fictional report inputs](../tests/preference_view_fixture.py) exercise a separate Papertrail example with **one decision, one shared cause, two mandatory adjustments and one unverified view**. Orders and Returns are measured. History is unverified. The fraction 2/3 means tested, not passing. The chart includes measured advice and gives its count separately. It counts individual supplied checks, not distinct tasks or apps. When scope is unknown the report withholds the rate. Confirmed failures remain visible. A missing receipt or incomplete parent result cannot yield Mandatory checks matched. A saved view cannot establish current freshness.

The [report checks](../tests/preference_view_test.py) cover withheld results, partial and advisory data, hostile text, private paths, missing comparisons, changes of scope and management actions. The [browser checks](../tests/preference_view_browser.cjs) compare a reconstruction of the approved wireframe with the rendered report. Both columns use the same initial scroll, fixture and viewport. The implementation adds explicit scope labels, warning text, counts, a freshness note and expandable evidence. It lists only supplied retained choices. The wireframe's illustrative required-label line is absent from the single-choice example. This is a comparison for owner review, not a claim of pixel identity.

| Viewport | Review pair | Result pair | Replacement scope |
| --- | --- | --- | --- |
| 320 × 710 | pair-review320.png | pair-result320.png | replacement320.png |
| 390 × 844 | pair-review390.png | pair-result390.png | replacement390.png |
| 1280 × 900 | pair-review1280.png | pair-result1280.png | replacement1280.png |

Private evidence set v11sheet7. The first sandboxed launch failed at Chromium startup. The ordinary Windows run then exposed a hidden mobile Defer button. The inherited collapsed-controls layout was corrected. All three widths passed on the final run, including management actions, a superseded choice, keyboard focus, enlarged RTL text, hostile input and no unexpected browser requests. These are component checks using constructed inputs. They cannot establish live native delivery, a new user's unaided success or final owner acceptance.

## Recheck

Use the existing approved local toolchain. From the repository root, run each discovery and view test, then use fresh private output folders outside Git. The browser scripts require the approved Playwright resolution and WSS_CHROMIUM_BINARY pointing at the control browser. PYTHON below denotes the approved interpreter path. Do not expose the generated reports as a public site.

```text
python -B -m unittest discover -s tests -p preference_inventory_test.py
python -B -m unittest discover -s tests -p preference_holdout_test.py
python -B -m unittest discover -s tests -p preference_view_test.py
node tests/preference_view_browser.cjs NEW_PRIVATE_REPORT_FOLDER PYTHON
node tests/preference_lifecycle_browser.cjs NEW_PRIVATE_RECORD_FOLDER
```

## Subsequent library exercise

The new [library inventory](../tests/preference_library_holdout_test.py) was fixed before its first run. The author had seen earlier detector versions. The test was not a fully blinded external audit. The raw Windows file hash before execution was 0fc997e3b0d6396f576b803d1ec0ba8c7bf04df52b8bcf23ad9c7a0745411c1e. The first run found 52/55 (94.55%), missing the grid, print receipt and slider. No wrong or duplicate classifications were observed. The detector now recognizes grid roles, print-prefixed frame titles and slider candidates. The same expectations then passed 55/55. Combined corrected examples are 135/135. Do not use this to erase either first-run shortfall or infer general website coverage.

| Family | First found | Corrected | Applicable |
|---|---:|---:|---:|
| 01 | 4 | 4 | 4 |
| 02 | 5 | 5 | 5 |
| 03 | 3 | 3 | 3 |
| 04 | 3 | 3 | 3 |
| 05 | 4 | 4 | 4 |
| 06 | 3 | 4 | 4 |
| 07 | 7 | 7 | 7 |
| 08 | 5 | 5 | 5 |
| 09 | 3 | 3 | 3 |
| 10 | 4 | 4 | 4 |
| 11 | 3 | 3 | 3 |
| 12 | 3 | 3 | 3 |
| 13 | 2 | 3 | 3 |
| 14 | 3 | 4 | 4 |

## Independent follow-up from 664653e

Two separate authors worked from the catalog without reading the detector, earlier samples or results. These are synthetic assessments, not human studies. Each isolated snippet must yield exactly the expected tag and family. No pooling, relabeling or credit for merely finding the element. The frozen fixtures and SHA checks are in tests/preference_garden_test.py. Line endings in the garden source were normalized for Git. First assessment used the checkpoint, second used the intervening garden corrections (detector SHA256 e07a26a34d2cc01bf3ce3e09432934fa5b8abb3c39fae625d1fa0307627d772f).

|Family|Garden first /5|Recheck /5|Theater first /6|Recheck /6|
|---|---:|---:|---:|---:|
|01|2|5|2|6|
|02|3|5|4|6|
|03|2|3|2|3|
|04|1|5|2|6|
|05|5|5|4|5|
|06|0|4|1|4|
|07|5|5|5|6|
|08|4|5|2|6|
|09|4|5|4|6|
|10|2|5|4|5|
|11|3|5|3|6|
|12|0|5|2|6|
|13|0|5|4|6|
|14|5|5|5|6|
|Total|36/70|67/70|44/84|77/84|

First scores 51.43% and 52.38% both miss 95%. Rechecks 95.71% and 91.67% are regressions only. An initial console encoding failure required unchanged UTF-8 execution. Development included a parser exception, an indentation error and intermediate 66/70 and 76/84 results. Retain all earlier cohorts above.

Run `python -B tests/preference_discovery_gate.py` separately. Exit 1 is a real acceptance miss. All 154 elements now appear, ten under a different family. For example a search box can be a form field or filter, a grid can be content or collection, and a progress bar need not identify an upload. Use surrounding controls and relationships where available. Define precedence for indistinguishable isolated cases with the owner before a new independent test. Preserve historical labels and misses. Do not infer interaction, absence or permission from classification.
