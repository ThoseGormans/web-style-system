# Check whether controls communicate their purpose

Use this during a page audit against the selected site style. The goal is consistency and recognizable interaction, with no workflow or component rewrite implied. Inspect the [audit evidence rules](audit.md) and [format contract](design.md#css-format-contract) first.

## Classify before judging appearance

Record three separate facts: the observed HTML/accessibility role, the intended operation or destination, and the visible treatment. An anchor, button, strong label or card does not establish intent by appearance alone. Existing SPA navigation buttons can be legitimate navigation controls; an icon-only command can be a legitimate button. Do not automatically retag markup or rewrite routes.

The WAI-ARIA Authoring Practices distinguishes buttons that trigger actions/events from links that refer to resources, and recommends aligning role and appearance with the intended function. Use that guidance to identify a concrete concern, not to infer behavior from a tag or activate an unsafe command. [Button pattern](https://www.w3.org/WAI/ARIA/apg/patterns/button/), [Link pattern](https://www.w3.org/WAI/ARIA/apg/patterns/link/).

An assigned ARIA role does not supply the native behavior, keyboard handling or destination by itself. Inspect the source and permitted visible context, and verify safe focus/keyboard behavior where authorized; do not click Save, Delete or another business action merely to test its semantics. [WAI-ARIA link guidance](https://www.w3.org/WAI/ARIA/apg/patterns/link/).

| Intended use | Evaluate against the selected site rule | Avoid false findings |
| --- | --- | --- |
| Primary command/progression | Recognizable action treatment, exact label, contrast, active target and focus; selected body-size token | Not every action must use the primary fill; identify actual priority |
| Enabled secondary/cancel | Its defined lower-emphasis treatment remains visibly enabled and operable | Cancel is not disabled merely because it is secondary |
| Destructive command | The existing destructive role and any established confirmation cue are clear | Do not execute deletion to audit its appearance |
| Inline text link | Recognizable navigation cue in prose, contrast, focus and destination meaning | Follow the site's approved link convention; color alone may warrant a separate accessibility finding |
| Navigation row/card/tab | Existing destination/selection cues, icon/text, current state and focus | A full-row navigation target need not resemble an inline underlined link |
| Icon button/menu control | Established button affordance, understandable icon or accessible name, focus and enabled state | Borderless icon controls can be valid; lack of a fill is not by itself failure |
| Toggle/chip/selection | Current state distinguishable by the established treatment; label and semantic role coherent | Do not confuse selected with disabled, or require a save-button fill |
| Link-styled command | It remains discoverable as the intended in-place command and matches the approved pattern | Appearance and semantics can raise different findings; a text treatment does not automatically make an action a link |

## Record an observable finding

For a control that does not look like its expected role, identify the exact current cue and missing or conflicting expected cue. For example: “The enabled Save control uses the site's passive body-link color and lacks its expected primary boundary/fill; rule B-primary defines the expected treatment.” Do not write only “button looks wrong.”

Capture the real control and state, measured styles where available, semantic evidence, current reference and exact rule ID. For component-only button specimens, crop the actual control without an application header/footer or form shell. Preserve its icon, exact wording and state. Broader page evidence can show placement separately.

Report these dimensions independently:

- **Style conformance:** current versus selected typography, color and component rule.
- **Semantic fit:** command, destination, selection or disclosure matches its observed role and context; unknown behavior stays unverified.
- **Discoverability and visual fit:** readable label/icon, visible interaction cue, no clipping/overlap or misleading disabled appearance.
- **Interaction/accessibility evidence:** actual reachable keyboard focus, name/state, contrast and target observations; do not claim full compliance from a screenshot.

When the style pack does not define the required treatment, record **Rule missing — recommendation pending**. When operation or state cannot be verified without a business mutation, record that limitation and inspect the visual evidence safely. A style inconsistency is not permission to change behavior, wording, icons, semantic fills or geometry. Keep fixes in the page inventory and implementation handoff until separately authorized.
