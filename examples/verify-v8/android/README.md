# Maintenance fixture · Android capture

**The fictional Jetpack Compose overlay and instrumentation APK compiled on Windows. Runtime and visual acceptance remain pending.** See [toolchain and evidence](TOOLCHAIN.md). This example uses a fresh, authorized, isolated emulator and a disposable blank Compose project with a native instrumentation test target. It never requires an application repository. Skip execution unless the host, emulator, build, local install and instrumentation are authorized. No production package, network service, signing adjustment or store account is involved.

## Expected host

Use an existing blank Material 3 Compose Activity project with namespace and application ID `example.maintenance`, debug test ID `example.maintenance.test` and `androidx.test.runner.AndroidJUnitRunner`. The template must already support Activity Compose, Material 3, Compose UI tests with JUnit 4 and AndroidX test instrumentation. Target Android API 34 or later for this example, a preapproved compatible installed Gradle/JDK, Android SDK, local offline build cache, emulator and ADB. Do not fetch a wrapper, install SDK packages, modify dependencies or enable device debugging under these instructions. If any component is missing, retain the missing proof and request approval separately. The Windows trial used Java and Kotlin bytecode target 17, minimum API 34 and compile and target API 35.

Suggested profiles are 360 × 800 and 412 × 915 dp. Test actual available sizes and report them, with orientation, density and font scale. Use a new emulator snapshot and output directory for each run. Use the approved host's Bash-compatible shell. Keep the emulator serial and tool paths private.

## Prepare and build

Run from the Web Style System root. Set `PROJECT` to the disposable template and `SERIAL` to the authorized booted emulator. Use only a clean committed revision matching the sources. Give each new build a distinct label.

```sh
set -eu
EXPORT="$PWD/examples/verify-v8/ios/export.py"
RUN="$(mktemp -d)"
RUN="$(cd "$RUN" && pwd -P)"
mkdir "$RUN/raw"
: "${PROJECT:?Set the disposable Compose template path}"
: "${SERIAL:?Set the dedicated emulator serial}"
case "$SERIAL" in emulator-*) ;; *) exit 1 ;; esac
device() { adb -s "$SERIAL" "$@"; }
{
  python3.12 --version
  java -version
  gradle --version
  adb version
  emulator -version
  device shell getprop ro.build.version.release
  device shell getprop ro.build.version.sdk
  device shell getprop ro.build.fingerprint
  device shell getprop ro.product.model
  device shell wm size
  device shell wm density
  device shell settings get system font_scale
} > "$RUN/toolchain.txt" 2>&1
REV="$(git rev-parse HEAD)"
python3.12 -B "$EXPORT" prepare android android-1 "$REV" "$RUN/source" > "$RUN/identity.txt"
```

In the fresh disposable project replace the generated activity with the prepared `MainActivity.kt`. Add `WSSIdentity.kt` alongside it in `app/src/main/java/example/maintenance/`. Copy `MaintenanceTest.kt` into `app/src/androidTest/java/example/maintenance/`. Copy the exact bytes with no automatic formatting. Confirm the existing manifest's launcher is `.MainActivity` and that no unapproved services or permissions are present. Record the exact template, plugin, Kotlin and resolved library versions and SDK path versions privately.

```sh
cd "$PROJECT"
gradle --offline :app:dependencies > "$RUN/dependencies.txt"
gradle --offline :app:assembleDebug :app:assembleDebugAndroidTest > "$RUN/build.log" 2>&1
APK="$PROJECT/app/build/outputs/apk/debug/app-debug.apk"
TESTAPK="$PROJECT/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk"
python3.12 -c 'import hashlib,sys; print(hashlib.file_digest(open(sys.argv[1],"rb"),"sha256").hexdigest())' "$APK" > "$RUN/binary.sha256"
```

Check that no package with either ID is present (`device shell pm list packages example.maintenance`). Stop on any existing install. The debug install below targets this dedicated emulator only and deliberately does not replace an existing package. Do not run it on a personal device. Complete the [common context file](../ios/README.md#common-context) using the prepared identity, APK digest and measured Android conditions.

## Instrumentation

```sh
device install "$APK"
device install -t "$TESTAPK"
trial() {
  method="$1"
  shift
  device shell am instrument -w -r -e class "example.maintenance.MaintenanceTest#$method" "$@" \
    example.maintenance.test/androidx.test.runner.AndroidJUnitRunner
}
trial captureThree > "$RUN/capture.txt"
trial searchAndBack > "$RUN/search.txt"
for fault in Denied Rejected Interrupted Uncertain; do
  trial refusal -e fixtureMode "$fault" > "$RUN/$fault.txt"
done
trial queue > "$RUN/queue.txt"
device shell am force-stop example.maintenance
trial reconnect > "$RUN/reconnect.txt"
```

Check **each** log for one executed successful test and no failures or skips. ADB's process exit code alone is insufficient. The final two methods must run in that order with a real process stop between them and app storage retained. Do not run an unordered full instrumentation suite for this pair. Isolated SharedPreferences represent the local queue and fictional service. The tests check one queued result and one simulated synchronization, never a remote write. The refusal modes model responses only. Search checks the five counts, a refresh, tied IDs and Back. The attachment is only a fictional filename.

```sh
for name in request.png list.png cards.png run.json long.png; do
  device exec-out run-as example.maintenance cat "files/capture/$name" > "$RUN/raw/$name"
done
python3.12 -B "$EXPORT" export "$RUN/source" "$RUN/raw" "$APK" "$RUN/bundle"
```

Use binary-safe redirection. These images are of the Compose root, excluding system chrome. The request capture has North workshop selected, Bracket.pdf attached and only the title missing. The card starts with PDF. Keep long.png separately for the longer Inspection certificate sample. Images cannot establish system keyboard occlusion or edge safety. Record observations for those conditions separately. Never change a hash or substitute an earlier image when a capture fails. Do not export a failed run as verified. Retain original logs and repeat in a new disposable snapshot. After evidence is secured, discard the disposable snapshot using the host owner's approved procedure.

Follow the [shared import and recovery procedure](../ios/README.md#import-and-resume). Keep the build, test APK, generated sources and raw captures private. An emulator run cannot attest to physical-device behavior, speech, real sync, attachment recovery, application permissions or another framework. Dynamic font scaling, enlarged display, rotation, long translations, actual keyboard visibility, dark theme and metadata wrapping still need separate matched observations and scoped approval.
