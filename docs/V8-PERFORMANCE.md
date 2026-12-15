# V8 local performance � 0ff7f47

December 13, 2026. Windows Chromium and driver 151.0.7922.34, Python 3.12.14 and Node 26.14.0. Five matched cycles, alternating forward and reverse, three-session maximum, one fresh Python process per workload. Same V2 fixture bytes, contexts, reference hashes, history lengths and results were checked across comparison arms. Watcher inactive, manual synthetic edits, no model calls. No native editor or mobile timing inference.

The first series stopped at the A7 baseline after Orders returned the blank startup URL. 54 successful records, one failed observation (3225.804 ms), one abort marker. 81 sessions closed, 80 captures. The fresh second series had 263 successful entries including setup and a baseline, 428 session starts, captures and closes, zero timed-out observations. Neither the first error nor the historical Windows driver instability is erased. Private v8cycles2 events SHA-256 7d9ce57a168a2debaa949fde8b9dacf07fc6470748e4fb0d9417590d5a1fd93f.

V4 is 1f3801c, V6 is 37aaae0. V7off and V7on use eded64c without and with the prior usability mapping. V8off and V8on both include that usability mapping. Only V8on adds platform coverage, with one mapped heading task and deliberately absent mobile evidence. A7 uses the candidate web correction engine without cross-platform writes. No current native app evidence enters this comparison.

## Process times in milliseconds

Workload limits include 500 ms for guidance and lookup, 5 s for isolated copy, 30 s for shared changes and 1 s for unchanged passing reviews. Overruns show one-based cycle numbers. The local automatic repair boundary differs from the native editor trial.

| Arm | Case | Samples in order | Median | Range | Overruns |
| --- | --- | --- | ---: | --- | --- |
| V4 | full | 3911.996, 3085.71, 2737.498, 2798.857, 2700.668 | 2798.857 | 2700.668 to 3911.996 | � |
| V4 | copy | 2561.4, 2144.466, 2230.235, 2279.779, 2336.81 | 2279.779 | 2144.466 to 2561.4 | none |
| V4 | shared | 3120.284, 2889.148, 2965.721, 2879.126, 3052.389 | 2965.721 | 2879.126 to 3120.284 | none |
| V4 | repeat14 | 3043.602, 2920.066, 2923.567, 2978.357, 3146.211 | 2978.357 | 2920.066 to 3146.211 | none |
| V4 | restore | 2834.556, 2956.254, 3171.447, 3137.927, 2954.897 | 2956.254 | 2834.556 to 3171.447 | none |
| V4 | repeat16 | 553.882, 527.085, 570.317, 612.641, 695.216 | 570.317 | 527.085 to 695.216 | none |
| V4 | lookup | 276.588, 278.759, 270.266, 297.64, 236.877 | 276.588 | 236.877 to 297.64 | none |
| V6 | full | 2721.08, 2671.293, 2748.8, 2761.965, 2761.559 | 2748.8 | 2671.293 to 2761.965 | � |
| V6 | guide | 159.58, 158.063, 174.409, 169.564, 167.812 | 167.812 | 158.063 to 174.409 | none |
| V6 | copy | 2555.589, 2081.816, 2188.229, 2101.691, 2366.515 | 2188.229 | 2081.816 to 2555.589 | none |
| V6 | shared | 3902.795, 2806.508, 2941.507, 2995.242, 3051.912 | 2995.242 | 2806.508 to 3902.795 | none |
| V6 | repeat14 | 2897.636, 2895.895, 2973.783, 3062.374, 2995.587 | 2973.783 | 2895.895 to 3062.374 | none |
| V6 | restore | 3005.306, 2796.88, 3174.822, 3002.682, 3132.678 | 3005.306 | 2796.88 to 3174.822 | none |
| V6 | repeat16 | 409.476, 496.993, 495.384, 521.857, 602.963 | 496.993 | 409.476 to 602.963 | none |
| V6 | lookup | 300.237, 301.304, 341.637, 364.911, 411.006 | 341.637 | 300.237 to 411.006 | none |
| V7off | full | 2951.02, 3018.124, 2760.327, 2847.273, 2949.163 | 2949.163 | 2760.327 to 3018.124 | � |
| V7off | guide | 192.097, 178.813, 169.133, 175.782, 158.037 | 175.782 | 158.037 to 192.097 | none |
| V7off | copy | 2110.33, 2079.147, 2144.147, 2264.013, 2238.811 | 2144.147 | 2079.147 to 2264.013 | none |
| V7off | shared | 3159.243, 2974.701, 3009.593, 3107.499, 2813.18 | 3009.593 | 2813.18 to 3159.243 | none |
| V7off | repeat14 | 3152.816, 2985.488, 2992.011, 3105.884, 3261.294 | 3105.884 | 2985.488 to 3261.294 | none |
| V7off | restore | 3070.393, 2978.931, 3139.869, 3081.092, 3154.931 | 3081.092 | 2978.931 to 3154.931 | none |
| V7off | repeat16 | 458.281, 465.33, 515.134, 523.201, 554.016 | 515.134 | 458.281 to 554.016 | none |
| V7off | lookup | 294.642, 320.531, 345.603, 366.822, 419.006 | 345.603 | 294.642 to 419.006 | none |
| V7on | full | 3476.773, 3153.404, 3304.773, 3308.197, 3426.369 | 3308.197 | 3153.404 to 3476.773 | � |
| V7on | guide | 138.993, 172.715, 175.161, 179.291, 165.451 | 172.715 | 138.993 to 179.291 | none |
| V7on | copy | 2424.217, 2400.403, 2543.662, 2668.557, 2587.764 | 2543.662 | 2400.403 to 2668.557 | none |
| V7on | shared | 3143.171, 3147.835, 3371.675, 3416.183, 3449.166 | 3371.675 | 3143.171 to 3449.166 | none |
| V7on | repeat14 | 3263.085, 3501.607, 3208.379, 3338.884, 3523.027 | 3338.884 | 3208.379 to 3523.027 | none |
| V7on | restore | 3239.701, 3460.155, 3410.964, 3455.515, 3435.412 | 3435.412 | 3239.701 to 3460.155 | none |
| V7on | repeat16 | 475.782, 541.908, 555.189, 592.429, 643.004 | 555.189 | 475.782 to 643.004 | none |
| V7on | lookup | 331.719, 379.921, 401.875, 367.509, 386.796 | 379.921 | 331.719 to 401.875 | none |
| V8off | full | 3333.084, 2963.273, 3121.48, 3148.94, 3260.758 | 3148.94 | 2963.273 to 3333.084 | � |
| V8off | guide | 162.337, 151.461, 169.546, 159.706, 172.02 | 162.337 | 151.461 to 172.02 | none |
| V8off | copy | 2373.551, 2582.257, 2574.732, 2511.588, 2719.163 | 2574.732 | 2373.551 to 2719.163 | none |
| V8off | shared | 3378.14, 3149.485, 3371.879, 3411.814, 3564.148 | 3378.14 | 3149.485 to 3564.148 | none |
| V8off | repeat14 | 3307.234, 3313.165, 3320.534, 3422.183, 3625.037 | 3320.534 | 3307.234 to 3625.037 | none |
| V8off | restore | 3455.282, 3487.357, 3527.759, 3408.899, 3456.694 | 3456.694 | 3408.899 to 3527.759 | none |
| V8off | repeat16 | 488.664, 528.677, 530.213, 612.548, 632.653 | 530.213 | 488.664 to 632.653 | none |
| V8off | lookup | 340.766, 338.123, 331.572, 435.929, 406.375 | 340.766 | 331.572 to 435.929 | none |
| V8on | full | 3346.305, 3343.603, 3165.234, 3259.313, 3239.288 | 3259.313 | 3165.234 to 3346.305 | � |
| V8on | guide | 197.271, 166.135, 187.877, 198.456, 180.197 | 187.877 | 166.135 to 198.456 | none |
| V8on | copy | 2394.747, 2802.886, 2463.515, 2562.863, 2727.822 | 2562.863 | 2394.747 to 2802.886 | none |
| V8on | shared | 3459.984, 3414.081, 3182.89, 3335.274, 3263.85 | 3335.274 | 3182.89 to 3459.984 | none |
| V8on | repeat14 | 3148.983, 3078.088, 3456.077, 3256.177, 3567.762 | 3256.177 | 3078.088 to 3567.762 | none |
| V8on | restore | 3244.47, 3549.193, 3485.83, 3353.22, 3561.976 | 3485.83 | 3244.47 to 3561.976 | none |
| V8on | repeat16 | 492.74, 511.262, 619.754, 605.019, 634.706 | 605.019 | 492.74 to 634.706 | none |
| V8on | lookup | 314.078, 354.217, 432.721, 367.404, 475.529 | 367.404 | 314.078 to 475.529 | none |
| A7 | guide | 155.026, 173.725, 134.741, 173.913, 160.201 | 160.201 | 134.741 to 173.913 | none |
| A7 | copy | 2380.348, 2568.373, 2462.561, 2725.797, 2576.832 | 2568.373 | 2380.348 to 2725.797 | none |
| A7 | repair | 5818.78, 5947.437, 5922.565, 5868.648, 6004.79 | 5922.565 | 5818.78 to 6004.79 | � |
| A7 | autoLookup | 351.553, 377.975, 392.789, 435.361, 448.009 | 392.789 | 351.553 to 448.009 | none |

* V6 lookup versus matched V4 +23.52%. Passing repeat reduction 83.46%.
* V7off lookup versus matched V4 +24.95%. Passing repeat reduction 83.28%.
* V7on lookup versus matched V4 +37.36%. Passing repeat reduction 83.84%.
* V8off lookup versus matched V4 +23.20%. Passing repeat reduction 84.66%.
* V8on lookup versus matched V4 +32.83%. Passing repeat reduction 82.64%.

No new metered trial. The 15% budget uses V4. Faster local operations provide no evidence for a 60% token reduction. Native editor card timing remains a separate target.

## Web import observations

Five different profiles, one import each. These are descriptive observations across sizes, not paired speed claims. Samples in order are 1280 × 900, dark enlarged 320 × 710, light 320 × 710, 390 × 844 and 844 × 390. The total command includes process startup, validation, journal publication and dashboard refresh. Import preparation ends before journal publication. Dashboard generation includes comparison. Do not sum overlapping phases. No import failure or timeout in this final series.

| Phase | Samples (ms) | Median | Range |
| --- | --- | ---: | --- |
| totalMs | 396.083, 382.407, 407.582, 412.54, 393.123 | 396.083 | 382.407 to 412.54 |
| importMs | 75.697, 72.291, 83.251, 95.571, 68.216 | 75.697 | 68.216 to 95.571 |
| comparisonMs | 57.576, 49.207, 53.484, 52.976, 59.437 | 53.484 | 49.207 to 59.437 |
| dashboardMs | 146.89, 139.08, 155.63, 144.88, 153.87 | 146.89 | 139.08 to 155.63 |

## Concurrent shutdown and receipt grouping follow-up · December 13, 2026

Compared the candidate based on 4e0e1ad using the same seven arms, five alternating matched cycles and three-session limit described above. Same local Windows fixture and process boundaries, watcher off. No model calls. Private v8GateBench events SHA-256 5e78f47892f94fd8c869232adb6e60161fb909dccef5334f3323305df2863caa. All 263 records succeeded, with no driver timeout responses. The benchmark counted 428 session starts, screenshots and closes excluding reference creation. The full local driver log contained 449 of each command and corresponding response including references.

| Process workload | Median ms | Range ms |
| --- | ---: | ---: |
| V4 lookup | 276.332 | 242.262–295.480 |
| V8 disabled lookup | 372.487 | 280.152–473.642 |
| V8 enabled lookup | 401.591 | 347.986–480.717 |
| V8 full | 3301.949 | 3094.380–3543.765 |
| V8 guide | 168.412 | 162.564–173.976 |
| V8 copy | 2610.899 | 2454.405–2687.945 |
| V8 shared | 3542.697 | 3385.922–3783.852 |
| V8 repeated adjustment | 3544.169 | 3477.022–3650.522 |
| V8 restore | 3488.016 | 3419.094–3807.988 |
| V8 unchanged pass | 615.638 | 491.456–641.870 |
| A7 local repair | 6000.553 | 5944.652–6130.590 |
| A7 local repair lookup | 389.353 | 364.397–453.203 |

Each row has five observations. At 5, 10, 15, 20 and 25 receipts, V8 enabled lookup took 347.986, 371.545, 401.591, 461.114 and 480.717 ms. All met 500 ms. The relative ceiling of 317.782 ms was missed (+45.33% over V4). The earlier V8 median was 367.404 ms. There is no measured end-to-end gain from removing redundant digest calculations in this series. Local repair timing cannot satisfy native editor or token targets.

