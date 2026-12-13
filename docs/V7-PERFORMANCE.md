# V7 matched local performance

## Post-hardening lookup diagnostic · 82c22c4

The three full benchmark attempts in VALIDATION.md all stopped on blank Chromium navigation. No complete new series. The prior complete series below still describes its original export only.

Five forward/reverse pairs used the unchanged local-result.py command in fresh Python processes against the original V4 and V7on roots from v7bound03 after one completed cycle for both. History was fixed at five records per arm. This is a diagnostic and cannot replace the growing-history benchmark. No browser or model starts during lookup. Each check required the prior run ID, verified outcome and counts. V7 governance metrics and usability projection matched the prior record. Hashes and modification times of all 391 files were unchanged.

| Arm | Samples in order (ms) | Median | Range | At least 500 ms |
| --- | --- | ---: | --- | ---: |
| V4 | 545.565, 598.082, 571.927, 747.855, 638.554 | 598.082 | 545.565–747.855 | 5/5 |
| V7 enabled | 630.654, 677.671, 859.35, 776.046, 703.466 | 703.466 | 630.654–859.35 | 5/5 |

Overhead 17.62%, above the 15% ceiling (687.794 ms). The absolute 500 ms limit and 350 ms aim were missed. No speedup claim for the digest change. No inference about token savings.

Windows 11 build 26300, 12 logical processors, 16 GiB installed RAM, 3.12.14 Python, Node v26.14.0 and Chromium with matching ChromeDriver 151.0.7922.34. Three browser sessions allowed. Watcher off. Eight source files, 2,003 bytes. The model-free trial makes no claim about account cost or tokens.

The V4 archive is 1f3801c and V6 is 37aaae0. The disabled and enabled V7 arms used the same frozen development snapshot with package digest 95104b34a78f0fe6275416d73b7ff967c6f2b8a99d2b3e24fdb0c87be009f07e. The separate A7 arm exercised authorized fictional automatic repair. This predated the final question log. The timings do not establish the performance of later changes.

One fresh process per observation. Five cycles alternate forward and reverse order. First sample includes the first workload after setup. No forced OS cache flush. Values are milliseconds in trial order. The last column lists 1-based cycles at or over the routine limit. A dash means no applicable limit. The automatic repair boundary is local and excludes native client time.

