# V11.2 browser comparisons

Chrome 158.0.8127.88 rendered Orders and Returns on a disposable site.
Each file shows the original, the update and the pixel differences.
Pink marks changed pixels. Open a link to inspect the full viewport.

| Page | CSS viewport | Cleanup pixels | Shared color pixels |
| --- | --- | ---: | ---: |
| Orders | 320 × 710 | [0](consolidate-orders-320.png) | [5,286](shared-orders-320.png) |
| Orders | 768 × 1024 | [0](consolidate-orders-768.png) | [5,286](shared-orders-768.png) |
| Orders | 1280 × 800 | [0](consolidate-orders-1280.png) | [5,286](shared-orders-1280.png) |
| Returns | 320 × 710 | [0](consolidate-returns-320.png) | [5,465](shared-returns-320.png) |
| Returns | 768 × 1024 | [0](consolidate-returns-768.png) | [5,465](shared-returns-768.png) |
| Returns | 1280 × 800 | [0](consolidate-returns-1280.png) | [5,465](shared-returns-1280.png) |
| **Total** | **6 conditions** | **0** | **32,253** |

## Cleanup

The tool removed 1 repeated `color:white` declaration.
CSS size fell from 423 to 411 bytes. All 6 updated views matched their originals.

![Orders after CSS cleanup at 320 pixels](consolidate-orders-320.png)

## Shared color

The fixture changed `--action` from `#154b78` to `#7b2155`.
Each new primary button matched its reviewed preview. Cancel stayed unchanged.
The scripted activation and accessibility checks passed.

![Orders with the changed primary color and the same Cancel button](shared-orders-320.png)

![Returns with the changed primary color and the same Cancel button](shared-returns-320.png)

## Rollback and dashboard

In a separate trial, the test server changed Cancel during the last Returns check at 1280px.
The system rejected the batch and restored the original CSS.
A fresh browser check confirmed restoration. [Review the checks and image hashes](dashboard-rollback.json).

The dashboard captures show a separate, incomplete inventory before any edit.
The dashboard withheld compliance and displayed the duplicate declaration count.

[Phone dashboard](dashboard-320.png) · [Desktop dashboard](dashboard-1500.png)

## Verification

[Browser job](https://github.com/ThoseGormans/web-style-system/actions/runs/50087876536/job/154425821053) · [Tested revision](https://github.com/ThoseGormans/web-style-system/commit/200c1b5d7de1e0b4bbe09d8a38d06a3cdd73b60d) · [Trial data and SHA-256 hashes](trial.json) · [Test procedure](../../../tests/style_live.py)

A separate check decoded all 12 exported PNGs and recomputed their SHA-256 hashes.
It compared each pair of panels pixel by pixel.
The difference masks matched exactly. Each cleanup result also matched the next original.
No extra PNG metadata appeared.

The samples use a fictional project, guest access, light mode and scale 1.
These checks grant no application permission. David retains visual and usability acceptance.

See the [acceptance record](../../V11-2-VALIDATION.md) for regression, rollback and native editor results.