The previous failed concurrent rollback had 21 quit commands and 18 responses. The separate v8GateTrial on the shutdown change alone completed five stages with 15 receipts, 48 sessions, 48 screenshots and 48 confirmed closes. The nine candidate batches each peaked at one outstanding quit while the older control peaked at three. The wait for a peer is bounded to one second, then the worker sends its mandatory DELETE even on contention. The original driver timeouts and fail-closed handling remain. A clean run does not establish that startup, navigation or teardown stalls are eliminated.

## Historical ownership follow-up · fb073a5 · December 13, 2026

Two fresh attempts at the same seven-arm, five-cycle workload with a three-session maximum stopped on failed observations. Neither supplies a complete comparable series. No failed attempt was resumed, filtered out or substituted for a successful measurement.

* v8HistBench events SHA-256 f3ebb1eb52ac03cd7d6a73746b4b8a76073c32099804bf9f46902534508bce0e. 158 successful records, one failure and one abort marker. Third cycle A7 copy took 35101.496 ms with one browser and no confirmed close. Driver shutdown also exceeded the harness wait. All 273 starts and screenshots received responses, 272 of 273 quits received responses including reference work. CPU load measured 100% after failure. No causal attribution. V4 / V8 enabled lookup pairs in ms were 268.547 / 355.651, 290.775 / 363.410 and 356.951 / 1785.828. Third unchanged pass took 1953.297 ms.
* v8HistFresh events SHA-256 8f0b9013f1eee18902d840e013c919be3dd7792bbdf55c4eea529e1b2075aa9a. 67 successful records, one failure and one abort marker. Second cycle V8 enabled repeat14 took 29917.807 ms. Renderer timeout during viewport configuration produced two Adjust and one Unverified. The count assertion stopped the series. 126 confirmed starts and quits, 125 screenshots, including references. First lookup pair 374.891 / 510.509 ms.

### Independent diagnostics

Six alternating fresh-process observations per arm. No diagnostic timeout. The final 25-receipt history reducer alone took a median 210.894 ms (202.696–229.608) against 216.603 ms (189.137–244.182) for the f3af507 runtime. Ranges overlap. All 30 output rows including repeats had the same digest. An earlier historical-only prototype measured 164.631 against 167.525 ms. Full lookup correctly refused the older runtime checkpoint with the changed verifier. No fingerprint override.

At 15 matched receipts from the first attempt, fresh local lookups in each project using its own installed runtime checked the original site hashes, run IDs, counts, dashboard metrics, platform gaps and unchanged file inventories. Six alternating observations per arm in ms.

| Arm | Median | Range | Over 500 ms |
| --- | ---: | ---: | ---: |
| V4 | 477.373 | 361.149–575.110 | 1 |
| V8 disabled | 664.078 | 535.529–918.232 | 6 |
| V8 enabled | 629.980 | 463.799–851.944 | 5 |

Fixed-history V8 enabled overhead was about 32%. This diagnostic misses both limits and cannot replace the original growing-history workload. The earlier completed five-cycle series remains the last complete comparison. No native editor or token measurement.

## Driver phase coordination · December 13, 2026

The feature branch candidate from 78cf77c retains a separate session per page, all driver request deadlines and the single navigation rule. It gives simultaneous launches up to 250 ms and viewport commands up to 500 ms to take turns. If another startup fails during this wait, queued work checks the capacity flag before launching. Mandatory close still waits at most one second for a peer before sending its own request. The waits limit bursts and do not guarantee serialization.

### Matched Chromium trial

Three concurrent Chromium 151.0.7922.34 sessions per round on three fictional loopback routes serving identical content, 90 ms response delay and no style rules. Four repetitions of control, candidate, candidate, control. Both use the same capture code and existing close coordination. Only the new startup and viewport locks differ. Eight rounds per arm. Private v8PhasesMatched log SHA-256 79b1708a1b10261afcb8b4282e23e648cd7d466ccfafd3c343175a69374e065f.

| Observation | Control | Candidate |
| --- | ---: | ---: |
| Successful captures | 24/24 | 24/24 |
| Round median seconds (range) | 2.1333 (1.9050–2.3268) | 2.2193 (2.0509–2.3031) |
| Peak session startups | 3 | 3 |
| Peak viewport commands | 3 | 1 |
| Peak navigations and screenshots | 3 | 3 |
| Confirmed closes | 24 | 24 |

Each session issued one startup, viewport command, navigation, screenshot and quit. All 48 PNG hashes matched and the server recorded each route once per round. No timeouts. The median round took 86 ms longer with coordination. This demonstrates the command scheduling behavior only. Neither arm reproduced a failure in the focused trial.

### Full workload

The unchanged seven-arm three-session series stopped in the first cycle, after 38 successful observations, one failure and one abort marker. Private v8PhaseBench event SHA-256 b0182bf1e872440ee6e4dfe56254617beb712408155a0175b2f0725dee66c06f. V4 lookup took 277.845 ms, V7 enabled lookup 1379.181 ms. V8 with comparison disabled took 34156.263 ms for the failed full review. All three sessions configured and captured. Two unconfirmed shutdowns left their pages Unverified. Driver process termination also exceeded the harness wait. Across setup and workloads the driver log showed 76 starts, viewport commands, navigations and screenshots, with 74 replies for 76 quits. The slowest confirmed close took 12549 ms. Host CPU sampled at 100% during the slowdown. No causal attribution or passing five-cycle result.

### Read-only history alternatives

Two separate in-memory experiments used the retained 25-receipt Windows project and six alternating pairs per experiment. All 30 rows including reuse results produced digest c84494b684d3a42bc94521fc50887c2f0f28a4b5b92e55c6bcf5191ad29708cb. Checked project file content hashes and modification times after every observation. No failures or timeouts. These are history processing measurements only.

| Method | Existing median ms (range) | Alternative median ms (range) |
| --- | ---: | ---: |
| Strict realpath string comparison with Path equality fallback | 167.420 (166.079–184.233) | 165.135 (161.163–178.207) |
| Dynamic assignments among four readers with ordered output | 210.370 (207.291–251.752) | 225.092 (204.754–230.910) |

Kept the existing strict path checks and static reader assignments. The first result had overlapping ranges and the second increased median elapsed time. Neither changes the relative lookup target.

## Driver isolation and offline projection · December 13, 2026

### Shared and independent driver processes

Two counterbalanced series on the 6cd35b4 runtime. Each round used three concurrent Chromium sessions, the same three loopback pages, a 90 ms fixture response delay and two background threads hashing synthetic buffers with brief pauses. Each session had a fresh browser profile. The control shared one driver. The alternative used one dedicated local driver per route. All four driver processes were started before timing. Timings exclude driver process startup and termination. Each of the following rows represents eight rounds and 24 captures per configuration.

| Order, repeated four times | Shared median ms (range) | Isolated median ms (range) |
| --- | ---: | ---: |
| Shared, isolated, isolated, shared | 2479.989 (2332.963–4055.050) | 2276.083 (2226.638–3121.899) |
| Isolated, shared, shared, isolated | 2251.652 (2173.557–2394.674) | 2253.247 (2173.498–2426.789) |

All 96 sessions returned the expected screenshot hash and confirmed close replies. Each route received one request per round. No observed timeouts. Maximum confirmed close durations were 313 ms shared and 312 ms isolated. No consistent advantage after reversing order. Kept the dedicated loopback driver configuration unchanged. This bounded synthetic load does not establish reliable shutdown at sustained host saturation.

Private trial log SHA-256 values were f0b6900ff6926b2225d349233910ef647a561ced0f7dc7f842c0d4dfa6511bce and d66ac2b13e8b4831ed00938b629af5b94dfd73db2bb5870b8c2e16cf163cf107.

### Projection and five-cycle workload

Ten alternating fresh-process pairs projected the same verified 15-receipt usability result. The pre-change projection median was 168.251 ms (163.905–175.347). After deferring command parsing and report calculation imports it was 163.615 ms (158.532–264.401). No failures or timeouts. All report digests matched df2ba9ff39fcfc6d69a8e3d4e94ac0a8363b04674b02cc7e6f1617047b542c58, and file hashes and modification times stayed unchanged. The timing ranges overlap. Do not infer a dependable speedup.

The candidate completed the original seven-arm sequence with five alternating matched cycles, three concurrent sessions, watcher off, manual fictional edits and no model calls. Private v8LoadBench events SHA-256 a453230b3e9137d497ebb47fb231a9ce768e81e5e708c03574433fb9703fc7a8. Matched inputs and conditions confirmed. All 263 records succeeded. The measured harness counted 428 starts, screenshots and quits excluding reference creation. Across all arms and reference work, 449 sessions each had one confirmed startup, viewport command, navigation, screenshot and quit. No missing replies or driver errors. Median confirmed shutdown 126 ms (88–214). Earlier shutdown and renderer failures remain open.

| Workload, five samples each | Median ms | Range ms |
| --- | ---: | ---: |
| V4 lookup | 281.283 | 273.870–310.067 |
| V8 comparison disabled lookup | 356.300 | 242.085–431.372 |
| V8 enabled lookup | 391.969 | 306.894–450.258 |
| V8 guidance | 179.515 | 156.218–193.123 |
| V8 full review | 3436.735 | 3027.097–3484.257 |
| V8 isolated copy | 2581.061 | 2474.822–2758.236 |
| V8 shared edit | 3512.529 | 3454.875–3746.863 |
| V8 repeat adjustment | 3589.654 | 3475.590–3618.389 |
| V8 restoration | 3504.112 | 3432.815–3857.383 |
| V8 unchanged pass | 593.258 | 507.577–641.155 |
| Local A7 repair | 6344.004 | 5934.165–6466.300 |
| Local A7 lookup | 366.387 | 335.019–424.496 |

V8 enabled lookup at 5, 10, 15, 20 and 25 receipts took 306.894, 335.974, 436.629, 391.969 and 450.258 ms. All passed the absolute 500 ms threshold. The 15% ceiling was 323.475 ms. Median overhead of 39.35% missed that limit. These timings cannot establish native editor latency or equivalent-session token reduction.

## Profile history and worker diagnostics · December 13, 2026

Local Windows diagnostics, separate from acceptance. Durations below are median milliseconds (minimum–maximum). No timeouts. Fixtures and trial tools stayed outside the repository.

One warmup pair then ten alternating pairs per web projection against 7eb5cd9. Twelve alternating clean and differing imports gave identical rows and image read counts. A preliminary comparison failed on accidentally re-encoded handoff separators. Restored the original UTF-8 strings and repeated from fresh fixtures without normalizing output.

| History | Previous | Profile index |
|---|---:|---:|
| One profile, repeated pixels, 4 reads | 17.096 (16.718–18.261) | 17.024 (16.363–20.165) |
| One profile, distinct pixels, 15 reads | 46.101 (43.517–54.346) | 45.832 (43.801–56.044) |
| Twelve profiles, 36 imports | 30.227 (27.263–31.629) | 29.333 (26.167–30.504) |

The multi-profile case used a failure, measured recovery and recurrence for each model. All finding IDs and evidence IDs matched in order. Correct recurrence counts increased from 1/12 to 12/12. Ranges overlap. The index preserves scope and avoids repeatedly hashing unrelated profiles. It retains no screenshot verdict between projections.

## Worker selection under load

Separately varied only the in-memory worker cap on the retained V8 enabled 25-receipt project during Windows regression. Rotated and reversed launch order in fresh processes. Ten samples per cap for the history reducer, six per finalist for the installed current_result function. Excludes process startup. All 30 rows had identical combined digest across 50 reads. The 18 result comparisons excluded only generated time, governance time and K10 duration. File inventories, timestamps and hashes stayed unchanged.

| Workers | History | In-process lookup |
|---:|---:|---:|
| 1 | 515.438 (502.752–529.647) | — |
| 2 | 340.971 (323.286–348.536) | — |
| 4 | 251.155 (235.865–260.722) | 403.932 (384.488–426.109) |
| 6 | 226.900 (217.541–236.815) | 379.796 (374.892–389.466) |
| 8 | 223.402 (217.602–232.193) | 383.195 (381.525–388.659) |

With regression finished, the same six per cap in-process comparisons gave 342.286 (337.484–346.096) for four, 319.358 (318.026–360.836) for six and 315.970 (314.837–354.541) for eight. All 18 comparisons agreed with the prior normalized digest, no timeout. Chose six to bound thread creation since eight did not consistently improve on six. Windows batches of at least 12 records provide at least two records per worker. Smaller batches and non-Windows readers keep their prior limits. No change to order, checks, failure propagation or join requirements.

