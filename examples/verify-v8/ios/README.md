# Maintenance fixture · iOS capture and shared offline export

**Proposed, awaiting native execution and David's review.** These are SwiftUI and XCTest source overlays for an isolated blank project. No native rendering, executable build, platform convention or user outcome is certified here. Use only an authorized disposable simulator and its own blank project, without accounts, network data, real files or existing apps. The [Android instructions](../android/README.md) use the same Python exporter.

## Preconditions

* A Mac with an existing authorized Xcode, iOS SDK and installed simulator runtime. Target Xcode 16 or newer with `xcresulttool export attachments`, SwiftUI, XCTest, CryptoKit and iOS 17 or newer. No package manager, third-party Swift library, signing change or store account is required for this example. These are proposed host requirements, not detected versions. Do not download or install missing tools under this procedure.
* Python 3.12 with the standard library. The local synthetic exporter test and final import use the existing Web Style System Python environment with Pillow. No new dependency is needed by the converter.
* Suggested starting sizes are 375 × 667 and 430 × 932 points, portrait and landscape. Record actual runtime, geometry and deviations. Prefer a blank iOS App template named `Maintenance` with SwiftUI, no persistence framework, and a working `MaintenanceUITests` UI test target. Use a fresh export directory per run. Leave signing and shared workflows alone.

## Prepare the source and record exact inputs

Run from the repository root. The example uses an isolated Mac host and shell with `python3.12` on PATH. Set `PROJECT` to the blank project directory and `SIM` to a dedicated booted simulator from the inventory. Keep the UDID private. Verify no unrelated project is selected.

```sh
set -eu
ROOT="$PWD"
EXPORT="$ROOT/examples/verify-v8/ios/export.py"
RUN="$(mktemp -d)"
RUN="$(cd "$RUN" && pwd -P)"
mkdir "$RUN/raw"
: "${PROJECT:?Set the disposable Maintenance project directory}"
: "${SIM:?Set the authorized simulator identifier}"
{
  sw_vers
  xcodebuild -version
  xcodebuild -showsdks
  xcrun swift --version
  xcrun simctl list runtimes
  xcrun simctl list devices available
  python3.12 --version
} > "$RUN/toolchain.txt"
REV="$(git rev-parse HEAD)"
python3.12 -B "$EXPORT" prepare ios ios-1 "$REV" "$RUN/source" > "$RUN/identity.txt"
```

The example assumes a clean committed source revision. Use a distinct build label when rebuilding. Do not label uncommitted changes with an earlier revision. In Xcode in the disposable project only, replace the generated ContentView with the prepared `ContentView.swift`. Add `WSSIdentity.swift` to the **app** target and `MaintenanceTests.swift` to the **UI test** target only, copied byte-for-byte from `$RUN/source`. The default app entry point should instantiate `ContentView()`. Keep the original generated identity. Confirm the template has no real data, remote calls or additional routes.

```sh
cd "$PROJECT"
xcodebuild -project Maintenance.xcodeproj -scheme Maintenance \
  -destination "platform=iOS Simulator,id=$SIM" -derivedDataPath "$RUN/derived" \
  build-for-testing > "$RUN/build.log" 2>&1
ditto -c -k --keepParent "$RUN/derived/Build/Products/Debug-iphonesimulator/Maintenance.app" \
  "$RUN/fixture.zip"
shasum -a 256 "$RUN/fixture.zip" > "$RUN/binary.sha256"
```

