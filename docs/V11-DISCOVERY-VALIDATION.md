# V11 discovery classification validation

**Historical single-category assessment at aab5fda.** Case 26 was open at this checkpoint. The owner subsequently approved multiple categories per control. See [new evidence](V11-MULTI-CATEGORY.md). Success means at least 95% of the independent inventory classified correctly at first use. Do not combine cohorts or substitute later rechecks. Start at a15f3a5 on the existing V11 branch. All sources are fictional. The five authors worked separately from the implementation, results and each other, using the coverage catalog. They are agents, not observed human participants.

## Independent measurements

Each row below shows the first and final scores against identical frozen expectations. Wrong = corresponding tag with a different family. Missing includes an unmatched expected family even when another family was reported for that element. Extras = unmatched returned entries including additional tags, counted separately. Each alignment matches the source tag in order before comparing family, without optimizing for agreement. A replacement counts as missing plus extra. No credit for duplicates. The first isolated set also requires exactly one candidate per snippet.

|Applications|First|Wrong / missing / extra|After corrections|Wrong / missing / extra|
|---|---:|---:|---:|---:|
|Orchard / Studio|68/84 (80.95%)|11 / 5 / 0|81/84 (96.43%)|3 / 0 / 0|
|Quay / Kiln|115/171 (67.25%)|29 / 27 / 0|168/171 (98.25%)|1 / 2 / 0|
|Birch / Reed|100/115 (86.96%)|4 / 11 / 4|113/115 (98.26%)|2 / 0 / 4|
|Harbor / Clay|115/140 (82.14%)|12 / 13 / 24|136/140 (97.14%)|4 / 0 / 12|
|Beacon / Ochre|97/140 (69.29%)|13 / 30 / 6|116/140 (82.86%)|8 / 16 / 5|

### Correct per family, first → final / expected

|Family|Orchard / Studio|Quay / Kiln|Birch / Reed|Harbor / Clay|Beacon / Ochre|
|---|---|---|---|---|---|
|01|5 → 6 / 6|10 → 12 / 12|7 → 8 / 8|3 → 8 / 10|9 → 9 / 10|
|02|5 → 6 / 6|9 → 13 / 13|9 → 10 / 10|8 → 10 / 10|9 → 9 / 10|
|03|4 → 5 / 6|9 → 21 / 22|8 → 8 / 8|9 → 10 / 10|7 → 8 / 10|
|04|6 → 6 / 6|10 → 14 / 14|8 → 8 / 8|10 → 10 / 10|9 → 9 / 10|
|05|4 → 4 / 6|7 → 7 / 8|6 → 7 / 8|10 → 10 / 10|1 → 1 / 10|
|06|5 → 6 / 6|9 → 15 / 15|7 → 8 / 9|6 → 9 / 10|7 → 10 / 10|
|07|5 → 6 / 6|14 → 15 / 15|8 → 8 / 8|10 → 10 / 10|4 → 4 / 10|
|08|5 → 6 / 6|8 → 9 / 9|7 → 8 / 8|10 → 10 / 10|6 → 9 / 10|
|09|6 → 6 / 6|10 → 14 / 14|8 → 8 / 8|10 → 10 / 10|9 → 10 / 10|
|10|4 → 6 / 6|5 → 11 / 12|7 → 8 / 8|10 → 10 / 10|5 → 8 / 10|
|11|5 → 6 / 6|6 → 9 / 9|7 → 8 / 8|9 → 10 / 10|7 → 9 / 10|
|12|4 → 6 / 6|5 → 10 / 10|3 → 8 / 8|2 → 9 / 10|8 → 10 / 10|
|13|6 → 6 / 6|5 → 8 / 8|7 → 8 / 8|8 → 10 / 10|6 → 10 / 10|
|14|4 → 6 / 6|8 → 10 / 10|8 → 8 / 8|10 → 10 / 10|10 → 10 / 10|

## Why this cannot be accepted yet

Beacon and Ochre have 140 listed classifications. Sixteen individual elements each require two families. An independent reviewer verified the markup and the theoretical single-family ceiling of 64/70 and 60/70 respectively, 124/140 (88.57%) combined. Passing requires at least 133. The counts remain unchanged. First-use 97/140 improved to 115 and then 116/140 after changes. The final shortfall against even the single-family ceiling is eight. Family 05 (actions) is particularly affected. The exact source-order scoring can count both a wrong and a missing classification when the only returned family matches the second expected one.