## Windows six-worker candidate · December 14, 2026

Private v8SixBench, original five-cycle seven-arm protocol, watcher off, three Chromium sessions allowed. 263 OK entries, zero failures or timeouts. Matched inputs and conditions confirmed. Event log SHA-256 0b965163b1256b494b40608ec80134d2b213f5886420e920747f306fb0ef80a3. All 449 sessions returned all five responses. Median (range) in ms for initialization 756 (523–1083), renderer configuration 24 (3–327), navigation 186 (50–511), screenshot 362 (232–677), shutdown 126 (90–275). This does not rule out earlier intermittent failures.

| Fresh process, five samples each | Median ms | Range ms |
|---|---:|---:|
| V4 lookup | 286.966 | 268.542–298.198 |
| V6 lookup | 361.777 | 272.647–401.430 |
| V7 disabled lookup | 339.054 | 265.125–412.219 |
| V7 enabled lookup | 399.585 | 329.324–483.760 |
| V8 disabled lookup | 356.140 | 318.659–372.966 |
| V8 enabled lookup | 359.234 | 328.052–401.886 |
| V8 full | 3377.650 | 3168.152–3537.942 |
| V8 guide | 176.170 | 169.473–190.504 |
| V8 isolated copy | 2501.719 | 2317.622–2778.588 |
| V8 shared edit | 3488.297 | 3239.429–3767.982 |
| V8 repeated adjustment | 3492.055 | 3182.524–3613.444 |
| V8 restoration | 3522.297 | 3337.274–3714.805 |
| V8 unchanged pass | 537.260 | 456.395–629.834 |
| A7 local repair | 5985.965 | 5933.830–6182.427 |
| A7 lookup | 371.528 | 321.012–390.710 |

V8 lookup samples by increasing history depth were 328.052, 359.234, 363.982, 356.926 and 401.886 ms. All below 500 ms. Median overhead 25.18% exceeds 15% (330.011 ms). Separate runs have different host load and cannot isolate the effect of the worker change. Unchanged review time reduction 84.75% does not measure token savings or editor latency.

## Visual finding history and lookup experiments · December 14, 2026

On the retained 25-receipt V8 project from ac5b9aa, six alternating fresh-process pairs timed current_result only. Parallel verifier fingerprint reads took a median 310.683 ms (309.499–313.158) versus 316.169 (313.818–328.396) sequentially. A separate rotated, reversed six observations per configuration gave 317.760 (316.030–369.485) for the existing six-worker schedule, 317.273 (313.972–352.493) with a shared six-worker queue and 312.823 (309.002–314.552) with eight queued workers. Neither prototype shipped. The small differences did not warrant additional threading or locking. The first two setup probes returned no current result without the matching Chromium environment. Restoring the original engine and three-session settings allowed all 30 diagnostic observations to agree after excluding generated timestamps and K10 elapsed time. No timeout or inventory change. This exercise excludes startup and does not supersede the matched benchmark.

For the visual history change, imported twelve repetitions of the reference, a difference and that same difference again. Compared against ac5b9aa in alternating order with one warmup pair and ten measured pairs per trial, while Windows regression was running. The earlier reader returned no recurrence count. The revised reader returned eleven and preserved current checks, finding ID and evidence ID. Median and range in milliseconds for one populated projection follow.

| Trial | ac5b9aa | Candidate |
|---|---:|---:|
| Initial | 25.626 (19.616–29.976) | 30.547 (24.102–33.692) |
| Repeat | 28.216 (23.995–29.964) | 32.307 (28.569–34.745) |
| After review corrections | 32.027 (26.556–36.512) | 36.954 (32.287–41.700) |

No timeouts or mismatched IDs. Profiling the initial implementation showed one additional bounded file read for historical evidence. Kept the verification. These synthetic projection costs exclude CLI startup and do not establish a new relative lookup result.

## Journal validation and sustained Chromium · December 14, 2026

Starting at ec07be5. The local history experiment used a retained 25-review V8 enabled project, ten alternating pairs per comparison, fresh Python processes, timing current_result only. Confirmed equal result digests after excluding only governance time, platform generation time and K10 elapsed time. Checked the file inventory, hashes and timestamps after each read. All 60 diagnostic reads completed without a timeout. No lookup baseline change.

| In-process ms, median (range) | Existing | Candidate |
|---|---:|---:|
| Prototype, overlapping Chromium load then idle | 480.697 (353.895–1258.467) | 465.921 (312.430–1143.577) |
| Prototype, idle | 350.517 (336.304–360.099) | 336.847 (327.687–347.506) |
| Final history function, idle | 314.157 (311.778–318.026) | 308.355 (304.640–353.084) |

The prototype kept one batch of payloads. The selected implementation discards older payloads immediately after validating them and reads the selected review last. The final diagnostic substituted only the isolated history function in memory against the original installation. It does not certify a new end-to-end median.

A separate sustained exercise used one local driver, 40 rounds of three concurrent routes, 90 ms fixture response delay and two threads hashing synthetic buffers with brief pauses. All 120 captures matched the pinned image hash and each route was requested once per round. Batch median 2291.239 ms (2089.787–2722.228). Each driver operation had 120 complete command/response pairs. Median (range) in ms for startup 840.5 (575–1142), viewport 19 (3–101), navigation 171 (107–315), screenshot 361.5 (243–577), close 132 (96–335). Zero errors or timeouts in this sample. Previous intermittent failures remain documented.

### Matched five-cycle trial

The candidate before adding the worker failure handler ran the unchanged seven-arm benchmark. 263 OK records. All 449 Chromium sessions completed all five stages, zero timeouts, shutdown median 130 ms (90–327). Alternated direction with the watcher off and three concurrent sessions allowed. The input and history comparisons passed. Private v8JournalBench events SHA-256 26e8cf793289479dd534418f27c297d491b8e00a14cfdfa8bc5108bca327cc83. Other diagnostics overlapped part of the run. Treat differences between runs cautiously.

| Fresh process, n=5 | Median ms | Range ms |
|---|---:|---:|
| V4 lookup | 284.229 | 280.333–307.759 |
| V6 lookup | 363.678 | 266.003–394.296 |
| V7 disabled lookup | 335.637 | 268.608–430.828 |
| V7 enabled lookup | 378.106 | 334.224–485.342 |
| V8 disabled lookup | 366.278 | 325.168–442.905 |
| V8 enabled lookup | 392.637 | 295.217–443.553 |
| V8 full | 3485.788 | 3315.372–3534.871 |
| V8 guide | 173.310 | 166.235–181.655 |
| V8 copy | 2558.733 | 2416.658–2621.908 |
| V8 shared edit | 3596.596 | 3343.700–3972.885 |
| V8 repeated adjustment | 3609.713 | 3434.856–3828.925 |
| V8 restoration | 3680.532 | 3528.398–3844.289 |
| V8 unchanged pass | 539.531 | 485.545–652.111 |
| A7 manual repair | 6310.237 | 6096.223–6642.026 |
| A7 lookup | 362.383 | 338.934–403.173 |

V8 lookup by depth 295.217, 348.922, 392.637, 443.553 and 430.447 ms. Absolute budget passed. The 326.863 ms relative ceiling was missed (+38.14% against V4). The previous matched run was +25.18%. Component diagnostics cannot establish an end-to-end improvement.

### Native editor delivery and token evidence

Five authorized Codex card edits on the final reader, following the V7 source-write to primary-receipt boundary. First preflight stopped on CRLF differences in two fixture scripts. Retained those logs, removed trust, restored the pinned LF bytes and verified their original hashes before retrying. No edit or model turn in that failed setup. Three project hooks verified, watcher inactive. Eight card views, 64 checks, matched reference bytes. All five edits changed only the scoped third field from 16 to 14 px. Each produced one automatic verified correction, 16 initial differences, 64 final matches, one primary receipt and agreeing lookup/dashboard metrics. All 137 pins checked per edit. Verification-only mode restored afterward. All four temporary trust entries removed, zero active project hooks. Seven failed pre-edit tool events (six command events, one MCP event), no timing exclusions. All 88 Chromium sessions completed all five phases with no missing responses or timeouts, median shutdown 137 ms (106–405).

| Native ms, n=5 | Median | Range |
|---|---:|---:|
| Source to receipt | 22567.931 | 22032.543–26335.434 |
| Original review | 9141 | 8234–9328 |
| Patch | 377.728 | 366.717–387.092 |
| Recheck | 8296.241 | 8222.094–8516.951 |
| Internal | 17766 | 16718–18125 |
| Stop | 19616 | 18184–20495 |
| Whole turn | 42034.950 | 40881.630–55286.310 |

Delivery samples 26335.434, 23074.006, 22032.543, 22340.779 and 22567.931 ms. All missed 20 seconds. Timings overlap. No delivery credit for the shorter internal time. The client recorded 654708 total tokens, including 562944 cached inputs, across these editing turns. These are not equivalent fresh/repeat comparisons.

Codex CLI 0.177.4 local debug previews used the retained measurement request. Initial sandbox preview failed. The prepared local environment showed 70462 input characters by default, 62848 with compressed skill paths, also 62848 when adding compact filesystem context and 59741 when additionally omitting namespace descriptions. An older catalog checker expected two Web Style System entries. Checking the exact installed path instead found one installed entry in both variants but 309 versus 408 total skills and one versus two Web Style System entries. All original entries survived, but equality failed. Structured tools alone did not establish equivalence. Stopped before any of the ten conditional metered starts. No saved client optimization or new 60% claim.

## Windows lookup investigation from f8f5f48 · December 14, 2026

The 25.18% and 38.14% results were separate matched runs. Their V4 medians differed by 2.737 ms, while the V8 median moved by 33.403 ms. Comparing the same receipt depths in milliseconds:

| Receipts | Earlier V8 | Journal candidate | Final fingerprint candidate |
|---:|---:|---:|---:|
| 5 | 328.052 | 295.217 | 310.695 |
| 10 | 359.234 | 348.922 | 353.284 |
| 15 | 363.982 | 392.637 | 363.348 |
| 20 | 356.926 | 443.553 | 445.789 |
| 25 | 401.886 | 430.447 | 455.312 |

At 20 receipts, even the V8-disabled arm rose from 356.140 to 430.777 ms across the first two series. In the final independent series, without another trial running, V7 with usability disabled still took 442.150 ms at 25 receipts. Historical work shared by multiple versions matters. The journal change alone does not explain the swing. No single filesystem or host cause established.

### Controlled diagnostics

Fresh Python processes on retained 25-receipt projects. Timed current_result only. All pairs compared the complete returned object digest except generated time, governance time and K10 duration. Rechecked inventories, timestamps and file hashes after each call. Twelve samples per arm, no timeouts or mismatched results. Median ms (range):

- Three-way rotation on the earlier project: serial usability 312.963 (309.550–316.417), batched usability 304.173 (301.571–308.432), serial usability with parallel verifier hashing 305.304 (303.690–331.739).
- With batched usability, alternating sequential versus parallel verifier hashing: 304.172 (302.265–330.933) versus 298.815 (295.073–330.457) on the earlier project and 305.267 (301.142–325.078) versus 297.779 (295.546–300.313) on the journal project.

After the full suite ended, repeated the comparison against the corrected candidate on its own 25-receipt project. Substituted only the original f8f5f48 fingerprint function in memory for the control, with both arms hashing the same installed files. Twelve alternating pairs gave 305.947 ms (304.335–310.006) for the control and 301.603 (298.714–303.311) for the final reader. All 24 normalized results and inventories matched with no timeouts. No startup credit.

This supports retaining bounded reads. No cross-call caching, reduced scope or startup credit. The verifier hashes all eligible files each time. The independent native trial used the first implementation before the shared helper moved to verify_state to avoid importing potentially broken metrics code.

### Five matched cycles on the corrected implementation

Original seven arms and alternating order, watcher disabled, three-session maximum, no concurrent diagnostic or editor trial. All 263 records passed matching and outcome checks. All 449 sessions returned every required response, zero timeouts. Shutdown median 126 ms (92–242). Private v8F8Bench events SHA-256 112ebe4d77723da949a322ddbf68f6f638778d3be444e6ece7b5058dc9fb0a12.

