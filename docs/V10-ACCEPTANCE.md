# V10 acceptance matrix

Local V9 base 8c498411e9fc87edf938df2c4c99335809005271. Evidence applies to the V10 branch only. Review [policy decisions](V10-POLICY.md), [KPI definitions](V10-KPI.md), [measurements](V10-SCALE.md) and the [operator guide](../skills/web-style-system/references/enterprise.md). A technical pass has no publication or owner-acceptance effect.

## Reproduction and scope

Windows 11, Python 3.12.14, Node and local Chromium 151.0.7922.34. All applications and actor roles in these checks were fictional. P, E, I and X below refer to the policy, evaluation, integration and export modules under tests/enterprise_*_test.py. From repository root run python -B -m unittest discover -s tests -p "enterprise*_test.py". Each expected result is an explicit test assertion. Use the current trusted interpreter and an unused local ChromeDriver endpoint for python -B tests/enterprise_browser.py NEW_EMPTY_PATH DRIVER_URL, with NEW_EMPTY_PATH absent. Run node tests/enterprise_dashboard_browser.cjs OUTPUT FOLDER/store/enterprise.html with an existing private OUTPUT, approved Playwright and WSS_CHROMIUM_BINARY. Never place private captures or generated dashboards in Git.

The initial integrated exercise ran on the development tree. The corrected evidence reader and export are in 2a66b26. Final action-priority and coverage checks correspond to e800253, following fe51222. All time claims retain their own documented batches. Evidence below is scoped to these configurations. Local private logs are named in VALIDATION.md.

| Case | Given and action | Expected and observed | Evidence and limit |
| --- | --- | --- | --- |
| 01 | Three V9 registrations, enable and disable | Prior history, standalone lookup and file bytes retained | P, I, baseline. No real upgrade |
| 02 | Approved version, adopt A, defer B, leave C out | Separate obligations and no sibling changes | P |
| 03 | Change reviewed proposal before recording | Stale digest refused | P |
| 04 | Wrong actor, self-review or missing proof | Refused at operation boundary | P. No enterprise identity |
| 05 | Mandatory failure with missing proof and open approval | Blocked with all three counts | E |
| 06 | Exercise six outcomes and partial scope | Outside scope earns no pass. Partial evidence cannot clear an application | E, I |
| 07 | Simulated waiver before, at and after UTC expiry, then revoke | Raw failure retained. Expiry at equality. Explicit repeated grants counted | P, E, I |
| 08 | Conflicting adoption, variant and dependency changes | No implicit override. Explicit resolution required | P |
| 09 | Roll back one application | Existing scope and sibling decisions retained | P |
| 10 | Switch checkout or application and reject foreign evidence | Stale publication refused. Prior snapshot preserved | P, E, I and V9 registry regression. Seven Windows junction cases and two offline Linux file-link cases passed. Windows file-link privilege unavailable |
| 11 | Corrupt snapshot or history, interrupt writes and contend for a decision | Refusal, independent recovery and preserved earlier records | P, I, X. Live interruption separate |
| 12 | Recurrence after resolution, shared input | One common source group retains separate obligations | E, I. Only when source provenance matches |
| 13 | Change synchronized document text, dialog order and list controls | Dialog 9/9. Cards 56 matches and 8 unverified under load. Serial retry 64/64, 16 adjusted after mutation, 64/64 restored. Eleven controls and 23 negative tests passed | Chromium. Preserve renderer risk |
| 14 | Conditional and optional fields at 16, 17 and 18 px | Nine size/width combinations passed. Presentation and behavior 12/12 each | Chromium. Overall 11/12 because speech remains unobserved |
| 15 | Mobile proof missing, incompatible or unsupported | No web result promoted to mobile evidence | E and V8 regression. Native platforms deferred |
| 16 | Reconcile original reports, dashboard and scoped archive | Expected counts, selected identities, image pairs and manifest verified. Changed ZIP and stale export refused | X, browser and dashboard harnesses. Synthetic identities |
| 17 | Keyboard, enlarged text, long values, hostile text | All three widths passed including navigation, six image pairs and review IDs | Chromium 320, 390, 1280. Dashboard visuals and usability accepted by David |
| 18 | Compare hashes and times around offline reads | No changes. Active time-dependent obligations checked | Baseline, I and browser |
| 19 | Install disposable Codex adapters, no watcher | Both approved project folders loaded exactly three trusted commands with inactive watchers. Trust removed | [Native record](V10-NATIVE.md), 5019d80 |
| 20 | Two ordinary changed turns | Four completed changed turns across both applications, four primary receipts. Repeat Stop produced no duplicate | [Native record](V10-NATIVE.md). One declined command flagged in A. Clean H repeat. Simulations excluded |
| 21 | Interrupt and recover a real review | Interrupt preserved pending state with zero new receipts. Fresh edit cleared pending with one receipt and three matches | [Native record](V10-NATIVE.md), G and R |
| 22 | Attempt release or source authority from governance | Release role denied. All outcomes run in a pure evaluator. Source inventory unchanged | P, E, I and browser. No remote or deployment test |

## Final evidence boundary

The [native trial](V10-NATIVE.md) used 5019d80 with the same underlying verifier and hooks. At 148d246 the 33 enterprise tests, dashboard checks at all three widths, scoped export and three-application exercise passed again. Fresh 64-check card baselines passed on V9 and V10. The earlier timeout remains recorded. See [regression and security results](../VALIDATION.md) and [unmet timing](V10-SCALE.md). No case grants acceptance or permission to publish.

## Integrated fictional results

Three applications adopted headers v1 for three specified web pages each. One application met that policy, one was blocked and one was incomplete. Three matches and three adjustments yielded 50% raw conformance. Three stale checks earned no credit. Six of nine checks were measured (66.67%). The separately tested unavailable scope withheld its denominator. There were no current exceptions or pending decisions. Mobile evidence and the deliberately excluded About page were outside this particular policy. The executive view never awarded an overall pass.

The reference is a reconstruction of the approved text proposal. Actual counts reflect three selected applications instead of the illustrative five. The implementation includes local navigation, UTC, simulation labels, private image comparisons and revision details. David accepted the visuals and usability.

## Formal functional closure

David accepted the documented validation results and functional closure recommendation for fd5522e9a68099b4579b87efe6c013be386b489a, including the Chromium interruption risks and editor feedback limitations. The [closure record](V10-CLOSURE-ASSESSMENT.md) preserves unresolved risks, performance targets and deferred checks. Acceptance changes no measured outcome, approval boundary or release permission.
