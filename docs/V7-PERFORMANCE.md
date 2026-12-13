# V7 matched local performance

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