| Fresh process, n=5 | Median ms | Range ms |
|---|---:|---:|
| V4 lookup | 285.559 | 282.292–295.158 |
| V6 lookup | 336.301 | 260.879–405.792 |
| V7 disabled lookup | 345.126 | 289.553–442.150 |
| V7 enabled lookup | 396.259 | 328.315–497.671 |
| V8 disabled lookup | 352.910 | 299.043–430.008 |
| V8 enabled lookup | 363.348 | 310.695–455.312 |
| V8 full | 3405.456 | 3333.660–3590.949 |
| V8 guide | 176.671 | 168.369–190.507 |
| V8 isolated copy | 2500.618 | 2490.374–2754.880 |
| V8 shared edit | 3523.819 | 3306.242–3880.277 |
| V8 repeated adjustment | 3415.418 | 3177.638–3624.790 |
| V8 restoration | 3650.852 | 3506.594–3732.380 |
| V8 unchanged pass | 555.885 | 437.848–621.384 |
| A7 repair | 6348.914 | 6132.268–6622.026 |
| A7 lookup | 388.470 | 325.868–427.409 |

All five V8 lookups passed 500 ms. Median overhead was 27.24%, missing the 328.393 ms ceiling by 34.955 ms. This is below 38.14% but above 25.18%. Do not attribute the whole change to the optimization.

### Browser transport, native cards and context equivalence

Under the same two synthetic hashing threads, one dedicated local driver, three concurrent routes and 90 ms fixture delay, alternated default and pipe transport in balanced blocks. Ten batches each. Default median 2201.875 ms (2087.704–2297.097), pipe 2161.258 (2108.723–2272.091). All 60 screenshot hashes matched and each route was requested exactly once per batch. No missing driver responses or timeouts. Overlapping ranges and small benefit did not support a transport change.

Native Codex trial in wss-v8-f8. Original cards16 source and reference hashes, three exact project-specific hooks, no watcher. Five ordinary edits, five automatic verified corrections and five primary receipts. Each had 16 differences before repair and 64 matching checks after. Five failed tool events retained, one per edit. No discarded timing samples. The 88 driver sessions each completed all five stages, no missing responses or timeouts. At cleanup only the policy pin changed across 137 files, consistent with returning to verification-only mode. Removed the folder and three hook trust entries. The client reported zero active project hooks.

| Five native edits | Median ms | Range ms |
|---|---:|---:|
| Source write to receipt | 21870.172 | 21207.769–27694.115 |
| Internal | 17250 | 17000–23109 |
| Initial review | 8656 | 8578–13265 |
| Patch | 365.598 | 333.029–406.288 |
| Recheck | 8321.861 | 8088.765–9496.857 |
| Stop | 19167 | 18960–25103 |

Delivery samples were 27694.115, 22983.361, 21254.850, 21207.769 and 21870.172 ms. Every sample exceeded the 20-second target. The median was 698 ms below the prior trial, with no causal claim. Internal timings overlap. Even removing patch time entirely would not close the gap. This trial preceded the import failure fix. It does not certify the corrected revision in a native editor.

Client counters summed to 580907 tokens including 491264 cached inputs for five editing turns. These do not constitute equivalent-session evidence. Local previews for the original measurement request repeated the default 70462 characters. Compact filesystem context gave identical text. Skill path compression gave 62848 characters but expanded the visible catalog from 309 to 408 entries. Omitting namespace descriptions gave 67355 characters with the same structured tools but removed instructional text. No shorter variant passed the equality check. All ten conditional paired starts remain unused. No 60% credit.

## December 14, 2026 · bounded capture scheduling and strict Windows reads

After df7ec2a. A long review now queues one additional inspection when the page count exceeds twice the parallel browser limit. A separate pool enforces the same session limit. After quit, another view can start while an earlier inspection validates its images. Each view still has its own browser. Startup, viewport, quit and uncertain-capacity gates remain shared. Publication waits for ordered results. Short and serial reviews keep the existing scheduling.

Two balanced comparisons used eight pinned fictional card views and three session slots. Each series alternated in four-run blocks, six observations per arm. The second series reversed the order. These are isolated inspection times in milliseconds.

| Series | Original median (range) | Overlap median (range) |
|---|---:|---:|
| Original first | 6156 (5687–6406) | 5961 (5860–6250) |
| Candidate first | 6336 (6250–6468) | 6101.5 (5985–6328) |

All 24 inspections returned 64 matches each and identical rows within each series including image digests. A separate file audit rehashed all 1728 PNGs against their row digests. All 192 sessions completed initialization, viewport configuration, navigation, screenshot and quit. No missing responses. The modest median reduction reproduced in both orders with overlapping ranges.

### Native editor

The five authorized card edits tested the scheduling change alone. All 107 installed package files matched the final export after the path experiment was discarded. The original pinned fictional workload ran with the watcher off and three reviewed project hooks. Five primary receipts, each with 16 initial differences and 64 matches after correction. Seven failed tool events retained. Driver counts were 88 starts, 88 screenshots and 88 quits. Temporary project and hook trust removed and zero active project hooks confirmed.

| Edit | Write to receipt (ms) | Internal (ms) | Stop hook (ms) |
|---|---:|---:|---:|
| 1 | 22495.181 | 16031 | 17499 |
| 2 | 21181.612 | 16875 | 18674 |
| 3 | 21727.498 | 17094 | 18951 |
| 4 | 21228.025 | 16734 | 19021 |
| 5 | 21594.648 | 16953 | 19172 |
| Median | 21594.648 | 16875 | 18951 |

Prior delivery median 21870.172 ms. All five missed 20000 ms. Stop duration includes work after receipt publication and cannot substitute for delivery. Across individual edits delivery minus internal time was 4306.612–6464.181 ms. Keep PostToolUse observation and Stop correction separate. Moving writes into observation could change an unfinished edit. The smaller delivery median alone does not establish causation. The five editing turns used 637375 tokens including 487552 cached inputs. They cannot establish matched token savings.

### Historical lookup

Each diagnostic used twelve alternating pairs on the retained V8on fixture. Compared normalized responses and checked file hashes and modification times after every read. These internal timings exclude process startup and cannot establish the relative budget.

* Concurrent usability and platform projections slowed the median from 334.222 to 341.190 ms. Discarded.
* Avoiding construction of a second identical Windows path after filesystem resolution reduced medians from 304.137 to 287.918 and from 302.909 to 286.307 ms. Discarded the broad variant because Python 3.12 performs an extra loop check for non-strict resolution.
* Restricted to strict reads, the two orders gave 304.887 to 298.191 and 304.605 to 295.861 ms. Rejected despite those savings. The existing forced resolution failure test intercepted Path.resolve and the prototype used os.path.realpath directly. It therefore returned a receipt when the test required withholding it. Restored the original validator in full. The unchanged failure test and a new swapped-directory regression passed. No actual filesystem escape observed.

### Rejected path prototype, seven-arm benchmark

These results belong only to the rejected prototype. The standard five cycles completed all 263 records. Inputs and conditions matched. The V8on process medians were 3547.594 ms for full review, 3467.268 ms for shared review and 541.353 ms for unchanged reuse. The 85.154% reuse time reduction is distinct from token savings.

| Lookup ms | Cycle 1 | Cycle 2 | Cycle 3 | Cycle 4 | Cycle 5 | Median |
|---|---:|---:|---:|---:|---:|---:|
| V4 | 281.589 | 262.055 | 316.323 | 351.200 | 322.511 | 316.323 |
| V8on | 305.059 | 341.645 | 376.120 | 419.248 | 489.404 | 376.120 |

Relative overhead was 18.904%, down from 27.24%. The baseline median increased, and V8on itself was 12.772 ms slower than the previous 363.348 ms. No claim that the change caused the relative improvement. The median passes 500 ms but exceeds the relative ceiling of 363.771 ms by 12.349 ms. No samples excluded.

All 449 driver sessions completed all five phases. Startup median 771 ms, maximum 62755 ms. Quit median 135 ms, maximum 18695 ms. No missing driver responses. The long delays remain unexplained. Completion in this series cannot establish consistently fast startup or shutdown.

### Token equivalence

Rechecking the five retained matched pairs gave a median first input of 25752 tokens, 49.726% of fresh usage. With that input unchanged, even eliminating all subsequent tokens would save at most 50.274% on that workload. This bound does not generalize to other clients. New offline prompt previews with code mode tool search alone and with compact filesystem context each kept 70462 text characters, changed the functions tool surface and increased serialized tool characters from 29283 to 29967. Character counts are diagnostic only. Neither qualified. No conditional starts consumed. Independent 60% reduction remains unverified.

### Retained implementation · final matched measurement

After restoring the original validator, the first attempt stopped at V7on reference setup. Ten session starts, nine quit responses and a driver shutdown timeout. A separate attempt stopped at the A7 repair in cycle 3 after 159 successful records, a failed repair and an aborted arm. The driver returned 274 of 276 quit responses and timed out at shutdown. The verifier recorded cleanup timeouts and withheld credit. The four-page plan cannot trigger the new long-batch path with three workers. No confirmed cause for the missing responses. Checked for leftover processes before starting fresh. No samples combined across attempts.

The final unchanged seven-arm, five-cycle run completed 263 records, including all repairs. All 449 sessions completed all five phases. Startup median 818 ms (555–1984), quit 146 ms (100–3502). V8on process medians were 3639.439 ms full, 3705.401 ms shared and 569.979 ms unchanged reuse. Unchanged time reduction 84.130%. The completed run does not resolve the intermittent shutdown failures.

| Lookup ms | Cycle 1 | Cycle 2 | Cycle 3 | Cycle 4 | Cycle 5 | Median |
|---|---:|---:|---:|---:|---:|---:|
| V4 | 562.119 | 303.952 | 288.294 | 297.120 | 542.912 | 303.952 |
| V8on | 319.359 | 345.407 | 381.278 | 417.279 | 532.634 | 381.278 |

Overhead +25.440%, above the unchanged +15% budget (349.545 ms ceiling). Absolute median below 500 ms, last sample above. Prior result +27.24% at 363.348 ms. Both medians increased and the lookup code is unchanged. No lookup speedup claimed. All three inherited goals remain open.

## December 14, 2026 · repeated report images after 1143739

The card ledger has 64 separately named reference images with eight distinct digests. Simply sharing filenames in the existing image flowable increased the median from 1181 to 1314 ms. ReportLab was still processing decoded image buffers for repeated table cells. The retained version passes a validated local filename to the PDF canvas for drawing. Each input still undergoes strict path resolution and hash verification. Only matching digests share a filename within the current PDF. No cross-run cache. Separate ledger records, comparison pages and original artifacts remain intact.

Six observations per renderer per series after one warmup. Same ledger and files within each series, alternating balanced blocks. The second series reversed order and used a verified report.

| Report | Original median ms | Filename drawing median ms | Equivalent pages |
|---|---:|---:|---:|
| 16 adjustments | 988.705 | 659.435 | 83/83 |
| Verified | 852.015 | 541.620 | 75/75 |

The page comparison normalized image resource names to SHA-256 of decoded RGB streams, then compared drawing content in order. Repeated against the original renderer for all 11 native reports including baseline, 865/865 pages equal. This checks the drawing instructions and image content. No claim of byte-identical PDFs, independent page rasterization or human approval.

### Native cards with report change, first group

Pinned cards16, 137 baseline files, same fictional edit request, watcher inactive. Five starts and five verified receipts with 16 original differences and 64 corrected matches each. One failed tool event per turn. All 88 sessions completed five driver phases. Startup median 881.5 ms (609–1460), quit 369.5 (116–4317). Prior native driver medians 730.5 and 163.5 ms. Removed the scoped folder and three hook trust entries through the client. Zero active project hooks afterward.

| Edit | Source write to receipt ms | Internal ms |
|---|---:|---:|
| 1 | 24990.083 | 19312 |
| 2 | 38922.397 | 32703 |
| 3 | 27473.815 | 21765 |
| 4 | 23479.637 | 18735 |
| 5 | 25771.618 | 19469 |
| Median | 25771.618 | 19469 |

Previous 21594.648 ms delivery, 16875 internal. All five new deliveries missed 20000 ms. The isolated PDF savings did not translate into faster measured native delivery. Browser timings varied substantially. No causal attribution or end-to-end improvement claimed.

### Rejected experiments and token eligibility

