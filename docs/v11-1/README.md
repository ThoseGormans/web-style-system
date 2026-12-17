# V11.1 button review

**Owner decision pending.** The screenshots show synthetic controls at scale 1. They demonstrate the checks.
The fixture uses Qt WebEngine 5.15.2 with Chromium 83.0.4103.122. Current ChromeDriver validation remains open.

## Automatic correction

| Reference | After the edit | After automatic correction |
|---|---|---|
| ![Approved fixture](reference.png) | ![Shifted label](edited.png) | ![Corrected label](corrected.png) |
| 18 px each side | 2 px left, 18 px right | 18 px each side |
| Centered | 8 px left of center | Centered |

A disposable project authorized one rule in one stylesheet.
A file edit moved the label left and changed 922 pixels.
The correction engine restored the original CSS. Fresh measurements changed Adjust to Match.
The corrected image and the reference have identical SHA-256 hashes. The approval digest stayed unchanged.
The dashboard recorded 1 verified automatic correction in 1 attempt in the final project.

## Visual review

1. Compare the first and last columns above.
2. Check the spacing around the arrow and loading icon below.
3. Check the enlarged Save label and the paired Cancel and Delete buttons.
4. Inspect the intentional failures listed below. Keep these defects in the regression fixture.

| 320 × 710 | 393 × 852 |
|---|---|
| ![Narrow phone](320.png) | ![Phone](393.png) |

[768 × 1024 capture](768.png) · [Numeric measurements](observations.json) · [Border clipping case](clipping.png)

Each viewport contains 12 passing controls and 8 intentional failures.
The failures cover Offset, the clipped long label, Save now, Wrong gap, Shift, Top, Empty and Up.
The 3 viewport documents fit without horizontal scrolling. The black squares represent fixture icons.
The separate clipping case cuts into the first letter of Download.
The earlier detector used the outside edge. The corrected detector uses the visible area inside the border.

## Remaining checks

Current standalone Chromium, real device behavior and native editor event delivery remain unverified in this run.
The trial invoked the actual verification and correction code with test events and an embedded browser capture adapter.
It did not use a watcher. No actual application or existing approval changed.
See [validation](../../VALIDATION.md) for the remaining driver commands. No acceptance or release is implied.