The ZIP is a private archive of the simulator build. It remains outside the bundle. Use the same derived data and do not rebuild between archiving and testing. Record the exact observed settings in the [common context](#common-context) before testing.

## Run and retain raw evidence

```sh
xcodebuild -project Maintenance.xcodeproj -scheme Maintenance \
  -destination "platform=iOS Simulator,id=$SIM" -derivedDataPath "$RUN/derived" \
  -only-testing:MaintenanceUITests/MaintenanceTests -parallel-testing-enabled NO \
  -resultBundlePath "$RUN/Maintenance.xcresult" test-without-building \
  > "$RUN/test.log" 2>&1
xcrun xcresulttool export attachments --path "$RUN/Maintenance.xcresult" \
  --output-path "$RUN/attachments"
```

Require four executed test methods with no failures or skips. Keep the failed result bundle and logs if the command fails. Inspect the attachment index for the single `testCapture` invocation. Copy the original bytes for its named `request.png`, `list.png`, `cards.png` and `run.json` into `$RUN/raw/`. Exported filenames can contain generated prefixes. Match by attachment name and invocation and never recompress or combine runs. Verify the identity label read from the app against `identity.txt` and all three conditions against your notes. If an attachment or dimension cannot be verified, keep the result Unverified and capture afresh.

```sh
python3.12 -B "$EXPORT" export "$RUN/source" "$RUN/raw" "$RUN/fixture.zip" "$RUN/bundle"
```

The runner exercises the two missing fields, clears only the corrected error, checks retained input and observes two valid button presses. It captures the later title-only error with North workshop selected and Bracket.pdf attached. It collects list IDs and observes the PDF document before and after cancelling removal. Keep the additional long.png attachment for private inspection of the Inspection certificate sample, outside the bundle. Separate methods test four simulated service faults, queue persistence across app termination, reconnection, counts, filtering and Back. They do not authorize remote success. The queue and service are local substitutes. The refusal modes model responses, not real permission prompts or a real interrupted service. Document attachment controls use a fictional filename only.

## Common context

Use a new `raw/context.json` created by the authorized operator. Here is a **shape example only**. Replace every value with the actual preflight observations. Never treat suggested profiles as measurements. Use the full line from `identity.txt` and the first 64 hexadecimal characters of `binary.sha256`.

```json
{
  "identity": "replace with generated identity",
  "binary": "replace with archived build SHA-256",
  "device": "simulator",
  "os": "actual iOS version and build",
  "runtime": "actual Xcode, simulator and SDK versions",
  "model": "actual simulator model",
  "orientation": "portrait",
  "width": 375,
  "height": 667,
  "density": 2,
  "fontScale": 1,
  "display": "actual scaling, text category and motion settings",
  "locale": "en-US",
  "theme": "light",
  "keyboard": false,
  "scroll": 0,
  "safeArea": "actual top, right, bottom and left insets in pt"
}
```

For Android use `emulator`, dp and the observed SDK, OS, model and runtime. Measure the app viewport and insets via Xcode View Debugger or Android Layout Inspector on that build. Use the effective scale for the recorded text role (on iOS record the actual Dynamic Type category and Body point size relative to its default in display). Density is pixels per point or dp. Scroll is vertical offset in the platform's layout unit. Use the system locale, theme and font/display settings observed on that host. Confirm these conditions at capture, including whether keyboard dismissal changed scroll or size. The sample exporter covers the three named screens only under a single common context with keyboard hidden. If the contexts differ, do not merge them. Use separate platform evidence manifests scoped to the observed views and conditions or recapture on a matching profile. Do not change the context to make a mismatch pass.

## Import and resume

* Only `bundle/manifest.json`, `request.png`, `list.png` and `cards.png` belong in a bundle. Preserve the raw test result, binary, toolchain log, exact test commands, host observations and prepared source privately. Do not commit or upload them. No native code executes on import.
* In a disposable V8 project, set each corresponding task's native target `build` and `revision` to the real prepared labels and `sourceHash` to the final identity segment **before** configuring the project. Record the reference approval scope separately. Never relabel existing evidence. Reconfigure using the same approved options if the plan changes.
* The exporter recomputes the source fingerprint (SHA-256 of concatenated lowercase SHA-256 strings for app then test), verifies the generated build constant, operator-supplied binary hash, task order and PNG digests and writes a new folder. Each view records `measurements.source`, `binary` and `trace` (SHA-256 of original run JSON). The capture time is the test summary time in UTC. Hashes establish file consistency, not authorship or proof of which binary ran. The operator must attest to the exact build, environment and run linkage. The common reader additionally validates schema, content, scope, safe paths and decoded PNGs.
* From the configured fictional project with the approved Python environment, set `SCRIPT` to the installed skill scripts directory and `BUNDLE` to the authorized local copy. Run `python -B "$SCRIPT/platform_review.py" import "$BUNDLE"` then `python -B "$SCRIPT/platform_review.py" review`. Inspect all three cells against their actual reference and action evidence. An unavailable, mismatched or failed capture stays Unverified. Keep prior history and use a fresh run directory and capture time for any retry.
* Verify typography, focus and error association, keyboard obstruction, navigation alternatives, long translated labels, large text, landscape and safe areas in separate observations. Measure the short and long metadata bounds and line counts in both profiles. These checks, full accessibility, speech, physical devices, attachment error recovery and complete sync semantics are not certified by this exporter. Keep direct speech deferred. Every platform needs its own approved evidence.

For a synthetic converter check on a prepared Web Style System development machine run `python -B examples/verify-v8/ios/test_export.py -v` from the repository root. It uses temporary files and labels both imports Simulation. It does not build either application.
