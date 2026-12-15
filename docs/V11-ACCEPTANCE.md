# Design preferences | local acceptance record

Integration 040118f plus the guard, inventory and follow-up tests delivered alongside this record on feature/v11-design-preferences. V10 baseline 45f7700f87cd95efbf485d4d0fed42f101bd63ba. Windows, Python 3.12, local Chromium 151, fictional projects only. Simulated consent is never David's approval. No release decision.

## Start and recover

Say **Set up my design standards** to the installed guided skill. See [first use](V11-FIRST-USE.md) for two installed-client starts and the boundaries of this evidence. Read the [operator steps and rollback procedure](../skills/web-style-system/references/preferences.md) before a trial. One command starts review after the project and permissions are known. Clean installation, discovery plan creation, driver startup, style references and trust are separate setup work. Opening the sheet grants nothing. A single confirmation applies only to the shown preference generation. Existing guided style approvals and correction permissions remain independent.

[Coverage](V11-COVERAGE.md) · [Timing](V11-PERFORMANCE.md) · [Examples](../examples/verify-v11/README.md)

## Evidence key

All short names below refer to tests/preference_*.py, except the indicated Node scripts. Recheck with the installed prerequisites from the repository root. Use a fresh private folder per journey, set WSS_CHROMIUM_BINARY to the approved local control and run a dedicated matching driver. Use only authorized disposable fixtures. Stop the driver after the checks.

```text
python -B -m unittest discover -s tests -p "preference_*test.py"
python -B tests/preference_journey_browser.py NEW_PRIVATE_FOLDER http://127.0.0.1:9593
python -B tests/preference_compatibility_test.py http://127.0.0.1:9593
```

J = journey_browser with fresh discovery then Harbor and Papertrail. B = behavior_browser plus behavior_routes.cjs. F = flow_test and runtime_test. S = store_test, boundaries_test and publication_test. C = compatibility_test with driver. V = view_browser.cjs, view_test and lifecycle_browser.cjs. Pass is limited to the stated fictional condition. Partial requires additional proof. Pending does not count as passed. Native delivery is separately required even when manual browser checks pass.

| Case | Starting condition and expected action | Result, evidence and remaining check |
|---|---|---|
|01|Fresh project, start once, review and apply|Pass for installed, pre-scoped entry only. Two real starts, an illustrated package, one simulated confirmation and unchanged active outputs. Automatic delivery checked separately. No cold install, human or broader style adoption credit.|
|02|Restart after approval, no repeated decision|Pass. J launches a fresh interpreter and finds zero new choices. F preserves deferred groups.|
|03|Approve Orders and defer Returns without changing source|Pass. F, S and J preserve scoped rules, withhold deferred guidance and compare source.|
|04|Remove required expansion during ordinary development|Pass. Harbor lost required expansion while the heading still matched. Native Adjust followed by Match on restoration.|
|05|Introduce prohibited icon-free expansion|Pass. Papertrail gained icon-free inline expansion. Both the prohibition and required navigation failed. Both recovered on the next native turn.|
|06|Permit unrelated controls without false positives|Pass in B for navigation, drawer and date input focus. Native picker internals excluded.|
|07|Hide a trigger without restoring details access|Pass in B. Inaccessible details fail even under a prohibition.|
|08|Exercise keyboard, focus, incorrect state and hidden content|Pass in B for bounded controls. No speech credit.|
|09|Revise shared preference and preview consumer adoption|Pass for shared_test. The existing shared standard preview names two consumers with different values. One adopted, one deferred, the third was refused. Foreign confirmation failed. Independent V11 preferences and exceptions survived adoption and rollback. This grants no transfer of behavior policy.|
|10|Add unmapped page or repeated custom element|Pass for grouped review queue in J and F. Mapping still requires review before interaction.|
|11|Narrow width, larger text, translation, theme and platform exception|Pass for the fictional web matrix and synthetic platform exception, expiry and withdrawal. Added light RTL, dark LTR and German currency. No native mobile claim.|
|12|Typography, wrapping, required fields, list settings and sync|Pass within the named fictional exercises. Document cards, dialog wrapping, required fields, paging and simulated save/sync exercised separately. No live synchronization claim.|
|13|Interrupt review, break hook and lose browser|Pass for adapter_test synthetic events, S interruptions, J 503 and outage_browser real disconnect. Four separate receipts show Match, Unverified, Adjust and Match. Live delivery is case 17.|
|14|Attempt foreign approval and unauthorized behavior change|Pass in S and C. Project binding and correction grants unchanged. Confirmed preference is verify-only.|
|15|Roll back and verify fresh proof|Pass. J rejects old result, restores prior choices with new version, reads original artifact unchanged and obtains a new receipt.|
|16|Disable overlay and retain standalone verification|Pass for J and C. New full verification returns one heading Match without preference output. V10 incomplete evidence retains its status.|
|17|Ordinary editor turns with trusted hooks, watcher off|Pass for the two installed projects. Three scoped client hooks, no watcher or manual editor invocation, independent observation and one receipt per changed turn. See native report for limitations.|
|18|Second application with opposing rule|Pass in J. Separate histories produce different expected adjustments and both recover.|
|19|Unassisted novice completes setup through restart|Authorized deferral, unpassed. A willing first-time participant must use the same clean fictional project without rescue. Record each setup and assistance event.|
|20|Ambiguous request, five meanings, exceptions and hard constraints|Pass in scope_test. Five meanings, ambiguous wording, mapped auditor exception and expiry. Inaccessible content stays mandatory. Device settings cannot be stored as a design decision.|
|21|Race or change the proposal|Pass. S admits one winner and rejects altered sheets, changed inputs, stale or foreign approval.|
|22|Interrupt each store write and tamper without changing metadata|Pass in S and J. Only coherent generations read back. Restore from prior images and recheck after rollback.|
|23|Misleading handler, redirect, injection and private fields|Pass for controlled B, S, view_test and transport_test cases. Two local ports, zero second-origin requests or submissions after the fix. Unsafe page text could not become a control. Private path refused. No claim about arbitrary websites.|
|24|Repeated or virtual rows and incomplete observations|Pass for the repeated-row alternative. Chromium detected hidden and missing second controls while the first remained accessible. F preserves mixed gaps and failure. No virtualized list coverage claimed.|
|25|Alter a helper or source after verification|Pass for S, J and C. Runtime bytes affect trust identity, stale results are rejected and historical evidence carries no new credit.|
|26|Reconcile inventory, lifecycle and dashboard totals|Partial. See coverage. Original unseen sample 43/48 missed the 95% requirement. Revised 48/48 is regression only. Library 52/55 before, 55/55 after. Two additional blind misses 36/70 and 44/84. Rechecks 67/70 and 77/84 cannot replace them. [Five further independent cohorts](V11-DISCOVERY-VALIDATION.md) all missed. Latest blind 97/140, corrected 116/140. See the single-family conflict before retesting.|
|27|Edit shared dependency, rename page, edit during lookup|Pass across S and native evidence. Dependency fan-out, route loss and racing reads were exercised separately from live duplicate prevention.|
|28|Measure enabled and disabled costs against V10|Carried forward, unpassed. Latest paired groups 26/32. The earlier populated group met 6/8 budgets. See the follow-up measurements and separate native report. Browser-backed scale and equivalent token comparisons remain open.|
|29|Preserve required fields, paging, focus, correction authority and readback|Pass in C plus archived V10 readback. Controls exercised separately from the verification plan. No old-client approval of new behavior.|
|30|Use sheet at three widths with keyboard and enlarged text|Pass for V scripted coverage. David retains visual and usability acceptance.|

