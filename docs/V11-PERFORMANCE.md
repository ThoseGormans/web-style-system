# V11 preference performance

**The 10% ceiling remains unmet.** In final3, 30 of 32 groups met the numerical ceiling. Disabled warm lookup for three applications added 11.42% and disabled warm snapshot for 50 added 14.77%. In final4, 6 of 8 met it. Enabled lookup added 14.82% cold and 23.06% warm. Keep both runs. Variation alone cannot establish cause or improvement. Empty-history 10 and 50 application snapshot medians were below 1 and 3 seconds respectively.

These reads cannot establish discovery, first usable review or edit latency, native editor timing, model calls or token savings. Maintain separate Chromium 151 rendering tests, the V10 versus V9 requirement (6/12 previously met, populated +11.46%), native median below 20 seconds and 60% independently measured token reduction. No combined allowance applies.

## Reproduction

Use Windows 11 build 26300, Python 3.12.14, existing prerequisites and a writable local temporary directory. From a frozen V11 root run in PowerShell with normal non-elevated subprocess access.

```powershell
$folder = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $folder
git archive --format=zip --output="$folder/base.zip" 45f7700f87cd95efbf485d4d0fed42f101bd63ba
Expand-Archive -LiteralPath "$folder/base.zip" -DestinationPath "$folder/v10"
python -B tests/preference_scale.py "$folder/v10" 3 1 10 50
python -B tests/preference_scale.py "$folder/v10" 3
```

These commands reproduce the workload on the caller's tree. The originals used distinct frozen V11 snapshots. Check verifier fingerprints before attributing a result to either. Require zero exit status and a completion row per cohort. The harness checks input digests, unchanged verifier fingerprints, unchanged fixture bytes and modification times, application IDs, freshness and incomplete outcomes.

- Each mode uses its own worker and fictional copies. V10 uses the closure archive. V11 enabled records a scoped preference with synthetic comparison images per application. Disabled records it then explicitly disables preferences.
- Cohorts of 1, 10 and 50 have no receipts and return never verified and incomplete. They do not exercise historical preference validation. Three applications share **five receipts total**, distributed 2, 2 and 1. Manual full runs without a driver return expected exit 2 and unverified findings. Receipts are current but incomplete. This does not establish equivalence to successful Chromium reviews.
- Cold includes a fresh CLI launch and output capture. Warm reuses the worker including JSON serialization. Both exclude fixture setup and subsequent assertions. Bytecode writes are disabled. Filesystem caches are not flushed. Measurements are sequential with three resident workers and a 120-second CLI timeout. Other contention was not controlled or quantified.
- Earlier attempts had temporary directory and subprocess access failures. Provisional runs also mixed V11 modules into the V10 worker through the test helper import path. A stale outcome and a module-origin assertion exposed the problem. Those runs are inconclusive and excluded from valid counts. The corrected harness selects both test and runtime directories per worker and checks lazy module origins on exit. No timeouts or worker failures occurred in the two isolated runs.
- Each group alternates V10 first on odd pairs and V11 first on even pairs. Each row uses its own control. Apply the ceiling separately to 100 × (V11 median / V10 median − 1) before rounding. All times are milliseconds.

## Verifier fingerprints

- V10 `275a8c06bb49b6d1531eca55d69c15d1576e1a475022225cbeaf292f157501ea`
- V11 final3 `015f31a46b8daf21aaf6df4e19c9958665886ebe5e57461dcaf0c8d37c148537`
- V11 final4 `00e856eae837fd5d5abc84b33fe96ee8cb0a3fe1ee4094a5c20cbddcc36c82ab`

## final3 medians and ranges