Examples:

- A single search field can filter a list and be part of a form. A file input can represent form entry and media. Recording two entries would duplicate the physical control under the existing model.
- The new navigation examples expect a link under Actions, whereas previous examples expect a navigation link under Structure. A noninteractive table is not reliably distinguishable from a collection by its tag.
- Some authors count nested options and list rows independently and others consider them supporting content. A CSS block can also describe an existing landmark. Retaining explicit landmark semantics takes precedence over raising a recheck score.

**Recommendation for David:** choose one owner decision per physical control and let secondary categories explain its other purposes. Keep a single stable identity and record all applicable obligations separately. This requires a decision about the user-facing grouping and evidence contract before changing the existing single-family behavior. Preserve all present scores and test both unique controls and family obligations on a newly frozen independent inventory. Do not regrade these samples as passed. No further draws were made after the last pair.

## Scope and method

1. Orchard / Studio tested isolated components. Quay / Kiln counted 112 marked elements plus 59 separately enumerated surrounding opportunities. The first scorer stopped because a marker looked like metadata. It was removed before comparing instrumented and ordinary results. That failed harness invocation produced no score. The first complete run scored 115. Intermediate rechecks included 164 and 168 and a menu regression to 167, restored to 168.
2. Birch / Reed added complete ordered snippets including embedded CSS. Initial 100, intermediate 114 with an earlier menu regression, final 113. Harbor / Clay identified a CSS source block and its styled subject as different possible units. First 115, intermediate 139, final 136 after protecting landmarks. Beacon / Ochre explicitly counted styled targets when present, and standalone style rules otherwise. No family labels or expectations were revised.
3. The original garden 36/70 and theater 44/84 remain independent misses. Their preceding rechecks were 67 and 77. Current rechecks are 69 and 81. Earlier packing, transit and library observations remain in [coverage](V11-COVERAGE.md). No claim of general application coverage.
4. Only local, inert source signals are used. The parser considers relationships, explicit roles, bounded text, inline style and simple embedded selectors. It does not resolve a stylesheet cascade, run page code, fetch URLs, infer consent or prove interaction. Embedded CSS inspection is limited to the first 65,536 characters per block. Complex selectors and conflicting labels can produce separate hints. Unknown controls still require review. Dynamic templates retain the mapping warning. The browser and evidence gates remain independent.

## Safety and isolated cost

A classification is a suggestion. The automatic review path separately preserves every earlier unfamiliar-control trigger. Simply moving a widget into a known purpose must not make the pending review disappear. The final change keeps the tag digest in the warning set even if a label, state, class or style gives the control a more specific likely family. No page text becomes an approval. The two final fixtures are scored exactly as before the warning changes.

A differential check compared a15f3a5 against the corrected source. The Cartesian product below yields 3,200 cases. Each is a single element with text Dark mode. All 1,309 cases previously emitting family 14 still produced the required warning. This check concerns retention, not detection of every possible new custom control.

- Tags: div, span, button, p, select, x-pane, output, section.
- Roles: empty, tab, switch, menuitem, button, grid, status, slider, combobox, treeitem.
- Additional attribute: absent, aria-expanded, display grid inline style, Go back aria-label, aria-disabled, aria-selected, data-theme or aria-sort.
- Class: empty, widget, new_VISUALIZER, map-simulator or error.

The in-memory timing diagnostic used source strings from the 112 contextual cases and the 140 Harbor and Clay cases, in that order, without a browser. Both detectors used the same interpreter. Warm up once per module, then time all 252 calls to inventory per sample with a monotonic timer, alternating which version goes first. Concurrent activity makes small differences noisy. Values in milliseconds for the final source:

- a15f3a5: 8.856, 9.316, 9.118, 7.245, 8.415, 9.266, 6.547, 8.570, 8.432, 8.392, 8.477, 8.433.
- Candidate: 14.324, 14.228, 13.858, 15.490, 13.157, 12.660, 9.967, 13.215, 13.643, 13.353, 14.325, 13.174.

