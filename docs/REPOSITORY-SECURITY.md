# Repository security checks

These checks cover the Web Style System repository and its downloadable packages. They use GitHub's free security features for public repositories and standard GitHub-hosted Ubuntu runners. The skill installer doesn't add these workflows to your application.

## What runs

| Check | Coverage | When |
| --- | --- | --- |
| Node tests | Runtime helpers, installers, reports and cases where a helper should refuse an operation | Pull requests, pushes to main, weekly and on demand |
| CodeQL | GitHub-managed JavaScript/TypeScript and Python analysis with extended queries | Pushes to default or protected branches and pull requests from this repository. Weekly scans start after a qualifying push or pull request following setup. |
| Gitleaks | Reachable Git history using upstream rules, with findings redacted | Pull requests, pushes to main, weekly and on demand |
| Python dependency audit | All direct and transitive packages in the documentation lockfile, which includes hashes | Pull requests, pushes to main, weekly and on demand |
| Dependency review | Fails if a change introduces a dependency with a known vulnerability rated low or higher | Pull requests |
| ClamAV | Checked-out source, images, PDFs and archives. Release, weekly and on-demand scans also cover published ZIP and PDF assets. | Pull requests, pushes to main, releases, weekly and on demand |
| Dependabot | Vulnerability alerts and proposals for security updates. It also proposes weekly version updates for Actions, Python and optional video tools. | GitHub monitoring and the configured update schedule |
| GitHub secret scanning and push protection | Supported provider-secret patterns | GitHub monitoring and pushes |

