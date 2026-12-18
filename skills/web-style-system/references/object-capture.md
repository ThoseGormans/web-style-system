# Capture buttons and other styled objects in 1 page state

1. Open an authorized page with a sanitized fixture. Wait for the document and fonts to finish loading.
2. Run [collect-dom.js](../scripts/collect-dom.js) with the approved read-only browser tool.
3. Review the result for private data. Keep the sample and the matching screenshot in the private evidence folder.
4. Map each reviewed structural selector to its stable object ID and existing rule IDs. Use a separate mapping per condition.
5. Import the reviewed sample with [object_capture.py](../scripts/object_capture.py).

```sh
python -B object_capture.py sample.json bindings.json
```

The command prints an `objects` array. Merge those rows into the matching Phase 1 condition's `row.objects`. Preserve the other objects.
The command cannot approve rules or edit the project.

## Example bindings.json

```json
{
  "html > body:nth-of-type(1) > button:nth-of-type(1)": {
    "objectId": "checkout-submit",
    "styleIds": ["action-primary", "button-text"]
  }
}
```

Use reviewed IDs instead of document IDs, field contents or labels. Keep each repeated control distinct.
When present, an existing `data-wss-object` must be unique in that view and match its reviewed object ID.
Never insert attributes during discovery. Never use account details or labels as IDs.
Recheck the mapping when controls move or change order. A selector alone cannot establish identity across changes.

## Coverage and gaps

The preview stops at 500 visible components. Keep both independent inventories with each new capture.
`componentInventory` records other supported visible elements, including links. Keep their selectors, measurements and bounds.
`buttonInventory` includes native buttons, button roles and button, submit, reset and image inputs. Disabled and off-screen controls remain in scope.

Unmapped controls keep their measurements with empty `styleIds`. Hidden or collapsed controls have no measured styles or assigned rules.
Open the relevant state through an authorized interaction. Capture that state separately with its own viewport and scroll position.

Recapture legacy samples. Missing rows, duplicate selectors, unsupported controls and incomplete inventories require review.
Inspect frames and shadow content separately through supported tools. Closed roots can be undetectable from the surrounding document.
Record any uninspected content as a coverage gap. Confirm dynamic lists and other page states separately.

These rows describe computed styles.
Compare the rendered width and height in the preview, the button inventory and the geometry measurement.
Compare border boxes only. A CSS content width can exclude padding and borders.
Allow a maximum spread of 0.5 CSS pixels on each axis across available readings.
Keep the button unverified if the readings conflict. Recapture the same state before recommending a change.
Preserve the original measurements, approved dimensions and exceptions.
Keep the independent [geometry and fit checks](button-alignment.md) and screenshot comparisons.
