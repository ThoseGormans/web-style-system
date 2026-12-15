# V9 local portfolio scale check

Run `python -B tests/portfolio_scale.py` from the repository root with the approved Python environment. Save JSON lines outside the repository. Read every failure row alongside the final medians. Reject any group with missing samples.

The harness creates 10 and 50 isolated registrations by repeating the three fictional templates, then removes the temporary trees. These are newly registered projects without review history. Their snapshots contain 0 primary receipts and all identities must appear exactly once as never verified. Measured summary sizes were 9,894 and 47,647 bytes. Initial setup lacked a parent directory. That invocation stopped before timing. The corrected run in local evidence/v9/scale2.log completed 60 samples without errors or timeouts.

Each size and action uses five pairs alternating cold-first and warm-first. Cold includes a new interpreter process, CLI startup, action, JSON output, exit and stdout collection. Warm calls the same implementation in a loaded interpreter and serializes its result in memory. OS file caches were uncontrolled. Timing uses a monotonic clock and excludes independent output assertions. Dashboard timing includes atomic HTML publication. Validation reads current checkout bindings and discovers absent receipts. The fixture cannot measure validation cost for long histories or rendered evidence. Neither lookup nor dashboard generation triggers fresh page verification. No model, native client, watcher, browser or network is required.

## Development run

Windows 11, Python 3.12.14, 12 logical CPUs, ordinary user, concurrent development possible. Each cell gives median and range in milliseconds.

| Applications | Action | Cold | Warm |
| --- | --- | --- | --- |
| 10 | Snapshot | 268.981 (253.035–277.833) | 7.676 (6.414–9.088) |
| 50 | Snapshot | 272.764 (247.803–285.881) | 16.188 (15.722–19.747) |
| 10 | Dashboard | 395.714 (284.163–441.788) | 24.903 (16.559–52.069) |
| 50 | Dashboard | 393.601 (340.835–418.897) | 57.740 (52.655–62.794) |
| 10 | Validate | 457.219 (434.072–575.597) | 134.559 (117.094–162.263) |
| 50 | Validate | 1551.845 (1511.398–1650.219) | 1261.114 (1211.198–1267.280) |

Snapshot medians meet the respective 1,000 and 3,000 ms thresholds for this workload. No V8 portfolio command exists. Keep the matched V8/V9 single-project comparison, fresh evidence validation, edits, adoption and recovery measurements separate.

## V9 final reporting and recovery exercise

Windows 11, Python 3.12.14, 12 logical CPUs. Each action and size had five alternating pairs. In the recovery arm only, truncate the disposable derived summary outside the timer, run refresh, then verify a new snapshot matches every registration. This tests recovery of the display cache. Project journal recovery is tested separately. The 10 and 50 app snapshots were 11,172 and 51,885 bytes. All 80 samples succeeded. The two cold lookup medians meet their 1,000 and 3,000 ms targets. Use the recorded range when comparing the small difference between those medians.

| Action | Apps | Start | Median ms | Range ms |
| --- | ---: | --- | ---: | ---: |
| lookup | 10 | cold | 256.413 | 232.563–301.688 |
| lookup | 10 | warm | 9.536 | 6.864–13.556 |
| lookup | 50 | cold | 250.706 | 241.496–260.728 |
| lookup | 50 | warm | 18.453 | 17.197–28.110 |
| dashboard | 10 | cold | 278.091 | 263.313–281.368 |
| dashboard | 10 | warm | 26.065 | 22.867–28.860 |
| dashboard | 50 | cold | 315.488 | 295.062–329.728 |
| dashboard | 50 | warm | 52.066 | 43.846–65.145 |
| validate | 10 | cold | 433.022 | 376.679–489.471 |
| validate | 10 | warm | 150.622 | 145.428–160.633 |
| validate | 50 | cold | 1640.503 | 1494.248–1742.623 |
| validate | 50 | warm | 1304.361 | 1253.507–1587.670 |
| refresh | 10 | cold | 406.795 | 394.450–470.294 |
| refresh | 10 | warm | 159.172 | 146.240–170.940 |
| refresh | 50 | cold | 1545.925 | 1530.240–1617.057 |
| refresh | 50 | warm | 1300.967 | 1245.701–1366.260 |