These are per-batch measurements. No end-to-end budget is redefined.

## Evidence and reproduction

Run from the repository root with the existing Python environment:

```text
python -B tests/preference_discovery_gate.py
python -B tests/preference_context_gate.py
python -B tests/preference_assessment_gate.py
python -B -m unittest discover -s tests -p "preference_*test.py"
```

The first two commands check corrected historical inventories. The third must report the remaining independent assessment miss separately from unit regressions. Output lists each disagreement. Fixture hashes are pinned after LF normalization. Birch / Reed normalized from b63d1b3909424721b0d9ad1ed349ded189c5d942722fc311353e7b39d79f22fd. Intermediate classifier byte digests below identify the point-in-time measurements. Only the final production source is committed. Earlier results are historical observations, not recreated by running the corrected detector.

|Pair in order|Classifier SHA-256 at first scoring|
|---|---|
|Orchard / Studio|fc5b99a2cc8e27ce649b0dda9492a9bc501c544fcc4658cf217e9f5a2d718969|
|Quay / Kiln|f4ba3e34db20e3a1cacaa7f83fc5e414c7a0d9b024e3efe960b28e4c336e9e40|
|Birch / Reed|0d3f6dfb00f0f015fc1ce5714cad59286a74ee8b088d5a8a787f459512f81a33|
|Harbor / Clay|83e4f0649579d87b9c84881db601e0af2219e1d80403a169f84a86080a72f8a3|
|Beacon / Ochre|4aee525032072bb9e15f13ef057f345a54c6fe6885c46556414edfb68e717ebc|

## Historical first-run differences

Stable fictional case IDs with ordered discrepancies. Lists with no targets represent extras. No raw page data or owner decisions.

### Orchard / Studio

```text
{"id":"orchard-3","reason":"missing","expected":"01","actual":[]}
{"id":"orchard-5","reason":"classification","expected":"02","actual":["06"]}
{"id":"orchard-8","reason":"classification","expected":"03","actual":["06"]}
{"id":"orchard-14","reason":"classification","expected":"05","actual":["14"]}
{"id":"orchard-16","reason":"classification","expected":"06","actual":["07"]}
{"id":"orchard-21","reason":"classification","expected":"07","actual":["05"]}
{"id":"orchard-30","reason":"classification","expected":"10","actual":["05"]}
{"id":"orchard-32","reason":"missing","expected":"11","actual":[]}
{"id":"orchard-41","reason":"missing","expected":"14","actual":[]}
{"id":"studio-9","reason":"missing","expected":"03","actual":[]}
{"id":"studio-14","reason":"classification","expected":"05","actual":["14"]}
{"id":"studio-24","reason":"classification","expected":"08","actual":["05"]}
{"id":"studio-29","reason":"classification","expected":"10","actual":["08"]}
{"id":"studio-35","reason":"classification","expected":"12","actual":["07"]}
{"id":"studio-36","reason":"classification","expected":"12","actual":["05"]}
{"id":"studio-41","reason":"missing","expected":"14","actual":[]}
```

### Quay / Kiln

