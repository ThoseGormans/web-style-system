[Previous: audit](02-audit.md) / **03 Implement** / [Next: release](04-release.md)

# 03 - Implement and compare locally

**The owner should see the approved reference beside the actual result and understand what changed, what passed and what remains open.**

![Preview of the human implementation review](../assets/sample03-preview.png)

Read the target project's current instructions and working tree, Stage 1's selected style version and Stage 2's finding ledger. Prepare the change plan and impact check before editing. Use the designated existing branch; create another branch only when the owner explicitly authorizes it.

## Fix the system, then its consumers

Map findings to existing shared styles and components. Apply approved tokens and variants at their owning layer, then check each affected page. A new one-off override per page usually recreates the inconsistency the standard is meant to remove.

| Change family | Verify locally |
| --- | --- |
| Typography and color | Exact role values, text descendants, state colors, body/button size and legibility |
| Tables | Compare frame, borders, headers, rows and paginator on the edited page and another page using that variant, where available. Use known records to check page size changes, sorting, ranges and the final partial page. |
| Date and money formatting | Trace a UTC instant to the approved local display, verify that a calendar date retains its day, and follow a known monetary amount and currency through list and detail. Use a storage readback for a persistence claim. |
| Cards and controls | Approved symmetry groups, padding/gutters, aligned actions and varied content lengths |
| Header and footer | Shared consumers, selected navigation, responsive layout, fixed-position clearance and report-specific exceptions |
| Forms and feedback | On a disposable local fixture, submit valid values, trigger a field error, correct it and retry. Exercise keyboard activation and rapid taps while Save is pending. Count resulting writes and check input retention and recovery. |

Preserve uncertainty in the data. A completed read with an unresolved field is different from a request failure. Keep known values visible, uncertain totals unconfirmed and genuine recovery actions usable. Changing presentation must not invent success, hide a broken request or reinterpret business rules.

## Compare under equivalent conditions

Use the supplied or latest approved reference and the actual rendered implementation with matching viewport, fixture, state and scroll conditions. Inspect full scroll ranges and relevant interactions. Explain legitimate dynamic-data and browser differences. If either side is unavailable, record that limit and do not claim a match.

Review text, layout, spacing, color, icons/imagery, selected states, focus, overflow and motion where applicable. Fix observable mismatches within the approved scope, recapture and compare again. An unresolved fit or layout decision stays open; a correct font size alone does not close it.

Update the original finding IDs with factual status: applied, verified for a recorded context, decision needed, blocked or still unverified. Implementation is not automatically owner acceptance. Do not delete unresolved members of a shared finding after testing only one consumer.

## The handoff

| Deliverable | Purpose |
| --- | --- |
| `IMPLEMENTATION-PLAN.md` | Approved batches, component impact, branch and regression checks |
| `IMPLEMENTATION-REVIEW.pdf` | Annotated reference/result comparisons and human-readable outcomes |
| Updated finding ledger and local evidence | Exact applied source, measured checks, failures and remaining coverage |
| `AI-RELEASE-PROMPT.md` | Concrete release preparation, destination and verification handoff; existing `CODEX-RELEASE-PROMPT.md` remains an accepted alias |

Run the build and meaningful checks appropriate to the actual change. Record failed, skipped and preexisting failures separately. Keep raw working evidence ignored; only reviewed sanitized material belongs in the project documentation.

## Cedar Studio sample

- [Open the sample implementation PDF](../examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf).
- [Read the sample release-preparation prompt](../examples/cedar-studio/03-CODEX-RELEASE-PROMPT.md).
- [Inspect the aligned demonstration](../../examples/cedar-studio/after/overview.html).

The fictional before/after pages demonstrate the same content and navigation with different presentation. Their examples do not establish a match for a private application's renderer. The sample release prompt is explicitly simulated; it cannot authorize a real push or deployment.

**Ready for Stage 4:** authorized changes are locally verified to their stated scope, the human PDF exposes remaining limits, and the owner has a concrete release candidate to review. Keep changes queued until the project's separate release authorization is given.
