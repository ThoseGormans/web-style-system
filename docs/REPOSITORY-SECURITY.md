# Repository security checks

Web Style System uses GitHub's free public-repository security features and standard GitHub-hosted Ubuntu runners. These checks protect this repository and its downloadable packages. Installing the skill does not install these workflows into a target application.

## What runs

| Check | Coverage | When |
| --- | --- | --- |
| Node tests | Runtime helpers, installers, reports and refusal paths | Pull requests, main pushes, weekly, manual |
| CodeQL | GitHub-managed JavaScript/TypeScript and Python analysis, with extended queries | Default/protected branch pushes and in-repository PRs; weekly starts after a post-setup push or PR |
| Gitleaks | Reachable Git history using upstream rules, with findings redacted | Pull requests, main pushes, weekly, manual |
| Python dependency audit | All direct and transitive packages in the hashed documentation lock | Pull requests, main pushes, weekly, manual |
| Dependency review | Newly introduced known vulnerable dependencies; fails at low severity or higher | Pull requests |
| ClamAV | Checked-out source, images, PDFs and archives; published ZIP/PDF assets on release/manual/weekly runs | Pull requests, main pushes, releases, weekly, manual |
| Dependabot | Known vulnerability alerts, security-update proposals and weekly version-update proposals for Actions, Python and optional video tooling | GitHub monitoring and configured update schedule |
| GitHub secret scanning and push protection | Supported provider-secret patterns | GitHub monitoring and pushes |

See [Actions](https://github.com/ThoseGormans/web-style-system/actions) for actual run results and [Security](https://github.com/ThoseGormans/web-style-system/security) for alerts visible to your account. A scheduled scan can reveal a new advisory without any source change. Security fixes and dependency proposals require review; there is no automatic merge or deployment.

## Execution boundaries and cost

The checked-in custom workflows use standard `ubuntu-24.04` runners, job timeouts and cancellation of superseded runs. Their actions are pinned to full commit SHAs. The repository allowlist permits only specific official actions; updated SHAs still require review. Checkout does not retain credentials. Workflow tokens default to read-only and cannot approve PRs. Fork PRs receive no repository secrets, and external-contributor runs require approval. There is no `pull_request_target` execution. CodeQL uses GitHub-managed default setup with standard runners, separately from those custom workflows.

The custom workflows do not upload artifacts, cache dependencies, use larger or self-hosted runners, or publish packages. They are limited to public repositories to avoid accidentally relying on public-repository pricing after a visibility change. Those custom controls do not describe GitHub-managed CodeQL internals. CodeQL is configured for standard runners and extended queries on this public repository. [Standard hosted compute is free for public repositories](https://docs.github.com/en/billing/concepts/product-billing/github-actions); paid AI Scan, agentic autofix and paid secret-detection extensions are outside this setup. [Classic Copilot Autofix](https://docs.github.com/en/code-security/concepts/code-scanning/autofix-for-code-scanning) is included for eligible public CodeQL alerts and is distinct from paid agentic features; a suggested patch still needs review.

Branch and version-tag protections, private vulnerability reporting and immutable releases remain in place. No CODEOWNERS file or additional maintainer is introduced. Workflow changes never grant an assistant permission to create branches, merge or release outside the user's approval.

## Understand the limits

- CodeQL and vulnerability databases cover recognized patterns and published advisories. They do not assess the full meaning of skill instructions or replace review of authorization boundaries.
- GitHub-managed CodeQL excludes fork PRs. An initial setup scan does not start its weekly schedule; a later push or in-repository PR scan must trigger first. Do not publish an advanced CodeQL workflow while managed setup is enabled: GitHub rejects those competing uploads. A future authorized migration must disable managed setup and verify the replacement analysis. [Setup behavior](https://docs.github.com/en/code-security/concepts/code-scanning/setup-types)
- Gitleaks is pattern detection, with redacted findings and no report upload. GitHub push protection covers supported provider patterns. A clean result is not proof that arbitrary private content cannot exist.
- ClamAV uses official signatures refreshed on each run. Updates, scan errors, stale signatures, encrypted inputs and exceeded scan limits fail the job. Its result means no signature was found within the successful scan's coverage, not proof that a file is harmless.
- Release downloads accept only this repository's public ZIP/PDF assets and GitHub release CDN redirects. Downloads are bounded to 25 MiB per asset and 100 MiB total. Files are not extracted or executed by the downloader. Unrecognized release types and historical releases are outside its scheduled latest-release coverage.
- FreshClam or GitHub can rate-limit shared runners. A failed download is reported as a failure, never as a clean scan. ClamAV is initially advisory for merge protection while hosted reliability is assessed.
- Tests validate package behavior. They do not claim live client, authenticated website, browser or PDF visual acceptance.

## Maintain the dependency lock

`tools/requirements-docs.txt` is the five-package, cross-platform documentation setup. `tools/requirements-docs.lock.txt` contains the resolved dependencies and wheel hashes for **CPython 3.13 on Ubuntu x86_64**. Other platforms may need different wheels; use the direct requirements for local PDF setup on those platforms. The runtime Node helpers have no npm dependencies.

For a dependency change:

1. Review the proposed direct pins and relevant advisories. Use a disposable Linux/Python 3.13 environment without production credentials.
2. Resolve from PyPI using wheels only. For example, use a reviewed `pip-tools` installation in that environment, then run:

   ```sh
   pip-compile --generate-hashes --no-emit-index-url --no-emit-trusted-host \
     --pip-args='--only-binary=:all: --index-url=https://pypi.org/simple' \
     --output-file=tools/requirements-docs.lock.txt tools/requirements-docs.txt
   python tools/check-audit-inputs.py
   python -m pip download --only-binary=:all: --require-hashes \
     --index-url https://pypi.org/simple --dest .local/docs-wheels \
     -r tools/requirements-docs.lock.txt
   ```

3. Review every added, removed or changed transitive package and hash. The restricted input validator accepts exact pins and SHA-256 hashes, rejects URLs, VCS/editable installs, custom indexes and directives, and verifies that the five direct versions agree. Changing the direct package set requires an explicit policy/code review too.
4. Run the tests and `pip-audit==2.10.1` with `--strict --no-deps --disable-pip -r tools/requirements-docs.lock.txt` in an isolated audit environment. CI downloads wheels to verify the complete dependency closure before this audit; it does not install documentation packages or execute their build hooks.
5. For changes that affect rendered documents, rebuild and inspect every changed PDF page as described in the [process guide](README.md#rebuild-the-example-documents). Commit the reviewed manifest and lock together. Keep the PR open if checks fail.

Dependabot can propose manifest or Action-pin updates; it may not regenerate this custom hash lock correctly. A failing lock check requires regeneration and review, never removal of the guard. Its proposals do not authorize automatic acceptance. The inline Gitleaks version/checksum and pip-audit bootstrap pin require periodic manual review against official releases. Review those scanner versions at least monthly and after security advisories; update pins and verified checksums together.

## Report and respond

Follow [SECURITY.md](../SECURITY.md) for private reporting. Inspect an alert, reproduce it with synthetic data, review the fix and rerun relevant checks before merging. Never paste a real secret into an issue or CI log. Revoke exposed credentials at their issuer; removing a file or passing a later scan does not revoke them.
