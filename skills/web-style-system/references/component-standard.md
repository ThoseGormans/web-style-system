# Approving and testing the site's components

Apply [Button Alignment and Padding](button-alignment.md) to every action. Verify the rendered content before owner review.

Use this guide in a Phase 1 owner review and when building or verifying a page. A table can use the right font while its last column sits under the wrong header. An amount can use the right currency symbol while the system has rounded away its value. Give the designer a visible specimen and give QA a known input and expected result for the same rule.

<a id="what-to-approve-in-step-1"></a>

## What to approve in Phase 1

For forms use the [required-field state matrix](required-fields.md#state-matrix), [visual specimens](../examples/required-fields/specimens.html) and [interactive fixture](../examples/required-fields/index.html). Record normal, focused, missing, invalid and corrected states with the project's actual tokens. Include focused failure, partial correction, optional and conditional examples, groups and a keyboard-operated picker. The inline “(required)” pattern is fixed. Obtain only unresolved scope permissions.

Start with two actual pages that serve different data through the same kind of component. For a shared table, capture the whole frame through the paginator. Record the existing differences, propose the best-supported theme, and show how it would look on both pages. Include a narrow viewport and enough data to see a page change. If the app has just one consumer, use it and label any additional demonstration as a fixture. Give a distinct report or print variant its own name and reason.

Use the [visual standards](visual-standards.md) to describe each applicable detail. For example, show the space between pager buttons on a wide screen and between rows when they stack. Mark the measured edges and compare both layouts with their proposals. Record horizontal and vertical gaps separately, along with dimensions, position and alignment. Include relevant states such as focus and selection. Give each measurement its units and use only a documented tolerance.

Group related choices once when their purpose, values and scope agree. Name the affected views and explain any exceptions. Keep shared definitions in the [shared stylesheet](central-styles.md). Recording a layout standard cannot expand a format-only review or authorize an edit.

The owner should be able to approve the table's appearance, the pager's behavior and the value formats individually. For each, record the version, rule ID, decision, shared implementation, applicable consumers and exceptions. Include the reference view, synthetic input, expected output and the conditions that would change it. Keep the readable CSS with the style pack and put behavior and storage decisions alongside it. The [site decision template](../templates/COMPONENT-DECISIONS.md) fits inside an existing site standard. Fill it with the target project's values.

| Owner decision | What the designer shows | What QA can establish |
| --- | --- | --- |
| Table and paginator | Two pages with the same frame, headers, dividers, cell padding, alignments, row states and footer controls. Show long text and the first and last pages. | Match computed styles to the approved variant. Check header associations, page boundaries, exact records delivered and preserved sort/filter state. [Tables and pagination](tables-and-pagination.md) |
| Repeated detail summary | Show the detail page and a subpage with the same content. Mark the first line beside the image and where a long value wraps. | Measure the title and metadata against the approved top and leading edges, including a subpage with an optional action absent. [Text placement in repeated components](consistency.md#text-placement-in-repeated-components) |
| Text and values | The same label, identifier, timestamp, calendar date and money amount in a list, detail view and applicable report. Show zero and missing values. | Compare typed inputs with approved display rules for the current locale, time zone and currency. Trace storage, display and sorting independently. [Value formatting](value-formatting.md) |
| Forms and actions | A valid entry, a field error, a pending action, a successful result and a recoverable failure. Show primary, enabled secondary and disabled controls. | In an isolated build test, assert the saved value, recovery, keyboard use and effect of a duplicate activation. Record exactly which effects the fixture can observe. [Controls and feedback](control-quality.md) |
| Navigation, media and feedback | Shared headers/footers, dialogs, menus, chart labels, crops, placeholders and status messages in the roles and states the site uses. | Follow focus and return paths. Check hidden or overlapping controls, image fit at the actual display scale, chart units, and what a person sees while data is loading or unavailable. [Controls and feedback](control-quality.md) |

Use the site's routes and rendered objects to extend this list. For each discovered family, record its purpose, variant, states and pages using it. Record an absent family as inapplicable with a reason. An inaccessible page or a state that could exist but has not been exercised stays **Unverified**. A redesign recommendation remains a proposal until the owner selects it.

## How the same decision travels through the project

**For an existing approved pack**, keep the earlier revision available. If it already defines the border but says nothing about page-size choices, verify the border immediately. Present the proposed pager with sample data as a small addendum, obtain the owner's decision, then update the project index to the newly selected revision. The next check can enforce the approved page sizes. Carry forward unaffected decisions and evidence that still applies.

1. **Define.** Put specimens and decisions in the site's versioned style standard. Keep a link to the selected version and its approval record in the site's documentation index. Show proposed and observed outcomes side by side in the owner PDF. Bind the handoff to the exact selected revision. The team can keep testing against that version while another proposal is under discussion.
2. **Audit.** Map each applicable rule to every in-scope page, role and state. Compare consumers even when their text and data differ. Capture safe navigation, measured styles and displayed values. If a storage read or mutation test is unavailable, record the open check with the evidence needed.
3. **Build.** Reuse the approved shared component and formatter. Test authorized work locally with disposable data. Include a successful path, invalid input, a boundary, and recovery for the behaviors affected. If a shared paginator changes, verify a second consumer and list the others that still need inspection. Evidence should identify the candidate it exercised.
4. **Independent Cross-Validation (V12 only).** Retain approved uses, exceptions, references and actual measurements. [Recheck the accepted candidate independently](workflow.md#independent-cross-validation). Hold any unresolved differences and required coverage.
5. **Release and Protect (legacy Phase 4).** Carry the tested revision, style version, unresolved checks and owner decisions into the release record. Distinguish the local results from the availability or smoke checks actually performed at the authorized destination.

Between edits, invoke **`$web-style-system verify`**. Resolve the page from the current task and the exact approved pack from the project index. Recheck that page against the same rules. Record the viewport, role, state, locale, resolved zone, currency and fixture identity where relevant. A quick page check can reference existing local behavior tests when their version and affected code still match. Collect fresh evidence after a relevant change.

## How to read the results

**Follow one record through the user's task.** In an order list, read a known ID, amount and timestamp. Open its detail view, check the same values, return to the list and inspect the approved filter, sort, selection and page state. Repeat the comparison in an applicable report or export under its declared formatting policy. Check stale responses, loading and failed reads separately from an empty result. If there is a bulk action, trace its selected IDs in a disposable build test. This catches disagreements that a collection of screenshots taken on unrelated records would miss.

Where the site has role-restricted actions or sensitive values, record the authorized test role, visible controls, masked fields and permitted empty/denied states. Inspect only with approved access and keep raw records out of reports. When a role cannot be exercised, record the coverage gap.

Give each applicable check its own row with its expected result, observed result, evidence and **Match**, **Adjust** or **Unverified**. Existing stage outputs can carry these details in their supported rule, observation, evidence and notes fields. Use a linked Markdown table for detail that exceeds a helper's schema. Keep owner acceptance and authorization for repairs as separate decisions.

For example, a verifier might measure the approved amount-column alignment and read the expected localized timestamp in the browser. That supplies evidence for two display checks. To close a UTC persistence check, QA also needs evidence at the storage boundary, such as a disposable integration test that writes, reloads and inspects the stored instant. A success message alone supplies evidence only of the UI response. A passing mock supplies evidence about the behavior that mock exercised.

Write coverage as a count with a denominator and list the gaps. For example, “18 of 20 applicable checks matched. The retry after a lost response and the narrow-screen last page still need testing.” Name omitted consumers and intentional variant exceptions. Reopen relevant checks when the style version, formatter, shared control or supporting test fixture changes.