```text
["quay2","surrounding","delete",[["01","use"]],[]]
["quay5","surrounding","classification",["02","a"],["05","a"]]
["quay9","surrounding","delete",[["03","p"]],[]]
["quay10","target","classification",["03","table"],["06","table"]]
["quay10","surrounding","delete",[["03","caption"],["03","tr"],["03","th"]],[]]
["quay11","target","delete",[["03","div"]],[]]
["quay14","surrounding","classification",["04","ol"],["06","ol"]]
["quay16","surrounding","classification",["04","button"],["05","button"]]
["quay24","target","classification",["06","select"],["07","select"]]
["quay24","surrounding","classification",["06","label"],["07","label"]]
["quay24","surrounding","delete",[["06","option"]],[]]
["quay27","target","classification",["07","small"],["01","small"]]
["quay32","surrounding","classification",["08","section"],["03","section"]]
["quay38","target","classification",["10","img"],["03","img"]]
["quay38","surrounding","delete",[["10","figcaption"]],[]]
["quay39","target","classification",["10","progress"],["08","progress"]]
["quay39","surrounding","classification",["10","label"],["07","label"]]
["quay40","surrounding","delete",[["10","li"]],[]]
["quay43","target","delete",[["11","span"]],[]]
["quay44","target","delete",[["11","dd"]],[]]
["quay44","surrounding","delete",[["03","dl"],["11","dt"]],[]]
["quay47","target","classification",["12","select"],["07","select"]]
["quay47","surrounding","classification",["12","label"],["07","label"]]
["quay47","surrounding","delete",[["12","option"]],[]]
["quay52","target","delete",[["13","iframe"]],[]]
["quay55","surrounding","delete",[["14","canvas"]],[]]
["quay56","surrounding","delete",[["14","canvas"]],[]]
["kiln3","target","delete",[["01","i"]],[]]
["kiln6","surrounding","classification",["02","a"],["05","a"]]
["kiln6","surrounding","classification",["02","a"],["05","a"]]
["kiln7","target","delete",[["02","div"]],[]]
["kiln9","target","delete",[["03","dl"]],[]]
["kiln9","surrounding","delete",[["03","dt"],["03","dd"]],[]]
["kiln10","surrounding","delete",[["03","figcaption"]],[]]
["kiln11","surrounding","delete",[["03","li"],["03","li"]],[]]
["kiln16","target","classification",["04","button"],["05","button"]]
["kiln16","surrounding","classification",["04","div"],["09","div"]]
["kiln18","target","classification",["05","a"],["13","a"]]
["kiln21","target","classification",["06","select"],["07","select"]]
["kiln21","surrounding","classification",["06","label"],["07","label"]]
["kiln21","surrounding","delete",[["06","option"]],[]]
["kiln34","surrounding","classification",["09","form"],["07","form"]]
["kiln34","surrounding","classification",["09","button"],["05","button"]]
["kiln35","target","classification",["09","button"],["05","button"]]
["kiln36","target","classification",["09","main"],["02","main"]]
["kiln39","target","classification",["10","p"],["07","p"]]
["kiln40","surrounding","classification",["10","label"],["07","label"]]
["kiln46","target","classification",["12","div"],["14","div"]]
["kiln47","target","classification",["12","button"],["05","button"]]
["kiln49","target","classification",["13","a"],["05","a"]]
["kiln52","target","delete",[["13","link"]],[]]
```

### Birch / Reed

```text
["birch-8","classification",["02","span"],["14","span"]]
["birch-14","classification",["05","div"],["04","div"]]
["birch-19","classification",["06","input"],["07","input"]]
["birch-20","insert",[],[["06","option"]]]
["birch-21","delete",[["06","div"]],[]]
["birch-44","delete",[["12","style"]],[]]
["birch-45","delete",[["12","style"]],[]]
["birch-47","delete",[["13","style"]],[]]
["reed-4","delete",[["01","style"]],[]]
["reed-10","insert",[],[["03","li"],["03","li"]]]
["reed-18","classification",["05","span"],["14","span"]]
["reed-22","insert",[],[["06","option"]]]
["reed-31","delete",[["08","div"]],[]]
["reed-38","delete",[["10","span"]],[]]
["reed-42","delete",[["11","td"]],[]]
["reed-43","delete",[["12","style"]],[]]
["reed-44","delete",[["12","style"]],[]]
["reed-46","delete",[["12","style"]],[]]
```

### Harbor / Clay