| Arm | Workload | First | Later four | Median | Range | Overruns |
| --- | --- | ---: | --- | ---: | --- | --- |
| V4 | full | 2840.058 | 3079.88, 2927.42, 2804.164, 2934.138 | 2927.42 | 2804.164 to 3079.88 | none |
| V4 | copy | 2171.318 | 2310.001, 2205.712, 2380.822, 2424.437 | 2310.001 | 2171.318 to 2424.437 | none |
| V4 | shared | 2871.77 | 3118.895, 2910.61, 3074.642, 3281.969 | 3074.642 | 2871.77 to 3281.969 | none |
| V4 | repeat14 | 2914.427 | 2859.552, 2945.631, 3000.815, 2895.37 | 2914.427 | 2859.552 to 3000.815 | none |
| V4 | restore | 2992.786 | 3081.188, 3094.041, 2955.196, 3200.918 | 3081.188 | 2955.196 to 3200.918 | none |
| V4 | repeat16 | 491.39 | 534.825, 613.702, 614.556, 721.361 | 613.702 | 491.39 to 721.361 | none |
| V4 | lookup | 300.734 | 305.383, 330.015, 307.494, 327.97 | 307.494 | 300.734 to 330.015 | none |
| V6 | full | 2850.233 | 3173.757, 2711.657, 2880.702, 2927.463 | 2880.702 | 2711.657 to 3173.757 | none |
| V6 | guide | 181.176 | 191.739, 166.816, 185.768, 176.065 | 181.176 | 166.816 to 191.739 | none |
| V6 | copy | 2230.439 | 2322.987, 2306.904, 2320.013, 2421.687 | 2320.013 | 2230.439 to 2421.687 | none |
| V6 | shared | 2871.939 | 3201.644, 2922.947, 2907.268, 3212.581 | 2922.947 | 2871.939 to 3212.581 | none |
| V6 | repeat14 | 2887.486 | 2926.686, 3036.119, 3123.342, 3038.815 | 3036.119 | 2887.486 to 3123.342 | none |
| V6 | restore | 2960.985 | 3143.443, 3079.357, 3027.103, 3280.033 | 3079.357 | 2960.985 to 3280.033 | none |
| V6 | repeat16 | 431.952 | 498.619, 485.092, 536.122, 594.167 | 498.619 | 431.952 to 594.167 | none |
| V6 | lookup | 261.827 | 353.121, 335.975, 375.258, 385.989 | 353.121 | 261.827 to 385.989 | none |
| V7off | full | 2898.385 | 3190.396, 2986.957, 2917.832, 2925.724 | 2925.724 | 2898.385 to 3190.396 | none |
| V7off | guide | 159.746 | 174.827, 188.963, 163.146, 181.352 | 174.827 | 159.746 to 188.963 | none |
| V7off | copy | 2204.014 | 2233.807, 2214.295, 2384.469, 2286.866 | 2233.807 | 2204.014 to 2384.469 | none |
| V7off | shared | 2872.01 | 2999.087, 3039.785, 3106.065, 2954.502 | 2999.087 | 2872.01 to 3106.065 | none |
| V7off | repeat14 | 3085.478 | 3143.707, 3027.437, 3021.545, 3014.475 | 3027.437 | 3014.475 to 3143.707 | none |
| V7off | restore | 3453.762 | 3503.028, 3122.23, 2909.253, 3164.92 | 3164.92 | 2909.253 to 3503.028 | none |
| V7off | repeat16 | 486.94 | 522.258, 544.947, 584.103, 619.648 | 544.947 | 486.94 to 619.648 | none |
| V7off | lookup | 308.861 | 363.762, 364.334, 397.238, 427.059 | 364.334 | 308.861 to 427.059 | none |
| V7on | full | 3418.66 | 3024.848, 3201.884, 3200.632, 3456.124 | 3201.884 | 3024.848 to 3456.124 | none |
| V7on | guide | 169.229 | 176.874, 159.61, 170.146, 179.25 | 170.146 | 159.61 to 179.25 | none |
| V7on | copy | 2549.354 | 2499.941, 2580.958, 2755.721, 2878.387 | 2580.958 | 2499.941 to 2878.387 | none |
| V7on | shared | 3355.542 | 3288.67, 3340.305, 3505.269, 3621.069 | 3355.542 | 3288.67 to 3621.069 | none |
| V7on | repeat14 | 3733.642 | 3205.301, 3522.432, 3487.789, 3676.999 | 3522.432 | 3205.301 to 3733.642 | none |
| V7on | restore | 3189.387 | 3537.765, 3456.117, 3561.507, 3649.759 | 3537.765 | 3189.387 to 3649.759 | none |
| V7on | repeat16 | 472.509 | 571.734, 605.016, 641.923, 570.35 | 571.734 | 472.509 to 641.923 | none |
| V7on | lookup | 293.728 | 440.057, 440.589, 479.739, 420.387 | 440.057 | 293.728 to 479.739 | none |
| A7 | guide | 164.859 | 190.989, 166.292, 166.012, 162.821 | 166.012 | 162.821 to 190.989 | none |
| A7 | copy | 2419.882 | 2835.507, 2667.008, 2385.609, 2631.463 | 2631.463 | 2385.609 to 2835.507 | none |
| A7 | repair | 6050.698 | 6343.747, 6084.0, 6134.401, 6251.673 | 6134.401 | 6050.698 to 6343.747 | - |
| A7 | autoLookup | 407.423 | 373.423, 408.339, 459.865, 510.372 | 408.339 | 373.423 to 510.372 | 5 |

* V4 lookup history sizes [5, 10, 15, 20, 25]. Relative to matched V4 +0.00%. Passing review reduction 80.08%.
* V6 lookup history sizes [5, 10, 15, 20, 25]. Relative to matched V4 +14.84%. Passing review reduction 83.81%.
* V7off lookup history sizes [5, 10, 15, 20, 25]. Relative to matched V4 +18.48%. Passing review reduction 82.78%.
* V7on lookup history sizes [5, 10, 15, 20, 25]. Relative to matched V4 +43.11%. Passing review reduction 83.84%.

* Automatic repair detectionInternalMs median 2656.0 ms. Samples [2562.0, 2718.0, 2656.0, 2563.0, 2688.0].
* Automatic repair patchMs median 193.501 ms. Samples [198.776, 205.325, 181.747, 189.255, 193.501].
* Automatic repair recheckMs median 2327.1 ms. Samples [2315.423, 2520.604, 2289.236, 2377.818, 2327.1].
* Automatic repair browserWindowMs median 4809.0 ms. Samples [4741.0, 5092.0, 4769.0, 4809.0, 4824.0].
* Automatic repair editToExitMs median 6134.401 ms. Samples [6050.698, 6343.747, 6084.001, 6134.401, 6251.673].

The completed set contains 176 workloads and five setups. Driver observations recorded 0 timeout responses. The first separate attempt stopped on the fifth V4 workload after 27,308.83 ms. Shipments browser configuration timed out and cleanup also reported a problem. Two checks matched, one was Unverified. This is a failure in reliability totals and cannot supply a paired estimate. A loopback connection reset was logged separately in the repeat. Keep native timing and the historical 60% token goal open.

