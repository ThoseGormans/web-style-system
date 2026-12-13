# Required fields and inline errors

Use this standard for website forms and equivalent Save actions. Option 2 is selected. Show **Task name (required)**. Reuse this decision without another pattern vote. A selected pattern grants no right to change an application.

Use the [initial](../examples/required-fields/specimens.html#initial) and [incomplete Save](../examples/required-fields/specimens.html#incomplete) specimens to compare placement and wording. The [interactive fictional form](../examples/required-fields/index.html) exercises synthetic records. Its tokens, outcomes and English examples supply no evidence about a particular site.

## Rule sources

| Rule | What to check |
| --- | --- |
| RF-01 | Trace every field by route, role, action and form state to the current application and server rules. Record the source and condition. Escalate conflicting or unknown rules. Appearance alone cannot establish requiredness. |
| RF-02 | Append one space and ordinary inline “(required)” to the visible label or legend. Reject stars, badges, detached keys and placeholders as substitutes. |
| RF-03 | Leave optional labels unmarked. A blank optional email passes that rule. Check supplied input only when the rule applies. |
| RF-04 | When a condition changes, update the marker, required semantics and applicable checks together. Remove obsolete errors only. If a blank becomes required, wait for Save before showing its error. |
| RF-05 | Mark a group once on its legend. Apply its actual minimum or combination rule, without making each choice mandatory. Identify the visible trigger of a custom picker. |
| RF-06 | Respect hidden, locked and disabled states. Report an impossible requirement to the workflow owner. Never bypass the rule or focus an inaccessible control. |
| RF-07 | Preserve cards, field order, controls, grid, responsive layout and help. Allow natural growth for instructions without replacing or rearranging fields. |
| RF-08 | Separate presentation permission from validation and business rules. This standard does not authorize source edits, application rollout or deployment. |

## State matrix

| State | Label and marker | Control and focus | Feedback |
| --- | --- | --- | --- |
| Normal | Standard label and applicable marker | Default surface, text and border | Existing help, no error |
| Focused | Normal until a validation failure | Visible focus ring in its approved shape | Focus alone raises no error |
| Missing after Save | Error label with matching marker treatment | Empty control with error border | Specific red instruction immediately below, then existing help |
| Invalid after Save | Same error treatment | Retained input with error border | Explain the actual format or rule, then show help |
| Corrected | Normal label with marker if still required | Default border and visible focus when active | Clear only this error, retain help, await Save |

- **RF-09** Check computed label, marker and error text against the approved body family and size at every breakpoint. Use the site tokens. No universal pixel size applies.
- **RF-10** Check control and help typography separately. Map the body, label, marker, help, input text and surface, default border, focus ring, error label, error border and red error text to their actual semantic tokens. Record names and resolved values separately. Flag conflicts or missing tokens.
- **RF-11** Keep the marker associated and readable. Let long labels and instructions wrap at word boundaries. Preserve linked help. Check for clipping, including focus rings.
- **RF-12** On a focused failure keep both a distinct focus indicator and the error border. Check readable text and non-color cues in every theme.
- **RF-13** Place each instruction immediately below its control or group, before existing help. Check approved spacing, no overlap and no reliance on color alone.

## Save and correction

Use the project's approved localized wording and actual accepted formats. Record unresolved copy or behavior decisions for the responsible owner.

| Rule | Expected behavior |
| --- | --- |
| RF-14 | Open with no errors. Keep Save available for incomplete input, subject to existing permissions, busy states, locks and duplicate protection. |
| RF-15 | Validate all applicable fields on pointer and keyboard Save before any final submission, queue admission or success navigation. Test native invalid events so browser feedback cannot suppress inline instructions. Track safe draft staging independently. |
| RF-16 | Give every missing field its own instruction such as “Enter a task name.” or “Choose a due date.” A toast, modal, browser bubble or separate page cannot replace it. |
| RF-17 | Distinguish malformed input from missing input. Use “Enter a date as DD/MM/YYYY.” only if that format is accepted. |
| RF-18 | On validation failure keep the form open, preserving text, selections, attachments and unrelated state. Prevent final submission, queue admission and workflow navigation. |
| RF-19 | After each failed field validation focus the first invalid editable control in visible reading order. Scroll just enough to expose it and the feedback, clear of sticky overlays. Avoid page resets. |
| RF-20 | On correction recheck affected rules. Remove the resolved message, error styling and invalid state only. Preserve unresolved errors and focus. No automatic submission. |
| RF-21 | Require a new intentional Save and revalidate. Allow only the existing authorized path. Preserve server enforcement and prevent duplicate requests or queue entries. |
| RF-22 | Map a server field rejection inline, retain input and block completion. For service failure give a persistent form-level explanation with safe recovery. Never blame valid fields, confirm unsupported success or retry an uncertain submission without establishing its outcome and retry safety. |

## Accessible feedback

- **RF-23** Associate visible labels with controls. Use native required semantics where supported and `aria-required` on supported custom roles. Avoid duplicate spoken markers. Verify that inline feedback remains available on Save.
- **RF-24** On failure append the unique error ID to `aria-describedby`, preserve existing help IDs and set `aria-invalid="true"`. On correction remove only the resolved error reference and clear the invalid flag.
- **RF-25** Use `fieldset` and `legend` or equivalent named group semantics. Associate the group error with an operable focus target. Check the picker's accessible name, state, keyboard operation and visible focus.
- **RF-26** Coordinate focus and any live region so each new failure is announced once per attempt. A focus change and a live region can repeat the same message. Verify actual speech independently and leave it Unverified if unheard.

## Acceptance cases

Use isolated local fixtures with synthetic inputs and service and queue substitutes. Reset between independent submission cases. Establish which effects the adapter can actually observe. Never trigger a live form submission in a read-only audit. A reference image establishes no interaction outcome.

Use the [local runtime](verify-runtime.md#required-fields) for measured cases. To explore the examples manually, open the interactive form with one scenario per fresh tab.

- Review [conditional location](../examples/required-fields/index.html?scenario=condition), [priority and team picker](../examples/required-fields/index.html?scenario=group) and [enlarged text](../examples/required-fields/index.html?scenario=long).
- With a fictional name and valid date, try [queue admission](../examples/required-fields/index.html?scenario=queue), [field rejection](../examples/required-fields/index.html?scenario=server) and [uncertain service outcome](../examples/required-fields/index.html?scenario=service) independently.
- Compare [permission denied](../examples/required-fields/index.html?scenario=denied) and [submission locked](../examples/required-fields/index.html?scenario=locked). The staged attachment is a synthetic selection, with no real file transfer.

| Case | Rules | Setup and exercise | Evidence required |
| --- | --- | --- | --- |
| AC-01 | RF-01–04 | Open with blank required fields and optional notes | Only required labels carry the marker, no errors, Save available |
| AC-02 | RF-14–19 | Save with both required fields blank | Both inline instructions, first editable field focused and visible, zero final writes, enqueues and success navigations |
| AC-03 | RF-18–20 | With two errors and a staged attachment, enter a valid task name | Only the name error clears. “Choose a due date.” remains. Input, selections, attachment and safe draft state persist |
| AC-04 | RF-20–21 | Fix the last error. Activate Save twice rapidly | Correction alone causes no submission. Exactly one authorized submission or queue entry follows deliberate Save |
| AC-05 | RF-03–04 | Toggle an errored conditional field off, then on | Marker and semantics follow applicability. Obsolete error clears and a new blank is checked on Save |
| AC-06 | RF-03, RF-17 | Save with blank optional email. Separately try malformed email | Blank passes the optional rule. Malformed input gets a format instruction |
| AC-07 | RF-05, RF-25 | Save an empty required group and custom picker, then correct each with the keyboard | One error per logical field, operable focus, independent clearing, actual minimum enforced |
| AC-08 | RF-21–22 | With local validation passing, simulate one field rejection | Server instruction inline, all input retained, no success navigation or automatic retry |
| AC-09 | RF-22 | Simulate a service failure with valid fields | Persistent form explanation and retained values, no false field error, duplicate or unsupported success |
| AC-10 | RF-14–15 | Try pointer and keyboard Save with permission denied and with a submission lock | Both restrictions hold, no unauthorized request or queue entry |
| AC-11 | RF-07–13 | Render long labels, help and errors at 320 CSS px and with enlarged text. Include a non-16px body fixture | Natural wrapping without overlap, marker association, visible focus and error cues, computed tokens match |
| AC-12 | RF-23–26 | Save invalid input on a control with help, then correct it | Preserve help IDs. Remove only the resolved reference and invalid state. Separately verify hearing the instruction once |

## Audit checklist

- [ ] **RF-27 · Phase 1** Record the fixed pattern, token sources and all five states. Show focused failure, partial correction, optional and conditional fields, choice group, custom picker and narrow phone. Link the [decision record](../templates/COMPONENT-DECISIONS.md#required-field-record).
- [ ] **RF-28 · Phase 2** Freeze the approved version. Inventory every in-scope route, role, action, field, state, variant and condition including hidden or unavailable controls. Compare labels, markers and grouping with the authoritative rules. Preserve each consumer and the original layout. Retain existing [coverage rules](page-audit.md#count-the-work-once).
- [ ] For each condition record the RF ID, rule source, synthetic inputs, matched reference and actual views, viewport, theme, zoom, scroll and revision. Check the [state matrix](#state-matrix), reading order, visible focus, associated help, typography, colors, borders, spacing and narrow wrapping. Record differences, evidence and coverage gaps even on shared variants.
- [ ] **RF-29 · Phase 3** Bind each finding and affected state to the permitted files and CSS properties. List prohibited changes. Require separate scoped permissions for copy, markup, accessibility semantics, focus, event handling, validation, server and queue behavior. Name the owner of each behavior gap and give a reproducible case. Follow the [handoff](apply.md#required-field-handoff).
- [ ] **RF-33 · All phases** Preserve the four phases, approved versions, exceptions, opt-outs, correction limits and owner acceptance. Implementation permission grants no Phase 4 release authority.

### Finding example

In `page-audit/1.0` add the optional `requiredFields` member to an existing finding in `findings`. This fictional JSON fragment shows only that member. Retain the finding ID, existing rule ID, page mappings, evidence and all other required fields.

```json
{
  "requiredFields": {
    "states": "New task, incomplete Save with a blank name and date",
    "approved": "No changes authorized. Read-only inspection.",
    "prohibited": "No CSS, copy, markup, focus, validation, server or queue changes.",
    "owner": "Task editor application team",
    "reproduction": "In the isolated task fixture leave both fields blank, press Save and inspect both instructions and first-field focus.",
    "cases": ["AC-02"],
    "rules": ["RF-16", "RF-19"]
  }
}
```

Use nonempty strings for `states`, `approved`, `prohibited`, `owner` and `reproduction`. Supply nonempty arrays of AC and RF identifiers. Link claims of permission to the original owner evidence, exact approval ID, version, files and properties. If evidence is unavailable leave the change pending. The generated `AI-HANDOFF.md` carries these details as data. Neither the object nor a validated handoff grants authority.

## Verify evidence

**RF-30** Collect evidence for initial display, incomplete Save, partial correction, complete correction, deliberate resubmission, rapid Save, server rejection, service failure and safe recovery. Check keyboard access separately. Record computed token values, active element, visible position, description IDs, retained synthetic values, choices and attachments. Count draft writes, final requests, queue admissions and navigation independently. Keep presentation, exercised behavior, accessibility-tree inspection and heard speech distinguishable. Record reader, browser, attempt and omissions or repetitions for actual speech. Never infer speech from the accessibility tree.

**RF-31** Keep one additive row per assertion and condition. Preserve original artifacts and run identity. Use sanitized local evidence. Never retain real field contents, identifiers or attachment bytes.

| RF ID | AC ID | Revision | Condition | Viewport | Fixture | Evidence type | Expected | Observed | Outcome | Artifact | Reason | Next action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| … | … | … | … | … | … | … | … | … | … | … | … | … |

Use **Match** for a supported pass, **Adjust** for an observed deviation and **Unverified** for missing, unsupported or untested evidence. Document genuine exclusions with reasons separately. Keep applicable untested cases in coverage. A pass on a fictional example cannot clear an application finding.

**RF-32** In the Verify summary and dashboard show tested versus applicable cases, Adjust and Unverified counts by evidence type. Count invalid final submissions, invalid queue admissions and duplicates separately. Each target is zero. Use **Unknown** when unmeasured. Keep raw counts distinct from outcomes and from page-edit totals. See [running the isolated checks](verify-runtime.md#required-fields).