```text
["harbor-1","insert",[],[["01","style"]]]
["harbor-2","replace",[["01","p"]],[["01","style"]]]
["harbor-4","insert",[],[["01","style"]]]
["harbor-4","classification",["01","aside"],["02","aside"]]
["harbor-5","replace",[["01","div"]],[["01","style"]]]
["harbor-10","classification",["02","section"],["03","section"]]
["harbor-12","insert",[],[["03","tr"],["03","td"]]]
["harbor-16","insert",[],[["04","summary"]]]
["harbor-27","insert",[],[["06","option"]]]
["harbor-28","classification",["06","select"],["07","select"]]
["harbor-30","classification",["06","select"],["07","select"]]
["harbor-56","replace",[["12","div"]],[["12","style"]]]
["harbor-57","insert",[],[["12","style"]]]
["harbor-57","classification",["12","main"],["02","main"]]
["harbor-58","replace",[["12","p"]],[["12","style"]]]
["harbor-59","replace",[["12","span"]],[["12","style"]]]
["harbor-61","insert",[],[["13","style"]]]
["harbor-61","classification",["13","article"],["03","article"]]
["clay-1","insert",[],[["01","style"]]]
["clay-2","delete",[["01","blockquote"]],[]]
["clay-3","insert",[],[["01","style"]]]
["clay-3","classification",["01","section"],["03","section"]]
["clay-4","replace",[["01","em"]],[["01","style"]]]
["clay-5","insert",[],[["01","style"]]]
["clay-5","classification",["01","aside"],["02","aside"]]
["clay-9","delete",[["02","div"]],[]]
["clay-13","insert",[],[["03","li"]]]
["clay-15","delete",[["03","p"]],[]]
["clay-16","insert",[],[["04","summary"]]]
["clay-28","classification",["06","select"],["07","select"]]
["clay-29","delete",[["06","div"]],[]]
["clay-30","insert",[],[["06","option"]]]
["clay-55","delete",[["11","span"]],[]]
["clay-56","insert",[],[["12","style"]]]
["clay-56","classification",["12","article"],["03","article"]]
["clay-57","replace",[["12","div"]],[["12","style"]]]
["clay-58","insert",[],[["12","style"]]]
["clay-58","classification",["12","section"],["03","section"]]
["clay-60","delete",[["12","meta"]],[]]
["clay-61","insert",[],[["13","style"]]]
["clay-61","classification",["13","section"],["03","section"]]
```

### Beacon / Ochre

```text
["beacon-mast","classification",["05","a"],["02","a"]]
["beacon-tabs","delete",[["05","button"]],[]]
["beacon-panel","delete",[["03","article"]],[]]
["beacon-roster","classification",["03","table"],["06","table"]]
["beacon-menu","classification",["05","li"],["04","li"]]
["beacon-more","delete",[["05","a"]],[]]
["beacon-search","delete",[["07","input"]],[]]
["beacon-filter","classification",["06","select"],["07","select"]]
["beacon-filter","delete",[["07","select"]],[]]
["beacon-choice","delete",[["06","div"]],[]]
["beacon-range","delete",[["06","p"],["11","p"]],[]]
["beacon-empty","delete",[["08","div"]],[]]
["beacon-pending","delete",[["08","span"]],[]]
["beacon-missing","delete",[["10","p"]],[]]
["beacon-preview","classification",["10","object"],["13","object"]]
["beacon-pdf","classification",["13","section"],["03","section"]]
["beacon-export","classification",["13","main"],["02","main"]]
["ochre-brand","insert",[],[["01","style"]]]
["ochre-brand","classification",["01","header"],["02","header"]]
["ochre-brand","delete",[["02","header"]],[]]
["ochre-crumb","classification",["05","a"],["02","a"]]
["ochre-back","delete",[["05","button"]],[]]
["ochre-bar","insert",[],[["02","style"]]]
["ochre-photo","replace",[["10","img"]],[["03","figcaption"]]]
["ochre-wrap","delete",[["03","span"]],[]]
["ochre-stats","insert",[],[["03","dt"],["03","dd"]]]
["ochre-toggle","delete",[["05","button"],["04","div"]],[]]
["ochre-detail","delete",[["05","a"]],[]]
["ochre-close","delete",[["05","button"]],[]]
["ochre-mask","delete",[["09","style"]],[]]
["ochre-page","replace",[["07","select"]],[["06","option"]]]
["ochre-lookup","delete",[["07","input"]],[]]
["ochre-upload","classification",["07","input"],["10","input"]]
["ochre-upload","delete",[["10","input"]],[]]
["ochre-issue","classification",["07","p"],["08","p"]]
["ochre-issue","delete",[["08","p"]],[]]
["ochre-lost","classification",["08","strong"],["01","strong"]]
["ochre-preview","delete",[["10","iframe"]],[]]
["ochre-money","delete",[["11","span"]],[]]
["ochre-locale","delete",[["11","p"]],[]]
["ochre-scale","delete",[["12","style"]],[]]
["ochre-theme","delete",[["12","meta"]],[]]
["ochre-mail","classification",["13","section"],["03","section"]]
["ochre-pdf","delete",[["13","div"]],[]]
```
