# V7 fictional usability study

Use the existing local Chromium, matching dedicated loopback ChromeDriver, Python environment with the repository's PDF tools and existing Playwright runtime. Run from the repository root. Set WSS_CHROMIUM_BINARY to the approved executable and WSS_PYTHON to the Python executable. No web application, server, credentials or real submission is needed. Keep the output outside the source tree.

## Protocol

Freeze the expected cases before tuning. The 40 repair views and 12 museum views have distinct IDs. Keep the museum sample separate. The detector receives a task inventory without answers. The three B cases are measurement checks outside either denominator. One probe targets one observation per case. Passing the probe makes no claim about unrelated page behavior.

1. Run `python -B tests/v7_fixture_test.py` to check the frozen inputs and separation.
2. Run `node examples/verify-v7/exercise.cjs ../probe-output` using a new directory. Playwright intercepts the fixed local pages in memory. Its independent targeted checks cover both the current and proposed states. The scripted form queue copies a synthetic submission on acceptance and drains it to an in-memory destination on reconnect. Neither the queue nor the form contacts a service. The 2× CSS zoom stress case separately checks fit under magnification.
3. With a fresh approved driver on loopback, run the following Python in a fresh process, replacing the port with that of the dedicated driver.

```python
import sys, json
from pathlib import Path
sys.path.insert(0, 'skills/web-style-system/scripts')
from usability_measure import capture
for sample in ('views', 'unseen-views', 'boundaries'):
    source = Path('examples/verify-v7', sample + '.json')
    target = Path('../driver-output', sample).resolve()
    target.mkdir(parents=True)
    capture('http://127.0.0.1:19693', target, json.loads(source.read_bytes()))
```

4. Run each independent adjudication and retain its full JSON output.

```text
python -B examples/verify-v7/adjudicate.py ../driver-output/views ../probe-output/checks.json
python -B examples/verify-v7/adjudicate.py ../driver-output/unseen-views ../probe-output/checks.json --unseen
```

Check the B captures separately. At 320 × 710, B01 must keep two rows and B02 and B03 must fit on one row. The cases set available space to the combined measured widths plus the 12 px gap, minus one, exactly, and plus one pixel, respectively. Both sides reserve 4 px focus clearance. Compare the unchanged V4 dialog separately with its owner-approved 320 × 710 reference using the original ChromeDriver rendering path. Other widths and other engines do not inherit approval.

## Frozen record and disagreements

The initial files ended with a Windows newline. The raw development oracle SHA-256 was `0e534d6e6b5a25fb868bad7e26447a9795a4e41b848dfffb2a02bd43a87df8e7` and the separate museum oracle was `d1774402c49586dd3fe8e3683540189aaf584c618283fed3af36af0fe081198a`. The adjudicator pins their LF-normalized equivalents. No expected case changed.

The first held-out run stopped at H08 because the detector lacked a measurement for an optional-only form. An isolated run covered the other 11 cases. Retesting after correcting the measurement is exposed regression evidence. Do not describe it as another blind trial.

Two proposal defects escaped target-only scoring. With the original repair specimen `5a34412251dfe2adb0a80d022fa77db337f60ff65d424da9b2cd94c773d15134`, D05 changed Export to Cancel. With the original museum specimen `84d9959bdc8d1e50e46873ae25cd756d4d3be0efd0540401f59c79d6154a8cb2`, H07 removed the Pending status. Both preservation tests failed on the original proposals. The revised D05 only changes the secondary treatment. H07 moves the status below the action. Record a fresh full capture with the new pins after these changes.

The independent keyboard probe also initially disagreed on D33. Chromium returned an outline width of 3 px while the outline style was none. The probe now checks the painted style as well as width. Probe development also exposed an incorrect assumption about the shorter 12 px card text wrapping and a Tab traversal assumption. The corrected checks require the 16 px counterpart to wrap and confirm actual button focus before inspecting its outline.
