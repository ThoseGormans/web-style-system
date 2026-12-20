# V11.2 Style Health

Open **Style Health** on the local dashboard after a style observation.
Expand a measurement to see its first value, previous value and last 12 observations.
Open a record group for relative files, lines, page IDs, severity and recommended action where available.

A possible issue requires review. A count does not grant permission to edit.

The dashboard uses the latest observation for the same source revision.
A changed revision hides the old values. Invalid history shows unavailable evidence.
A dashboard refresh does not add an observation.

The first observation is a trend reference. Keep immutable migration screenshots separately.

The current dashboard generation time covers data collection, projection and page preparation.
It excludes final serialization and file writes. A refresh does not change prior timing samples.

## Measurement rules

Use the same scope for each numerator and denominator.
Multiply each ratio by 100 and truncate at 2 decimal places.
A missing input, impossible ratio or zero denominator gives **Unknown**.

Partial scans describe observed sources only. They cannot establish centralized compliance.

The preservation bundle supersedes ordinary scan counts for matching fields.
Conflicting case counts suppress coverage, visual equivalence and compliance.
Verified corrections and rollbacks cannot exceed the attempt count together.

| Percentage | Numerator | Denominator |
|---|---|---|
| Shared token adoption | Declarations referencing tokens with known definitions | All declarations except token definitions |
| Shared component adoption | Unique selectors with an authoritative non-token declaration | Unique selectors with non-token declarations |
| Centralized style compliance | Verified compliant declarations | Assessed declarations in a complete review |
| Affected page coverage | Verified cases | Affected cases |
| Visual equivalence in verified cases | Equivalent cases | Verified cases |
| Automatic correction success | Verified corrections | Attempted corrections |

Selector counts approximate component reuse. They do not prove component behavior.

An ordinary verification counts pages. A preservation run counts each page, state and viewport combination separately.

A verified comparison can detect a difference. Check unexpected pixels and regressions before acceptance.

| Measurement | Calculation for 1 observation |
|---|---|
| Inventoried sources | Count source records, including markup and scripts |
| Stylesheets | Count source records flagged as sheets |
| Application-owned stylesheets | Exclude generated and third-party sheets from the sheet count |
| CSS declarations | Count parsed declarations, including repeated declarations |
| Selectors | Count distinct selector keys |
| Design token definitions | Count distinct token names with definitions |
| Approved and expired exceptions | Count active plus expiring records and expired records separately |
| Unverified sources | Count each source with identified gaps once. Unmapped gaps leave the total unknown. |
| Duplicates, excessive specificity, undefined tokens and orphaned stylesheets | Count scanner findings of each corresponding kind |
| Confirmed conflicts | Count confirmed winning-rule conflicts. Exclude possible competing values. |
| Cleanup candidates | Count scanner-proposed edits |
| Unused CSS candidates | Count findings whose kind begins with `unused-` |
| Proven unused CSS | Count candidates with sufficient static and rendered proof of non-use |
| Unapproved hardcoded values and inline styles | Count confirmed policy violations for each kind |
| Unnecessary important declarations | Count reviewed redundant importance flags |
| New findings | Count stable IDs absent in the prior scan. Both scans require unique IDs and no recorded gaps. |
| Pages captured, verified and unverified | Count captured and verified cases separately. Unverified equals affected minus verified. |
| Unexpected pixels and approved pixels | Sum changed pixels outside and inside approved differences separately |
| Layout shifts, functional and accessibility regressions | Sum failed checks by category |
| Approved differences | Count approved changes reported by the comparator |
| Attempts, automatic rollbacks and new regressions | Count attempted corrections, completed reversals and new regression events separately |
| CSS size and local gzip size | Sum sheet bytes and locally compressed sheet bytes separately |
| Before, after and reduction | Compare matched CSS byte totals. Subtract after from before. Negative means growth. |
| Compressed transfer size | Sum measured compressed CSS response bytes. Local gzip cannot establish network transfer. |
| Discovery and incremental verification | Record elapsed milliseconds for initial analysis and subsequent cached analysis separately |
| Dependency analysis, cleanup, capture, verification and dashboard generation | Record elapsed milliseconds per instrumented phase |
| Memory and local cost | Record measured bytes and actual local processing cost in USD separately |
| AI calls and token consumption | Count invocations and sum reported token use separately |

