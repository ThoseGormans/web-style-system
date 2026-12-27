# Did every button get the right style?

Ask **“Show my style worksheet.”** Select **Show only open rows** to find missed changes.

Your assistant builds the worksheet. Approve the whole guide or review individual styles with **Approve** or **Keep current**.
You can also change, reject or defer a proposal. Your earlier decisions and exceptions still apply.

## Example from an order page

The shared style calls for 16px text. A rule on the order page still sets **Save copy** to 14px.

| Page ID | Object ID | Style ID | Decision | Target | Measured | Result |
| --- | --- | --- | --- | --- | --- | --- |
| orders | save | action-text | Approved | 16px | 16px | Verified |
| orders | **save-copy** | action-text | Approved | **16px** | **14px** | **Review** |
| orders | cancel | secondary-text | Keep current | 14px | 14px | Verified |
| orders | help | compact-text | Exception | 13px | 13px | Verified |

**3 of 4 buttons match.** The assistant shows the approved and current images together when both are available.
It explains the difference and proposes only the verified change. Cancel and Help keep their own sizes.

The private worksheet groups rows by style ID. Each row shows 1 property, its original value, target and result.
It shows the file, line and local override when the source is known. Unknown locations stay visible.

## How 1 decision travels through a review

1. **Define.** Your assistant records every observed page, object, style and state. It checks current measurements before recording your decisions.
2. **Audit.** It compares each occurrence with the approved worksheet. You get one summary. If a fix needs your approval, the assistant asks once.
3. **Implement.** It changes only the fixes you approve. It also checks other controls on the affected pages.
4. **Independent check in [V12](README.md#the-five-v12-review-phases) only.** A separate reviewer uses the approved values in the worksheet to check the accepted pages with fresh evidence. Your assistant fixes and rechecks differences already covered by your approval.
5. **Release and protect (Phase 4 in earlier reviews).** You receive the [final results](FINAL-RESULTS.md) and a private dashboard, even if the changes stay local. Later edits get automatic checks only when verification is active.

The approved worksheet stays unchanged. The assistant stores each review separately.
The worksheet cannot approve an edit. A conflict with a kept value or exception stays open.

If 1 capture reports a width of 120px and another reading reports 60px, the button stays open.
The assistant measures the same view again. It keeps the approved size and the results for other buttons.

## How to read the dashboard

Open **Buttons and other objects**. Expand **Object and style IDs** for the open rows.
Select **Review measurements and images** when available.

- **Verified** counts an object once per view. Every assigned style must pass. Buttons also need their fit and alignment checks.
- **Final results** count each changed object once across screen sizes and states. Several worksheet rows can describe the same object.
- **Open** includes new or missing objects, changed styles, clipped controls and incomplete evidence.
- **Partial coverage** means the assistant could not verify every required object or state.
- **Latest recheck** can change 3 matches to 4 after a correction. A recheck adds no edit.

A page check covers the listed views only. Earlier packages without an object worksheet cannot establish complete coverage.
Your assistant can build a new worksheet from permitted evidence and preserve your earlier decisions.

[Process guide](README.md) · [Technical worksheet](../skills/web-style-system/references/object-inventory.md) · [Check later edits](PAGE-VERIFICATION.md)
