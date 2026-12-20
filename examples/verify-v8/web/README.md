# Maintenance web exercise

Use a local test machine with an existing Playwright module on Node's module path and a compatible Chromium binary. The tested combination was Node 26.14.0, Playwright 1.62.1, Chromium 151.0.7922.34 and Python 3.12.14 on Windows. Use the existing approved toolchain. No installer, native mobile runtime or trusted editor hook is required.

From the repository root, point `WSS_CHROMIUM_BINARY` at the local Chromium executable. Choose a new output directory whose parent exists outside the repository.

```sh
node examples/verify-v8/web/collect.cjs ../maintenance-proof
python -B tests/v8_web_check.py ../maintenance-proof
```

The runner intercepts the mock origin inside an isolated browser context. It serves three local files from memory and rejects other resources. The second command checks the local runner output independently. Use it only for the trusted exercise you just ran. Use the platform evidence importer for external bundles.

## Results

Each successful profile contains `manifest.json` and three captures named `request.png`, `list.png` and `cards.png`. Supply **one profile directory**, for example `../maintenance-proof/390x844-light`, to the V8 reader. Keep `checks.json` and the supplemental focused-field, confirmation and long-metadata images alongside the folders. Preserve failed attempts. Repeat using a fresh directory after correcting the source or environment.

The source identity is SHA-256 of the three concatenated **binary SHA-256 digests**, in order `index.html`, `style.css`, `app.js`. Hash exact bytes. Revision `r1` and build `web-1` are fictional identifiers. The collector digest is separate. A checksum cannot authenticate the producer.

## What the exercise checks

* **A–C.** Save with keyboard and pointer, partial correction, retained description and simulated attachment, two immediate activations, denied submission, field rejection, interrupted and uncertain delivery, and reconnection. A second browser process receives the queued browser storage snapshot. The fictional service uses a separate storage key. Only a confirmed result in that local substitute earns the synchronized message. No remote write or real network recovery is tested.
* **D–E.** IDs doc-01 through doc-09, page size five, counts 0/1/5/6/9, search, filters, ties, sorting, refresh and browser Back.
* **F–G.** One line for compact metadata when it fits. At normal scale the longer certificate wraps to two lines at 320 CSS px. Enlarged text may use more lines within a group. The `rows` metric counts group starts. Cancel returns focus and preserves the record after reload.

The profiles use CSS pixels at density one, reduced motion, en-US and desktop keyboard input. Light profiles cover 320 × 710, 390 × 844, 1280 × 900 and 844 × 390. A dark 320 × 710 profile doubles the root font size. The collector checks focus and feedback before resetting scroll for the manifest captures. The visible software keyboard, OS zoom, long translated copy, direct speech, native devices and visual approval remain outside this demonstration. A simulated file choice tests attachment state without opening or transferring files.
