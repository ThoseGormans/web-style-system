# One fictional maintenance task, three platforms

Use an authorized, isolated local folder and a separate output folder per profile. Start with the [frozen expectations](EXPECTATIONS.md) and the [portable review guide](../../skills/web-style-system/references/platforms.md). This exercise requires no real service, account, signing or client trust. The supplied HTML, SwiftUI and Compose designs are proposals. No cross-platform design decision follows from this example.

## Prepare and review the web exercise

From the repository root on a prepared host, follow the [web collection instructions](web/README.md). Use the repository's existing test environment. Replace the path placeholders, using absolute paths and a new project outside this repository.

```sh
python -B examples/verify-v8/prepare.py NEW_PROJECT
python -B tests/v8_web_check.py CAPTURE_OUTPUT
cd NEW_PROJECT
python -B SCRIPT/verify.py setup --host manual --plan v8.json
python -B SCRIPT/verify.py doctor
python -B SCRIPT/platform_review.py guide --task request --platform web --shared
python -B SCRIPT/platform_review.py import CAPTURE_OUTPUT/390x844-light
python -B SCRIPT/platform_review.py review
python -B SCRIPT/platform_review.py handoff --platform ios
python -B SCRIPT/platform_review.py handoff --platform android
```

SCRIPT is the absolute path of skills/web-style-system/scripts. Inspect .local/web-style-system/v2/dashboard.html offline. Verify the JSON export against dashboard-summary.v3.json. The base V2 training project supplies the standalone web setup and its existing reference scope only. The maintenance collector supplies separate platform observations. This standalone example does not establish a V2 page receipt for the maintenance form. Use a project with a valid web run and normal approved setup for end-to-end web lookup. Do not grant hooks for this demonstration.

The initial proposal lists three tasks on three platforms. Mapping is complete. Web-only evidence supports six outcome assertions, three overflow checks and one focus check. Nine visual references are pending separate approval. The other six platform tasks lack twelve native outcome observations. Expect 10/31 supported checks, three incomplete shared tasks, no confirmed shared task success and no native execution credit. The sample's native targets omit detailed accessibility expectations until defined and approved. Empty groups do not demonstrate support. A complete assessment must add those expectations and collect their evidence.

## Resume native collection

* [SwiftUI and XCTest](ios/README.md)
* [Compose and Android instrumentation](android/README.md)

Keep the same synthetic dataset. Update build, revision, sourceHash and control mappings to the actual build under review before import. Repeat setup after an approved plan change. Verify host metadata and the native action trace, then import the exported directory. Confirm the earlier web record remains intact and the missing platform stays Unverified. A platform-specific approved reference requires its own capture, version, context and decision ID. Do not promote the sample image into an approved reference.

## Limits and recovery

Use a separate disposable profile for each viewport. Do not enter private files or text. The supplied import reader can compare the recorded evidence but cannot establish who created it. Synthetic unit tests cover comparison behavior. They do not validate native apps. Direct speech remains deferred.

If import fails, preserve the original and inspect the bundle contract. A missing, corrupt or older submission receives no new credit. After publication problems rerun refresh. Preserve the journal and avoid deleting unrelated results. For disablement, remove the optional platforms member from a copy of the approved plan and repeat setup with its previous options. To return to the exact original training setup use the original plan.json. Re-enable using v8.json. Do not change trust, native projects or global settings as part of recovery.

## Independent controlled audit

Only with the trusted web exercise outputs generated locally, run the following from the repository root.

```sh
node tests/v8_web_access.cjs NEW_ACCESS_FOLDER
python -B tests/v8_audit.py CAPTURE_OUTPUT PROJECT_390/.local/web-style-system/v2 NEW_AUDIT_FOLDER
```

Use the matching 390 × 844 light import and a fresh directory outside Git. The audit reconciles the project summary, checks all five web profiles and performs independent reader probes in a temporary directory. Its separate dashboard copy labels the controlled results and never changes the normal project summary. K04 covers twelve seeded outcomes, K05 one scoped icon, K06 two other consumers, K07 four incident types over five fictional browser profiles and K08 four controlled decision probes. These samples are not a general safety guarantee. See the exported controlledTrial for individual counts and evidence IDs. K04–K08 remain Unknown on a normal report without this independent assessment. Do not treat simulated controls as actual project findings or release evidence.