* Eight alternating pairs each on the retained V8on history, fresh processes with normalized output and inventory checks. Overlapping optional imports with history increased diagnostic median from 586.395 to 934.239 ms. Using the caller for one worker slot increased it from 624.193 to 860.549 ms. Twelve further pairs with a JSON duplicate-key fast path and report-local repeated field-name checks gave 760.075 versus 826.904 ms. Host load varied. These are internal diagnostics, separate from the original matched benchmark. None retained.
* Direct viewport capture through the Chromium protocol gave 8562 versus 8187.5 ms for the standard driver method. Twelve eight-view batches matched all 64 checks and rows. Shared admission for start and quit failed in batch four after three successful batches. Three missing quit responses from 27 starts. The remaining five views were blocked for unknown capacity. No timeouts changed and neither prototype retained.
* Offline client previews kept the original measurement request. Skill catalog deltas increased text from 70462 to 70478 characters. Deferring environment context reduced text to 69123 but changed the tool surface. Deferring the time tool changed the tool surface without reducing text. Deferring image generation preserved text and tools without saving context. No shorter equivalent candidate, no conditional starts consumed. No token reduction inferred from characters, PDF size or timing.

### Seven-arm benchmark on retained change

Same pinned inputs, five cycles in alternating order, 263 successful records. All 449 driver sessions completed initialization, viewport configuration, navigation, screenshot and quit with no missing responses. Startup median 779 ms (518–1697), quit 133 ms (90–711). This series does not disprove intermittent failures under different load. V8on full review median 3698.086 ms, shared 3572.209 ms and unchanged reuse 574.759 ms. Unchanged time reduction 85.090%. No token credit.

| Lookup ms | Cycle 1 | Cycle 2 | Cycle 3 | Cycle 4 | Cycle 5 | Median |
|---|---:|---:|---:|---:|---:|---:|
| V4 | 298.941 | 318.369 | 308.375 | 300.747 | 304.092 | 304.092 |
| V8on | 307.089 | 353.894 | 412.141 | 442.729 | 568.486 | 412.141 |

Relative overhead +35.532% versus +25.44% previously. Last sample above 500 ms. Median below 500 ms but above 349.706 ms relative ceiling. No historical reader change retained. The measurements do not isolate a cause for the increase.

### Native replication after the matched benchmark

The lower quit median in the completed benchmark prompted a second independently scoped group on the same export with the identical pinned card workload, inactive watcher and three reviewed commands. Five verified receipts, 16 initial differences and 64 corrected matches each. Five failed tool events retained. All 88 sessions completed five driver phases. Startup median 878 ms, quit 351.5 ms (111–2386). Removed trust and confirmed zero active project hooks. The prior 865-page comparison covers the first group only.

| Edit | Source write to receipt ms | Internal ms |
|---|---:|---:|
| 1 | 28898.828 | 24421 |
| 2 | 21368.583 | 16968 |
| 3 | 28853.700 | 23563 |
| 4 | 26907.262 | 22219 |
| 5 | 33455.577 | 28390 |
| Median | 28853.700 | 23563 |

Neither five-edit group met the target. All ten authorized starts used. Descriptive median across ten deliveries 27190.539 ms. All three performance goals remain open.

## Diagnostic follow-up to e5dc383 · December 14, 2026

No new production optimization retained. These measurements do not replace the original acceptance runs.

### Separating history growth and feature cost

Three complete 263-record series, each with lookup after 5, 10, 15, 20 and 25 prior receipts. Values are process milliseconds. The final column subtracts the first V8on lookup from the last in that series.

| Retained series | V4 median | V7on median | V8off median | V8on median | V8on change |
|---|---:|---:|---:|---:|---:|
| v8F8Bench | 285.559 | 396.259 | 352.910 | 363.348 | +144.617 |
| v8DfIsolated | 303.952 | 411.200 | 372.769 | 381.278 | +213.275 |
| v8RpBench | 304.092 | 405.448 | 363.571 | 412.141 | +261.397 |

Over those same intervals V4 changed by −2.132, −19.207 and +5.151 ms. V8off grew by 130.965, 175.443 and 136.844 ms. In the last run even V8off exceeded the 349.706 ms ceiling. The pattern points to accumulated history work shared with earlier releases. History length also rises with elapsed benchmark time, so this cannot isolate host load or assign the entire difference to one feature.

Nine instrumented internal reads on the retained 25-receipt project had median 637.400 ms overall, 371.743 ms in records and 56.123 ms in usability projection. Its eight file hashes averaged 3.395 ms combined. Output and fixture inventories matched. A direct unbuffered journal and ledger read prototype reduced median internal lookup from 334.574 to 322.322 ms over 12 alternating pairs. Reversed order on a second history gave 390.375 to 397.008 ms over 16 pairs. After concurrent checks ended, two additional series on the first history gave 307.318 to 305.952 ms (12 pairs) and 314.139 to 309.715 ms (16 pairs). Gains were small relative to variability across histories. Rejected. No change to path resolution, hashing, ownership checks or metadata trust.

### Native delivery decomposition

Reconstructed three retained groups, five edits each. Bound 16 InitSession to Quit response intervals per edit to its observed Stop window. Count overlapping intervals once for elapsed browser activity. Subtract this union from delivery for the remainder. For the scheduling estimate, add one third of the sum of the individual session durations to that remainder. This assumes the same measured session durations, three concurrent slots, identical time outside the union, perfect packing and no phase barriers. The estimate is a counterfactual, not a measured delivery or a universal hardware limit. Columns are independent medians in milliseconds.

| Group | Delivery | Browser union | Remainder | Idealized scheduling |
|---|---:|---:|---:|---:|
| Earlier bounded scheduling | 21594.648 | 12590 | 8777.5 | 19239 |
| Report change, first group | 25771.618 | 15704 | 10067.62 | 23122 |
| Report change, second group | 28853.700 | 17991 | 9799.70 | 25858 |

In both report groups scheduling alone misses 20000 ms under these assumptions. A successful design must shorten individual browser lifetimes, cut work outside those intervals or both. These logs do not justify sharing browser state between captures, overlapping an edit with automatic correction or skipping the independent recheck.

### Token feasibility

The documented V7 medians of 46265 fresh and 46286 repeat permit 18506 tokens for repeat. A separate retained five-pair workload independently rechecked here gives 51788 and 51809 with a 20715 limit. Median first input alone was 25752 in that series. Both have a 21-token repeat increase. Equal fixed savings on both arms preserve that increase. Holding the latter fresh baseline constant requires removing at least 31094 repeat tokens. A viable client needs to avoid resending repeated context specifically on repeat while preserving instructions, accessible tools, the single verifier invocation, the model response and full token accounting. Cached input counts still count. This is a limit on the measured protocol, not proof against all future clients.

### Browser lifecycle experiments

Three simultaneous routes per batch, two synthetic hashing threads, 90 ms fixture delay, pinned screenshot digest and original navigation and cleanup checks. Compared per-command connections with a connection scoped to one independent session. In the first four batches 11/12 captures matched. The ordinary arm received a successful navigation acknowledgment followed by a blank startup URL. Only two of three routes reached the server. No screenshot counted for the missing destination and no request replayed.

Reversed-order series, ten batches per arm. All 60 screenshots matched, all expected route requests observed once and 60 quits confirmed. Reuse cut TCP opens from 360 to 30 but changed the median from 2328.583 to 2338.549 ms. Not retained. Separate single-navigation experiment required a document loader and frame ID from Chromium and rejected protocol errors and downloads. The original URL and rendering checks remained in place. All 60 screenshots and quits passed. Ten batches each, standard median 2364.817 ms (2162.288–3204.254), candidate 2353.959 (2134.817–3422.759). Overlapping ranges and zero failures on both sides do not demonstrate better reliability. Not retained.

The missing route before server receipt narrows one failure to browser or driver navigation rather than application rendering. It does not explain the older missing quits. A useful next comparison requires a separately approved matching browser and driver pair or an isolated second host with identical fixture inputs. Keep the original pair as control, retain failures and test startup, actual request arrival, screenshot and completed shutdown separately. No evidence that changing timeout lengths, skipping closes or sharing profiles would preserve the contract.

### Exact-byte incremental validation prototype

Compared a 256-entry process-local parser cache against the same uncached 25-receipt fixture. Every read still opened the source. Keys used the complete bytes. The diagnostic checked the normalized output digest, entire fixture file hashes and modification times and reparsed cache entries for equality. No production state, watcher or editor hook was involved.

The first design shared mutable decoded records. The guard caught a change to the usability history envelope after the first lookup. An independent replay also disagreed on the output. The reader derives a previous field in memory and rejects that field in stored input. Sharing the same object could therefore invalidate the next read. Normal uncached reads have no such problem. Copying on insert and on read preserved results for 139 entries (959337 raw bytes) but increased median internal time from 283.074 to 290.783 ms over 12 pairs.

Restricting reuse to the 25 report ledgers (550029 raw bytes) preserved results. Twelve balanced pairs per order measured 285.661 to 276.938 ms and 283.484 to 276.657 ms. This is a warm-process diagnostic. The standard lookup uses a fresh process and would have no warm cache. Even under warm conditions this gain is small beside the last 62.435 ms relative budget gap. No cache shipped.

The new same-metadata test also demonstrates why unchanged names, identity, size and mtime cannot certify historical artifacts. A useful next architecture would require an independently trusted change signal covering every write, rename, link and deletion, with a complete reread on any uncertainty, or a verified immutable evidence store. A root digest stored alongside mutable files alone cannot prove that the files still match. Neither alternative is established in this portable, read-only, watcher-independent workflow. No claim of general impossibility.

## V8 read-only startup and renderer timing after b952d18

The local projection reads the same full history and verifies the same files. It defers the usability calculator and review builder to their callers and UUID initialization to ID creation. The public review names remain accessible. No new persisted trust, metadata shortcut, browser reuse or watcher. All changes are local.

### Diagnostic boundaries

* The first candidate lost four V7 module attributes. Restored analyze, KINDS, build and CHOICES with deferred access. Restored the original hypothesis separator. The import guard now catches accidental calculator or UUID loading during the offline projection.
* Across 24 alternating pairs of fresh processes, timed module initialization fell from 200.600 to 183.081 ms, faster in 21 pairs. Excludes interpreter launch and history traversal. Other validation jobs were active. The earlier prototype measured 133.288 to 124.639 ms. Neither is the lookup acceptance test.
* An attempt to run scripts from a detached directory on a retained project exited 3. Excluded this invalid comparison and kept the integrity checks. Only installed project lookups qualify.
* During concurrent testing the pre-fix benchmark stopped at record 240 including the abort. Two connection resets were logged. The unchanged V7 enabled control failed cycle index 4 shared review at 30230.249 ms. Of 410 sessions, 409 completed all five phases. One timed out waiting for the renderer in ExecuteCDP at 26 s. All returned from Quit. No inference of causation or acceptance from this run.

### Native delivery sensitivity

Replayed 15 retained edit intervals. For each edit, retain the entire delivery interval outside browser activity. Partition 16 sessions into the original two nonoverlapping groups of eight. In each group take the greater of the longest adjusted lifetime and one third of summed adjusted lifetimes. Add both bounds to the remainder. Subtract the measured InitSession, Quit or both from each lifetime for these deliberately optimistic scenarios.

| Group of five | Original median ms | Free startup | Free shutdown | Both free |
|---|---:|---:|---:|---:|
| Earlier | 21594.648 | 15246.98 | 18093.31 | 14101.31 |
| First report group | 25771.618 | 18259.62 | 21232.28 | 16369.95 |
| Second report group | 28853.700 | 20674.70 | 22229.03 | 17046.03 |

Even eliminating either phase entirely misses 20 seconds for the second group under those assumptions. Preserve the independent browser boundaries. A useful next trial must measure both phases, renderer configuration and delivery under the same load. These are bounds under fixed remaining work, never new editor measurements. The combined measured ten-edit median remains 27191 ms.

### Offline context

Reused the original request and instruction block. Local preview baseline had 70462 text characters and 29283 serialized tool characters. Context management left both identical. Host skill reading grew tools to 30025. Adding pathless host skills cut text to 59545 but removed the installed path and exposed two skill identifiers with different tool definitions from control. No smaller equivalent candidate. Character counts cannot establish token savings. No account starts or project trust changes.


### Corrected export

Original seven arms, five cycles, three sessions, existing 151 pair, 263 records. All 449 driver sessions completed five phases. Median startup 771 ms, configuration 29, navigation 204, screenshot 369 and quit 130. This isolated success leaves concurrent reliability open.

| Lookup process ms | 1 | 2 | 3 | 4 | 5 | Median |
|---|---:|---:|---:|---:|---:|---:|
| V4 | 282.379 | 291.360 | 324.282 | 297.016 | 341.253 | 297.016 |
| V8 enabled | 299.854 | 345.892 | 371.949 | 419.971 | 480.116 | 371.949 |

Overhead +25.229% versus +35.532% previously. Missed 341.5684 ms ceiling by 30.381 ms. V8 full 3544.372, shared 3576.104, unchanged 569.595 ms medians. Do not attribute the entire ratio change to the imports.

