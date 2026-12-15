# V8 functional closure assessment

**Recommendation — ready for David's scoped functional closure decision.** Accept the local web workflow, offline comparison, evidence protection, native handoffs and dashboard subject to the limitations below. V8 remains open pending David's decision. No full three-platform claim or release authority. See the [acceptance matrix, regression and security review](V8-ACCEPTANCE.md).

## Evidence and scope

| Measure | Current evidence | Decision |
| --- | --- | --- |
| Local exercises | 15/15 A through O in [frozen expectations](../examples/verify-v8/EXPECTATIONS.md) | A–G web portions, H–M synthetic reader controls, N–O compatibility and repeat behavior |
| Local exercises plus four targets | 16/19 (84.2%) | Includes the prior complete lookup result once |
| K02 required platform checks | 10/31 (32.3%) | 21 checks missing. This is platform coverage. No approved overall weighting exists. |
| K03 shared tasks | 0/3 complete | No task has all required native evidence |
| Lookup overhead | 349.533 ms V8 and 393.980 ms V4, -11.28% | Met the +15% ceiling in the last complete benchmark. Later incomplete runs cannot establish repeatability. |
| Native card edit to receipt | 27.191 s median | Above the strict 20 s target |
| Equivalent token reduction | 51,788 fresh and 51,809 repeat in retained pairs | 60% savings unverified. Repeat budget 20,715 tokens. |
| Chromium 151 | Blank destination, renderer timeout and incomplete shutdown across trials | Sustained reliability open |

See [validation history](../VALIDATION.md), [performance evidence](V8-PERFORMANCE.md) and [report storage](V8-REPORT-STORAGE.md). Preserve all V1–V7 behavior, automatic verification, local lookup, receipt ownership, legacy report reading, portable exports and complete byte verification. Existing web, synthetic, APK build and offline export checks remain distinct from native runtime results.

## Supervisor assessment

The disposable Windows owner started a waiting launcher, assigned it to a job, then allowed it to create the local driver. It pinned the launcher, driver and verified console host with open handles. Its nonblocking batch gate rejected overlapping callers within that owner. It required the original live members after each batch. A separate 500 ms experiment limit applied only to the ownership check. Missing admission proof, a failed check or an interruption quarantines that owner. A successful OS cleanup cannot repair a missing protocol response or retroactively validate a failed review.

**Keep the supervisor experimental.** The [follow-up diagnostics](V8-PERFORMANCE.md) verified a pinned listener and rejected competing fixture launchers. A stale file cannot safely authorize a new owner. The failed original test endpoint stays quarantined. The new endpoint completed 63 workload events and failed final teardown. A separate test identified the original console helper outliving the launcher in 28/28 fresh jobs. Use one existing termination budget across all original handles and require zero descendants. Keep the failure if confirmation is late. Independent client authentication, host-loss recovery, portable ownership and native hook integration remain open.

The failed Returns navigation exposed a Chromium cancellation before the server received the request. ChromeDriver acknowledged it anyway. The verifier correctly refused the blank destination. The cancellation trigger and the long browser shutdown stalls remain unresolved. Capture network cancellation details on a failing request and correlate scheduler activity with the actual stalled processes. Carry these issues forward without enabling the prototype.

A production candidate should meet these conditions before enabling it.

1. Bind a dedicated driver endpoint to the verified process and an exclusive request owner. Queue or refuse a second batch without consuming capacity from the first. Treat a stale lease or uncertain client death as quarantine. Require verified driver termination and zero job members before replacing the endpoint.
2. Keep the existing single navigation, exact destination, frame and document checks, viewport, screenshots and cleanup deadlines. Correlate a failing request with server receipt and CDP loader identity. Preserve failed results. No replay of a failed capture or premature release on timeout.
3. Keep PostToolUse observation, Stop correction and Interrupt behavior separate. A client must check the same approved edit identity before and after an isolated review. Preserve authorization and rollback checks even if the supervisor disappears. Prove this with a watcher-off native trial before enabling integration.
4. Keep Windows-specific imports outside portable lookup. A Linux process group or macOS process snapshot alone cannot establish equivalent descendant ownership. Keep the current driver path on unsupported hosts. Require platform-specific lifecycle tests before claiming parity.
5. Recheck overlapping callers, host loss, cancellation, stale identity, PID reuse, unrelated listeners, residual descendants and acknowledgement loss. Reproduce improvements across the original seven-arm benchmark and approved native workloads. Recheck security, compatibility, dashboard links and evidence integrity on the exact candidate.

