# V10 controlled timing

## Method

Run `python -B tests/enterprise_scale.py PATH_TO_V9` from the repository. Use an isolated tracked export of 8c498411e9fc87edf938df2c4c99335809005271. No checkout switch or external service. Python 3.12.14 on Windows 11 build 26300. One operation at a time with two resident isolated workers. OS caches and other host activity uncontrolled.

Each cohort registers 1, 10 or 50 new V9 fictional applications in a private temporary store. V9 and V10 read the same project trees and same registry. There are zero existing primary receipts. V10 adds one fictional web TABLE-01 orders obligation per application, explicit independent review and one adoption per application. These deliberate gaps must never pass. This measures empty-history current validation, not the cost of rehashing captures. Prior V9 history trials remain separate.

Six matched V9/V10 pairs per action, size and mode, alternating first version every pair. Cold includes a new interpreter, CLI startup, operation and serialized output. Warm includes a resident module call and JSON serialization. Setup and output assertions are excluded. Lookup compares V9 validate with V10 lookup. Snapshot compares V9 lookup with V10 snapshot. Refresh publishes the derived summary. Dashboard measures publication, where V9 renders its saved snapshot but V10 also rebuilds and rechecks current evidence before publication. Do not read dashboard differences as isolated rendering overhead.

V9 has no equivalent scoped enterprise export. Six V10 export publications per size and mode use freshly reviewed fictional previews. The timer excludes the preview and includes scope revalidation, publication and archive validation. There is no V9 export speedup claim. Output inspection after timing checks the selected count and archive against the preview. No native edits or model usage were measured.

## Observations

Milliseconds, median [minimum, maximum]. Delta is 100 × (V10 median / V9 median − 1). Only snapshot and current lookup are evaluated against the additional 10% budget. A complete cohort has 108 timed operations including exports. Cold child timeout 120 seconds. Workers stop on validation error.

### 1 application

4 policy events, 2037 V9 snapshot bytes and 1536 V10 snapshot bytes.

| Operation | Mode | V9 | V10 | Delta |
| --- | --- | --- | --- | --- |
| snapshot | cold | 199.55 [181.02, 226.21] | 242.33 [216.99, 300.92] | 21.44% |
| snapshot | warm | 5.92 [4.39, 6.97] | 12.15 [11.12, 13.18] | 105.33% |
| lookup | cold | 187.78 [178.59, 242.50] | 260.59 [249.16, 324.55] | 38.78% |
| lookup | warm | 16.05 [13.33, 19.10] | 22.00 [19.73, 53.50] | 37.05% |
| refresh | cold | 252.72 [242.51, 264.79] | 343.62 [323.07, 348.56] | 35.97% |
| refresh | warm | 30.25 [28.73, 38.10] | 31.33 [29.13, 37.26] | 3.56% |
| dashboard | cold | 253.63 [198.95, 273.46] | 388.67 [345.09, 422.13] | 53.24% |
| dashboard | warm | 16.65 [13.51, 21.79] | 50.18 [39.73, 55.28] | 201.44% |
| export | cold | N/A | 389.85 [369.45, 420.90] | N/A |
| export | warm | N/A | 71.16 [51.45, 76.49] | N/A |

### 10 applications

13 policy events, 11172 V9 snapshot bytes and 12416 V10 snapshot bytes.

| Operation | Mode | V9 | V10 | Delta |
| --- | --- | --- | --- | --- |
| snapshot | cold | 229.19 [219.05, 240.53] | 283.47 [260.00, 299.07] | 23.69% |
| snapshot | warm | 6.38 [6.12, 10.61] | 10.98 [10.33, 16.10] | 72.07% |
| lookup | cold | 272.34 [264.15, 358.35] | 335.43 [326.19, 348.99] | 23.17% |
| lookup | warm | 136.69 [110.99, 142.78] | 116.85 [92.94, 151.33] | -14.51% |
| refresh | cold | 373.13 [332.60, 399.94] | 471.93 [461.12, 535.55] | 26.48% |
| refresh | warm | 134.03 [113.24, 157.87] | 143.82 [123.79, 156.57] | 7.30% |
| dashboard | cold | 237.25 [196.82, 241.48] | 550.98 [494.06, 604.46] | 132.23% |
| dashboard | warm | 18.38 [15.13, 22.82] | 208.14 [190.71, 242.28] | 1032.66% |
| export | cold | N/A | 527.45 [465.11, 605.12] | N/A |
| export | warm | N/A | 219.79 [211.39, 296.95] | N/A |

### 50 applications

53 policy events, 51885 V9 snapshot bytes and 60918 V10 snapshot bytes.

| Operation | Mode | V9 | V10 | Delta |
| --- | --- | --- | --- | --- |
| snapshot | cold | 236.04 [187.49, 250.87] | 305.13 [285.26, 328.23] | 29.27% |
| snapshot | warm | 15.91 [15.56, 18.26] | 22.31 [21.77, 23.41] | 40.22% |
| lookup | cold | 1221.05 [917.54, 1394.64] | 1081.42 [991.68, 1325.85] | -11.44% |
| lookup | warm | 1265.89 [1214.92, 1318.94] | 1322.91 [1218.70, 1382.08] | 4.50% |
| refresh | cold | 1682.94 [1529.89, 2064.17] | 1780.34 [1614.19, 2319.28] | 5.79% |
| refresh | warm | 2034.56 [1377.27, 2654.69] | 2138.52 [1562.47, 2485.20] | 5.11% |
| dashboard | cold | 661.27 [542.25, 1195.48] | 5990.38 [5379.44, 6832.73] | 805.89% |
| dashboard | warm | 92.56 [59.81, 146.13] | 4393.31 [3905.23, 5412.94] | 4646.31% |
| export | cold | N/A | 3100.67 [2918.91, 3784.46] | N/A |
| export | warm | N/A | 2414.16 [2272.10, 2581.39] | N/A |

