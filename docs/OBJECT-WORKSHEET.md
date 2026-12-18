# Did every button get the right style?

You choose **Approve** or **Keep current** on the examples you see.
Your assistant records the decision once and checks each place where it applies.
You can still ask for a change, reject a proposal or defer it.

## What happens to the worksheet?

1. **Define.** Your assistant records each page, object, style and current measurement in a private worksheet.
2. **Audit.** It checks each occurrence against the approved values and keeps your exceptions.
3. **Implement.** It changes only approved items and checks the other controls on the page.
4. **Protect.** It checks affected views after later edits when automatic verification is active.

The original worksheet stays with the approved version. The report records new results separately.
You can ask **“Show the buttons that still need review.”**

## Example from an order page

The approved button text is 16px. A page-specific rule still sets the second button to 14px.

| Object ID | Style ID | Decision | Expected | Measured | Result |
| --- | --- | --- | --- | --- | --- |
| save | action-text | Approve | 16px | 16px | Verified |
| save-copy | action-text | Approve | 16px | 14px | Review |
| cancel | secondary-text | Keep current | 14px | 14px | Verified |
| help | compact-text | Existing exception | 13px | 13px | Verified |

**3 of 4 buttons verified.** The assistant shows the difference beside the matching images when available.
It checks the missed button again after an authorized correction.
The approved exception and the kept style remain unchanged.

## How to read the dashboard

- **Buttons verified** counts a button once per view. Each assigned style must pass.
- **Open** includes missing objects, unexpected controls, changed styles and incomplete evidence.
- **Partial coverage** means the assistant could not confirm every required object or state.
- **Latest edit** covers the views checked for that edit. A page check cannot certify the whole application.

The assistant keeps earlier approvals intact. Earlier packages without an object worksheet cannot prove complete button coverage.
Your assistant can build a new worksheet from authorized evidence and preserve your existing decisions.

[Process guide](README.md) · [Technical worksheet](../skills/web-style-system/references/object-inventory.md) · [Check later edits](PAGE-VERIFICATION.md)