| ID | Apps | Mode | Action | Start | V10 median (min–max) | V11 median (min–max) | Change | ≤10% |
|---|---:|---|---|---|---:|---:|---:|---|
| 1 | 3 | disabled | snapshot | cold | 139.5450 (134.663–141.45) | 140.4700 (135.401–152.86) | 0.66% | Yes |
| 2 | 3 | enabled | snapshot | cold | 138.5115 (132.726–144.105) | 139.3250 (135.31–144.191) | 0.59% | Yes |
| 3 | 3 | disabled | snapshot | warm | 3.7485 (3.327–4.302) | 3.6890 (3.458–3.843) | -1.59% | Yes |
| 4 | 3 | enabled | snapshot | warm | 3.7240 (3.64–3.806) | 3.6360 (3.546–4.374) | -2.36% | Yes |
| 5 | 3 | disabled | lookup | cold | 415.4330 (407.653–528.08) | 452.0630 (442.971–556.174) | 8.82% | Yes |
| 6 | 3 | enabled | lookup | cold | 453.4480 (415.87–531.351) | 464.0120 (451.466–592.314) | 2.33% | Yes |
| 7 | 3 | disabled | lookup | warm | 321.8070 (298.818–402.576) | 358.5660 (321.457–418.526) | 11.42% | **No** |
| 8 | 3 | enabled | lookup | warm | 335.9980 (293.486–384.817) | 356.9885 (343.789–395.219) | 6.25% | Yes |
| 9 | 1 | disabled | snapshot | cold | 164.5180 (144.39–169.096) | 164.8110 (139.495–173.5) | 0.18% | Yes |
| 10 | 1 | enabled | snapshot | cold | 175.9320 (166.052–201.303) | 174.6065 (164.221–232.575) | -0.75% | Yes |
| 11 | 1 | disabled | snapshot | warm | 3.4770 (3.227–4.446) | 3.5205 (3.06–4.379) | 1.25% | Yes |
| 12 | 1 | enabled | snapshot | warm | 3.3045 (3.134–3.546) | 3.5625 (3.146–4.128) | 7.81% | Yes |
| 13 | 1 | disabled | lookup | cold | 223.6840 (209.71–305.251) | 235.0000 (220.479–253.509) | 5.06% | Yes |
| 14 | 1 | enabled | lookup | cold | 242.9025 (217.604–398.918) | 240.1705 (232.926–266.897) | -1.12% | Yes |
| 15 | 1 | disabled | lookup | warm | 12.6270 (12.117–17.55) | 11.6550 (9.958–12.256) | -7.70% | Yes |
| 16 | 1 | enabled | lookup | warm | 12.9130 (12.036–15.939) | 12.8745 (11.423–18.022) | -0.30% | Yes |
| 17 | 10 | disabled | snapshot | cold | 183.0865 (163.06–242.04) | 183.8890 (172.298–211.938) | 0.44% | Yes |
| 18 | 10 | enabled | snapshot | cold | 191.5285 (185.424–252.781) | 191.2825 (176.037–360.779) | -0.13% | Yes |
| 19 | 10 | disabled | snapshot | warm | 8.2695 (7.704–8.435) | 8.1900 (6.474–11.574) | -0.96% | Yes |
| 20 | 10 | enabled | snapshot | warm | 8.5330 (6.761–10.689) | 8.7065 (8.165–9.685) | 2.03% | Yes |
| 21 | 10 | disabled | lookup | cold | 295.5465 (261.814–333.355) | 292.6310 (271.825–376.863) | -0.99% | Yes |
| 22 | 10 | enabled | lookup | cold | 289.1460 (223.292–348.599) | 268.1025 (225.402–314.199) | -7.28% | Yes |
| 23 | 10 | disabled | lookup | warm | 81.8240 (66.849–89.634) | 75.0860 (60.287–83.721) | -8.23% | Yes |
| 24 | 10 | enabled | lookup | warm | 63.7685 (58.031–85.909) | 60.7755 (51.367–77.311) | -4.69% | Yes |
| 25 | 50 | disabled | snapshot | cold | 195.1050 (184.452–198.568) | 193.3755 (172.687–199.865) | -0.89% | Yes |
| 26 | 50 | enabled | snapshot | cold | 189.3110 (179.101–195.784) | 188.5870 (179.667–195.129) | -0.38% | Yes |
| 27 | 50 | disabled | snapshot | warm | 20.5470 (18.741–26.721) | 23.5820 (18.504–25.793) | 14.77% | **No** |
| 28 | 50 | enabled | snapshot | warm | 23.7520 (17.552–25.876) | 22.9890 (19.002–28.65) | -3.21% | Yes |
| 29 | 50 | disabled | lookup | cold | 1119.9610 (1104.05–1211.296) | 1100.1315 (1033.837–1113.793) | -1.77% | Yes |
| 30 | 50 | enabled | lookup | cold | 1179.0050 (1117.115–1451.65) | 1076.8605 (1026.354–1206.853) | -8.66% | Yes |
| 31 | 50 | disabled | lookup | warm | 941.5675 (913.527–978.39) | 884.5745 (840.453–921.491) | -6.05% | Yes |
| 32 | 50 | enabled | lookup | warm | 957.2965 (940.565–986.977) | 906.4510 (856.441–998.302) | -5.31% | Yes |

### final3 raw pairs in V10 / V11 order