## Interpretation

All 324 timed operations completed with no output assertion failures or timeouts. The raw series remains private. This development batch used the working V10 integration with e766e1b evaluator. Snapshot, lookup and refresh figures predate subsequent optimization and additional refresh confirmation. The host was shared with other development and checks. Cold calls load the current tree, warm workers retain their imported code. Treat these as development measurements rather than a frozen final build. Apparent improvements are not evidence of a lasting speedup.

Both absolute snapshot targets were met in this batch. The additional 10% median limit was missed for snapshot display in every cohort. Current lookup missed in both modes at one application and cold at ten. Only 50-app current validation met the relative target in both modes. Retain the limit and rerun matched trials after substantive changes. Additional history checks, policy evaluation and repeated publication checks add work. Investigate reducing redundant metadata reads without skipping ownership, expiry or evidence validation. No standalone V9 regression, production history timing or V8 acceptance credit is inferred here.

## Lookup-only follow-up

Append `--lookup-only` to the same command after reducing startup imports and eliminating the duplicate policy read. Fresh disposable cohorts, same six alternating pairs, 144 timed calls, no output assertion failures or timeouts. Snapshot bytes differ slightly across fixture generations. Timing alone does not isolate the contribution of each change.

### 1 application

4 policy events, 2037 V9 snapshot bytes and 1547 V10 snapshot bytes.

| Operation | Mode | V9 | V10 | Delta |
| --- | --- | --- | --- | --- |
| snapshot | cold | 232.49 [216.01, 295.67] | 238.70 [224.87, 261.09] | 2.67% |
| snapshot | warm | 6.03 [5.14, 7.01] | 9.36 [8.34, 9.94] | 55.19% |
| lookup | cold | 261.40 [231.82, 331.36] | 318.52 [301.19, 334.06] | 21.85% |
| lookup | warm | 18.65 [14.33, 21.61] | 23.55 [22.46, 64.67] | 26.29% |

### 10 applications

13 policy events, 11172 V9 snapshot bytes and 12431 V10 snapshot bytes.

| Operation | Mode | V9 | V10 | Delta |
| --- | --- | --- | --- | --- |
| snapshot | cold | 201.53 [180.28, 261.18] | 226.93 [182.77, 249.52] | 12.60% |
| snapshot | warm | 6.64 [5.95, 10.51] | 8.30 [8.13, 9.91] | 25.03% |
| lookup | cold | 344.44 [261.26, 382.56] | 389.57 [352.34, 494.67] | 13.10% |
| lookup | warm | 138.23 [101.33, 161.46] | 153.97 [132.78, 164.95] | 11.39% |

### 50 applications

53 policy events, 51885 V9 snapshot bytes and 60872 V10 snapshot bytes.

| Operation | Mode | V9 | V10 | Delta |
| --- | --- | --- | --- | --- |
| snapshot | cold | 192.56 [184.60, 213.30] | 218.51 [189.66, 257.24] | 13.48% |
| snapshot | warm | 16.41 [15.53, 17.05] | 18.58 [17.92, 20.02] | 13.24% |
| lookup | cold | 1651.48 [1160.65, 2033.94] | 1620.70 [1076.96, 1776.25] | -1.86% |
| lookup | warm | 1513.16 [1370.78, 1732.71] | 1526.80 [1364.07, 1696.28] | 0.90% |

The absolute 10- and 50-application snapshot budgets held. Both 50-application current validation comparisons and one-application cold snapshot met the relative limit. The remaining nine comparisons missed. Warm snapshot overhead fell in all three sizes but remains above 10%. No change to the original thresholds or inherited performance gates.

## Integrated report diagnostic

Six alternating cold process pairs on e800253 used three registered fictional apps and five primary receipts from Chromium 151. A separate archive first classified every history as stale, so that attempt could not be compared. The absolute installation paths differed, and 46 earlier script files differed only in checkout line endings. No bindings were rewritten. The subsequent diagnostic used the unchanged V9 portfolio.py validate entry point and enterprise.py lookup from the original installation. No previously tracked script changed relative to 8c49841. This diagnostic cannot replace the archived benchmark.

The same two current applications and one stale application were required in every call. V9 median 1359.715 ms (1209.720–2524.012), V10 median 1610.474 ms (1389.003–2208.981), +18.44%. No completed pair failed. All 198 file hashes and modification times were unchanged. The relative target remains open. On the earlier three-app in-memory evidence set, 12 independent evaluation-only calls took a median 0.508 ms (0.488–0.634). This excludes receipt reads and process startup.

Startup profiling identified optional imports and repeat journal parsing. The follow-up eliminated the dataclass import, a statistics import and a repeated policy file read. The retained snapshot still checks registration, policy continuity, current effective scope, ownership and snapshot integrity. In a 20-read diagnostic, 203 of 316 ms were spent resolving scope, including registry and policy checks. Investigate reusing already verified receipt bytes within one evaluation with explicit final ownership and source rechecks. Do not cache by timestamp or reuse unvalidated evidence across reads. Time observations do not establish token savings.