Separate balanced comparison on the installed previous and current 25-receipt projects, 24 fresh process pairs. Python scripts differ only in usability, verify and verify_state after newline normalization. Each arm retained its own receipt identities, identical file hashes and mtimes across reads, three matches and stable output after ignoring generation times and K10 timing. Medians 585.410 to 578.140 ms, faster in 19 pairs. By order 583.737 to 568.754 and 589.457 to 578.730. Absolute timings include the diagnostic environment and differ from the official benchmark. Import tracing confirmed a verified lookup loaded usability without either calculator or uuid. Retain the startup change. Long histories still require full validation.

## Matched browser comparison after 0c8bd1f

Disposable Google Chrome for Testing and ChromeDriver 159.0.8154.59 win64 against the unchanged 151.0.7922.34 pair. Checked Google archive MD5 values, package notices and runtime versions. Windows reported both executables unsigned. SHA256 browser archive 111C3B64DDE36B711AF2B676D7A36ED224F7DE9CCE7F59690B272E5809B7716D and driver 77B58427ABF039BBFAEAD3A271E5F235A9D92B9BB02C10E0B8D52FB38D174B69. Removed the disposable packages. No installation, account or trust changes.

### Controlled run

Ten ABBA blocks, A = 151, dedicated driver per version, three fresh sessions per batch, two concurrent synthetic hash workers. Same guest context, three fictional routes serving one receipt fixture, 90 ms server delay, one navigation each. All 120 matched the pinned image digest and route counts. Independent review confirmed driver versions and timings. Session phases overlap and cannot be added to estimate delivery.

| Median ms | 151 | 159 |
|---|---:|---:|
| Batch | 2346.993 | 2654.565 |
| InitSession | 809 | 741.5 |
| ExecuteCDP | 15.5 | 41 |
| Navigate | 238 | 217.5 |
| Screenshot | 377 | 466 |
| Quit | 130.5 | 146 |

The 159 median batch was 13.10% slower. Its maximum was 3907.040 vs 2629.286 ms. Keep 151. This small synthetic comparison cannot establish general reliability or editor latency.

### Scheduling and pressure

Sharing the bounded viewport and shutdown lock on 151 measured 2393.049 to 2350.475 ms over 16 batches per arm. All 96 captures matched. No viewport and shutdown commands overlapped even under the control, so the difference does not establish a benefit. Sharing startup and viewport coordination instead yielded two incomplete trials. In batch indices 0 and 4 respectively, the unmodified control reported data:, after navigation. Both rejected the blank destination before capture. No scheduling change retained.

Reversed BAAB comparison under further load stopped early. The first 159 batch passed in 5656.377 ms. Both 151 batches (29115.712 and 30070.031 ms) and the next 159 batch (30467.499 ms) each rejected all three captures on cleanup timeout. Interrupted the next batch. Driver logs show 6/6 and 9/9 eventual Quit responses, maxima 60024 and 49477 ms respectively. Both logs reached six outstanding Quit commands across batch boundaries. Each diagnostic batch used independent capacity state. A new batch can therefore start while the prior driver is still draining. This is a harness limitation, not evidence that production ignores its capacity guard. Future trials should quarantine the affected driver across batches until every outstanding session is accounted for. Do not relax deadlines or count late responses. The data cannot identify the underlying host bottleneck.

### Historical validation

Tested assigning one disjoint validation lane to the calling thread while keeping the same total concurrency, ordered publication, full reads and joins. Initial attempts without the recorded browser environment failed the result guard. Restoring the recorded 151 binary and three-session configuration enabled two alternating 16-pair series on separate 25-receipt histories in opposite starting orders. Normalized result digests, three matches and complete fixture inventories including modification times stayed stable within each history. Internal median ms 331.755 to 332.423 and 337.764 to 341.418. Rejected. No new official lookup, editor or token measurements.

## Driver accounting and image identity after 4476ae0

### Guarded load

Use a single capacity event for the lifetime of a dedicated driver in a load trial. Pass it through every batch. Once startup or cleanup is uncertain, stop sending requests to that driver. Keep the original failure recorded. Reconcile outstanding sessions independently before retiring the driver. Do not use a fresh event to resume on the same uncertain driver. The experiment does not share state across native client processes.

With Chromium 151 and two synthetic CPU workers, 40 consecutive batches of three produced 120 matching image hashes and 120 exact route visits. Median batch 2345.222 ms. All sessions closed, peak three. Median startup 858 ms, viewport 26.5, navigation 173, screenshot 346.5 and shutdown 147. In a separate test the local wrapper withheld one real successful shutdown acknowledgement. The original capture failed and all three later requests sharing the event were refused before any new HTTP call. This tests the refusal path, not a real delayed driver.

Six ABBA blocks compared one startup frame with two consecutive visible frames at the requested viewport. Same single navigation and deadlines. All 72 captures and route counts matched. Batch medians 2229.441 vs 2310.283 ms. No demonstrated benefit. Keep the existing check. Neither clean run resolves the earlier blank URLs, viewport timeout or slow cleanup under different load.

### Offline lifecycle diagnostic

For a dedicated three-slot ChromeDriver INFO log, run from the repository in a shell supporting input redirection:

```sh
python -B tools/driver_lifecycle.py < driver.log
```

Use original complete logs locally. The tool counts from InitSession command to successful Quit response, including outstanding shutdowns when new batches start. Exit 1 flags more than three concurrent sessions, unresolved capacity, driver lifecycle errors or logged startup/shutdown durations at least 12/24 seconds. Exit 2 signals rejected input. Exit 0 indicates no such lifecycle flags in the supplied records. Driver timestamps cannot certify client deadlines or complete logs. Always check client errors, URLs, rendered hashes and receipt ownership independently. The two retained blank navigation trials correctly have no lifecycle flags despite rejected captures.

The reversed comparison logs each reached six simultaneous sessions. The auditor counted six slow quits for 151 and three for 159 even though all returned. These remain failures. A truncated response initially looked successful. Strict record suffix and newline checks now reject it.

### Historical image storage diagnostics

Counted opens inside private evidence during verified lookup on two retained 25-receipt projects. Each read had 516 opens across 432 distinct paths, including 305 files under runs. Both returned three matches with unchanged file hashes and modification times. Extra edit and result reads include intentional owner rechecks. Keep them.

Each history contained 220 separately named PNGs with 16 distinct digests, or 188 distinct run/digest pairs. Twenty alternating pairs per history compared just path resolution and hash checks, using disposable copies for shared objects. Times below are milliseconds within each separate series under variable host load. They exclude interpreter startup, full ownership validation, other assets, report readers and migration. Never subtract these values from the official benchmark.

| Diagnostic | First baseline | First candidate | Second baseline | Second candidate |
|---|---:|---:|---:|---:|
| Serial, shared across runs | 220.835 | 15.886 | 218.109 | 15.638 |
| Parallel, shared across runs | 143.169 | 16.886 | 158.397 | 26.984 |
| Parallel, shared only within run | 109.300 | 99.484 | 105.215 | 99.193 |

Separate 20-read prototype bound all 220 logical names to 16 objects using an in-memory pinned manifest digest, checked every object and reread the manifest after validation. Medians 10.579 and 10.910 ms. Both rejected same-size, restored-mtime mutations to the mapping and content, and a missing object. Clean reads recovered after restoration. This models a different storage contract. A process-local pin from fixture creation is unavailable to a subsequent cold lookup. Existing named artifacts remain independently mutable and must all be verified.

A future shared store needs immutable object identity bound to each receipt, safe atomic publication and retention across rollback, handling for concurrent removal, and verified portable export for independent report readers. Keep old ledgers on full verification. A manifest beside mutable originals cannot certify those originals. No change to the current evidence layout or lookup baseline.

### Matched context limit

Reconciled ten retained completed records against per-call counters. Fresh and repeat median first inputs were 25752 tokens each. Second inputs were 25990 and 26011. Both included 25728 cached tokens on call two and 46 total output tokens across the calls. Actual totals 51788 and 51809. Even hypothetically omitting the entire cached prefix only on repeat leaves 26081, exceeding 20715 by 5366. A viable equivalent client must also reduce initial context or carry it differently while preserving the same available tools, instructions, verification call and response. No discount applied and no conditional starts spent.

### Independent report bundle experiment after 2cb691e

A second design keeps all images within their own report. The disposable prototype concatenated the PNGs without compression, preserving even identical images under separate names. The initial in-memory length table measured 68.451 to 11.276 ms and 67.628 to 11.523 ms for image reads alone. A page-only inventory check then failed. Some V5 images appear in the artifact table rather than page images. The revised test required the union of artifact PNGs, page images, before images and comparison references to match the actual directory. Duplicate names had to agree on SHA256. Both histories matched exactly.

Revised layout used an eight-byte length before every member. Each reader validated the whole bundle and every logical member, checking lengths and trailing bytes. The separate-file control validated all 220 files against the same expected names and digests. Both used the existing parallel batch reader across 25 reports. Over 24 alternating pairs on each history, medians were 67.227 to 11.745 ms and 65.976 to 11.396 ms. Faster in all 48 pairs. Truncation, a trailing byte and a same-size restored-mtime mutation were rejected for each fixture, also when the test recomputed the outer digest. No changes to installed reports.

A separate reader rebuilt 50 disposable report directories including 440 PNGs. The original artifact validator rejected all 50 before image restoration, then accepted every report after extraction. Directory filename and byte digest inventories matched the originals. This was same-host Windows round-trip validation. A portable format would need explicit canonical name ordering independent of host path comparison, a versioned receipt binding the bundle and names, bounded reads, mixed-version support and compatible standalone exports. The prototype used expected identities in memory and does not establish that contract.

Keeping both extracted files and a bundle authoritative would still require reading both, because each existing named file is independently mutable. Replacing the files breaks existing direct readers. The experiment therefore remains outside runtime. No relative lookup credit. Local experiment records use packed447, bound447 and export447 prefixes.

## Versioned bundle integration after 311a0f4

Both runs used the original seven arms, five alternating cycles, fresh processes, three-session maximum and Chromium 151 with the watcher off. Same fictional input and outcome checks. Both returned 263 successful records with 449 complete five-phase sessions each. No retries, new native turns or model calls. The first build preceded exact directory inventory, shadow-file checks and deriving the permitted output list from the report. Keep its result separate.

| Build | V4 lookup median ms | V8 enabled ms | V8 disabled ms | Enabled overhead | Limit ms |
|---|---:|---:|---:|---:|---:|
| Initial | 299.760 | 321.957 | 364.700 | +7.40% | 344.724 |
| Corrected | 285.833 | 356.474 | 355.721 | +24.71% | 328.708 |

Corrected V4 samples 282.338, 285.833, 281.239, 303.181 and 292.325 ms. V8 samples 275.632, 342.102, 357.956, 356.474 and 394.752 ms. All under 500 ms. Relative budget missed by 27.766 ms. Previous +25.23%. Changes in controls, load and validation prevent attributing the difference between the runs to one check.

Corrected process medians in milliseconds were full 3603.564, copy 2833.198, shared 3713.954, unchanged passing 621.848, guidance 171.799. Unchanged passing reduction 83.28%. A7 local repair 6246.633 ms excludes editor delivery. Driver medians 771 startup, 33 viewport configuration, 209 navigation, 366 screenshot and 129 shutdown. No earlier sustained-load failures are erased.

Independent reconciliation on each build compared 25 receipts, their edit owners, archive and ledger hashes, 255 members and 280 exported artifacts against directory inventories, dashboard counts and paths. The 30 rows included five reuses and 15 eligible recorded edits. No warnings. Chromium loaded all 130 exported image elements on Findings at each of 1280 by 900, 390 by 844 and 320 by 710 without horizontal overflow. No visual redesign or owner acceptance inferred.

### Retention decision

A separate 24-pair comparison alternated the installed cold CLI on v8B95FinalBench and v8PackCRun with 25 receipts each. Verified three matches, stable normalized output per installation, unchanged file hashes and modification times. Previous median 485.992 ms, corrected 425.371 ms. By starting order 488.522 to 424.115 and 485.361 to 426.476 ms. Faster in all 24 pairs. Differences include installation and receipt identities. This supports retaining the new storage implementation and does not replace the V4 baseline.

Replacing stream positions with explicit remaining-byte arithmetic preserved integrity checks but moved internal medians 266.953 to 269.361 ms on the corrected history and 238.995 to 236.295 ms on the first build in 12 pairs each. Rejected. One instrumented corrected lookup spent 12.772 ms summed over 26 concurrent run-directory listings, not additive wall time. Keep shadow checks. Further gains must also address cold initialization or the remaining journal and receipt I/O, including required owner rereads. No metadata trust or migration.

