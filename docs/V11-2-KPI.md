# V11.2 Style Health

Open **Style Health** on the local dashboard after a style observation.
Expand a measurement to see its first value, previous value and last 12 observations.
Open a record group for relative files, lines, page IDs, severity and recommended action where available.
A possible issue requires review. A count does not grant permission to edit.

The dashboard uses the latest observation for the same source revision.
A changed revision hides the old values. Invalid history shows unavailable evidence.
A dashboard refresh does not add an observation.
The first observation is a trend reference. Keep immutable migration screenshots separately.

## Measurement rules

Use the same scope for each numerator and denominator.
Multiply each ratio by 100 and truncate at 2 decimal places.
A missing input, impossible ratio or zero denominator gives **Unknown**.
Partial scans describe observed sources only. They cannot establish centralized compliance.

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
| Unverified sources | Count distinct unverified sources when known. Multiple gaps can affect 1 source. |
| Duplicates, excessive specificity, undefined tokens and orphaned stylesheets | Count scanner findings of each corresponding kind |
| Confirmed conflicts | Count confirmed winning-rule conflicts. Exclude possible competing values. |
| Cleanup candidates | Count scanner-proposed edits |
| Unused CSS candidates | Count findings whose kind begins with `unused-` |
| Proven unused CSS | Count candidates with sufficient static and rendered proof of non-use |
| Unapproved hardcoded values and inline styles | Count confirmed policy violations for each kind |
| Unnecessary important declarations | Count reviewed redundant importance flags |
| New findings | Count stable IDs absent in the prior scan. Require comparable IDs and no recorded gaps. |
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
It can supply additional measured counters in `metrics` or `extra`, correction records in `corrections` and an evidence digest in `evidence`.
The projection retains summaries and the latest source and finding references.
It excludes declaration values, selectors and captured page text.
The local checksum detects inconsistent writes. It does not authenticate an author.

Different producers supply different measurements.
An inventory alone cannot establish approval violations, browser equivalence, cleanup outcomes, costs or correction history.
The dashboard leaves unsupported measurements unknown.
Related records provide context. An unknown violation count can still have candidates for review.

## Synthetic visual check

![Style Health after a local inventory](v11-2/dashboard.png)

The disposable orders, cart and returns pages each loaded `site/core.css` and used the same Save button.
The sheet defined 2 tokens, repeated 1 padding declaration, referenced an undefined surface token and included an unused selector.
The example shows 4 sources, 1 sheet, 7 declarations and 3 selectors.
The scan had no owner approval or rendered application verification.

Qt WebEngine rendered the dashboard at 1500 × 960 and 320 × 710.
An initial check exposed a duplicate disclosure marker and missing navigation spacing.
The corrected document widths measured 1485 and 305 CSS pixels, including space reserved for the scrollbar outside the document.
The temporary harness supplied missing DOM and array methods and translated a nullish assignment for older Chromium.
It updated the local script hash and opened Style Health.
This visual check does not establish current Chromium or native editor compatibility.
