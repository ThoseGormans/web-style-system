# Security policy

## Supported versions

Security fixes target the latest published **0.3.x** release. Earlier versions are not maintained. Install a reviewed release or commit and review updates before replacing an existing skill.

## Report a vulnerability privately

Use [GitHub's private vulnerability reporting form](https://github.com/ThoseGormans/web-style-system/security/advisories/new) to contact the maintainer, **ThoseGormans**. If that option is unavailable, open an issue asking for a private reporting channel **without vulnerability details, exploit code, private files or credentials**.

Include the affected version or commit, impact, reproduction steps using synthetic data, and any proposed fix. Share only the minimum information needed to reproduce the problem. If a credential was exposed, revoke or rotate it through its issuer; do not include the credential as proof.

Please coordinate disclosure with the maintainer while the report is assessed and a fix is prepared. Response and release timing depend on the issue and maintainer availability.

## What to report

Reports are welcome for issues such as:

- Skill instructions or handoffs that cause unauthorized actions, override project authority, or disclose private material.
- HTML, Markdown or PDF report injection; unsafe paths; credential or session leakage.
- Installer behavior that overwrites existing files or writes outside the selected destination.
- Vulnerabilities in bundled scripts or documentation-build dependencies.

Ordinary design suggestions and reproducible non-security bugs belong in Discussions or Issues. Keep private application content out of public reports.

## Safe use and review

The [repository security guide](docs/REPOSITORY-SECURITY.md) describes automated coverage, permissions and maintenance. CodeQL, dependency alerts, Gitleaks and ClamAV detect different classes of known issues; passing scans does not establish that an AI skill's instructions are safe. The maintainer reviews instruction changes and authorizes releases.

Treat skill instructions, supporting files and executable helpers as code that can influence an AI assistant's actions. Review unfamiliar revisions before loading or running them. Passing tests does not establish that instructions are trustworthy, grant tool access or authorize a push or deployment. The active environment and target project's instructions control access and execution.
