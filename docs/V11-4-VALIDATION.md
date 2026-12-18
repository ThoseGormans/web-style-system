# V11.4 worksheet checks across all 4 phases

[Owner guide](OBJECT-WORKSHEET.md) · [Technical guide](../skills/web-style-system/references/object-inventory.md) · [Installation](INSTALLATION.md) · [V11.3 record](V11-3-VALIDATION.md)

**Stage — Built and tested.** Work started on `develop` at [6851da5](https://github.com/ThoseGormans/web-style-system/commit/6851da5ace629d38308848d230e32e938b775182).
Tests used synthetic pages, images and decisions. No customer application changed. No merge or deployment occurred.

## The missed button

The original audit reported 4 inspected buttons and no findings. **Save copy** still used 14px text.

| Observation | Approved | Measured | Result |
| --- | --- | --- | --- |
| Original replay without paired images | 16px | 14px | 3 of 4 matched. The difference stayed open. |
| Complete paired evidence | 16px | 14px | The audit proposed 1 pending fix. |
| Corrected measurement | 16px | 16px | 4 of 4 matched. |
| Text still correct, icon shifted 2px and clipped | 16px | 16px | 3 of 4 matched. The geometry check caught the defect. |

A separate test found 2 missed buttons under 1 style. The owner received 1 approval question.
The Phase 3 ledger verified exactly 2 selected fixes and all 4 buttons.
A later change to another button reopened its row. The Phase 1 approval stayed unchanged.

## The 6 corrections

| # | Earlier gap | Verified behavior |
| --- | --- | --- |
| 1 | An empty Phase 2 findings list hid a missed button. | [Audit tests](../tests/v114_audit_test.py) compare the original rows with new measurements before selecting repairs. Duplicate or unsupported proposals stay on hold. |
| 2 | Keep current could preserve 11px against 16px evidence. | [Baseline tests](../tests/v114_baseline_test.py) reject conflicting values and invalid source locations. An earlier approved worksheet still verifies unchanged. |
| 3 | Correct text hid a clipped button. | [Control tests](../tests/v114_objects_test.py) check spacing, alignment, wrapping, dimensions and clipping across repeated controls. Kept geometry needs matching evidence. |
| 4 | The dashboard kept the previous count. | [Recheck tests](../tests/v114_recheck_test.py) changed the match count from 4 to 3 and back to 4. The edit count stayed at 1. Stale evidence lost credit. |
| 5 | A new link or an element beyond the preview could disappear. | [Collection tests](../tests/v114_objects.test.mjs) and import tests retained 502 objects. A new link stayed open. Incomplete samples could not establish full coverage. |
| 6 | A page showed a match with unresolved differences. | [Page tests](../tests/v114_visibility_test.py) kept the page unverified. The [dashboard](../tests/v114_visibility.test.mjs) exposed all 5 open rows and rejected stale report links. |

Additional tests held conflicting changes to the same property while allowing a separate approved property.
[Worksheet tests](../tests/v114_sheet_test.py) checked read-only access, source details, missing objects, escaped text and preserved approval files.
Only the user's selected fixes authorize edits. The worksheet and dashboard do not grant permission.

## Button dimensions and platform verification

We continued from [fff9094](https://github.com/ThoseGormans/web-style-system/commit/fff9094db86b4d64016d66cee5fcaebe81b5d243).
The [correction](https://github.com/ThoseGormans/web-style-system/commit/f3f06074dca69427924a47691ea5b62aace2c953) compares rendered widths and heights across all available measurements.
The preview showed 60px while the inventory and geometry showed 120px. Both checks previously accepted the button.
The worksheet now reports **3 of 4**. The button audit marks that control **Unverified**.
A new capture must resolve the conflict. No correction or exception receives automatic approval.

- [Dimension tests](../tests/v114_objects_test.py) reproduced 15 failing cases before correction. All 47 focused tests then passed.
- 112 additional comparisons covered 4 buttons, 2 axes, 2 measurement sources and 7 offsets.
- A difference of 0.5 CSS pixels passed. A difference of 0.51 failed. The original measurements and decisions stayed unchanged.
- Separate checks caught 32 geometry defects and 4 incorrect colors. Missing, hidden, swapped and newly added controls stayed open.

| Platform | Verified evidence | Passed | Skipped |
| --- | --- | ---: | ---: |
| [Windows Server 2025](https://github.com/ThoseGormans/web-style-system/actions/runs/50331785936/job/155261063867) | Open readers during 3 individual replacements and 1 batch publication | 4 | 0 |
| [Chrome 151 on Windows](https://github.com/ThoseGormans/web-style-system/actions/runs/50331989211/job/155261773334) | Required fields and pagination across 5 preference states | 1 | 0 |

The first [Linux browser job](https://github.com/ThoseGormans/web-style-system/actions/runs/50331785936/job/155261063175) stopped during session creation.
The unchanged test passed on Windows with Chrome for Testing and ChromeDriver 151.0.7922.138.
The [supplemental Linux job](https://github.com/ThoseGormans/web-style-system/actions/runs/50331989211/job/155261772860) checked 20 button cases at each of 320px, 393px and 768px.
Chrome 158.0.8127.88 returned all 60 expected results. The job also passed 14 worksheet tests.
The temporary workflow used read-only repository access. We removed it after verification.

## Regression tests

### After the dimension correction

We matched the results against all 1,169 Python test names. Each test counts once.
Windows ran the 5 platform cases that Linux skipped. The additional browser examples are separate.

| Suite | Passed | Failed | Pending |
| --- | ---: | ---: | ---: |
| Node | 214 | 0 | 0 |
| Python on Linux | 1,164 | 0 | 0 |
| Python on Windows, including Chrome 151 | 5 | 0 | 0 |
| **Total** | **1,383** | **0** | **0** |

A separate 4-button test followed the same approved worksheet through the audit and the later page check.
The approved label size was 16px. The button geometry measured 44px wide.

| Preview width | Text size | Verified buttons | Proposed changes | Page result |
| --- | --- | --- | --- | --- |
| 60px | 14px | 3 of 4 | 0 | Unverified |
| 44px | 14px | 3 of 4 | 1 | Unverified |
| 44px | 16px | 4 of 4 | 0 | Match |

The conflicting width blocked the proposal until the measurements agreed.
The assistant then proposed only the text correction. The original worksheet and checkpoint stayed identical.

We also installed the package from `fff9094` in a disposable project with a saved approval.
We upgraded, rolled back and upgraded again. Each installation matched the expected 182 package files.
All 36 original project and approval files kept their hashes. The read-only view granted no edits.

### Original V11.4 results

The suites ran on Linux in a separate checkout with Python 3.12.16 and Node.js 24.24.0.
The second run included the overlap correction and the updated installed instructions.

| Suite | Passed | Failed | Could not run |
| --- | ---: | ---: | ---: |
| Node | 214 | 0 | 0 |
| Python | 1,161 | 0 | 5 |
| **Total** | **1,375** | **0** | **5** |

Run these commands from the repository root to repeat the automated checks.

```sh
node --test
python -B -m unittest discover -s tests -p '*_test.py' -v
```

## Installed upgrade and recovery

1. Installed the 180 files from the starting commit in an isolated project.
2. Checked the upgrade preview. The original files stayed unchanged.
3. Upgraded to 182 files. Saved approvals, kept choices, exceptions, settings and project instructions stayed identical.
4. Rolled back and compared all 180 original file hashes. Every hash matched.
5. Reinstalled the package. All 50 V11.4 Python tests passed from the installed directory.
6. Started the local watcher 4 separate times. It recorded 4 distinct results and 12 unverified comparisons without a browser.
7. Removed the test adapter. All 13 original example files matched.

The first test harness used a symbolic link. Node did not run the audit command through that path.
The installer requires real directories. The installed retest used the actual path and the same tests.

A separate test used `6851da5` to create a synthetic Phase 1 approval.
V11.4 opened the 4 original rows in JSON and HTML. All 32 saved file hashes stayed identical.
The new view included the existing button dimensions for verification. It granted no edit permission.

## Remaining checks

- The worksheet example had 4 rows and 1 open difference. Print approximations fit 320px, 390px and 1180px.
- Live worksheet layout, native assistant execution and owner acceptance remain unverified.
- The test data cannot establish coverage for a customer application. A fresh check needs its authorized views and measurements.