## Evidence and limits

The local producer passes scan records to `style_health.record(home, report)`.
Supply extra measurements in `metrics` or `extra`. Use `corrections` for actions and `evidence` for the evidence digest.

The projection retains summaries and the latest source and finding references.
It excludes declaration values, selectors and captured page text.

The local checksum detects inconsistent writes. It does not authenticate an author.
A caught checksum write error triggers restoration of the preceding index.

A process interruption can leave a checksum mismatch. Treat the result as unverified.
Keep the original evidence for recovery.

Different producers supply different measurements.
An inventory alone cannot establish approval violations, browser equivalence, cleanup outcomes, costs or correction history.
The dashboard leaves unsupported measurements unknown.

Related records provide context. An unknown violation count can still have candidates for review.

New finding, cleanup candidate and rollback details show only the corresponding records.
Unverified source details can identify affected files even when other sources remain unknown.

## Focused regression checks

Run these commands from the repository root with the existing test environment.

1. Run `python3 -B -m unittest discover -s tests -p 'style_health_test.py'`.
2. Run `node --test tests/style_health.test.mjs`.

The Python checks exercise the scanner, measurement calculations, history integrity and dashboard output.
The Node checks use a simulated document for record selection and timing.
The checks do not establish browser compatibility.

## Chrome 158 verification on December 17, 2026

The [browser check](https://github.com/ThoseGormans/web-style-system/actions/runs/50088719900/job/154428815541) opened the dashboard on a disposable Orders and Returns project.
Each width showed 56 measurements in 4 sections.
The inventory showed 1 duplicate and withheld compliance until coverage was complete.
Opening the duplicate displayed its prior count, source file and both affected pages.
The expanded record fit each width. Refresh preserved the 2 observations.
An edit triggered the stale warning and hid the old measurements.

| CSS viewport | Available width | Document width | Horizontal overflow |
| --- | ---: | ---: | ---: |
| [320 × 710](v11-2/chrome-158/dashboard-320.png) | 305px | 305px | 0px |
| 768 × 1024 | 753px | 753px | 0px |
| [1500 × 960](v11-2/chrome-158/dashboard-1500.png) | 1485px | 1485px | 0px |

The scrollbar used 15px at each width.
The same generated dashboard reported 44.76 ms for preparation. This single sample does not establish a performance target.

The [separate rejection test](v11-2/chrome-158/dashboard-rollback.json) showed 1 rollback and 5,852 unexpected pixels.
Chrome confirmed the original appearance after recovery. The [acceptance record](V11-2-VALIDATION.md) lists the remaining native editor checks.

## Earlier synthetic visual check

![Style Health after a local inventory](v11-2/dashboard.png)

The disposable orders, cart and returns pages each loaded `site/core.css` and used the same Save button.
The sheet defined 2 tokens, repeated 1 padding declaration, referenced an undefined surface token and included an unused selector.
The example shows 4 sources, 1 sheet, 7 declarations and 3 selectors.
The scan had no owner approval or rendered application verification.
The image predates source gap counting and dashboard timing fixes.

Qt WebEngine rendered the dashboard at 1500 × 960 and 320 × 710.
An initial check exposed a duplicate disclosure marker and missing navigation spacing.
The corrected document widths measured 1485 and 305 CSS pixels, including space reserved for the scrollbar outside the document.
The temporary harness supplied missing DOM and array methods and translated a nullish assignment for older Chromium.
It updated the local script hash and opened Style Health.
This visual check does not establish current Chromium or native editor compatibility.
