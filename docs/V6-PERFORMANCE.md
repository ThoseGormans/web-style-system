# V6 performance protocol and results

## Open targets at functional closure

All three targets remain open following the [V6 functional closure](../STATUS.md#v6-closed-as-functionally-complete) at `8196107`. Retain the original workloads, evidence checks and measurement boundaries for future comparisons.

| Target | Recorded evidence | Status |
| --- | --- | --- |
| Lookup median at most 15% above V4 | [Five cycles](#required-fields-and-privacy-filters-from-8fb567a) measured 367.5 ms versus 307.7 ms, or +19.45%. Cycle five also exceeded 500 ms. | Open · missed |
| Native edit to receipt under 20 seconds | [Five ordinary edits](../VALIDATION.md#native-cards-from-8fb567a) took a median 23.28 seconds. All five exceeded the limit. | Open · missed |
| At least 60% fewer tokens for equivalent repeat sessions | [Five paired sessions](../VALIDATION.md#equivalent-session-limit) measured medians of 46,265 fresh and 46,286 unchanged. The repeat budget was 18,506. | Open · reduction unverified |

### Required fields and privacy filters from 8fb567a

Frozen tree 53ae8f1653adc996896c1f20b031cd6b15916834 before documentation. Same host, browser, versions and four-arm protocol as the prior series. Five alternating cycles on byte-matched inputs. Eight source files, four views, maximum three browser sessions, new process per command, no cache flush, hooks, watcher or model calls. V4 1f3801c and V5 5b28327 remain controls. Standard histories grew from five to 25 receipts. Full review preserves intentional gaps. Repeat16 measures unchanged passing review. Milliseconds.

All 140 records returned the expected outcomes. The measured commands recorded 233 sessions started, 233 closed, 233 screenshots and no driver timeouts. Five automatic repairs passed. The temporary repair scope reverted to verify only. See [native card results](../VALIDATION.md#native-cards-from-8fb567a) for independent end-to-end timing.

The V4 lookup median sets a 353.80 ms ceiling. V6 exceeded that ceiling by 13.70 ms. Two of five individual pairs were within 15 percent. V5 and V6 both exceeded 500 ms on cycle five. Privacy filtering was faster in [isolated replay](../VALIDATION.md#privacy-filter-replay) but that saving did not establish a full lookup pass. V6 was 2.90 percent faster than V5 in this series. That comparison does not replace V4.

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 2663.7 [2600.0–2953.5] | 2600.0 | 2735.8 |
| V5 full | 2898.6 [2789.0–3056.6] | 2890.7 | 2934.1 |
| V6 full | 2912.1 [2791.8–3947.7] | 3045.7 | 2905.9 |
| V5 guide | 173.1 [168.9–200.0] | 171.1 | 183.6 |
| V6 guide | 187.4 [175.0–253.3] | 191.8 | 185.9 |
| V6 automatic guide | 186.2 [166.1–225.2] | 186.2 | 181.6 |
| V4 copy | 2166.5 [1949.4–2306.3] | 1949.4 | 2223.5 |
| V5 copy | 2323.7 [1949.7–2481.7] | 1949.7 | 2344.8 |
| V6 copy | 2241.0 [2134.6–2738.7] | 2134.6 | 2312.4 |
| V6 automatic copy | 2261.6 [2133.5–2778.1] | 2261.6 | 2229.1 |
| V4 shared | 3013.7 [2704.8–3059.5] | 2704.8 | 3015.6 |
| V5 shared | 2941.9 [2854.8–3720.7] | 2896.2 | 2951.6 |
| V6 shared | 3169.3 [2970.3–3793.1] | 2970.3 | 3198.4 |
| V4 repeat14 | 2983.1 [2532.8–3157.6] | 2532.8 | 2990.4 |
| V5 repeat14 | 2976.2 [2837.6–3340.8] | 2837.6 | 3043.4 |
| V6 repeat14 | 3094.2 [2810.8–3687.7] | 2810.8 | 3127.8 |
| V4 restore | 2990.3 [2617.9–3299.7] | 2617.9 | 3089.1 |
| V5 restore | 3052.2 [2847.9–3786.0] | 2847.9 | 3119.6 |
| V6 restore | 3102.8 [2845.1–4057.3] | 2845.1 | 3265.2 |
| V4 repeat16 | 588.4 [452.2–705.7] | 452.2 | 615.9 |
| V5 repeat16 | 573.5 [443.6–860.9] | 443.6 | 586.2 |
| V6 repeat16 | 525.7 [436.5–732.8] | 436.5 | 566.4 |
| V4 lookup | 307.7 [297.7–334.5] | 304.5 | 309.2 |
| V5 lookup | 378.5 [289.7–558.2] | 289.7 | 406.4 |
| V6 lookup | 367.5 [285.5–525.6] | 285.5 | 372.6 |
| V6 automatic repair | 5599.9 [5391.0–7002.5] | 5784.3 | 5531.4 |
| V6 automatic detectionInternal | 2516.0 [2453.0–2937.0] | 2516.0 | 2523.5 |
| V6 automatic patch | 204.8 [181.0–239.1] | 217.4 | 199.0 |
| V6 automatic recheck | 2239.5 [2071.1–2943.0] | 2398.2 | 2179.5 |
| V6 automatic browserWindow | 4575.0 [4390.0–5604.0] | 4713.0 | 4540.5 |
| V6 automatic editToExit | 5599.9 [5391.0–7002.5] | 5784.3 | 5531.4 |
| V6 automatic autoLookup | 381.8 [340.9–492.1] | 372.6 | 400.3 |

V6 relative to V4 for full +9.33%, copy +3.44%, shared +5.16%, repeat14 +3.73%, restore +3.76%, repeat16 -10.66%, lookup +19.45%.
V6 relative to V5 for full +0.47%, copy -3.56%, shared +7.73%, repeat14 +3.97%, restore +1.66%, repeat16 -8.34%, lookup -2.90%.

Individual target overruns in ms

- V5 lookup cycle 5 (558.2)
- V6 lookup cycle 5 (525.6)

### Evidence reads from bc28733

Same host, versions, byte-matched workloads, four arms and five alternating cycles as the driver capacity series below. Source tree 2e52f7c528dbec172f8a45374fe1e56a95623b45 before documentation. Fresh processes, three sessions maximum, no watcher, native hooks or model turns. Milliseconds. The 140 records met expected outcomes including the deliberate incomplete review. Measured commands recorded 233 starts, 233 quits, 233 screenshots and zero driver timeouts. All five automatic repairs passed.

All individual absolute limits held. The median lookup exceeded the V4 relative limit of 361.23 ms by 11.00 ms. Two of five matched lookup pairs were within 15 percent. The lower V6 median than V5 does not satisfy the V4 requirement. The older series used its own measured controls, so the change in percentage between series cannot be attributed entirely to the reader. See [native results](../VALIDATION.md#native-card-retest-from-bc28733) for the separate live workload.

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 2865.8 [2650.4–3022.3] | 2880.0 | 2832.6 |
| V5 full | 2878.9 [2795.0–3158.6] | 2833.1 | 2882.7 |
| V6 full | 2808.6 [2632.2–2919.6] | 2808.6 | 2758.7 |
| V5 guide | 180.6 [162.9–182.1] | 181.7 | 176.0 |
| V6 guide | 182.9 [167.3–188.0] | 178.0 | 185.1 |
| V6 automatic guide | 171.4 [162.3–191.0] | 162.3 | 175.6 |
| V4 copy | 2131.3 [2021.6–2186.3] | 2021.6 | 2144.6 |
| V5 copy | 2186.4 [1983.1–2278.7] | 1983.1 | 2229.2 |
| V6 copy | 2042.6 [1985.9–2171.9] | 2042.6 | 2084.0 |
| V6 automatic copy | 2114.0 [2070.9–2161.6] | 2079.9 | 2114.5 |
| V4 shared | 3002.9 [2741.4–3060.6] | 2896.2 | 3025.7 |
| V5 shared | 2987.5 [2911.4–3035.1] | 2911.4 | 2988.2 |
| V6 shared | 2877.5 [2685.2–3002.4] | 2685.2 | 2912.6 |
| V4 repeat14 | 2872.6 [2805.7–3149.5] | 2805.7 | 2917.3 |
| V5 repeat14 | 2993.1 [2789.9–3153.8] | 3153.8 | 2906.3 |
| V6 repeat14 | 2988.9 [2823.1–3127.2] | 2823.1 | 3042.7 |
| V4 restore | 3021.0 [2795.5–3249.7] | 2795.5 | 3093.7 |
| V5 restore | 3041.6 [3005.4–3099.5] | 3081.8 | 3024.7 |
| V6 restore | 3002.8 [2892.5–3126.8] | 2982.3 | 3050.2 |
| V4 repeat16 | 612.3 [425.3–695.3] | 425.3 | 640.4 |
| V5 repeat16 | 552.3 [424.6–649.2] | 424.6 | 570.3 |
| V6 repeat16 | 536.5 [424.2–617.7] | 424.2 | 544.5 |
| V4 lookup | 314.1 [276.8–322.6] | 276.8 | 314.9 |
| V5 lookup | 377.1 [271.0–470.4] | 271.0 | 391.4 |
| V6 lookup | 372.2 [275.7–420.7] | 275.7 | 375.7 |
| V6 automatic repair | 5464.3 [5237.1–5812.3] | 5464.3 | 5614.5 |
| V6 automatic detectionInternal | 2547.0 [2328.0–2578.0] | 2562.0 | 2492.5 |
| V6 automatic patch | 186.9 [172.8–209.0] | 181.1 | 188.4 |
| V6 automatic recheck | 2247.5 [2067.4–2420.2] | 2149.4 | 2299.5 |
| V6 automatic browserWindow | 4577.0 [4326.0–4840.0] | 4577.0 | 4568.5 |
| V6 automatic editToExit | 5464.3 [5237.1–5812.3] | 5464.3 | 5614.5 |
| V6 automatic autoLookup | 378.7 [307.7–441.9] | 307.7 | 391.3 |

V6 relative to V4 for full -1.99%, copy -4.16%, shared -4.17%, repeat14 +4.05%, restore -0.60%, repeat16 -12.38%, lookup +18.50%.
V6 relative to V5 for full -2.44%, copy -6.58%, shared -3.68%, repeat14 -0.14%, restore -1.28%, repeat16 -2.87%, lookup -1.28%.

### Driver capacity follow-up from a2d6a79

The same four-arm, five-cycle protocol as the V6A series below. Source tree 164f8dadf3d836dea0c78aeab691bdbb0ff7218b before documentation. Windows 11 build 26300, AMD64 family 25 model 80, 12 logical processors, 16 GiB, Node 26.14.0, Python 3.12.14 and full Chromium and ChromeDriver 151.0.7922.34. Eight source files, four planned views, three concurrent sessions maximum. Each arm preserved byte-matched inputs and conditions. Standard lookup histories grew by five through 25 receipts. Automatic histories grew by two from three through eleven. Fresh processes, no cache flush. First and later samples shown separately. Manual host, no hooks, watcher or AI calls in this comparison. Full review retains the expected incomplete scope. Unchanged passing review is repeat16. Units are milliseconds.

All 140 records met expected outcomes. The measured commands recorded 233 session starts, 233 quits, 233 screenshots and no driver timeout responses. Five automatic repairs passed. See [five ordinary card edits](../VALIDATION.md#five-ordinary-card-edits) for the separate native trial, including one failed capture. These manual workload results cannot establish reliable native delivery.

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 2829.7 [2653.5–2946.5] | 2653.5 | 2832.5 |
| V5 full | 2795.3 [2698.4–3037.5] | 2852.0 | 2764.7 |
| V6 full | 2838.1 [2595.5–2934.3] | 2595.5 | 2855.2 |
| V5 guide | 165.7 [153.2–171.1] | 171.1 | 160.4 |
| V6 guide | 163.8 [156.7–168.8] | 156.7 | 165.9 |
| V6 automatic guide | 160.8 [159.6–167.3] | 159.6 | 163.6 |
| V4 copy | 2181.3 [2069.4–2419.7] | 2069.4 | 2215.4 |
| V5 copy | 2205.9 [2122.5–2271.1] | 2122.5 | 2220.0 |
| V6 copy | 2187.7 [2078.1–2363.9] | 2078.1 | 2244.9 |
| V6 automatic copy | 2171.5 [2064.8–2245.3] | 2064.8 | 2189.4 |
| V4 shared | 2919.5 [2750.2–3104.0] | 2946.9 | 2892.0 |
| V5 shared | 2874.2 [2776.3–2961.6] | 2941.8 | 2860.6 |
| V6 shared | 2949.3 [2800.8–3047.9] | 2949.3 | 2963.2 |
| V4 repeat14 | 2850.6 [2631.0–3308.4] | 2631.0 | 2989.8 |
| V5 repeat14 | 3011.0 [2843.4–3126.5] | 2851.6 | 3028.0 |
| V6 repeat14 | 2848.7 [2712.4–3198.0] | 2848.7 | 2912.0 |
| V4 restore | 3033.2 [2816.5–3205.1] | 2816.5 | 3101.3 |
| V5 restore | 3003.5 [2845.2–3085.6] | 2845.2 | 3017.2 |
| V6 restore | 3019.3 [2944.1–3116.7] | 2944.1 | 3062.7 |
| V4 repeat16 | 568.1 [408.1–729.8] | 408.1 | 631.0 |
| V5 repeat16 | 500.3 [400.0–584.6] | 400.0 | 516.0 |
| V6 repeat16 | 508.0 [409.2–573.6] | 409.2 | 534.8 |
| V4 lookup | 278.0 [269.6–320.4] | 269.6 | 283.9 |
| V5 lookup | 344.0 [270.1–422.5] | 270.1 | 359.6 |
| V6 lookup | 348.8 [259.5–437.5] | 259.5 | 370.3 |
| V6 automatic repair | 5348.5 [5115.2–5608.1] | 5265.3 | 5425.4 |
| V6 automatic detectionInternal | 2422.0 [2266.0–2500.0] | 2422.0 | 2461.0 |
| V6 automatic patch | 173.5 [170.2–188.7] | 171.4 | 173.9 |
| V6 automatic recheck | 2173.9 [2109.5–2298.3] | 2173.9 | 2203.3 |
| V6 automatic browserWindow | 4481.0 [4236.0–4632.0] | 4481.0 | 4511.5 |
| V6 automatic editToExit | 5348.5 [5115.2–5608.1] | 5265.3 | 5425.4 |
| V6 automatic autoLookup | 347.8 [313.6–425.1] | 314.9 | 360.8 |

V6 relative to V4 for full +0.30%, copy +0.29%, shared +1.02%, repeat14 -0.07%, restore -0.46%, repeat16 -10.58%, lookup +25.49%.
V6 relative to V5 for full +1.53%, copy -0.83%, shared +2.61%, repeat14 -5.39%, restore +0.52%, repeat16 +1.55%, lookup +1.40%.

Individual absolute target overruns in ms

- None

**Relative lookup remains open.** Median 348.837 ms versus V4 at 277.970 ms. The relative ceiling was 319.666 ms. The pairs at 15, 20 and 25 receipts exceeded 15 percent. V6 was 1.40 percent above V5. No experimental filesystem change was retained, so the lower overhead compared with the preceding +31.50 percent series does not establish an optimization.

### V6A matched series from 70d3168

Windows 11 build 26300, AMD64 family 25 model 80, 12 logical CPUs, 16 GiB, Python 3.12.14, Node 26.14.0 and Chromium and ChromeDriver 151.0.7922.34. Same manual protocol below, V4 1f3801c, V5 5b28327 and V6 source tree 5829e85. Eight source files and four planned views, three-session cap, five alternating cycles, independent subprocesses and no OS cache flush. First sample separated from four subsequent samples. No watcher, model calls or native hook delay in this benchmark. Unchanged passing review is repeat16. Repeat14 retains the failing result. The full workload retains an intentionally unavailable comparison. Lookup histories were 5, 10, 15, 20 and 25 receipts for each comparison version, and 3, 5, 7, 9 and 11 in the separate automatic arm.

All 140 records met expected outcomes, with 233 measured driver starts and quits, 233 screenshots and zero driver timeout responses. Five of five automatic repairs passed. The [native pager edit](../VALIDATION.md#ordinary-native-pager-edit) is separate and cannot close the five-edit card reliability gap. Durations in milliseconds.

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 2733.6 [2579.6–2868.9] | 2579.6 | 2792.4 |
| V5 full | 2738.3 [2542.2–2898.8] | 2542.2 | 2809.3 |
| V6 full | 2844.8 [2695.4–2931.5] | 2844.8 | 2806.2 |
| V5 guide | 161.2 [155.8–165.7] | 155.8 | 162.1 |
| V6 guide | 163.7 [157.2–173.1] | 161.7 | 166.7 |
| V6 automatic guide | 159.7 [154.6–170.1] | 159.7 | 159.1 |
| V4 copy | 2158.9 [1975.0–2333.7] | 1975.0 | 2222.3 |
| V5 copy | 2187.0 [2049.7–2277.1] | 2049.7 | 2221.6 |
| V6 copy | 2181.0 [2101.6–2283.4] | 2101.6 | 2209.4 |
| V6 automatic copy | 2181.0 [2122.8–2216.1] | 2122.8 | 2183.8 |
| V4 shared | 2819.4 [2707.6–3002.3] | 2707.6 | 2879.0 |
| V5 shared | 2922.7 [2807.8–3008.1] | 2925.0 | 2871.2 |
| V6 shared | 2911.3 [2808.6–2973.5] | 2808.6 | 2928.6 |
| V4 repeat14 | 2980.8 [2597.5–3197.0] | 2597.5 | 3035.9 |
| V5 repeat14 | 2828.7 [2640.1–3129.0] | 2821.6 | 2847.6 |
| V6 repeat14 | 3058.1 [2885.1–3261.1] | 2885.1 | 3129.4 |
| V4 restore | 2972.3 [2755.1–3186.4] | 2802.7 | 3021.9 |
| V5 restore | 2868.2 [2758.2–3135.6] | 2826.9 | 2932.1 |
| V6 restore | 2955.5 [2822.5–3162.9] | 2934.0 | 2987.4 |
| V4 repeat16 | 542.1 [425.7–682.2] | 425.7 | 555.2 |
| V5 repeat16 | 512.1 [469.3–590.8] | 469.3 | 527.3 |
| V6 repeat16 | 525.5 [413.3–601.9] | 413.3 | 529.5 |
| V4 lookup | 275.0 [261.6–304.9] | 261.6 | 287.2 |
| V5 lookup | 331.8 [294.6–436.6] | 294.6 | 352.5 |
| V6 lookup | 361.6 [261.7–441.7] | 261.7 | 383.4 |
| V6 automatic repair | 5382.4 [5268.5–5564.7] | 5268.5 | 5429.2 |
| V6 automatic detectionInternal | 2516.0 [2312.0–2562.0] | 2547.0 | 2477.0 |
| V6 automatic patch | 178.6 [168.0–190.6] | 176.8 | 179.4 |
| V6 automatic recheck | 2182.8 [2000.3–2275.1] | 2000.3 | 2227.7 |
| V6 automatic browserWindow | 4459.0 [4415.0–4685.0] | 4415.0 | 4518.5 |
| V6 automatic editToExit | 5382.4 [5268.5–5564.7] | 5268.5 | 5429.2 |
| V6 automatic autoLookup | 340.7 [332.7–422.6] | 332.7 | 364.4 |

V6 relative to V4 for full +4.06%, copy +1.02%, shared +3.26%, repeat14 +2.59%, restore -0.57%, repeat16 -3.07%, lookup +31.50%.
V6 relative to V5 for full +3.89%, copy -0.28%, shared -0.39%, repeat14 +8.11%, restore +3.05%, repeat16 +2.61%, lookup +8.98%.

Individual absolute target overruns in ms

- None

**Relative lookup missed.** Four of five pairs exceeded 15 percent. The 361.6 ms median remained under the absolute 500 ms limit but exceeded the 316.25 ms relative ceiling. In a separate five-read warm profile of the 25-receipt V6 workload, median in-process time was 306.46 ms. Records took 219.34 ms, both source snapshots together 59.71 ms and governance 7.57 ms. List coverage validation nested within records took 0.10 ms on this non-list workload.

An offline diagnostic varied only history workers in memory for five alternating rounds. The original equality probe caught the changing governance observation timestamp. Every other field matched throughout the subsequent comparison. Median in-process times for 1, 2, 4, 6 and 8 workers were 480.31, 373.51, 294.49, 292.94 and 289.24 ms. The small gain above four workers cannot explain or close the measured 86.6 ms median gap. Kept four workers and all evidence checks. These diagnostics exclude process startup and cannot replace the matched measurements.

### Three-session live cards and rendering diagnostics from 52258cb

The [five native edits](../VALIDATION.md#v6-three-session-native-regression-from-52258cb) used three simultaneous full Chromium sessions versus two in the preceding trial. The all-edit median fell from 31.098 to 23.441 seconds and the successful median from 30.790 to 22.207 seconds. Both series had three successes in five starts. The two builds and host conditions differ. These observations cannot isolate a concurrency effect. Retain the five-cycle matched results below separately.

Private browser diagnostics used three simultaneous independent sessions on the first three document views. Each arm ran in pairs of alternating blocks. A non-blank error stopped the series. The ordinary arm used the same full Chromium configuration as the native trial. Measurements are seconds per three-view round. No model turns or native correction credit.

| Comparison | Rounds completed | Ordinary captures | Alternate captures | Ordinary median and range | Alternate median and range |
| --- | ---: | ---: | ---: | --- | --- |
| Distinct Headless Shell engine | 32/32 | 48/48 | 48/48 | 2.270 [1.913–2.802] | 1.029 [0.928–1.713] |
| Full Chromium without GPU acceleration | 32/32 | 48/48 | 48/48 | 2.065 [1.872–11.594] | 1.332 [1.209–1.483] |
| Full Chromium without GPU shader disk cache | 14/32 | 20/21 | 21/21 | 2.058 [1.913–2.200] | 2.032 [1.894–2.149] |

The initial unmodified harness rejected all three shell sessions because chrome-headless-shell differs from chrome, despite the same version number. The separate shell diagnostic explicitly requested and required its own engine identity in memory. No approval transferred. In a further eight-view comparison at 390 × 844, all eight shell PNGs differed from full Chromium after RGBA decoding, by 5,589–6,083 pixels per view. Disabling acceleration in full Chromium also changed all three tested hashes. The shader-cache experiment reversed the order. Successful screenshots retained the same hashes, but an ordinary browser disconnected during capture. The driver recorded 42 starts, 41 successful captures and 41 Quit responses. No trial processes remained. Neither the timing difference nor the sample size supports a reliability claim.

No change to the installed browser contract, rendering options, timeouts or reference images. Local diagnostics under evidence/shell522, strict522, pixels522, sw522 and gs522. The native client counters include differing follow-up work after failures. They do not demonstrate equivalent-session token savings. Offline review found no verifier-initiated inference to remove.

### Short-history candidate from ce545b1

Five matched alternating cycles with three sessions and no watcher. Fresh processes without an OS cache flush. All 140 records succeeded with matched byte inputs. The driver recorded 245 starts, navigations, screenshot responses and quits including setup. No driver error responses. Correction permission returned to verify only. These are manual timings in ms. Evidence under evidence/ceMatched and evidence/ceSuite.

The lookup median was within the approved 15% relative budget for this series. The fourth pair alone exceeded that margin (394.44 versus 318.24 ms). The previous series was over budget. Load varied and V4 also slowed across cycles. This result does not prove a sustained improvement or attribute the entire change to the threshold. All absolute limits below refer to the matched workloads only. See the separate native and longer card results.

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 2740.3 [2531.2–3114.4] | 2531.2 | 2817.7 |
| V5 full | 2815.8 [2608.6–3583.5] | 2608.6 | 2815.9 |
| V6 full | 2788.9 [2654.8–2859.7] | 2746.0 | 2811.3 |
| V5 guide | 158.8 [156.0–226.1] | 158.8 | 163.4 |
| V6 guide | 156.6 [152.7–177.2] | 152.7 | 160.9 |
| V6 automatic guide | 154.8 [153.8–187.2] | 154.8 | 156.9 |
| V4 copy | 2149.8 [2004.8–2442.9] | 2004.8 | 2182.6 |
| V5 copy | 2164.7 [2073.8–2549.9] | 2073.8 | 2196.8 |
| V6 copy | 2234.6 [2106.6–2255.2] | 2231.2 | 2240.5 |
| V6 automatic copy | 2172.0 [2119.2–2293.7] | 2119.2 | 2190.8 |
| V4 shared | 2856.4 [2648.5–4186.0] | 2856.4 | 2874.5 |
| V5 shared | 2909.5 [2665.0–3048.7] | 2665.0 | 2957.3 |
| V6 shared | 2790.2 [2665.4–3005.9] | 2665.4 | 2862.7 |
| V4 repeat14 | 3006.1 [2609.0–3912.3] | 2609.0 | 3135.1 |
| V5 repeat14 | 3077.0 [2712.8–3161.0] | 2712.8 | 3089.6 |
| V6 repeat14 | 2904.8 [2709.8–3112.3] | 2709.8 | 2912.5 |
| V4 restore | 3058.1 [2636.3–4257.1] | 2636.3 | 3168.1 |
| V5 restore | 3043.0 [2792.6–3218.0] | 3117.3 | 3034.7 |
| V6 restore | 2939.4 [2737.3–2953.8] | 2737.3 | 2946.3 |
| V4 repeat16 | 578.4 [415.0–918.9] | 415.0 | 626.5 |
| V5 repeat16 | 522.7 [427.9–582.7] | 427.9 | 537.6 |
| V6 repeat16 | 494.9 [400.2–608.8] | 400.2 | 537.2 |
| V4 lookup | 314.8 [266.9–407.3] | 266.9 | 316.5 |
| V5 lookup | 379.6 [291.0–416.8] | 291.0 | 392.1 |
| V6 lookup | 333.2 [262.1–437.2] | 262.1 | 363.8 |
| V6 automatic repair | 5273.0 [5061.0–5322.9] | 5081.5 | 5286.0 |
| V6 automatic detectionInternal | 2375.0 [2329.0–2438.0] | 2375.0 | 2382.5 |
| V6 automatic patch | 169.6 [161.9–176.2] | 161.9 | 170.9 |
| V6 automatic recheck | 2046.5 [1991.2–2194.8] | 1991.6 | 2109.1 |
| V6 automatic browserWindow | 4331.0 [4205.0–4388.0] | 4205.0 | 4354.0 |
| V6 automatic editToExit | 5273.0 [5061.0–5322.9] | 5081.5 | 5286.0 |
| V6 automatic autoLookup | 346.3 [304.7–398.1] | 316.4 | 366.9 |

V6 relative to V4 for full +1.77%, copy +3.94%, shared -2.32%, repeat14 -3.37%, restore -3.88%, repeat16 -14.43%, lookup +5.84%.
V6 relative to V5 for full -0.96%, copy +3.23%, shared -4.10%, repeat14 -5.60%, restore -3.41%, repeat16 -5.32%, lookup -12.22%.

Individual absolute target overruns in ms

- None

### Diagnostics from ce545b1

**Journal and driver.** The [five native edits](../VALIDATION.md#v6-native-regression-from-ce545b1) included two safe skips and no journal rollback. Median session lifetime including setup and manual resets measured 2,231 ms across 96 sessions versus 1,536 ms in the earlier 120-session card log. Median startup took 885 versus 677 ms and Quit 305 versus 140 ms. Different host loads and workloads preclude attributing these differences to the journal patch.

**Fresh tabs.** Three concurrent Chromium sessions, ordinary then new-tab then new-tab then ordinary. Each experimental session created and selected one fresh tab before viewport configuration, preserving the same target URL, checks and timeouts. Round 24 of 32 stopped at the first non-blank error, an ordinary session configuration timeout. Ordinary tabs captured 35/36, fresh tabs 36/36. All 72 sessions closed. One screenshot hash per view across both arms. Median round 2.356 versus 3.112 seconds. One failure and a slower alternative did not justify a change. See evidence/ceTab/trace.log.

**Buffer experiment.** Twelve rotating fresh-process rounds on the earlier matched histories gave median lookup times of 396.485 ms V4 and 517.365 ms V6. Reusable 256 KiB buffers with buffered and raw reads measured 518.820 and 504.445 ms. Even the faster median was 27.23% over V4. All 742 files unchanged. No adoption or acceptance credit. See evidence/ceLookup.log.

**Local operation.** An audit hook refused Python socket operations, child processes and file writes. Without the recorded session counts both initial reads returned Unavailable. Restoring the exact counts produced five correct reads each, median 477.6 ms for the retained three-session table history and 2018.5 ms for the two-session card history. Each result matched the recorded run and counts. No change to 501 and 1,731 files respectively. No inference was needed for these reads. They are outside the equivalent-session token comparison.

**Short histories.** On the retained manual card history, alternate the order of two fresh processes in each of 12 pairs. In memory, change only the minimum batch size for the existing parallel reader from eight to four. Both arms retain the same four-worker limit, 32-entry batch bound, serial mode, ordering, path validation, artifact digests and failure checks. Median 2063.690 ms (2001.13–2197.73) versus 1787.655 ms (1738.01–1918.94), faster in all 12 pairs. Responses matched apart from generation time. All 1,731 files retained their hashes and timestamps. This improvement does not meet the 500 ms absolute goal on that history. Local samples in evidence/ceThreshold.log.

### Windows diagnostics from 755a0ce

These concurrent-load experiments do not replace the matched benchmark below.

* Chromium 151, fictional cards, three new sessions per round. Eight blocks of four rounds used ordinary, spaced, spaced and ordinary launches. With 150 ms spacing, the capture count rose from 43/48 to 47/48. Median round times were 2.612 and 2.615 seconds respectively. All 96 sessions closed. Six blank startup URLs coincided with DevTools reporting net::ERR_ABORTED despite successful WebDriver responses. All 90 captures had stable per-view hashes. Spacing still failed once and failures clustered within rounds. No change adopted. In the prior configuration timeout, the trace showed a pending startup navigation before viewport emulation. The timeout alone does not identify a defect in viewport emulation. Local evidence under evidence/755browser.
* Read-only lookup profiles on the previous matched histories showed V4 versus V6 receipt calls 2 versus 26, file hashes 76 versus 352, path resolutions 102 versus 540 and Windows final-path calls 210 versus 1,083. Twelve rotating rounds yielded median ms of 804.665 V4, 868.330 V6, 1205.365 two workers, 949.645 six workers, 828.615 unbuffered 64 KiB reads and 1230.125 strict realpath comparison. Unbuffered reads won only five paired comparisons. All 742 files were unchanged. No alternative adopted. The apparent relative difference under load earns no acceptance credit. See evidence/lookup755.
* An independent offline reconciliation of the previous ten equivalent sessions found 20 counters. Median fresh usage was twice the initial 22,975 plus 315 tokens, unchanged twice 22,975 plus 336. Even retaining only the initial input and eliminating all output would save at most 50.34% against the measured fresh median. That hypothetical would omit required work. Shortening identical inputs on both arms alone leaves the 21-token difference if other usage stays fixed. Continue using local-result.py for deterministic local reads. No new account starts or savings claim.

### Follow-up from f92da77

On the retained 25-entry history with five reuses, a single replay of 52 privacy calls over 217,493 serialized characters took 95.441 ms originally and 42.753 ms with the new predicate. In 12 rotating fresh-process rounds with identical instrumentation, medians and ranges in ms were V4 420.197 (356.868–458.468), original V6 537.051 (483.575–560.746), changed predicate 528.057 (474.520–547.599). The candidate remained 25.67% above V4. The isolated replay difference did not translate directly into process savings. All 742 files retained their hashes and modification times. Responses agreed within each version except generation time, and scope, counts and outcomes agreed across versions. This diagnostic injected the predicate into the retained copy in memory. See evidence/f92/privacyprofile.log and privacybench.log.

Across 49 retained driver logs from mixed builds, first navigations returned blank for 0/1366, 1/1004 and 8/945 with peak overlaps of one, two and three. These observations cannot establish causation. In a separate three-session comparison of navigation limits, the first seven rounds captured all three views. Round eight with ordinary concurrency stopped on a 26-second renderer timeout in Emulation.setDeviceMetricsOverride before navigation, while Windows and Linux testing overlapped. Two other views succeeded. Only eight of 36 planned rounds ran. No scheduling change adopted. See evidence/f92/expanded.json, gate.log and gated/trace.log. The two native blank pages during rollback are separate.

#### Matched candidate results in milliseconds

Five alternating cycles with three sessions, watcher off, fresh processes and no OS cache flush. All 140 records succeeded. The driver recorded 245 starts, navigations, screenshots and quits including reference creation, with zero driver error responses. One local server connection reset had no observed missing capture. This series cannot rule out intermittent failures. The automatic project returned to verify only. Local evidence in evidence/f92matched/events.jsonl and driver.log. Absolute timings passed in this series. The relative lookup budget of 15% against V4 failed.

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 2712.2 [2500.0–3026.2] | 2500.0 | 2720.4 |
| V5 full | 2658.6 [2524.9–2945.8] | 2524.9 | 2736.5 |
| V6 full | 2779.6 [2706.6–2976.1] | 2706.6 | 2815.5 |
| V5 guide | 158.3 [152.9–169.9] | 158.3 | 163.4 |
| V6 guide | 161.9 [150.3–184.2] | 157.4 | 164.2 |
| V6 automatic guide | 156.5 [155.0–167.5] | 155.0 | 158.6 |
| V4 copy | 2148.9 [2055.0–2234.0] | 2055.0 | 2161.8 |
| V5 copy | 2216.8 [2129.9–2304.6] | 2129.9 | 2246.3 |
| V6 copy | 2134.5 [2126.4–2354.7] | 2134.5 | 2208.5 |
| V6 automatic copy | 2271.1 [2104.0–2389.3] | 2104.0 | 2279.0 |
| V4 shared | 2737.6 [2684.6–2982.5] | 2684.6 | 2821.1 |
| V5 shared | 2884.7 [2740.1–2911.6] | 2740.1 | 2888.4 |
| V6 shared | 2946.3 [2753.6–3155.7] | 2779.9 | 3010.8 |
| V4 repeat14 | 3030.4 [2641.2–3056.1] | 2641.2 | 3042.5 |
| V5 repeat14 | 2750.1 [2643.7–3023.0] | 2741.6 | 2886.4 |
| V6 repeat14 | 2969.6 [2758.5–3130.2] | 2758.5 | 2995.6 |
| V4 restore | 3025.4 [2837.9–3171.8] | 2837.9 | 3033.6 |
| V5 restore | 3109.5 [2670.9–3244.8] | 2670.9 | 3131.7 |
| V6 restore | 2938.0 [2798.9–3121.2] | 2798.9 | 2948.3 |
| V4 repeat16 | 569.3 [498.1–630.3] | 498.1 | 592.3 |
| V5 repeat16 | 511.9 [404.7–565.0] | 404.7 | 513.7 |
| V6 repeat16 | 514.7 [399.1–585.5] | 399.1 | 522.4 |
| V4 lookup | 278.7 [272.1–300.3] | 300.3 | 275.8 |
| V5 lookup | 352.9 [256.4–412.8] | 256.4 | 359.8 |
| V6 lookup | 352.6 [261.7–437.0] | 261.7 | 361.9 |
| V6 automatic repair | 5533.9 [5381.9–5581.6] | 5533.9 | 5486.6 |
| V6 automatic detectionInternal | 2390.0 [2281.0–2532.0] | 2484.0 | 2359.0 |
| V6 automatic patch | 178.2 [168.6–207.0] | 207.0 | 174.4 |
| V6 automatic recheck | 2277.9 [2255.7–2348.0] | 2308.4 | 2270.3 |
| V6 automatic browserWindow | 4552.0 [4380.0–4725.0] | 4725.0 | 4485.5 |
| V6 automatic editToExit | 5533.9 [5381.9–5581.6] | 5533.9 | 5486.6 |
| V6 automatic autoLookup | 362.1 [286.5–409.8] | 286.5 | 362.7 |

V6 relative to V4 for full +2.48%, copy -0.67%, shared +7.62%, repeat14 -2.01%, restore -2.89%, repeat16 -9.59%, lookup +26.51%.
V6 relative to V5 for full +4.55%, copy -3.71%, shared +2.14%, repeat14 +7.98%, restore -5.51%, repeat16 +0.55%, lookup -0.09%.

Individual absolute target overruns in ms

- None

### Follow-up diagnostics

A separate navigation experiment alternated ten ordinary and ten experimental rounds with three Chromium sessions per round and the same 90 ms loopback delay. The experimental copy issued one Page.navigate through the driver with a 12 s deadline and required a loader and frame without a navigation error or download. All URL and measurement checks remained in place. The 60 screenshots had one common digest. Ordinary median 2.33 s (1.89–2.76), experiment 2.29 s (2.03–2.78). Neither failed, so this did not demonstrate a reliability gain. Discarded the experimental copy's change.

An alternate-port experiment stopped before the V4 reference because the training fixture requires its original loopback origin. It produced no timing credit.

On the retained two-session V6 history, an in-memory experiment rotated four reader schedules over eight rounds. The first profiling invocation lacked the original environment and produced no usable lookup. With matching settings, all 32 responses agreed except for generation time. Median lookup within the process was 729.33 ms (512.88–981.49) with the current stride, 824.32 (461.20–1073.18) with a four-reader queue, 689.58 (488.31–1169.44) with six and 691.01 (584.47–1165.45) with eight. Concurrent scans affected these timings. No change adopted or acceptance credit claimed.

An unbuffered 64 KiB SHA-256 read loop reduced median in-process lookup from 387.02 to 365.35 ms in ten alternating pairs. In 12 rotating fresh-process rounds with identical instrumentation, V4 measured 502.32 ms (450.09–528.70), V6 625.37 (610.88–685.93), and the experiment 618.30 (578.97–714.83). The experiment was still 23.09% above V4. The 742 private files retained identical hashes and modification times. Version-specific responses agreed except for generation time, and counts, outcomes and scope matched across versions. Discovery and native work overlapped. Discarded this experiment. These diagnostic runs do not replace the matched benchmark.

### Environment

Windows 11 build 26300, AMD64 family 25 model 80, 12 logical CPUs, 16 GiB, Python 3.12.14, Node 26.14.0, ChromeDriver and Chromium 151.0.7922.34. Manual processes with watcher off. No hooks in the benchmark, no model calls by deterministic commands. Account tokens and cost unknown. The equivalent-session 60% target remains unverified.

## Reproduction

1. Use the same eight application files in four separate copies of the V2 fictional exercise from 1f3801c. Install the archived V4 skill, 5b28327 V5, V6 and a second V6 with an explicit TABLE-01 grant for site/header.css. Use manual loopback setup, pinned training references, governance on all but V4 and one fresh driver session per captured page. Verify all source and reference hashes, 390 × 844 guest/default/light conditions and browser version across arms.
2. Run five cycles, reversing arm order each cycle. Set WSS_CHROMIUM_SESSIONS to 1, 2 or 3 for separate series. Include first-use process startup and preserve histories within each arm. No OS cache flush. Time each command in a fresh process using a monotonic clock. Record source hashes before and after, counts, new receipts, driver starts and closes, errors and reuse.
3. Each ordinary cycle runs full review (3 Match and About Unverified), Orders guidance where available, a one-page Maple/Acorn edit, a shared change from 16px to 14px, the unchanged failure again, restoration to 16px, unchanged passing reuse and offline lookup. End with 25 reviews and five reuses. Verify full review exits 2, adjustments exit 1 and matching checks exit 0. Compare all outcomes and context sets. For automatic mode take one full baseline, then guidance, the same copy edit, the same shared defect with explicit correct.py run and final lookup each cycle. End with 11 primary reviews. Require 1 original and 1 fresh measured ledger per repair, 3 final matches, one primary per edit, original CSS restored and no duplicate. Reconcile governance and correction metrics with lookup on every cycle.
4. Browser time spans first session request through last successful close. Patch and recheck come from the journal. Detection uses the complete original run's internal elapsed time. End-to-end runs from the edit write through command exit. Intervals overlap and must not be added. Hook delay unavailable for these manual runs. No inference about other projects.

## Sequential trial before final journal hardening

The first series stopped in cycle four, with 2 Adjust and 1 Unverified in the shared V6 review (31.74 s). The final Quit command had no response. Driver termination also exceeded a 10 s coordinator wait. A separate PDF task experienced a stall in the same period. Cause unresolved. Across the driver trace including reference generation, 167 sessions started and 166 closes were acknowledged. No extra retry or changed timeout. Keep this failure in reliability results.

The next independent series followed a change to validate correction ledgers in bounded batches. All 140 recorded setup and measurement commands succeeded, with 233 measured sessions started and closed, excluding reference creation. This run predates additional revocation, restart and source checks. Timings in milliseconds show median, range, first sample and later median. The initial process sample does not imply cold OS caches.

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 4915.7 [4874.3–5422.2] | 5422.2 | 4907.7 |
| V5 full | 5258.6 [4954.7–10263.2] | 10263.2 | 5223.3 |
| V6 full | 5139.1 [5105.1–5415.0] | 5128.1 | 5200.6 |
| V5 guide | 190.9 [159.2–227.1] | 159.2 | 191.6 |
| V6 guide | 166.0 [158.8–183.4] | 158.8 | 167.5 |
| V6 automatic guide | 155.2 [147.6–189.2] | 155.2 | 155.6 |
| V4 copy | 2217.8 [2144.0–2432.3] | 2217.8 | 2236.5 |
| V5 copy | 2442.2 [2285.2–3086.8] | 3086.8 | 2413.3 |
| V6 copy | 2342.4 [2130.1–2452.3] | 2161.7 | 2357.1 |
| V6 automatic copy | 2434.5 [2259.1–2959.8] | 2818.3 | 2357.5 |
| V4 shared | 5063.7 [4790.9–5307.7] | 5307.7 | 5059.1 |
| V5 shared | 5146.9 [4963.7–6058.8] | 6058.8 | 5074.1 |
| V6 shared | 5107.7 [4860.5–5768.4] | 4989.6 | 5176.2 |
| V4 repeat14 | 5121.3 [4650.8–5386.7] | 5386.7 | 5053.2 |
| V5 repeat14 | 5198.9 [5055.2–5457.0] | 5457.0 | 5142.9 |
| V6 repeat14 | 5202.1 [4951.4–5519.7] | 4991.0 | 5280.9 |
| V4 restore | 5449.4 [4799.4–7458.7] | 7458.7 | 5253.1 |
| V5 restore | 5128.6 [5084.1–6529.5] | 6529.5 | 5117.3 |
| V6 restore | 5040.4 [4994.5–5545.9] | 5067.9 | 5036.8 |
| V4 repeat16 | 627.3 [468.9–884.8] | 884.8 | 590.7 |
| V5 repeat16 | 568.4 [394.3–651.7] | 435.6 | 589.6 |
| V6 repeat16 | 547.0 [501.5–672.6] | 501.5 | 571.1 |
| V4 lookup | 284.2 [267.3–341.7] | 284.2 | 309.3 |
| V5 lookup | 408.2 [264.6–461.9] | 292.1 | 427.3 |
| V6 lookup | 393.6 [254.6–455.5] | 254.6 | 398.5 |
| V6 automatic repair | 9932.7 [9571.7–12336.4] | 12336.4 | 9845.9 |
| V6 automatic detectionInternal | 4657.0 [4484.0–5641.0] | 5218.0 | 4602.0 |
| V6 automatic patch | 190.6 [170.8–388.3] | 388.3 | 187.8 |
| V6 automatic recheck | 4476.6 [4319.7–5960.1] | 5960.1 | 4440.1 |
| V6 automatic browserWindow | 9036.0 [8734.0–10962.0] | 10962.0 | 8944.0 |
| V6 automatic editToExit | 9932.7 [9571.8–12336.4] | 12336.4 | 9845.9 |
| V6 automatic autoLookup | 360.6 [312.8–451.8] | 312.8 | 404.7 |

V6 relative to V4 for full +4.55%, copy +5.62%, shared +0.87%, repeat14 +1.58%, restore -7.51%, repeat16 -12.80%, lookup +38.47%.
V6 relative to V5 for full -2.27%, copy -4.09%, shared -0.76%, repeat14 +0.06%, restore -1.72%, repeat16 -3.77%, lookup -3.58%.

Individual target overruns in ms

- V6 automatic detectionInternal cycle 1 (5218.0), cycle 2 (5641.0), cycle 3 (4547.0), cycle 4 (4657.0), cycle 5 (4484.0)
## Two sessions after journal hardening

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 3647.2 [3417.7–3892.8] | 3417.7 | 3658.3 |
| V5 full | 3631.0 [3505.8–3876.5] | 3505.8 | 3724.1 |
| V6 full | 3703.5 [3579.9–4030.0] | 3639.5 | 3793.7 |
| V5 guide | 161.5 [155.5–169.1] | 155.5 | 163.4 |
| V6 guide | 155.4 [133.1–179.1] | 155.4 | 153.8 |
| V6 automatic guide | 160.1 [133.6–181.9] | 181.9 | 147.0 |
| V4 copy | 2144.2 [2052.2–2430.9] | 2052.2 | 2191.4 |
| V5 copy | 2197.9 [1807.8–2304.8] | 1807.8 | 2245.1 |
| V6 copy | 2153.8 [1999.7–2436.9] | 1999.7 | 2169.4 |
| V6 automatic copy | 2257.8 [2028.3–2408.4] | 2028.3 | 2332.4 |
| V4 shared | 3650.1 [3567.6–3917.1] | 3606.5 | 3691.3 |
| V5 shared | 3694.3 [3599.1–4024.4] | 3683.1 | 3759.5 |
| V6 shared | 3731.6 [3485.0–4224.2] | 3485.0 | 3875.9 |
| V4 repeat14 | 3833.7 [3668.3–4179.1] | 3668.3 | 3897.2 |
| V5 repeat14 | 3674.4 [3565.2–3969.1] | 3565.2 | 3756.8 |
| V6 repeat14 | 3819.1 [3542.1–3981.1] | 3754.2 | 3865.8 |
| V4 restore | 3748.9 [3604.6–3898.9] | 3604.6 | 3823.3 |
| V5 restore | 3940.6 [3747.8–4067.6] | 3747.8 | 3956.7 |
| V6 restore | 3853.5 [3588.4–3994.6] | 3588.4 | 3898.0 |
| V4 repeat16 | 546.6 [429.3–603.6] | 429.3 | 560.2 |
| V5 repeat16 | 524.9 [392.2–766.6] | 407.5 | 585.4 |
| V6 repeat16 | 508.9 [454.6–604.0] | 508.9 | 511.9 |
| V4 lookup | 273.8 [224.2–283.2] | 224.2 | 276.8 |
| V5 lookup | 342.5 [256.3–546.8] | 256.3 | 420.3 |
| V6 lookup | 331.1 [261.0–420.6] | 314.3 | 348.1 |
| V6 automatic repair | 7625.4 [6866.1–7807.9] | 6908.7 | 7673.7 |
| V6 automatic detectionInternal | 3500.0 [3250.0–3625.0] | 3250.0 | 3523.5 |
| V6 automatic patch | 171.4 [159.8–197.7] | 166.9 | 182.4 |
| V6 automatic recheck | 3270.2 [2844.2–3385.5] | 2971.3 | 3275.4 |
| V6 automatic browserWindow | 6631.0 [6051.0–6798.0] | 6104.0 | 6690.0 |
| V6 automatic editToExit | 7625.4 [6866.1–7807.9] | 6908.7 | 7673.7 |
| V6 automatic autoLookup | 435.8 [282.2–481.0] | 282.2 | 452.9 |

V6 relative to V4 for full +1.54%, copy +0.45%, shared +2.23%, repeat14 -0.38%, restore +2.79%, repeat16 -6.89%, lookup +20.95%.
V6 relative to V5 for full +2.00%, copy -2.01%, shared +1.01%, repeat14 +3.94%, restore -2.21%, repeat16 -3.05%, lookup -3.32%.

Individual target overruns in ms

- V5 lookup cycle 4 (546.8)
- V6 automatic detectionInternal cycle 1 (3250.0), cycle 2 (3313.0), cycle 3 (3500.0), cycle 4 (3547.0), cycle 5 (3625.0)


The two-session sample completed 140 commands and 233 measured starts, screenshots and closes with no failed command. The manual workflow stayed sequential by default. The optional setting changes browser concurrency, not evidence coverage.

## Three-session failure

The first three-session series stopped on restoration in cycle two. Driver logs including reference creation recorded 81 starts and screenshots but only 79 acknowledged closes. Orders and Shipments retained no images and returned Unverified after cleanup timeouts. Returns retained one matching capture. The overall result was Incomplete after 32.11 s. Driver termination also exceeded the coordinator's 10 s wait. No parallel PDF renderer was active for this failure. It cannot be attributed solely to that workload. Neither failed series establishes a comparison median. The failed commands count against reliability independently of any later complete series.

## Lookup experiment

During diagnosis, six alternating pairs read exactly the same four-repair history with and without bounded parallel validation of the correction sidecars. Both paths checked the journal, contexts, complete artifacts and owning primary receipts. Responses agreed after removing only the governance generation timestamp. Median in-process lookup fell from 381.41 to 304.11 ms. This did not include interpreter startup and cannot establish the 15% limit. The complete-process comparisons above remain authoritative for those builds.
## Navigation and isolated-tab experiment

A separate three-session series on the staged package stopped in cycle one. ChromeDriver acknowledged navigation to Shipments but reported its blank startup URL immediately afterward. The trace recorded 58 starts, 57 screenshots and 58 closes including reference creation. The original approval remained 16 px and the unchanged 14 px source had two Adjust and one Unverified without a Shipments image. The event was skipped with no attempt. A subsequent comparison stopped during V4 reference setup, before the candidate executed. Only one of two V4 Quit commands completed. Both failures are retained.

A focused comparison ran 20 alternating three-session rounds on fictional 390 × 844 pages with 90 ms loopback delay. Before emulation the experimental copy opened a separate tab and verified the selected handle. Each arm captured 30/30 pages. All 60 screenshot hashes agreed. Ordinary median round time was 2.32 s (2.03–2.82), versus 2.625 s (2.29–3.29) with the extra tab. The experiment demonstrated no reliability gain and increased median time, so the extra tab was discarded. These captures do not complete the missing matched three-session review series.

## Final export limitation

The staged sequential run stopped on the automatic fixture baseline in cycle one after 30.05 s. Two Match, one Shipments cleanup timeout with no retained image, and the independent About gap gave two Unverified. The trace recorded 54 sessions, 54 screenshots and 53 acknowledged closes including reference creation. No automatic repair was attempted in that series. This is a failed final timing trial. Earlier complete comparison medians cannot establish performance acceptance for this export.

A first-use check before the visual work took 1.141 s for 44 Node tests. The additional audit input, stage-one and guided journey suites ran in 0.138 s, 7.338 s and 16.369 s respectively. These are component timings, not five matched end-to-end discovery or regression samples. No paid telemetry, native timing, token or cost estimate was used.

## Five matched discovery and dialog samples

On the unchanged exported skill, alternated discovery first and regression first over five cycles. Each used new processes and disposable projects. No OS cache flush. The first sample is first use, not proof of a cold OS cache. Native work overlapped and the first cycle overlapped the end of other validation. Times include process startup.

| Workload in seconds | First | Later samples | Later median | Overall median |
| --- | ---: | --- | ---: | ---: |
| Discovery | 48.877 | 28.519, 33.401, 26.583, 28.659 | 28.589 | 28.659 |
| Dialog regression | 33.437 | 36.671, 30.525, 29.092, 30.258 | 30.392 | 30.525 |

Discovery ran the audit_inputs, stage1 and guided_journey unittest modules in that order (5, 24 and 2 tests per cycle, no skips). The representative regression used the verify-v6 dialog exercise, from creation and install through setup, fictional reference generation, governance, full baseline, guidance, scoped automatic mode, one row-to-column fault, repair, lookup and revocation. One browser session at a time. Each cycle produced 9 baseline Match, 9 original Adjust and 9 fresh Match across three viewports. Each had one verified repair, no duplicates and byte-identical restored CSS. Rechecked ledger artifact hashes and Verify mode. All ten samples finished within 600 s. This is a fixture regression, separate from timing the repository-wide suites.

In cycle order the original review took 6969, 8735, 6719, 6282 and 6094 ms. Patching took 207.767, 236.022, 206.459, 179.762 and 166.536 ms. Rechecks took 6549.888, 7773.359, 6264.421, 6064.464 and 6153.939 ms. No hook or model was invoked by these manual commands.

## Native table timings

One actual client turn per case, in execution order. Times are ms. Stop durations include verification. PostToolUse durations sum all observed calls, including calls unrelated to the changed file. Edit time starts at the first observed edit, including in C where the CSS changed twice. Turn duration includes the editor. Durations overlap. The failure column counts failed client tool events, not failed repairs. Token totals are cumulative per ephemeral thread and already include cached input. Billing and equivalent-task savings are unknown.

| Case | PostToolUse total (calls) | Stop | Internal | Edit to receipt | Turn | Failed tools | Tokens (cached input) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 26973 (29) | 7551, 636 | 6422.0 | 90985.128 | 244021.85 | 4 | 1109926 (1053184) |
| B | 20427 (29) | 6352, 640 | 5000.0 | 55684.1 | 212022.13 | 11 | 993886 (942720) |
| C | 2683 (2) | 16252 | 14359.0 | 21490.746 | 45066.93 | 1 | 105735 (90368) |
| F | 4805 (7) | 7728, 601 | 6672.0 | 11738.982 | 92851.07 | 1 | 337263 (308864) |
| E | 1574 (2) | 5620 | 4625.0 | 9436.899 | 31381.64 | 1 | 113804 (94336) |
| G | 1559 (2) | — | — | — | 28679.26 | 2 | 109680 (90240) |
| R | 1766 (2) | 5588 | 4609.0 | 8793.388 | 34305.15 | 1 | 105981 (90624) |

A and B used short ordinary requests. From C onward the requests specified the file and exact change and asked the editor to stop after that edit. No request instructed the editor to run verification. Comparisons across these prompts cannot measure equivalent-task savings. A, B and F had a blocking first Stop and a subsequent stop without a duplicate receipt. G was interrupted and has no Stop or receipt duration. R is a separate valid edit after G.

C took 1193.733 ms to patch and 4988.484 ms to recheck. At 21490.746 ms from edit to receipt it exceeded 20 seconds even though the internal total was lower. This is one live sample, separate from the five-cycle manual benchmark.

### Native cards and usage

D used a separate card project. Two PostToolUse calls totaled 2805 ms. Stop took 39945 ms, internal verification 37563 ms, patching 453.757 ms and the fresh review 17420.471 ms. Edit to receipt was 43676.49 ms and the turn took 67950.28 ms. This eight-view sample exceeded 30 s. One failed tool event. Thread total 105461 tokens with 90240 cached input.

The eight editor threads including interruption and recovery reported 2970448 input (2760576 cached) and 11288 output, totaling 2981736 tokens. Across threads there were 75 PostToolUse calls and 22 failed tool events. These counters exclude orchestration and manual tests. No extrapolation to cost, another application or the 60% goal. The lead used up to three active subagents at once for implementation, independent review and validation. The local deterministic path invoked no model.

## Final export with two sessions

The same frozen package completed five cycles on the original training ports. All four setup records and 136 subsequent commands passed the expected outcome and integrity checks. Excluding reference setup, 233 measured sessions opened, captured and closed. Matched byte inputs, approvals and contexts agreed. The first cycle overlapped the card editor trial. The median edit-to-exit repair met 20 s. Every detection exceeded 3 s. Ordinary lookup met 500 ms but exceeded the V4-relative limit. The automatic project was returned to Verify after recording results. Times in ms.

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 3734.0 [3627.2–3990.5] | 3990.5 | 3729.1 |
| V5 full | 3826.5 [3691.4–4813.4] | 4813.4 | 3820.3 |
| V6 full | 3725.1 [3631.7–4679.6] | 4093.2 | 3713.5 |
| V5 guide | 162.9 [160.1–288.0] | 288.0 | 161.9 |
| V6 guide | 167.4 [151.9–184.7] | 184.7 | 162.2 |
| V6 automatic guide | 160.2 [150.3–201.5] | 160.2 | 157.2 |
| V4 copy | 2262.1 [2104.6–2367.1] | 2262.1 | 2260.7 |
| V5 copy | 2314.2 [2155.9–2694.4] | 2694.4 | 2304.9 |
| V6 copy | 2277.7 [2217.7–2846.9] | 2273.5 | 2323.9 |
| V6 automatic copy | 2220.2 [2196.6–2551.7] | 2196.6 | 2254.3 |
| V4 shared | 3723.9 [3560.8–4487.8] | 4487.8 | 3671.8 |
| V5 shared | 3828.3 [3732.4–4130.1] | 4130.1 | 3784.5 |
| V6 shared | 3951.3 [3719.9–4608.1] | 4129.7 | 3836.6 |
| V4 repeat14 | 3839.8 [3604.9–4632.5] | 4632.5 | 3774.6 |
| V5 repeat14 | 3902.6 [3522.5–4682.9] | 4682.9 | 3726.2 |
| V6 repeat14 | 3853.9 [3754.2–4387.2] | 3853.9 | 3851.7 |
| V4 restore | 3933.3 [3714.0–5211.2] | 5211.2 | 3859.9 |
| V5 restore | 3874.4 [3663.5–4485.4] | 4485.4 | 3874.3 |
| V6 restore | 4016.9 [3935.2–4210.6] | 4025.5 | 4014.4 |
| V4 repeat16 | 615.8 [535.7–740.5] | 615.8 | 605.5 |
| V5 repeat16 | 557.9 [453.0–680.7] | 680.7 | 557.3 |
| V6 repeat16 | 552.2 [472.8–634.2] | 486.7 | 560.5 |
| V4 lookup | 283.2 [277.4–473.3] | 473.3 | 283.2 |
| V5 lookup | 379.3 [291.4–404.7] | 379.3 | 368.7 |
| V6 lookup | 369.6 [299.3–418.0] | 299.3 | 374.0 |
| V6 automatic repair | 7287.7 [7007.2–8552.4] | 8538.9 | 7263.2 |
| V6 automatic detectionInternal | 3532.0 [3266.0–4047.0] | 3938.0 | 3461.5 |
| V6 automatic patch | 185.1 [163.5–226.6] | 209.6 | 178.2 |
| V6 automatic recheck | 3089.0 [2967.0–3760.2] | 3760.2 | 3041.8 |
| V6 automatic browserWindow | 6413.0 [6091.0–7563.0] | 7563.0 | 6391.0 |
| V6 automatic editToExit | 7287.7 [7007.2–8552.4] | 8538.9 | 7263.2 |
| V6 automatic autoLookup | 383.6 [358.4–467.2] | 383.6 | 387.0 |

V6 relative to V4 for full -0.24%, copy +0.69%, shared +6.11%, repeat14 +0.37%, restore +2.13%, repeat16 -10.34%, lookup +30.49%.
V6 relative to V5 for full -2.65%, copy -1.58%, shared +3.21%, repeat14 -1.25%, restore +3.68%, repeat16 -1.02%, lookup -2.57%.

Individual target overruns in ms

- V6 automatic detectionInternal cycle 1 (3938.0), cycle 2 (4047.0), cycle 3 (3391.0), cycle 4 (3532.0), cycle 5 (3266.0)


## Final export with three sessions

No concurrent native work or external scans. Identical sources, approvals, references and contexts, same five-cycle protocol. All 140 records met outcome and integrity checks. Excluding references, 233 sessions started, captured and closed. The project returned to Verify after the run. Times in ms. No absolute timing overruns in this series. The relative lookup ceiling was 311.72 ms and the median was 339.98 ms, 25.43% above V4. Detection met 3 s only with this concurrency in the final matched comparisons. Sequential remains the default. These results cannot clear prior failures.

| Workload | Median [min–max] | First | Later median |
| --- | ---: | ---: | ---: |
| V4 full | 2631.0 [2593.6–2991.7] | 2616.9 | 2757.8 |
| V5 full | 2963.3 [2607.1–3021.4] | 2870.0 | 2984.3 |
| V6 full | 2796.6 [2666.5–3076.9] | 2666.5 | 2811.1 |
| V5 guide | 155.9 [152.9–168.7] | 152.9 | 158.2 |
| V6 guide | 161.0 [156.1–165.3] | 156.8 | 162.6 |
| V6 automatic guide | 154.9 [153.8–160.8] | 154.5 | 155.7 |
| V4 copy | 2129.0 [2091.3–2407.7] | 2091.3 | 2137.2 |
| V5 copy | 2202.0 [2091.5–2264.2] | 2091.5 | 2230.1 |
| V6 copy | 2288.8 [2173.8–2304.9] | 2195.3 | 2293.6 |
| V6 automatic copy | 2210.0 [2097.9–2262.2] | 2097.9 | 2210.7 |
| V4 shared | 2878.2 [2666.6–2906.9] | 2851.3 | 2889.0 |
| V5 shared | 2875.9 [2778.9–3007.3] | 2778.9 | 2913.6 |
| V6 shared | 2994.5 [2891.9–3087.9] | 2933.4 | 3038.2 |
| V4 repeat14 | 2893.0 [2709.7–2999.7] | 2893.0 | 2827.9 |
| V5 repeat14 | 2998.0 [2702.7–3062.9] | 2702.7 | 3019.9 |
| V6 repeat14 | 3049.0 [2854.5–3092.6] | 2854.5 | 3060.8 |
| V4 restore | 2908.2 [2697.1–2984.3] | 2697.1 | 2910.7 |
| V5 restore | 2957.2 [2807.0–3072.5] | 2807.0 | 3011.4 |
| V6 restore | 2871.5 [2818.0–3170.6] | 2934.9 | 2858.1 |
| V4 repeat16 | 559.5 [432.3–649.3] | 432.3 | 580.4 |
| V5 repeat16 | 495.1 [397.1–661.1] | 397.1 | 517.2 |
| V6 repeat16 | 483.0 [439.5–610.1] | 439.5 | 527.5 |
| V4 lookup | 271.1 [264.1–292.7] | 264.1 | 275.7 |
| V5 lookup | 326.0 [262.3–443.7] | 262.3 | 361.5 |
| V6 lookup | 340.0 [291.3–420.4] | 291.3 | 371.7 |
| V6 automatic repair | 5387.7 [5296.2–5462.5] | 5387.7 | 5351.6 |
| V6 automatic detectionInternal | 2437.0 [2359.0–2500.0] | 2453.0 | 2421.5 |
| V6 automatic patch | 173.0 [167.4–190.0] | 167.4 | 175.3 |
| V6 automatic recheck | 2211.2 [2086.4–2253.2] | 2253.2 | 2209.3 |
| V6 automatic browserWindow | 4519.0 [4321.0–4598.0] | 4598.0 | 4477.0 |
| V6 automatic editToExit | 5387.7 [5296.2–5462.5] | 5387.7 | 5351.6 |
| V6 automatic autoLookup | 369.5 [307.6–430.5] | 307.6 | 382.7 |

V6 relative to V4 for full +6.29%, copy +7.51%, shared +4.04%, repeat14 +5.39%, restore -1.26%, repeat16 -13.69%, lookup +25.43%.
V6 relative to V5 for full -5.63%, copy +3.94%, shared +4.12%, repeat14 +1.70%, restore -2.90%, repeat16 -2.45%, lookup +4.29%.

Individual absolute target overruns in ms

- None