## Final export after profiling

Commit ea7e01e, same host and three-session limit. Skill digest c8122a47dec04e5f5f7ac3b01e8de7c1261dcea001e13088c272cd706b4d54fe. The 102 package files of the preceding working copy agree after LF normalization. The indexed export uses Git blob bytes. The completed final trial recorded 298 session starts, 298 screenshots and 298 session quits excluding reference creation.

One fresh process per observation. Five cycles alternate forward and reverse order. First sample includes the first workload after setup. No forced OS cache flush. Values are milliseconds in trial order. The last column lists 1-based cycles at or over the routine limit. A dash means no applicable limit. The automatic repair boundary is local and excludes native client time.

| Arm | Workload | First | Later four | Median | Range | Overruns |
| --- | --- | ---: | --- | ---: | --- | --- |
| V4 | full | 2868.62 | 2703.941, 2843.014, 3409.597, 2886.972 | 2868.62 | 2703.941 to 3409.597 | none |
| V4 | copy | 2086.995 | 2173.944, 2504.933, 2606.892, 2459.424 | 2459.424 | 2086.995 to 2606.892 | none |
| V4 | shared | 2992.434 | 2911.877, 2924.504, 3035.081, 3371.608 | 2992.434 | 2911.877 to 3371.608 | none |
| V4 | repeat14 | 3044.836 | 2860.896, 2946.634, 3103.996, 3315.368 | 3044.836 | 2860.896 to 3315.368 | none |
| V4 | restore | 2975.08 | 2965.361, 2816.334, 3439.517, 3317.679 | 2975.08 | 2816.334 to 3439.517 | none |
| V4 | repeat16 | 469.657 | 534.426, 640.208, 670.123, 768.034 | 640.208 | 469.657 to 768.034 | none |
| V4 | lookup | 309.206 | 299.135, 328.445, 279.356, 326.819 | 309.206 | 279.356 to 328.445 | none |
| V6 | full | 2998.295 | 2968.276, 3459.122, 3656.199, 3721.756 | 3459.122 | 2968.276 to 3721.756 | none |
| V6 | guide | 202.322 | 161.021, 210.6, 227.984, 218.872 | 210.6 | 161.021 to 227.984 | none |
| V6 | copy | 2185.534 | 2341.189, 2397.129, 2950.286, 3165.194 | 2397.129 | 2185.534 to 3165.194 | none |
| V6 | shared | 2971.753 | 2828.202, 3039.575, 3567.112, 4113.818 | 3039.575 | 2828.202 to 4113.818 | none |
| V6 | repeat14 | 2965.11 | 2960.65, 2994.06, 4163.677, 3981.418 | 2994.06 | 2960.65 to 4163.677 | none |
| V6 | restore | 3099.88 | 3092.882, 2905.77, 4023.921, 4268.65 | 3099.88 | 2905.77 to 4268.65 | none |
| V6 | repeat16 | 441.888 | 534.468, 529.097, 708.903, 1188.569 | 534.468 | 441.888 to 1188.569 | 5 |
| V6 | lookup | 297.245 | 351.201, 320.835, 459.263, 818.521 | 351.201 | 297.245 to 818.521 | 5 |
| V7off | full | 2633.111 | 2878.25, 2875.765, 3074.54, 5098.64 | 2878.25 | 2633.111 to 5098.64 | none |
| V7off | guide | 174.308 | 160.233, 172.378, 188.334, 342.908 | 174.308 | 160.233 to 342.908 | none |
| V7off | copy | 2121.349 | 2149.494, 2257.569, 2548.264, 4363.932 | 2257.569 | 2121.349 to 4363.932 | none |
| V7off | shared | 2949.95 | 2989.412, 2870.64, 3645.49, 4859.69 | 2989.412 | 2870.64 to 4859.69 | none |
| V7off | repeat14 | 2976.187 | 3034.599, 3159.702, 3767.191, 5525.982 | 3159.702 | 2976.187 to 5525.982 | none |
| V7off | restore | 2940.572 | 2985.194, 3218.843, 4175.678, 4776.743 | 3218.843 | 2940.572 to 4776.743 | none |
| V7off | repeat16 | 490.973 | 499.602, 582.093, 749.083, 772.271 | 582.093 | 490.973 to 772.271 | none |
| V7off | lookup | 294.708 | 341.104, 333.484, 480.833, 509.626 | 341.104 | 294.708 to 509.626 | 5 |
| V7on | full | 3124.89 | 3198.261, 3243.039, 3297.42, 3614.281 | 3243.039 | 3124.89 to 3614.281 | none |
| V7on | guide | 170.273 | 166.244, 161.873, 179.371, 174.41 | 170.273 | 161.873 to 179.371 | none |
| V7on | copy | 2349.453 | 2547.983, 2587.217, 2906.1, 2743.501 | 2587.217 | 2349.453 to 2906.1 | none |
| V7on | shared | 3210.299 | 3276.93, 3345.706, 3526.936, 3369.471 | 3345.706 | 3210.299 to 3526.936 | none |
| V7on | repeat14 | 3285.464 | 3169.402, 3368.191, 3319.993, 3641.98 | 3319.993 | 3169.402 to 3641.98 | none |
| V7on | restore | 3268.036 | 3351.574, 3646.986, 3633.783, 3700.193 | 3633.783 | 3268.036 to 3700.193 | none |
| V7on | repeat16 | 498.533 | 494.7, 635.428, 647.617, 700.344 | 635.428 | 494.7 to 700.344 | none |
| V7on | lookup | 342.269 | 357.144, 422.391, 450.993, 539.109 | 422.391 | 342.269 to 539.109 | 5 |
| A7 | guide | 178.818 | 180.423, 180.546, 173.907, 160.184 | 178.818 | 160.184 to 180.546 | none |
| A7 | copy | 2479.794 | 2605.837, 2653.329, 2533.867, 2723.212 | 2605.837 | 2479.794 to 2723.212 | none |
| A7 | repair | 5833.096 | 5961.046, 5950.811, 6275.018, 6005.233 | 5961.046 | 5833.096 to 6275.018 | - |
| A7 | autoLookup | 397.857 | 401.005, 408.561, 476.677, 461.094 | 408.561 | 397.857 to 476.677 | none |