## Outstanding defects register

No 🔴 critical closure blocker identified in the reviewed local scope. Neither issue below was shown to produce a false verified result. David must explicitly accept the interruption risk for scoped closure. A newly confirmed false pass, unauthorized edit or lost evidence blocks closure until corrected or separately accepted.

| Issue | Daily impact and remaining risk | Recovery and next proof |
| --- | --- | --- |
| 🔴 Unresolved functional defect — navigation or renderer failure | An ordinary edit can stop unverified. The browser sometimes cancels before the page reaches the server. The exact trigger is unknown. | Keep the failure. Start a fresh authorized review on a healthy dedicated driver. Correlate frame, request and process activity on a failing run, then repeat the original sustained workload. |
| 🔴 Unresolved functional defect — shutdown under load | A browser can linger after quit and delay later work. Reusing uncertain capacity risks overlapping jobs. A short successful run cannot rule this out. | Keep the suspect endpoint quarantined. Verify process exit before reuse. Test the ownership design above against interrupted and competing jobs before enabling it. |

The isolated restart lookup error could temporarily hide a result. No incorrect approval observed. Four subsequent passes including three on stable code. Monitor and preserve the exact state if it recurs. No reproducible blocker identified.

## Performance carry-forward register

| Requirement | Evidence and impact | Resource and exit test |
| --- | --- | --- |
| ✅ Completed and verified — lookup ≤15% in last complete run | −11.28%. Later incomplete batches leave repeatability uncertain. Everyday local lookup remains available. | Repeat the unchanged matched V4 comparison after browser stabilization. No closure hold. |
| 🟠 Performance target carried forward — editor median under 20 s | 27.191 s. Users wait longer for receipts. Shortening dispatch alone has insufficient demonstrated benefit. | Reduce browser work without dropping checks. Use the approved watcher-off card edits with unchanged timing and at least five alternating matched cycles. No closure hold. |
| 🟠 Performance target carried forward — 60% fewer repeat tokens | 51,809 repeat vs 51,788 fresh. Initial context alone exceeds the repeat budget. No savings promised for everyday use. | Need client support for equivalent deferred context and independent counters. Prove identical workload and protections before five matched pairs. No closure hold. |
| 🟠 Performance target carried forward — sustained Chromium 151 | Nine successful captures do not settle the failures above. Review availability remains uncertain under load. | Require clean original sustained runs including shutdown, without extending deadlines. Subject to the owner's defect decision above. |

## Deferred validation register

Every row is an 🟠 authorized deferral. None independently prevents scoped closure. None passes by deferral.

| Missing proof and reason | Daily impact and risk | Resource and later check |
| --- | --- | --- |
| Windows kernel trace and administrator consent unavailable while locked | No everyday dependency. Deep causes of stalls remain unknown. | Only in a later attended authorized session, elevate the recorder alone, correlate a failed interval and remove local traces. No policy changes. |
| Android acceleration and runtime. Software emulation did not establish runtime success. | Web use unaffected. Compiled APKs cannot prove Android behavior. | Use a separately authorized accelerated emulator host and [approved toolchain](../examples/verify-v8/android/TOOLCHAIN.md). Run instrumentation and import build-bound results. |
| iOS runtime requires Apple tools | Web use unaffected. Simulator behavior remains unknown. | [iOS procedure](../examples/verify-v8/ios/README.md) on a Mac with Xcode 16+, iOS 17+ simulator, XCTest and attachment export. Validate actual build and hashes. |
| Physical devices unavailable | Hardware, touch and display differences may escape simulation. | Repeat shared tasks on authorized representative phones with recorded conditions. |
| Screen reader speech previously deferred | Keyboard checks cannot establish spoken focus, errors or retry announcements. | Later use an attended screen reader session and record the actual sequence and any omissions. |

## Owner acceptance checklist

- [ ] Review the labeled desktop and phone pairs and dashboard usability. David retains final visual acceptance.
- [ ] Accept the two interruption risks for scoped use or identify a blocking correction.
- [ ] Authorize formal local functional closure with these limitations. This does not approve a release or certify native outcomes.

For future platform credit, supply approved per-platform task references under matching conditions. Current web captures lack a matching reference decision. This limits comparison confidence in normal use. Keep all three tasks unverified until references and missing native evidence are reconciled, then recompute K02 and K03. Dashboard approval alone does not approve task references. No physical interaction required for the scoped decision.
