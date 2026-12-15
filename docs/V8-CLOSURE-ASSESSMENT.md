# V8 functional closure assessment

**Recommendation — keep V8 open.** The web and offline comparison work can be retained. Full three-platform acceptance still needs real Android and iOS evidence, the shared task outcomes and David's review. A browser failure can still prevent verification of an ordinary edit. The new supervisor is a local experiment only. No change to existing approvals or release authority.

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

## External dependencies and sequence

* **Windows diagnostics.** The [separate recording proposal](#optional-windows-recording) has David's approval for one session and still needs an administrator present for Windows consent. Investigate blocked browser threads, disk waits and host scheduling on the same failed interval. A clean diagnostic run cannot prove reliability.
* **Android.** Use a separately authorized, working accelerated disposable emulator host with the [approved Android build inputs](../examples/verify-v8/android/TOOLCHAIN.md). The two verified APKs do not prove execution. Keep acceleration and Windows settings unchanged pending authorization.
* **iOS.** Use an authorized Mac with Xcode 16 or later, SwiftUI, XCTest, CryptoKit, iOS 17 or newer simulator, xcresulttool attachment export, Python 3.12 and the existing verifier environment. Follow the [iOS fixture procedure](../examples/verify-v8/ios/README.md). No physical device, account or signing change is required for the fictional simulator fixture.
* **Efficiency.** Require an equivalent client configuration with counters and deferred context that leaves instructions, approvals, tools and skill resolution intact. The native path needs savings during rendering and evidence processing in addition to dispatch improvements. Preserve the ten native starts and ten conditional matched starts. Do not spend them on an unchanged design.
* **Final review.** Reconcile build-bound evidence for all required platform checks, rerun three shared tasks, compare desktop and mobile references with the actual implementations and return the results to David. Only David can grant final visual and usability acceptance. Keep the remaining performance targets visible if a future scope decision defers them.

## Optional Windows recording

**Approved for one session. No recording started.** Windows rejected the recorder-only elevation preflight with 0xc0000409. Both status checks showed no recording. No elevated browser, client or project code. The authorization remains unused. One local recording up to three minutes, ending earlier on a relevant failure. Only the recorder needs an approved elevated Windows session. The current token lacks the system profiling privilege (SeSystemProfilePrivilege). No change to policy, group membership, registry, service configuration or boot settings is proposed. If elevation requires a local UAC response or the policy still blocks the recorder, leave it pending. Never elevate the browser or project code.

The installed WPR 10.0.26100 CPU profile lists CSwitch, ReadyThread, ProcessThread and SampledProfile. DiskIO adds disk request and initiation data. This could distinguish ready threads waiting for CPU from storage waits and delays after shutdown commands. These machine-wide profiles may capture other applications' process names, command lines, file paths and stacks, can add overhead and need local space. Treat timings as diagnostics only. See [Microsoft WPR command options](https://learn.microsoft.com/en-us/windows-hardware/test/wpt/wpr-command-line-options) and [system trace provider permissions](https://learn.microsoft.com/en-us/windows/win32/etw/configuring-and-starting-a-systemtraceprovider-session).

Use a new private local directory outside Git and define $trace as its checked absolute path. Check for conflicting sessions first. Use the installed System32 recorder. Run each step separately, checking success before continuing. Never stop or cancel a session started by someone else.

```powershell
wpr.exe -status
wpr.exe -status -instancename WSSV8CC
wpr.exe -start CPU -start DiskIO -instancename WSSV8CC
# Run the approved fictional workload separately without elevation.
wpr.exe -stop "$trace\wss.etl" "WSS V8 disposable Chromium" -skipPdbGen -instancename WSSV8CC
wpr.exe -status -instancename WSSV8CC
```

On interruption or failed save, if this trial's recording remains active, use the following commands.

```powershell
wpr.exe -cancel -instancename WSSV8CC
wpr.exe -status -instancename WSSV8CC
```

Decode locally using the installed tracerpt utility from that private directory without elevation where possible. No symbol downloads, uploads or new analysis software. If data is missing or undecodable, record the gap.

```powershell
tracerpt.exe "$trace\wss.etl" -of CSV -o "$trace\events.csv" -summary "$trace\summary.txt"
```

Retain only redacted aggregate measurements. Delete the specific ETL, CSV, summary and any additional trial-created files after analysis. Verify removal and inactive recorder status, then close the elevated session. No system setting requires restoration.