## Matched single-application benchmark

Run [benchmark_portfolio.py](../tools/benchmark_portfolio.py) with a new private output directory and a dedicated isolated driver. Verify lifecycle events separately. The control is the actual local V8 closure, with the same fictional Harbor site, reference hashes, interpreter and Chromium 151.0.7922.34. Each successive pair alternates the V8 and V9 order. Six pairs, one registration, three concurrent browser sessions at most, three to thirteen primary receipts. The single edit changes only Orders. The shared CSS edit uses the approved automatic correction. The test invokes simulated hook events, checks source hashes and receipt identities, then compares V8 local-result.py with V9 portfolio.py open. Cold includes process launch, warm uses an already loaded interpreter. Keep the independent V4 comparison and V8 evidence in [V8 performance](V8-PERFORMANCE.md).

Each numbered batch has its own local events and summary under evidence/paired9_N. All four batches completed with no timed workload errors or timeouts. Each closed 96 driver sessions. Initial development runs used a private runner, then the portable harness ran twice with competing test loads paused. Large swings during regression are a repeatability risk. The fourth batch measured the last delivery-reporting changes. A later status-only refinement for missing V8 task cells received a separate fixed-history check.

| Batch | Workload | V8 median (range), ms | V9 median (range), ms | Change |
| --- | --- | ---: | ---: | ---: |
| 1 | single | 2232.774 (2079.692–2759.063) | 2300.472 (2134.222–2635.860) | +3.032% |
| 1 | shared | 5957.713 (5718.325–6610.419) | 6122.947 (5856.579–6741.719) | +2.773% |
| 1 | cold | 369.789 (332.586–452.439) | 458.072 (359.329–523.568) | +23.874% |
| 1 | warm | 162.204 (116.566–234.326) | 169.694 (115.606–236.493) | +4.617% |
| 2 | single | 2535.508 (2206.249–2912.296) | 2693.435 (2167.345–6155.220) | +6.229% |
| 2 | shared | 7523.803 (6015.339–8829.515) | 9342.763 (6091.755–17145.531) | +24.176% |
| 2 | cold | 495.308 (345.983–880.773) | 604.636 (398.214–1024.007) | +22.073% |
| 2 | warm | 211.421 (116.554–292.201) | 267.841 (135.175–483.474) | +26.686% |
| 3 | single | 2241.266 (2201.817–2463.198) | 2266.628 (2150.066–2340.461) | +1.132% |
| 3 | shared | 6279.569 (6069.301–6789.998) | 6362.056 (5990.983–6664.775) | +1.314% |
| 3 | cold | 401.399 (330.061–428.038) | 422.732 (347.194–518.444) | +5.315% |
| 3 | warm | 172.338 (121.257–240.445) | 189.305 (146.198–248.322) | +9.845% |
| 4 | single | 2116.702 (2018.573–2218.292) | 2150.018 (2076.037–2247.041) | +1.574% |
| 4 | shared | 5712.462 (5567.028–6023.526) | 5603.285 (5464.987–6021.573) | -1.911% |
| 4 | cold | 348.780 (310.295–457.210) | 363.585 (325.868–432.602) | +4.245% |
| 4 | warm | 155.827 (107.830–242.463) | 165.025 (114.521–211.118) | +5.903% |

The first cold run and both second-run lookups missed 10%. Both subsequent isolated batches met the relative limit. Avoiding redundant startup work and checking identity before the final source comparison did not relax receipt validation. There is insufficient evidence to attribute the entire timing difference to code.

A supplemental six alternating cold pairs using the final 13-receipt trees after the platform label change measured 541.211 (535.664–567.688) and 566.506 (556.918–571.628) ms respectively, +4.674%. No receipt identity, file hash or modification time changed. Both absolute medians exceeded 500 ms in that fixed-history run. No absolute speed guarantee. These timings measure neither native turn latency nor token consumption.

Registration, local lookup and dashboard generation start no model. Actual account counters are unavailable. The prior 27.191 s editor median, unverified 60% equivalent-session token savings and Chromium cancellation and shutdown risks remain open. No interpretation of the above measurements changes native platform or speech status.