### Remaining limits

The latest ten retained native delivery intervals have median 27190.538 ms. Scaling just the union of browser intervals to 60% while keeping each edit's remainder fixed still yields 20112.339 ms. Break-even requires about 40.635% less occupied browser time under that model. Removing delivery minus internal time alone would still leave 21992 ms. These are sensitivities only. The authorized card workload uses the individual-file plan. No reason to spend account starts to measure a platform-only writer on that workload.

Offline prompt previews retained the original request. Deferred tool world state and omitted skill descriptions produced identical text and tools (70462 and 29283 serialized characters). Per-environment context increased them to 70738 and 29519 and changed the tool definitions. No equivalent smaller workload. No token credit. A viable client still needs lower initial and repeated context without losing instructions, tools or the original two-call evidence. No account or trust changes.

## Deferred offline imports after 9337a9c

Moved browser-independent helpers into verify_state. Capture, layout, access and correction modules load when needed. No persistent validation cache. Every receipt and artifact still requires verification. A historical profile included 148.7 ms for records and 66.9 and 55.7 ms for two snapshots. Neither unchanged metadata nor a previous successful read proves current bytes or ownership. An incremental replacement would need a trusted immutable snapshot spanning the source tree, journal and exports plus independently validated changes. No such external dependency introduced.

Exploratory module initialization excluding interpreter startup and historical reads improved from 138.434 to 121.722 ms in 22/24 paired wins before the final shlex change. Final V8 lookup import trace confirmed verify_capture, correction_metrics, verify_layout, verify_access and list_controls absent. The offline regression test enforces the boundary.

Seven arms, five cycles, Chromium 151, three sessions, matched byte inputs and original conditions. All 263 operations completed, zero driver timeout responses. Process lookup samples in ms in cycle order.

| Arm | Samples | Median |
| --- | --- | --- |
| V4 | 315.414, 398.855, 387.694, 410.049, 393.980 | 393.980 |
| V8 off | 442.686, 314.032, 393.813, 465.594, 445.756 | 442.686 |
| V8 on | 363.911, 304.957, 316.234, 349.533, 553.289 | 349.533 |

Both V8 medians met 453.077 ms. V6 and V7 on missed this ceiling. V8 on -11.28% vs previous +24.71%. The V4 control rose from 285.833 ms. Do not attribute the full difference to code. V8 full, copy, shared and unchanged passing medians were 4336.032, 2903.277, 3961.978 and 649.793 ms. Last full, copy and shared took 32422.951, 14538.110 and 28154.325 ms. All 449 sessions completed initialization, configuration, navigation, screenshot and quit. Quit median 183 ms. Five quits took 20329, 20471, 20727, 21560 and 23064 ms. Need host scheduling, process-exit and driver traces at the stall to distinguish resource contention from browser teardown. Preserve deadlines and ownership until exit is confirmed.

Supplementary alternating fresh Python CLI pairs on the prior and current 25-receipt installations favored the new build 23/24. Medians 581.379 to 541.737 ms (-6.82%). Both ordering subsets favored the new installation. Each arm produced three matches, stable normalized output excluding timing and generation fields and unchanged file digests and timestamps. Separate histories can differ. Local evidence under v8Cold933Run, direct933.log, slots933.log, phases933.json and context933.log.

### Other targets and limits

* Chromium 151. Previously 61/64 batches saw the second and third requests arrive within 10 ms, including both failed batches. A disposable ABBA comparison kept three synthetic routes, two competing hash workers, the 250 ms admission bound, failure guard, existing deadlines and expected screenshot digest. Nominal 0/125/250 ms slots cut simultaneous arrivals within 10 ms from 19/20 to 0/20. Median second-to-third gap moved from zero to 125 ms. Batch median 2738.738 vs 2689.967 ms. Both groups passed all 60 sessions each from initialization through quit. No demonstrated reduction in failures. Keep production scheduling unchanged. Capture process and renderer state at the next actual failure before considering a cross-batch admission change.
* Native timing. Reanalyzed ten retained edits with 16 sessions each. Median 27190.539 ms from edit to receipt, 17603.5 ms with at least one driver session active and 9933.659 ms outside sessions. Medians are independent. Mixed phases overlap for a median 14236 ms. Removing only exclusive client gaps, ExecuteScript and GetUrl intervals mathematically leaves a median 26589.039 ms. This diagnostic cannot predict an actual speedup. Instrument hook dispatch and evidence publication separately and prove a safe reduction in repeated work across isolated renders before spending fresh starts.
* Offline Codex prompt inspection with defer_goal_tools, defer_async_user_messaging and model_catalog_lookup preserved 70462 text characters and 29283 serialized tool characters. Even repeated controls varied in one segment. No smaller equivalent configuration demonstrated. Previous first input 25752 already exceeds the entire 20715 budget against 51788 fresh tokens. Require a client supporting deferred tool schemas with equivalent tools, policies, workload and counters before five matched pairs. Ten native and ten conditional token starts remain. No new trust entries or account trials.

### Shutdown overlap audit

The five quits above 20 seconds in v8Cold933Run occurred in two clusters of two and three starting approximately 777 and 827 seconds after the first driver operation. Sorting all session command and response timestamps inside each long quit showed periods of 16.577 and 20.329 seconds without any logged boundary. No other session completed a navigation or screenshot wholly within a long quit. This does not establish that the host froze. The log cannot distinguish driver waits from unscheduled processes or delayed profile cleanup. See local overlap933.log. Next capture requires correlated Windows scheduling, disk wait and process exit events for the disposable driver and its Chromium children. Host-wide recording may include unrelated activity and needs separate approval. Do not abandon live sessions to free capacity.

### Windows sampling after f439b41

The named logman probe rejected the kernel session name. WPR CPU and DiskIO then failed with 0xc5585011 under the current Windows token. No policy changes. The fallback used NtQuerySystemInformation process snapshots with a 100 ms requested pause, retaining only the test driver and descendants. Correlation used the browser process ID from each successful session and the driver command timestamps. 1101 snapshots, maximum interval 275.03 ms. All 180 quits matched a browser sample in the window from 150 ms before the command through 500 ms after its response. Median last observation was 69.5 ms after the command. This is a sampled observation, not an exit timestamp. Live thread switch totals decrease as threads exit and were excluded. Process I/O counts do not measure disk waits.

Chromium 151.0.7922.34, one fresh driver, three concurrent fictional loopback pages per batch, two competing hash workers, existing gates and deadlines. All 60 consecutive batches passed all 180 digest, coverage and exact route checks. Batch minimum, median and maximum 2058.063, 2288.605 and 2607.841 ms. Each session completed initialization, configuration, navigation, screenshot and quit with zero logged errors or missing responses. Median/max ms respectively 833/1069, 25/149, 178.5/396, 343.5/580 and 128/191. Peak simultaneous quits one. No reproduction of the prior five slow quits. This shorter synthetic run did not reach the previous clusters at 777 and 827 seconds or exercise the entire mixed workload.

No scheduling change or reliability credit. A kernel trace of the mixed workload still needs a Windows session permitted to run CPU scheduling and disk I/O recording. Temporary process, driver, route and batch logs removed after analysis. Aggregate evidence only. No native or token starts used.

### Mixed workload with process sampling after 4c76d6e

Reused the same tested Python export and original seven-arm controls with external driver-tree sampling. Incomplete run v8PhasesTrace440. 155 event records including the failed V8 enabled repeat14 in zero-based cycle 2 and its arm abort. First two completed V4/V8 lookup pairs 279.295/286.896 and 279.272/288.785 ms. No five-cycle result. Keep the previous completed benchmark separately. No retries or replacement samples.

269 sessions initialized, configured, navigated and quit. 268 screenshots. Shutdown median 128 ms, maximum 779 ms, peak three concurrent quits. 3296 samples, maximum interval 596.75 ms, 269 browser PID matches. The failed shipments session initialized in 800 ms, configured in 43 ms and passed the pre-navigation script. Navigate returned after 292 ms. At 333 ms from the request GetUrl returned data:, and the verifier rejected the blank destination before screenshot. Quit completed in 171 ms. Browser process CPU time increased by about 172 ms between samples at navigation start and +327 ms. This excludes a fully idle browser process throughout that interval but cannot show whether the intended document committed. ChromeDriver returned no command error.

For the next diagnostic correlate local server receipt, frame and loader events with the exact failed request. Require a single navigation, exact final URL and all current checks. No evidence yet supports changing the readiness gate. Original shutdown clusters remain unexplained. Temporary Windows process samples, driver log and console log removed after analysis. Ordinary benchmark events and failure evidence retained.

## Driver and document correlation after 2962ba9

Local Chromium 151.0.7922.34 with three concurrent fictional pages. Diagnostic logging can perturb scheduling. These runs do not replace the original measurements. No runtime, acceptance, history, permissions or browser settings changed in the package.

* With two competing hash workers, 60 batches of three passed the exact digest and route checks. Matched 180/180 performance logs by document request ID, 200 response, requested URL, frame and loader. Excluded initial document events before the target request. Median ms from navigation command to server receipt 13.45, from document request to load 155.31, to driver acknowledgement 183. Server handling median 90.99 ms with 90 ms intentional delay. Arrival maximum 514.18 ms. Batch median 2325.307 ms. All 180 shutdowns returned, median 130.5 ms, maximum 237 ms.
* Mixed v8PhasesTrace442 used the same measured export, verbose driver events and server timing. 188 records including the failed V7 enabled restore in zero-based cycle three and arm abort. All 325 sessions reached screenshot. All 304 measured routes matched one server interval, requested URL, frame, loader, DOM and load sequence. The 21 setup sessions use a separate handler. No blank URL reproduced. Median ms from Page.navigate to server entry 12.12, frame commit 139 and load 206.5. Maximum entry 1166.2 ms. The previous blank navigation remains open. To distinguish an unissued request from a failed commit requires these events on a failing navigation.
* 323/325 quit acknowledgements. Median 144 ms among responses, maximum 12954 ms. Twelve completed quits exceeded one second including two without any overlapping quit. The two unacknowledged browser PIDs remained through the last sample 43.591 and 43.121 seconds after their commands. Sampled CPU increments about 16 and zero ms. The third browser in the cluster remained until at least 12934 ms and had a ready thread in 92/93 samples during its quit. With 4762 samples and maximum gap 407.93 ms, this identifies delays while the processes still existed. It cannot distinguish CPU starvation, system I/O or a browser wait. No owned browser or driver remained at recheck. The verifier correctly returned incomplete. No timeout extension, retry or early release.
* Mixed lookup samples V4 294.517, 358.414, 320.641 and V8 266.561, 613.083, 351.763, 343.872 ms. Incomplete, no acceptance score. Prior five-cycle result retained separately.
* Follow-up without synthetic workers measured 81.8% aggregate CPU over the sampling interval using Windows GetSystemTimes. All 48/48 additional visits matched frame, loader, HTTP and image checks. Maximum quit 199 ms, median 141.5. CPU use alone does not establish the cause. A definitive wait analysis needs a Windows host permitted to record kernel scheduling, disk and process-exit events during the same failing interval. No privilege changes. All temporary driver, process, CDP, server and console traces removed after analysis. Ordinary failure records retained.
* Local benchmark harness only. The 10-second driver termination wait raised before the disposable A7 policy reset. Restored verify mode directly with no authorized files or rules. The separate local measure_v8_cleanup.py copy puts restoration in an inner finally. Five isolated simulations covered normal exit, prior exit, termination error, wait timeout and wrong policy. Cleanup ran on each and errors remained visible. No full rerun of this harness variant. Use it for future local trials.
* Native median 27.191 s and 60% token target unchanged. No proven faster equivalent candidate for these starts. Ten native and ten conditional starts remain unused.

## Windows driver ownership after af6ce70

Chromium and ChromeDriver 151.0.7922.34, three sessions, original seven-arm workloads, unchanged controls, fresh processes and inactive watcher. The earlier tested export has the same skills as this checkpoint. Only the first run uses the original lifecycle with the corrected cleanup harness. The others are supplementary diagnostics. No run yielded five complete matched cycles. Keep the previous -11.28% result scoped to its original run.

