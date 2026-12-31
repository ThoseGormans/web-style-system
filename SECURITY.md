# Security policy

## Supported versions

Security fixes cover the latest published 0.3.x release. Earlier versions are no longer maintained. Review the release or commit before installing it or replacing an existing copy of the skill.

## Report a vulnerability privately

Contact the maintainer, ThoseGormans, through [GitHub's private vulnerability reporting form](https://github.com/ThoseGormans/web-style-system/security/advisories/new). If the form is unavailable, open an issue asking for a private way to report the problem. **Keep vulnerability details, exploit code, private files and credentials out of the public issue.**

In your private report, include the affected version or commit, the impact, steps to reproduce the issue with synthetic data and any fix you suggest. Share only what's needed to reproduce the problem.

If a credential was exposed, revoke or rotate it with the issuer. Never include the credential as proof.

Please coordinate disclosure with the maintainer while they assess the issue and prepare a fix. Response and release times depend on the issue and the maintainer's availability.

## What to report

Use the private channel for issues such as these.

- Instructions or handoffs that lead an assistant to take unauthorized actions, override project rules or reveal private material.
- Injection into HTML, Markdown or PDF reports, unsafe file paths, or leaks of credentials or session data.
- An installer that overwrites existing files or writes outside the selected destination.
- Vulnerabilities in bundled scripts or dependencies used to build the documentation.

Use Discussions or Issues for design suggestions and reproducible bugs unrelated to security. Keep private application content out of public reports.

## Safe use and review

Keep browser sessions, cookies, network recordings, private keys and customer screenshots outside the project. Git ignores common filenames, but renamed files and tracked files can still be published. Check every file before sharing it. Use [GitHub's no-reply address](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address) for public commits.

Review unfamiliar skill instructions, supporting files and helpers as you would code. They can influence what your assistant does. Your environment and project rules determine which tools it can use and which actions you authorize, including pushes and deployments.

CodeQL, dependency alerts, Gitleaks and ClamAV check for different kinds of known issues. Even when tests and scans pass, the instructions still need review. The maintainer reviews instruction changes and authorizes releases. The [repository security guide](docs/REPOSITORY-SECURITY.md) covers the checks, their permissions and how to maintain them.
