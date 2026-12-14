# Disposable Android trial

Windows x64, CLI only. David approved this disposable toolchain, SDK license and fictional software emulator trial only. No standing permission or Windows feature changes. Keep Android unverified until actual instrumentation, captures and observations are reviewed. The [capture guide](README.md) assumes a prepared offline build.

| Item | Version | License or distribution terms |
| --- | --- | --- |
| [Temurin HotSpot JDK](https://adoptium.net/docs/faq/) | 17.0.21.1+2 Windows x64 ZIP | GPLv2 with Classpath Exception |
| [Gradle](https://gradle.org/releases/) | 8.11.1 binary | Apache 2.0 |
| [Android Gradle Plugin](https://developer.android.com/build/releases/agp-8-10-0-release-notes) | 8.10.1 | Apache 2.0 |
| Kotlin Android and Compose compiler plugins | 2.2.21 | Apache 2.0 |
| [Compose BOM](https://dl.google.com/dl/android/maven2/androidx/compose/compose-bom/2025.05.01/compose-bom-2025.05.01.pom) | 2025.05.01, UI, Foundation, Runtime, UI test JUnit4 and test manifest 1.8.2, Material 3 1.3.2 | Apache 2.0 |
| AndroidX Activity Compose, Test Runner, Test Ext JUnit | 1.10.1, 1.6.2, 1.2.1 respectively | Apache 2.0 |
| JUnit | 4.13.2 | EPL 1.0 |
| [Google SDK packages](https://dl.google.com/android/repository/repository2-3.xml) | Command-line tools 24.0 (17093898), API 35 platform r2, Build Tools 35.0.0, Platform Tools 37.0.3 | [Android SDK license](https://developer.android.com/studio/terms) and bundled notices |
| Emulator and [default Android 15 image](https://dl.google.com/android/repository/sys-img/android/sys-img2-3.xml) | 37.3.10 (16970787), API 35 default x86_64 r2 | Android SDK license and bundled notices |

Reserve 15–20 GB for archives, unpacked tools, caches, virtual device and output. Isolate JAVA_HOME, ANDROID_HOME, ANDROID_USER_HOME, ANDROID_AVD_HOME, GRADLE_USER_HOME, temporary files and PATH to the disposable process tree. No Android Studio, global install, physical device, external project, hosted build, store account or production credentials. Use only a disposable debug key.

After separate approval, verify vendor archives against published checksums before execution. Resolve required transitives from official repositories in a fictional project, inventory versions, notices and hashes and check for unexpected terms before offline build and instrumentation. Pin compile and target SDK to 35. Do not silently substitute newer packages. Accept only specifically authorized licenses.

Run one emulator at a time, aiming for 360 × 800 and 412 × 915 dp at 320 dpi. Record actual metrics. Try software CPU and graphics if authorized. [Windows Hypervisor Platform](https://developer.android.com/studio/run/emulator-acceleration) was disabled at inspection. Enabling it requires separate administrator approval and may require a separately approved restart. Never lower validation requirements for a slow or unavailable emulator. Retain evidence privately and remove disposable tools after the trial.

## Windows evidence · December 13, 2026

Prepared android-1 from c5e426994caafb2a672b4a5817cb48e6848710c4 with the shared exporter. All three Kotlin input hashes matched. The eight vendor ZIP checks matched the published checksums. The SDK index provided SHA-1, Gradle and Temurin provided SHA-256. Also recorded SHA-256 for all archives.

The disposable single-module Gradle build initially failed because Java defaulted to 8 and Kotlin used 17. Set both Java compileOptions to 17. The two assemble tasks succeeded. A clean replay with the same pinned dependencies ran as follows.

```
gradle.bat --offline --no-daemon --dependency-verification strict clean assembleDebug assembleDebugAndroidTest
```

63 tasks executed in 46 seconds. Gradle verification metadata SHA-256 9d68deed83ed679c7cb1dc43ff0ef7b3ee1674924330dee2bed3694c56bc8ab5 covers 793 artifact entries across 446 component versions. Checksums generated on first resolution establish repeatability only. Private POM license inventory SHA-256 2860c4b7cf2171d510b292630a423d7971877d07440c166aa45dde555c135c9c. Four parent POMs lacked declarations (net.java jvnet-parent 1 and 3, org.sonatype.oss oss-parent 7 and 9). None of those entries contains a binary. No legal clearance or vulnerability scan is inferred.

Both APKs passed apksigner verification with the same debug certificate. aapt reported API 34 minimum and 35 target, no INTERNET permission.

| Package | Offline APK SHA-256 |
| --- | --- |
| example.maintenance | 58e06bb8f34d23b860a95bc98dae4a6a1e2347dd9d1565bdfce2e7882899ed1b |
| example.maintenance.test | 256d3f1c8016d4bb7b85fd8d3697c795611f95653789c6f0056f34b98d1546f7 |

The emulator rejected plain -accel off. The process-only TCG setting allowed initialization with SwiftShader and then a separate one-core GPU-off diagnostic. Both remained offline. The latter showed 73 suspended QEMU threads. No device install, instrumentation, Android screenshot, behavior, physical-device or visual result. Recovery requires an authorized working emulator host. Keep Windows settings unchanged.
