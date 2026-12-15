# Controlled disclosure examples

These are fictional exercises. None establishes owner consent. From the repository root with the approved prerequisites already available:

- Run `python -B -m unittest discover -s tests -p "preference_*_test.py"` for synthetic scope, registration and refusal cases.
- Use `python -B tests/preference_behavior_browser.py http://127.0.0.1:9591` with a dedicated matching ChromeDriver and WSS_CHROMIUM_BINARY set to the approved Chromium 151 executable. Start and stop your own disposable driver separately. This test creates isolated pages on a temporary loopback port. It cannot inspect arbitrary sites.
- Use `node tests/preference_behavior_routes.cjs` with the same browser executable and approved Playwright available. This independent test intercepts the two fictional HTML routes inside a disposable browser. No product endpoint is needed.

## What is measured

The Python harness checks 34 browser cases against four policies each and refuses one redirected response before starting a browser. Source identity, live response, DOM, navigation, association, keyboard, actual visibility, hidden focus, pointer and settled state provide distinct observations. A native details control, icon-free button, icon-only control, accordion and repeated rows are among the cases. A keyboard-only fixture demonstrates detection even when pointer activation has no effect. This is not proof of touch accessibility. The slim examples omit unrelated inputs for the existing verification harness. Unknown or unsafe cases, altered source and incomplete discovery must stay unverified. One inline case also exercises page-specific exception expiry and revocation. Four examples test restored defaults after reload.

The navigation example uses the #details route within one document. The independent Playwright check instead requires a new document at /details.html and a working return link. It exercises a drawer, date input and chevron link at 320, 390 and 1280 CSS pixels before save, after fictional save, during pending sync, after fictional sync and after reload. These simulated transitions do not contact a server. Neither exercise establishes native editor delivery, speech, accessibility conformance or support for arbitrary application logic.

## Frozen source inventory

`inventory.html.txt` is inert test input. Its expected counts are in `tests/preference_inventory_test.py`. Source detection initially found 31 of 32 instances. The generic tab now appears as an unmapped candidate. The unchanged known fixture reached 32/32. A separately authored set in tests/preference_holdout_test.py initially scored 43/48. It missed a fieldset, alert dialog, popover, language-only HTML and print-preview frame. After detection changes all 48 were recognized. The post-fix result is a regression measurement, not another blind trial. These are structural candidates. No iframe title can establish printed output or markup prove behavior.