You can check the results of each run and see the security alerts available to your account. [Actions](https://github.com/ThoseGormans/web-style-system/actions) · [Security](https://github.com/ThoseGormans/web-style-system/security)

A new advisory can trigger an alert even if the source hasn't changed. Security fixes and dependency updates require review. Merges and deployments are manual.

## Before a merge

Work on `develop`. Both `develop` and `main` block deletion and force pushes. For `main`, open a pull request, bring it up to date and resolve the review threads. GitHub requires **Node tests**, **Secret scan** and **Dependency review** from GitHub Actions. Dependabot can propose fixes but cannot merge them.

Also review the Python audit, CodeQL and malware scan. These checks do not block a merge automatically. If the Python audit reports a package with no fixed release, keep the alert open, document the affected operation and check the next release. Do not suppress the advisory to make the build pass.

The [Pillow ImageMath advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) affects the image library in the document build. The direct requirements and the lockfile both pin Pillow, so GitHub can show two alerts for this one issue. The audit tests check our Python tools and skill scripts, including nested folders, for direct imports of `PIL.ImageMath` and `PIL._imagingmath`. This check cannot rule out use inside a dependency or a dynamic import. Keep the alerts open. When a patched version is available, upgrade both files together, rerun the audit and check the rendered PDFs.

## Execution boundaries and cost

The custom workflows run on standard `ubuntu-24.04` runners. Jobs time out and newer runs cancel those they supersede. The repository allows only specified official actions, each pinned to a full commit SHA. Changes to those pins require review.

Checkout discards credentials. Workflow tokens default to read-only access and can't approve pull requests. Pull requests from forks receive no repository secrets, and runs from external contributors require approval. The workflows don't use `pull_request_target`.

Standard hosted compute is free for public repositories. The custom workflows run only while the repository is public. They don't upload artifacts, cache dependencies, publish packages or use larger or self-hosted runners. [GitHub Actions pricing for public repositories](https://docs.github.com/en/billing/concepts/product-billing/github-actions)

GitHub manages CodeQL separately through its default setup, with standard runners and extended queries. The custom workflow controls don't govern how GitHub runs CodeQL. This setup excludes paid AI Scan, agentic autofix and paid secret-detection extensions. Classic Copilot Autofix is included for eligible public CodeQL alerts. Review any patch it suggests. [Classic Copilot Autofix](https://docs.github.com/en/code-security/concepts/code-scanning/autofix-for-code-scanning)

The repository has branch and version-tag protections, private vulnerability reporting and immutable releases. The setup adds no CODEOWNERS file or additional maintainer. Assistants still need the user's approval to create branches, merge or release.

## Understand the limits

- CodeQL and vulnerability databases check for known patterns and published advisories. A reviewer still needs to read the skill instructions and assess what they authorize.
- GitHub-managed CodeQL excludes pull requests from forks. A scan after setup, triggered by a qualifying push or a pull request from this repository, starts the weekly schedule. Keep only one CodeQL setup active. GitHub rejects uploads from an advanced workflow while managed setup is enabled. An authorized migration must disable managed setup and verify the replacement analysis. [Setup behavior](https://docs.github.com/en/code-security/concepts/code-scanning/setup-types)
- Gitleaks redacts findings and uploads no report. Both Gitleaks and GitHub push protection look for specific patterns, so private content can escape detection.
- ClamAV refreshes official signatures on every run. A failed update, stale signatures, a scan error, encrypted input or an exceeded scan limit fails the job. A successful scan means the files checked had no signature matches. Harmful files can still go undetected.
- The release downloader accepts only public ZIP and PDF files from this repository and redirects to GitHub's release CDN. It allows up to 25 MiB per file and 100 MiB in total, and neither extracts nor runs the files. Scheduled scans cover the latest release only and skip other file types.
- FreshClam or GitHub may rate-limit shared runners. If a download fails, the scan fails. ClamAV is initially advisory for merge protection while the project assesses the reliability of hosted scans.
- Package tests check the skill's behavior. Live assistant sessions, signed-in sites, browser rendering and visual acceptance of PDFs require separate checks.

## Maintain the dependency lock

`tools/requirements-docs.txt` lists the five direct packages for building documentation across platforms. `tools/requirements-docs.lock.txt` records the resolved versions and wheel hashes for CPython 3.13 on Ubuntu x86_64. If your platform needs different wheels, use the direct requirements to build PDFs locally.

The core Node helpers need no runtime npm packages. The optional [design guide capture tool](../skills/web-style-system/references/design-capture.md) uses a trusted local Playwright installation and Chromium. The Python dependency lock does not cover those tools.

When updating a dependency, follow these steps.

1. Review the proposed versions of the direct dependencies and any relevant advisories. Use a disposable Linux environment with Python 3.13 and no production credentials.
2. Resolve dependencies from PyPI using wheels only. With a reviewed installation of `pip-tools`, you can run the following commands.

   ```sh
   pip-compile --generate-hashes --no-emit-index-url --no-emit-trusted-host \
     --pip-args='--only-binary=:all: --index-url=https://pypi.org/simple' \
     --output-file=tools/requirements-docs.lock.txt tools/requirements-docs.txt
   python tools/check-audit-inputs.py
   python -m pip download --only-binary=:all: --require-hashes \
     --index-url https://pypi.org/simple --dest .local/docs-wheels \
     -r tools/requirements-docs.lock.txt
   ```

3. Review every transitive package and hash added, removed or changed. The input validator accepts exact versions and SHA-256 hashes and checks that the five direct versions match the manifest. It rejects URLs, VCS and editable installs, custom indexes and directives. Changing the set of direct dependencies also requires an explicit review of the policy and code.
4. Run the tests and `pip-audit==2.10.1` with `--strict --no-deps --disable-pip -r tools/requirements-docs.lock.txt` in an isolated audit environment. Before the audit, CI downloads the wheels to check that the lockfile covers all dependencies. It runs this check without installing the documentation packages or executing their build hooks.
5. If the update affects rendered documents, rebuild them and inspect every changed PDF page. Commit the reviewed manifest and lockfile together. Keep the pull request open if checks fail. [Process guide](README.md#rebuild-the-example-documents)

Dependabot can propose updates to the manifest or pinned actions, but it may produce an incorrect lockfile. If the lock check fails, regenerate and review the lockfile. Keep the check enabled and review each proposal before accepting it.

At least once a month and after security advisories, check the pinned Gitleaks version and checksum and the pip-audit bootstrap version against their official releases. Update version pins and verified checksums together.

## Report and respond

Use the private reporting process for vulnerabilities. [SECURITY.md](../SECURITY.md)

Inspect the alert, reproduce the issue with synthetic data, review the fix and rerun the relevant checks before merging. Keep real secrets out of issues and CI logs. Revoke an exposed credential with its issuer even if you've removed the file and later scans pass.
