# Evidence for the local implementation review

Use these records when preparing a guided Phase 3 package. The owner sees the illustrated result and the remaining gaps. Keep technical receipts with the private working evidence. Paths in these records are relative to the project root.

## Identify the tested source

For a measured V12 audit also use [implementation verification](implementation-visual.md). Its exact occurrence, visual census, source, test and pending acceptance requirements apply to the records below. An older report retains its original contract.

Use the Phase 3 seed and [object worksheet](object-inventory.md) together.
The worksheet defines checks. Only the approved correction IDs authorize changes.
Use the same worksheet digest as the Phase 2 observations. Retain complete button and component inventories in the measurement.
Compare all assigned styles and button geometry, including controls without selected changes.
Use [supplemental observations](object-inventory.md#check-later-captures) for the remaining views. Keep missing and conflicting evidence open.
Reconcile every observed object before requesting local acceptance. Measure [what changed](final-results.md) against the original inventory. Separately compare each [approved page](design-guide.md#use-the-approved-baseline) with a fresh capture of the implementation. Keep these full-page comparisons separate from the checks for each finding.

After the last authorized edit, take a checkpoint of the local files that determine the selected result. Include the component, stylesheet, consuming views, runtime styles, assets, configuration and relevant build inputs. Include uncommitted files. A scoped file manifest proves the bytes of the files it lists. Document dependencies that could not be bound and keep affected checks unverified.

```text
python scripts/implementation_evidence.py checkpoint PROJECT --source src/form.ts --source src/theme.css --out WORK/source.json
```

Use the resulting `sha256` in the ledger, test results and each capture measurement as `sourceSha256`. If it changes, reassess the dependencies, recapture affected states and rerun affected tests. Never relabel older evidence as a current observation. Preserve previous packages.

## Describe the observations

Add `sourceCheckpoint` and `testResults` paths to the [Phase 3 bundle descriptor](guided-records.md). Keep `testEvidence` and `visualEvidence` as lists of project-relative files. If a category is entirely blocked, link a written account of the gap. The ledger's `findings` cover exactly the final selected IDs. A row can report a subset of a finding's consumers verified using `checks`, a map from each selected check ID to its actual disposition. Use `implemented-unverified`, `blocked`, `failed`, `deferred`, `excluded` or `uninspected` with a reason for remaining gaps. Use `implemented: true` on a failed or incomplete finding only for a change actually applied.

For each verified pair include `selector` and `measurement`. The selector identifies the **current measured object**. If it differs from the audit's selector, retain the old address in `historicalSelector`. The measurement JSON follows this shape. Values below illustrate the fields:

```json
{
  "sourceSha256": "<checkpoint hash>",
  "context": "<same context object as this actual capture and approved comparison>",
  "image": {"path": "evidence/form.png", "sha256": "<actual image hash>"},
  "method": "disposable-local-fixture",
  "stateOrigin": "application-flow",
  "rasterScale": 1,
  "binding": {"path": "src/form.ts", "line": 12, "anchor": "className={saveClass}", "selector": "button.save"},
  "sample": {
    "viewport": {"width": 390, "height": 844}, "scroll": {"x": 0, "y": 0}, "pixelRatio": 2,
    "components": [{"tag": "button", "selector": "button.save", "bounds": {"x": 12, "y": 18, "width": 120, "height": 44},
                    "styles": {"font-size": "16px"}}]
  }
}
```

Use an object for `context`. Read the engine, fixture, state, viewport, theme, scroll and other applicable fields from the capture. Obtain `sample` from the local renderer using permitted read-only inspection. DOM selectors must resolve to the specific observed element. For a native output use its measured role, page coordinates, scale and `method: "native-render"`. `method: "authorized-ui"` is also supported. `rasterScale` is the number of saved image pixels per coordinate unit. A browser with device pixel ratio 2 can save a screenshot at CSS scale 1. `imageBounds` gives the complete crop in the same coordinate system as the object's bounds. A full viewport is assumed when omitted. Include `rootFontSizePx` on the measured object when comparing a relative font size. The helper rechecks image size, source anchor, selector, computed properties and crop bounds. The reviewer confirms that the real source produces that object, that the state was reached naturally and that the preserved content remains visible.

## Test real control behavior

The separate test results file contains `sourceSha256` and a `cases` array. Each case needs a unique `id`, `kind` (`automated` or `manual`), `status` and observed `result`. Passed and failed cases link their independent output using `evidence: {"path":"…","sha256":"…"}`. Reference the same output from the descriptor and the relevant finding's `testEvidence`. For a changed control, a passing case also records its `findingId`, `checkId`, `criterion`, `method`, `fixture` and `expected` result. An authorized UI path or disposable local fixture establishes control behavior. Leave a state blocked if it cannot be reached in that environment.

Use `skipped` only for a test the runner explicitly skipped. Record its reason in `result`. Keep `blocked`, `deferred`, `excluded` and `uninspected` separate. The progress summary counts each manual or automated case once. The PDF retains the automated test count.

On the finding, use `controlChecks` keyed by check ID. Within each consumer/check account for `enabled`, `unavailable`, `processing`, `selected`, `validation-error`, `recovery`, `repeat-activation`, `focus` and `keyboard`. For example `"processing":{"status":"passed","caseId":"save-in-progress"}` refers to a test that actually observed the busy state. For a visual state or focus pass include `appearance` on the case with its approved `ruleId`, current `selector` and measured `styles` for that rule. An observed genuinely unavailable control can pass its unavailable-state check. An environment that cannot produce that state records `"unavailable":{"status":"blocked","reason":"…"}`. Use `not-applicable` with a reason for a behavior the control does not have. Verify each changed control in every selected consumer; a missing applicable state keeps the corresponding finding incomplete.

Use any specialist sequence required by the project and recorded in the approved implementation plan. Keep the [implementation review](apply.md) and the owner's visual acceptance separate. `ownerAcceptance` defaults to pending. A different status (`accepted`, `partial`, `declined`) records the real `by`, `at`, `messageRef`, `scope` and `sourceSha256`.

## Security and regression results

Run the permitted security checks and regressions on the final local source.
Use `"purpose":"security"` and `"purpose":"regression"` on their respective test cases.
Each needs its own observed result and original output linked through the test index.
Include at least one passing case for each purpose. Every required case must pass.
Generic or earlier test passes cannot establish the missing checks.
Never change a result or remove a check to clear a gate.

## Check project QA requirements

Read the target project's rules before preparing the ledger. Record each unmet requirement in the ledger's `qaBlockers` list. For example, use `"qaBlockers": ["The project requires a keyboard test before QA."]`. Include required skipped cases and any missing required sign-off. Keep the reason until evidence resolves it. An empty list cannot override a project rule.

Missing comparisons, required tests, security checks, specialist reviews or unresolved feedback hold release.
Keep local acceptance pending until the owner accepts the verified result. This separate acceptance step occurs after the local review.
Always record independent project requirements. Never let a passing test imply visual acceptance.
Keep reports private unless requested. Follow the [Phase 3 review](phase3-summary.md).

## Prepare, inspect and bind the report

```text
python scripts/implementation_evidence.py prepare STATE DESCRIPTOR.json --out PACK/implementation-inputs.json
```

Run this after the final evidence is ready and before creating the report. The helper verifies the frozen approvals, selected scope, source and evidence. It writes the approved IDs, captions and artifact hashes, then prints the owner-facing `reportSummary` lines and a `Review SHA-256 …` line. Include every summary line as readable text in the PDF. Include the SHA-256 line in both the PDF and the release handoff. The summary points to the final inspection receipt for inspected PDF page counts. Identify the source checkpoint, version, proposed testing environment, scope, exclusions and remaining risks in plain language. Use a fresh version folder on revision.

For an explicitly authorized Phase 3-only request use `prepare-standalone PROJECT DESCRIPTOR.json --style-approval P1.json --fix-approval P2.json --out PACK/implementation-inputs.json`. The approval inputs are the existing frozen approval records in the format exported by `guided.py approval`. After inspecting the final PDF, use `verify-standalone` with the same project, descriptor and approval paths to print the final verification receipt. Preserve a historical approval's original identity and scope. For other legacy formats, check equivalent evidence manually and disclose which helper checks were unavailable. A receipt does not grant permission to start a phase or release anything.

Place each verified comparison's full reference and actual image together, at the same displayed scale. Include the labels **Approved reference** and **Actual implementation**. Use the `caption`, `findingId`, current `selector` and `source` from the prepared record on that PDF page. Cite historical selectors explicitly if useful. The helper matches embedded image pixels and placement when available. For an intentionally composed or flattened page, inspect the actual rendered PDF page and add a `comparisonReviews` entry to that page's `inspection.json` row with the finding ID (`findingId`), `checkId`, page raster `imageSha256`, `reason` and actual observations `bothImagesVisible`, `scaleMatches`, `objectsComplete`. This fallback reports reviewer inspection separately from a machine-matched embedded pair. An absent image remains a gap.

Render and inspect every final PDF page. Submit the finished package through the [guided completion event](guided-records.md). It compares the freshly recomputed report inputs to the prepared record, checks the PDF and handoff identity, and rechecks the final PDF inspection. Report approved groups implemented (including partial groups), selected pages, consumers and states actually verified, automated tests passed, inspected PDF pages, and the owner's acceptance separately. Carry forward gaps from the audit. These counts apply only to the selected implementation. If evidence is missing, show the gap and [recheck steps](guided-records.md#recover-a-blocked-report) first. Keep the report available. Ask about deployment only at the [release handoff](release.md) when the workflow, evidence and project rules permit it.