| ID | Pair 1 | Pair 2 | Pair 3 | Pair 4 | Pair 5 | Pair 6 |
|---|---|---|---|---|---|---|
| 1 | 141.45 / 141.244 | 141.323 / 138.127 | 138.325 / 141.677 | 138.778 / 152.86 | 134.663 / 135.401 | 140.312 / 139.696 |
| 2 | 133.308 / 142.092 | 138.531 / 139.675 | 144.105 / 137.156 | 138.492 / 135.31 | 143.459 / 138.975 | 132.726 / 144.191 |
| 3 | 3.698 / 3.487 | 3.327 / 3.458 | 3.448 / 3.843 | 3.799 / 3.796 | 4.302 / 3.596 | 4.195 / 3.782 |
| 4 | 3.715 / 3.546 | 3.733 / 3.741 | 3.783 / 3.555 | 3.643 / 3.712 | 3.806 / 4.374 | 3.64 / 3.56 |
| 5 | 435.524 / 453.169 | 419.898 / 450.957 | 407.653 / 449.121 | 410.806 / 442.971 | 410.968 / 495.435 | 528.08 / 556.174 |
| 6 | 483.498 / 460.223 | 423.398 / 458.103 | 415.87 / 451.466 | 416.568 / 481.589 | 531.351 / 592.314 | 513.496 / 467.801 |
| 7 | 338.238 / 381.17 | 316.905 / 335.962 | 402.576 / 384.825 | 303.523 / 321.457 | 298.818 / 335.284 | 326.709 / 418.526 |
| 8 | 293.486 / 350.405 | 312.926 / 343.789 | 384.817 / 395.219 | 373.548 / 359.62 | 359.07 / 356.664 | 307.035 / 357.313 |
| 9 | 162.125 / 143.152 | 144.414 / 139.495 | 144.39 / 173.5 | 167.859 / 166.587 | 166.911 / 163.035 | 169.096 / 172.762 |
| 10 | 173.155 / 175.115 | 199.107 / 232.575 | 201.303 / 178.259 | 178.709 / 164.221 | 166.052 / 174.098 | 166.534 / 166.62 |
| 11 | 3.369 / 3.194 | 3.746 / 3.06 | 3.381 / 3.46 | 3.227 / 4.379 | 4.446 / 3.581 | 3.573 / 4.189 |
| 12 | 3.163 / 3.146 | 3.546 / 3.291 | 3.389 / 3.834 | 3.22 / 3.253 | 3.134 / 3.883 | 3.472 / 4.128 |
| 13 | 234.699 / 240.399 | 215.824 / 229.601 | 305.251 / 253.509 | 222.66 / 247.093 | 224.708 / 223.701 | 209.71 / 220.479 |
| 14 | 220.707 / 240.045 | 257.118 / 266.897 | 273.172 / 244.035 | 228.687 / 232.926 | 217.604 / 234.619 | 398.918 / 240.296 |
| 15 | 12.251 / 11.499 | 12.117 / 9.958 | 12.228 / 11.811 | 13.181 / 10.974 | 13.003 / 12.108 | 17.55 / 12.256 |
| 16 | 13.18 / 13.855 | 15.236 / 18.022 | 15.939 / 12.583 | 12.036 / 11.423 | 12.351 / 11.711 | 12.646 / 13.166 |
| 17 | 171.036 / 172.298 | 221.158 / 172.861 | 242.04 / 211.938 | 163.06 / 180.587 | 168.984 / 187.191 | 195.137 / 196.213 |
| 18 | 189.678 / 200.706 | 186.786 / 176.037 | 193.379 / 181.859 | 185.424 / 181.741 | 252.781 / 360.779 | 194.272 / 266.153 |
| 19 | 8.328 / 7.386 | 8.247 / 8.186 | 8.292 / 8.194 | 8.435 / 6.474 | 8.194 / 11.574 | 7.704 / 9.463 |
| 20 | 8.111 / 8.509 | 6.849 / 8.904 | 6.761 / 9.685 | 8.955 / 8.165 | 10.689 / 8.495 | 10.389 / 9.099 |
| 21 | 333.355 / 308.201 | 261.814 / 274.502 | 290.228 / 271.825 | 288.329 / 277.061 | 300.865 / 325.328 | 303.144 / 376.863 |
| 22 | 270.968 / 225.402 | 223.292 / 253.034 | 304.215 / 287.71 | 300.618 / 280.519 | 277.674 / 255.686 | 348.599 / 314.199 |
| 23 | 89.389 / 64.405 | 89.634 / 60.287 | 88.794 / 76.859 | 74.854 / 75.243 | 70.928 / 74.929 | 66.849 / 83.721 |
| 24 | 60.089 / 51.367 | 58.031 / 57.912 | 58.515 / 51.892 | 79.322 / 63.639 | 85.909 / 77.311 | 67.448 / 72.244 |
| 25 | 198.568 / 194.255 | 184.452 / 172.687 | 195.493 / 192.286 | 184.769 / 195.044 | 194.996 / 192.496 | 195.214 / 199.865 |
| 26 | 188.556 / 191.607 | 190.528 / 182.285 | 195.784 / 194.663 | 190.066 / 195.129 | 179.101 / 179.667 | 185.548 / 185.567 |
| 27 | 26.721 / 18.504 | 21.158 / 20.345 | 21.789 / 22.645 | 19.936 / 24.519 | 18.741 / 25.48 | 19.427 / 25.793 |
| 28 | 23.246 / 24.725 | 17.552 / 21.395 | 25.876 / 19.002 | 25.122 / 28.65 | 21.689 / 24.583 | 24.258 / 20.271 |
| 29 | 1104.05 / 1097.105 | 1123.309 / 1109.472 | 1211.296 / 1113.793 | 1116.613 / 1033.837 | 1114.101 / 1099.653 | 1143.279 / 1100.61 |
| 30 | 1199.211 / 1089.73 | 1117.115 / 1026.354 | 1135.989 / 1063.991 | 1451.65 / 1059.825 | 1263.294 / 1147.969 | 1158.799 / 1206.853 |
| 31 | 977.401 / 876.363 | 913.527 / 885.984 | 943.385 / 883.165 | 938.721 / 917.75 | 939.75 / 840.453 | 978.39 / 921.491 |
| 32 | 942.529 / 904.582 | 941.91 / 856.441 | 972.628 / 947.585 | 986.977 / 998.302 | 940.565 / 857.682 | 972.064 / 908.32 |