| Local evidence | OK / failed / abort | Observations |
| --- | --- | --- |
| v8CleanAF6 | 35 / 1 / 1 | Corrected harness. V7 enabled restore failed in cycle zero. 73 starts and closes, 72 screenshots. ExecuteCDP error after 26014 ms. The renderer timeout does not appear in lifecycle-only counts. V4 lookup 267.545 ms. |
| v8OwnedBaf6 | 18 / 1 / 1 | Process census before each arm and workload. V6 repeat14 failed in cycle zero. 44 screenshots, 42 quit responses, two missing. Slowest acknowledged quit 17631 ms. Four processes still recorded at driver termination. Later no sampled browser PID or direct child matched. Full tree exit for this run is unproven. |
| v8RotateAF6 | 14 / 1 / 1 | A new driver job per arm. Nine jobs reached zero. 37 sessions closed. V6 full rejected the first Returns navigation when GetUrl reported data:, 270 ms after the navigation command. No screenshot credited for that destination. V4 lookup 277.040 ms. |

All three runs produced verification-only A7 policies after failure. No driver wait exceeded the ten-second termination wait in the corrected baseline. A real application failure exercised cleanup. The previous simultaneous termination timeout and policy restore combination remains simulated only. Initial observation harness generation had a syntax error before execution. A separate preflight v8OwnedAF6 rejected the initial two-process job before any sessions. Three clean launches identified Windows console hosting as the second member.

### What the process tree adds

In disposable Windows trials the launcher assigned only its newly started driver to a job before accepting work. No termination flags, priority changes or privilege changes. The later observer bound the initial driver PID and, when present, the Windows System32 console host PID before any sessions. A time-of-check snapshot cannot guarantee future ownership or prevent another client using an exposed driver. Use one exclusive launcher and hold the original process handles for a production supervisor.

* Three successful images still left an additional process at the immediate count. The first conservative gate stopped. Next, all 24 three-page stress batches had more than one job member after their final acknowledgement. Median time to driver alone 17.150 ms, maximum 32.955 ms. This measurement includes console helpers. No inference about live page count from process count.
* With exact initial membership, 24/24 probes while sessions were open refused new admission. All eight batches cleared, median 12.186 ms from batch return through the membership check. Zero processes at driver exit. Separate first-navigation tracing on 16 fresh jobs matched 48/48 expected digests, server visits, URLs, frame IDs and loader IDs. Median server arrival 16.54 ms after Page.navigate, maximum 651.72 ms. All jobs emptied. A clean series cannot erase the failed rotation.
* The isolated harness observed the job after driver exit before admitting another arm. Extra observation was outside verification and never converted an error to success. Driver rotation alone did not prevent a blank page. No change to shipped scheduling. Preserve failed receipts and refuse further admission on unknown cleanup. A supervisor should separately track protocol acknowledgement and OS process lifetime, retain the job through failure, quarantine the endpoint and require a new verified attempt after recovery. A process count alone cannot establish evidence validity.

Temporary driver, route, console and prompt logs removed after analysis. Ordinary events, automatic-disabled records and aggregate results retained. To isolate the long waits, the next discriminating evidence is a correlated scheduler, disk and process-exit trace on a Windows test host already allowed to collect those events. For navigation, capture a failing request with server and CDP frame evidence. Current failures demonstrate neither that old processes caused the blank page nor that new driver ownership fixes it.

### Native scheduling and context experiments

Retained ten card edits, two groups of five. For each edit verify all 16 command sequences and the two separate eight-session phases. Keep time outside the union of browser lifetimes fixed. Divide each phase's total lifetimes by three, optimistically assuming perfect occupancy. Subtract up to the three longest initialization costs in each eligible phase before dividing. This models free pre-initialization, without actually opening sessions before authorization or overlapping an edit.

| Group | Perfect packing ms | First three starts free | Three per phase free | Also remove entire patch interval |
| --- | ---: | ---: | ---: | ---: |
| Earlier report group | 23854.95 | 22587.95 | 21634.28 | 21211.36 |
| Later report group | 25857.70 | 24521.03 | 23434.37 | 22955.84 |

These are sensitivity estimates, not measurements of a new implementation. Even optimistic prewarming alone misses the target with the other costs held fixed. A faster design needs savings inside sessions and outside them. Profile the source-write to Stop interval, local preparation and evidence publication separately. Preserve the PostToolUse observation and Stop correction boundary, independent fresh captures and post-edit hashes. No native starts used. Retain 27191 ms.

Offline prompt previews on the unchanged fixture. The sandboxed preview failed before measurement. Local repeat matched 70462 text and 29283 serialized tool characters. code_mode_tool_search expanded tools to 29967. Combined environment, clock and image deferral yielded 69123 and 29353. Combining deferred tool world state, code-mode search and compact paths, filesystem and namespace descriptions yielded 59741 and 29967. Tool definitions changed. Character counts cannot verify token savings. The 25752-token recorded first input still exceeds the entire 20715 repeat allowance against 51788 fresh. Need an equivalent client that can defer context while preserving instructions, accessible tools, installed skill resolution, security and original per-call accounting. Keep ten matched starts conditional and ten native starts unused.

## Supervisor feasibility after cce8607

Experiments outside the package on Chromium 151, three sessions, no watcher, model calls or trust changes. See the [closure assessment](V8-CLOSURE-ASSESSMENT.md). No release or platform approval follows from these trials.

* First trial matched 18 captures and quit acknowledgements. Batch six failed the additional 500 ms ownership check after five clear batches. The job reached zero after shutdown. Follow-up with member diagnostics had 24/24 batches, 72 verified captures, 72 rejected concurrent admission attempts and three simulated interruptions that refused reentry. All three jobs emptied. The residual process type from the first trial remains unknown.
* Supplemental manual V8 and fictional correction workloads, v8DiagCC. V8 on 25 OK, A7 12 OK, one failed repair and one abort. 66 sessions reached screenshot and 64 acknowledged quit. Third A7 repair failed at 32749.705 ms. Both driver and host termination waits failed. Verified A7 restoration to verify mode with empty scope. No matching browser or direct child at recheck, full tree exit unproven. Lookup 257.624, 293.316 and 615.812 ms, no comparable V4 samples. Do not score this as a complete benchmark.
* Negative review found the prototype resettable after failed preflight or census error. The corrected prototype latches quarantine before inspection. Five isolated cases verified including both earlier failures. Original shutdown also released observation handles after a wait timeout. A revised check refused collection on a residual after eight successful batches. In a final separate series 12 batches, 36 exact captures and 36 overlapping admission refusals completed. Injected missing membership, failed query and lost acknowledgement each prevented reuse. Injected host wait timeout retained handles. One member was still counted on first post-failure inspection of each job. All three reached zero during later observation (0–15 ms). The failures remained recorded. This is diagnostic recovery, not a production fix or a retest of the mixed workload.
* Alternative native schedule. Matched independent source mtimes to hook times for the two retained groups of five. Subtracting all edit-to-Stop time from each measured delivery leaves medians 20795.41 and 24981.27 ms. Subtracting only the interval from first post-edit PostToolUse completion to Stop leaves 22224.62 and 26455.70 ms. These optimistic estimates assume all later costs stay fixed. Neither meets 20000 ms. Do not move correction to an earlier edit boundary.
* Offline review of local standard and experimental app-server schemas identified persisted history selection, capability roots, plugin disabling and dynamic tool deferral. None demonstrated equivalent access with lower measured input. Deferring the required verify_training declaration changes the original nondeferred setup. No token acceptance credit. Temporary schemas removed.

## Windows listener, process exit and navigation evidence after 7d7cde1

Supplemental diagnostics outside the package. Chromium and driver 151, isolated fictional pages, three sessions, no native turns, watcher or trust changes. The two mixed runs used V8 enabled and automatic correction only. Neither can score the original comparative workload. The original deadlines and fail-closed behavior remained in effect.

| Run | Measured outcomes | Disposition |
| --- | --- | --- |
| v8Diag7d | 19 OK, one failed full V8 review at 37050.86 ms, one arm abort. 39 screenshots, 37 quit responses. Two automatic repairs completed. | Failed. The original disposable 9515 lease remains quarantined. No direct PID matches at recheck. Job emptiness unproven. |
| v8Diag7m | 63 OK events, 109 screenshots, 109 quit acknowledgements, median quit 137 ms, maximum 637 ms. All five repair cases completed. | Failed at host exit with one job member still present. Reached zero during separate post-failure observation. No acceptance credit for teardown. |

Both A7 policies returned to verification only with empty authorization lists. Each arm checked the pinned driver's IPv4 loopback listener, rejected the launcher PID as a substitute and challenged a separate client to acquire an exclusive local file. Six admission checks in the first run and twelve in the second. An exclusive file coordinates cooperating launchers only. Neither it nor a listener snapshot authenticates each subsequent command. This remains a Windows-only prototype.

The second run used a fresh endpoint. Its internal sampling thread failed because the job membership helper was missing from its imports. The independent sampler attached later using the exact local driver and descendants. 1184 partial samples, 515 ms maximum gap, mean host CPU 62.46%, 91 observed browser quits. The 637 ms quit overlapped 99.38% aggregate CPU and four samples. No conclusion about CPU load during the first run's missing responses. V8 lookup samples 299.658, 392.765, 403.943, 370.106 and 348.437 ms. Median 370.106 ms. Independently rechecked 25 receipts, 255 bundled members and 280 exported files.

### Short-lived console host versus stalled browser

A shared ten-second termination budget covered launcher exit, the remaining original pinned handles and a final exact zero-member job census. No browser wait or verification deadline changed. Across two initial jobs, ten verbose jobs and sixteen network-instrumented jobs the sole immediate residual was the original Windows console host in all 28. This included six idle jobs. All 28 emptied. This identifies an exit ordering issue. It cannot explain earlier browser processes still alive after 43 seconds. The identity of the single member at v8Diag7m exit was not recorded.

### Blank navigation diagnosis

* First fresh rendered batch rejected Shipments at the blank startup URL. Two screenshots for three acknowledged navigations. All three quit responses arrived.
* Verbose series of five rendered batches plus five idle jobs. Fifteen acknowledged navigations and fourteen matching server requests and screenshots. On Returns, Chromium started a different-document navigation. Page.navigate returned net::ERR_ABORTED about 54 ms after the CDP command. The frame stopped loading without committing the target. ChromeDriver returned a successful Navigate and then the original data:, URL. The loopback handler saw no Returns request. No retry and no screenshot for the failed page. This is a pre-commit cancellation masked by the driver acknowledgement. The initiating cause is unknown.
* Separate Network.enable diagnostic, sixteen fresh jobs. All 48 target visits, screenshots and quit responses matched. Fourteen startup data:, frame starts preceded target starts by 228–528 ms. No abort recurred. The extra command perturbs timing and does not establish a fix. Keep the exact URL and evidence checks. Waiting longer after the observed abort cannot supply a missing request.

### Performance limits

Recomputed from the two complete five-pair token datasets. Fresh and repeat medians remained 51788/51809 and 46265/46286. Removing the same fixed prefix in both calls on both sides leaves the 21-token gap. Relative to the unchanged fresh median, a repeat-only reduction split evenly across the two calls would have to save at least 15547 or 13890 tokens per call respectively. The partial one-pair dataset was excluded from these five-pair calculations. No equivalent smaller operation was established.

Using ten retained native edits, reduce the measured union of browser-active intervals uniformly in one percentage point steps, holding every outside cost fixed. The first below-20-second median occurs at 37% and 47% reductions in the earlier and later groups. Even granting free time between the first post-edit PostToolUse completion and Stop, the required reductions are 15% and 34%. This is a sensitivity calculation. No early correction, speculative reuse, additional model calls or measured native improvement.

## Locked workstation closure review after 24757cf

The Returns failure is a real cancellation. The frame stopped with net::ERR_ABORTED before any matching request reached the server. The driver acknowledged navigation while the destination remained blank. Server delay cannot explain a missing request by itself. Acknowledgement alone cannot establish a committed document. The verifier rejected the destination. The later instrumented successes do not identify who cancelled navigation.

The new response checks address a separate reproducible protocol defect. Three fresh Windows jobs on a separate endpoint ran nine concurrent captures in groups of three with Chromium 151. All nine returned the required digest and exact route pairs. Three peaks of three, no outstanding sessions, slow starts, slow quits or driver errors. All pinned processes including the console helper exited and each job reached zero within its existing deadline. Temporary diagnostic logs removed. No new proof of sustained reliability or safe replacement of the quarantined endpoint. The supervisor remains experimental.

Retain the last complete matched lookup result of −11.28% and the native median of 27.191 s. Comparison time of 455.152 ms in the audit is a different workload. No change to the baseline, clock boundaries, trial budgets or verification scheduling. Existing sensitivity and first-input evidence above do not justify spending native starts on the same path or matched starts on a non-equivalent client. See [carry-forward register](V8-CLOSURE-ASSESSMENT.md).
