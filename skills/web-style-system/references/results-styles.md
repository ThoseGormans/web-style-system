# Styles and component definitions in Results

Use the same application checkout and approved package exclusions for both observations.
The guided workflow captures source evidence with the original worksheet and again after implementation.
Preserve the original. A missing or incompatible pair leaves counts unknown.
The private record holds safe relative stylesheet names, property names, component IDs and fingerprints.
It omits selectors, declaration values, marker text and component bodies.

## What the counts mean

- **Stylesheets** count maintained standalone stylesheet files under the selected root. Discovery skips hidden, dependency, vendor, generated and build trees, minified files, generated headers, `proposed.css` and the supplied approval artifact. Keep other generated packages outside the source tree or pass their relative filenames to `snapshot(..., exclude=...)`.
- **Rules** count selector blocks, including empty blocks. A selector list counts once. Media, layer and other supported group conditions separate matching selectors. A grouping wrapper or import directive adds no selector rule.
- **Original duplicates** count extra occurrences of an identical declaration on the same selector, property and condition within one file. **Original conflicts** count those groups with competing values. Both can reflect deliberate fallbacks. Inspect the rendered cascade before proposing a repair.
- **Added, modified and removed** compare blocks by file, condition and selector set. A changed declaration list on a retained rule is one modification. Moving a rule to another file or renaming a selector appears as removal and addition. **Consolidated** counts excess blocks eliminated by retaining an exact duplicate, joining same-selector declarations or grouping identical single-selector blocks.
- These counts describe source files. Embedded, inline, dynamically injected and remote styles need separate review. Unsupported syntax, including preprocessors and nested selectors, can leave rule totals and changes unknown. Unreadable files and safety limits remain gaps. The reader uses the scanner's 4 MiB file limit and caps each file at 100,000 selector and declaration entries after expanding selector lists.

## Bind definitions independently

Use a stable `componentId` on each occurrence. Supply the same `componentSource` for that ID throughout the inventory.
Use just `path` only when the entire file defines that single component.
For a file with several definitions, use existing unique, non-overlapping boundaries.

```json
{
  "componentId": "order-action",
  "componentSource": {
    "path": "src/actions.jsx",
    "startMarker": "/* Begin order action */",
    "endMarker": "/* End order action */"
  }
}
```

Only the source between the markers contributes to that definition's fingerprint.
Missing, overlapping or ambiguous boundaries leave the definition comparison unknown.
A definition change counts once even when many objects use it. Check each rendered object separately.
A source edit can include formatting or logic and cannot establish a visible change by itself.

For shared stylesheet attribution, bind the measured property to the exact relative stylesheet path and selector in `sharedStyles`.
Compare the matching selector and property fingerprints with the measured before and after values.
Automatic attribution requires one unconditional declaration on each side at that same binding.
Missing, competing or conditional origins remain outside this count.
Review local overrides, fallback values and conditions. A changed file alone cannot prove which consumers changed.