## final4 medians and ranges

| ID | Apps | Mode | Action | Start | V10 median (min–max) | V11 median (min–max) | Change | ≤10% |
|---|---:|---|---|---|---:|---:|---:|---|
| 1 | 3 | disabled | snapshot | cold | 182.5840 (167.885–221.704) | 186.5330 (168.612–255.202) | 2.16% | Yes |
| 2 | 3 | enabled | snapshot | cold | 204.6265 (187.653–221.63) | 208.7215 (191.412–265.144) | 2.00% | Yes |
| 3 | 3 | disabled | snapshot | warm | 4.7800 (4.529–6.934) | 4.4145 (4.08–6.08) | -7.65% | Yes |
| 4 | 3 | enabled | snapshot | warm | 4.9920 (4.098–6.248) | 5.1050 (4.606–5.809) | 2.26% | Yes |
| 5 | 3 | disabled | lookup | cold | 618.0600 (579.725–778.233) | 659.4165 (607.691–745.659) | 6.69% | Yes |
| 6 | 3 | enabled | lookup | cold | 587.5645 (553.302–613.633) | 674.6355 (604.581–755.216) | 14.82% | **No** |
| 7 | 3 | disabled | lookup | warm | 355.0445 (323.359–395.035) | 365.3800 (320.118–484.649) | 2.91% | Yes |
| 8 | 3 | enabled | lookup | warm | 349.7475 (346.196–397.682) | 430.4065 (403.661–479.355) | 23.06% | **No** |

### final4 raw pairs in V10 / V11 order

| ID | Pair 1 | Pair 2 | Pair 3 | Pair 4 | Pair 5 | Pair 6 |
|---|---|---|---|---|---|---|
| 1 | 182.667 / 178.041 | 167.885 / 168.612 | 182.501 / 188.653 | 188.095 / 184.413 | 179.862 / 190.24 | 221.704 / 255.202 |
| 2 | 214.037 / 199.998 | 212.394 / 216.783 | 196.859 / 265.144 | 221.63 / 234.802 | 190.186 / 200.66 | 187.653 / 191.412 |
| 3 | 6.934 / 4.08 | 4.741 / 4.674 | 4.652 / 5.397 | 4.819 / 4.155 | 4.529 / 4.116 | 4.85 / 6.08 |
| 4 | 4.098 / 5.668 | 4.354 / 4.606 | 4.889 / 5.809 | 6.248 / 4.961 | 5.095 / 5.249 | 5.78 / 4.773 |
| 5 | 590.681 / 745.659 | 579.725 / 607.691 | 645.439 / 701.698 | 688.957 / 711.179 | 586.353 / 617.135 | 778.233 / 612.72 |
| 6 | 600.503 / 604.581 | 574.626 / 637.482 | 554.961 / 743.926 | 613.633 / 711.789 | 602.999 / 630.859 | 553.302 / 755.216 |
| 7 | 323.359 / 333.795 | 332.613 / 320.118 | 349.777 / 371.428 | 361.246 / 359.332 | 360.312 / 380.577 | 395.035 / 484.649 |
| 8 | 346.196 / 448.986 | 346.298 / 479.355 | 346.934 / 409.517 | 368.453 / 403.661 | 397.682 / 473.245 | 352.561 / 411.827 |