## Reconciliation

27/30 demonstrated under the stated boundaries (90%). Independent discovery below threshold (26), novice observation deferred (19), performance carried forward (28). See [closure review](V11-CLOSURE-ASSESSMENT.md). For outage_browser use a fresh project path and the path to a dedicated matching driver executable as positional arguments. It starts and stops only its own child. The follow-up runs used manual credentials-free fixtures and no watcher. A passing manual run cannot replace case 17.

## Limits and next verification

Never interpret this table as clearance for an arbitrary real application. Automated comparisons recognize controlled examples. Unmapped or unsafe content must use the existing guided process and remains unverified for unsupported checks. Do not activate a handler simply because a label looks familiar. Expansion rules do not authorize changing navigation.

For any future trials obtain fresh authorization. Use only the named fictional trial folders, reviewed hooks and bounded starts. Keep the watcher disabled. Count attempts independently, including failures. Compare changed source and receipt identities, record guidance separately from consumption and remove temporary trust. Never fill in a missed event by running the verifier manually. Then run the novice protocol, scanners and platform-specific link cases with the approved tools. Preserve inherited V10 Chromium interruptions, editor feedback limitations, token and timing goals, deferred diagnostics, Android, iOS, physical-device and speech validation. No new acceptance of these risks is inferred.

## Browser and approval boundary checks

The original probe detected a changed location too late. In a controlled two-port test a second loopback origin received one request before the result became Unverified. The first Chrome filter configuration was rejected and the next allowed a redirect hop. Neither was accepted as protection.

For recognized, self-contained fictional probes, preference_behavior.pinned now fetches exactly the mapped local path without following redirects, rejects unexpected metadata and checks the entire response against the expected body. Chromium renders those same bytes on a temporary isolated loopback origin. The receipt identifies that transport. This cannot prove behavior that depends on authentication, original-origin storage, external assets, server headers or real services. Do not use this fixture channel to certify general applications. The legacy renderer and uncontrolled applications are outside this isolation claim.

The controlled rerun recorded a single source request, zero destination requests and zero submissions. At the isolation checkpoint all 32 browser conditions and the pre-browser refusal met their expected outcomes. This includes deliberate Unverified results. Six socket resets were logged by the server during the full rerun. No affected assertion was suppressed. Separate negative tests initially exposed acceptance of restrictive content policy, attachment disposition and conflicting media type. Those three responses, refresh and cookie-setting are now refused. A synthetic instruction displayed as text could not create a confirmation button. Same-sized and same-time report modification invalidated lookup. A substituted approval sheet and a source change during lookup were refused after correction. No new trust was set.

The initial review of two separate deferrals of the same task counted one. Labels now include the relevant page scope and decision identity. The regression counts two. A single unknown repeated custom element is still grouped for review.

The follow-up includes two extra repeated-row cases. All 35 conditions met their expected outcomes with two logged connection resets. The correct first row did not mask a hidden trigger or missing details in the second.

## Observed manual journey times

One final Windows run of journey_browser with the approved local Chromium 151 and matching driver recorded 0.004 s for the isolated discovery call and 3.081 s until the clean review command returned. This excludes installation, driver start, human reading and trust. Four changed-page checks took 2.421, 3.642, 3.723 and 3.158 s in execution order (median 3.400 s). The earlier pre-isolation run took 2.594, 3.696, 3.665 and 3.117 s. These are single fictional journeys, not statistically comparable cohorts or evidence of native editor latency. The separate paired scale report predates final transport and discovery changes. Do not treat it as a pass on the final code.

## Validation gates

The independent reviews were local and targeted. Pattern checks before commits do not replace repository history, malware, dependency and source scanning. The original manual checks used no native trust or metered sessions. See [native validation](V11-NATIVE.md) for subsequently authorized trials, scanner and platform results. Owner acceptance remains pending.
