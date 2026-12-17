# Original pages, updates and differences

These images come from a disposable application. Each image has 3 panels.
The left panel shows the original. The middle panel shows the change. Pink marks changed pixels on the right.

| Page and CSS viewport | Cleanup | Approved fixture color | Rejected Cancel change |
| --- | --- | --- | --- |
| Orders, 320 × 710 | [0 pixels](cleanup-320.png) | [5,664 pixels](token-320.png) | [5,955 pixels](regression-320.png) |
| Returns, 768 × 1024 | [0 pixels](cleanup-768.png) | [5,879 pixels](token-768.png) | [6,193 pixels](regression-768.png) |
| Orders, 1280 × 800 | [0 pixels](cleanup-1280.png) | [5,664 pixels](token-1280.png) | [5,955 pixels](regression-1280.png) |
| Total | 0 | 17,207 | 18,103 |

The [evidence file](evidence.json) records image hashes, pixel counts and outcomes.
Each comparison matched its retained original and updated captures. Each pink pixel count matched the recorded difference count.
The 3 conditions cover 2 pages. A complete 2-page test at all 3 widths requires 6 conditions.

## Cleanup

The fixture removed 1 duplicate `color:white` declaration from the primary button.
The pixel, computed style and dimension comparisons found 0 changes.

![Orders before and after cleanup, with no highlighted changes](cleanup-320.png)

## Shared color

The fixture changed `--action` from `#154b78` to `#7b2155` once.
All 3 updated images matched their separate fixture previews.
The primary background changed. Cancel stayed unchanged.

![Only the primary action changes color](token-320.png)

## Rejected change

The negative case added an orange Cancel label.
All 3 checks rejected the changed images. The image hashes differed from the preview.
The comparison counted all 18,103 pixels as unexpected. This total includes the primary background.

![The unapproved Cancel label also appears in pink](regression-320.png)

## How to interpret this trial

The December 17, 2026 trial used Qt WebEngine with embedded Chromium 83.0.4103.122.
It used software rendering, scale 1, light mode and DejaVu Sans.
The fixture waited for fonts and 2 animation frames.

The comparison checked all RGBA channels without tolerance.
The fixture focused and activated each button by script.
It checked focus, tab position, enabled state, labels, 44px targets and single click delivery.

A separate trial kept the primary button width at 142px. It changed both horizontal insets from 18px to 20px.
The strict check rejected all 3 cases despite 0 changed pixels.
An explicit fixture target permitted all 6 inset changes. The other button measurements stayed equal.

A later offline replay used the saved captures to test application, rejection and restoration.
It did not exercise a current browser. Fixture decisions grant no application permission.

See the [test record and live test procedure](../../V11-2-VALIDATION.md).
Use the [owner guide](../../../skills/web-style-system/references/central-styles.md) for supported sources, approval limits and recovery.