* V4 lookup history sizes [5, 10, 15, 20, 25]. Relative to matched V4 +0.00%. Passing review reduction 78.48%.
* V6 lookup history sizes [5, 10, 15, 20, 25]. Relative to matched V4 +13.58%. Passing review reduction 82.76%.
* V7off lookup history sizes [5, 10, 15, 20, 25]. Relative to matched V4 +10.32%. Passing review reduction 81.92%.
* V7on lookup history sizes [5, 10, 15, 20, 25]. Relative to matched V4 +36.61%. Passing review reduction 82.51%.

* Automatic repair detectionInternalMs median 2516.0 ms. Samples [2516.0, 2485.0, 2640.0, 2672.0, 2500.0].
* Automatic repair patchMs median 195.976 ms. Samples [202.337, 192.596, 191.489, 205.662, 195.976].
* Automatic repair recheckMs median 2283.109 ms. Samples [2169.929, 2389.101, 2154.853, 2335.477, 2283.109].
* Automatic repair browserWindowMs median 4648.0 ms. Samples [4544.0, 4669.0, 4648.0, 4887.0, 4636.0].
* Automatic repair editToExitMs median 5961.047 ms. Samples [5833.096, 5961.047, 5950.811, 6275.019, 6005.234].


All 176 workload observations and five setups succeeded. No driver timeout responses. The preceding optimized attempt stopped at V4 cycle four on the failing-style repeat. The driver returned its blank startup URL after navigation for Returns. Two checks were Adjust and one Unverified. The harness stopped after 142 successful records and one failed record, retaining the incomplete sample separately. This failure and the earlier configuration timeout preclude any universal Chromium reliability claim.

The V7 lookup median was 422.391 ms versus 309.206 ms for V4. The 15% ceiling is 355.587 ms. The enabled lookup missed this relative target and the 350 ms aim. The fifth enabled lookup also missed 500 ms. The earlier enabled median was 440.057 ms. Different control timings and contention prevent attributing the entire difference to code.

The historical 60% repeat-session target still requires direct account measurements. The smallest prior first input of 22,975 already exceeded the entire 18,506-token budget by 4,469. No new equivalent-session budget was spent. The local repair timings exclude the native editor. Neither zero model calls nor the unchanged-review speedup demonstrates token savings.

Separate synthetic dashboard scale check, five generations per history size under concurrent load, in ms. These replicate retained V2 receipt shapes and do not replace fresh browser trials or measure enabled V7 lookup.

* 10 edits. Median 296.19 ms. Samples [556.14, 223.02, 230.35, 296.19, 342.38]. Output 153188 bytes.
* 100 edits. Median 1126.17 ms. Samples [3373.34, 1343.16, 1126.17, 1051.5, 1007.27]. Output 473242 bytes.
* 1000 edits. Median 25561.29 ms. Samples [25561.29, 19077.18, 21362.54, 27319.13, 30981.25]. Output 3674623 bytes.
