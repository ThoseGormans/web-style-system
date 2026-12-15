# Optional enterprise review

Use only an explicitly selected private [V9 registry](portfolio.md). Never discover neighboring checkouts, copy another application's decisions, change Verify preferences or install a service. The existing package commands and all four phases remain available without enrollment.

## Define

Use the trusted package scripts folder, Python 3.12 with bytecode writes off and absolute paths. Before upgrading, retain verified local backups of the registry, policy journal, package and each project's evidence. Keep originals private. Install only into a separately approved location. There is no bulk migration. Use the existing V9 application IDs and verify the checkout before every decision.

`python -B enterprise_policy.py STORE enable` starts an empty local catalog. This package has no enterprise identity provider. When proof of identity is absent, protected actions remain blocked. The only writable decision exercise supplied here is explicitly fictional. For a fresh disposable fictional registry use `enable --fictional`. This is an immutable simulation choice, never real consent. Never attach simulations to a real registry.

Draft one version with purpose, severity, expected properties, rule, exact pages and platform, responsibility, dependencies, invited application IDs, effective and review times in UTC, reason, evidence and remedy. Preview before recording. Save the exact reviewed digest. Author, reviewer and owner act separately. Adoption is per application. A catalog entry cannot grant source changes, repair authority or publication. Use the existing primary approved rule in the same scope. An incompatible approved value requires new evidence and approval, never an automatic update.

## Audit

Run these commands from the trusted scripts directory. Store outputs only in the private local review area.

```text
python -B enterprise.py STORE lookup --policy headers v1
python -B enterprise.py STORE lookup --app APP_ID
python -B enterprise.py STORE refresh --policy headers v1
python -B enterprise.py STORE snapshot
python -B enterprise.py STORE dashboard --policy headers v1
```

Lookup validates current original records. The policy argument selects an adoption denominator. It does not narrow application obligations. Refresh writes a separate enterprise-snapshot.v10.json. Snapshot shows earlier observations and checks current decision history. Refresh after a time boundary or changed binding. A saved view cannot establish present compliance. Open enterprise.html privately. It can contain actual screenshots and decisions. Inspect the application, original verification result, relevant approved and actual images and missing checks before acting. Existing portfolio and platform views remain separate.

Use `python -B enterprise.py STORE review --app APP_ID --policy headers v1` for a freshly calculated review proposal. In a fictional store only, repeat with `--reviewed DIGEST --fictional-owner Owner` to record it. The next comparable review can show a change. A changed checkout or adoption invalidates comparison. An exception requires a current eligible failure, its exact evidence ID, risk, reason, mitigation and UTC expiry. Read the raw failure even when the governance decision permits it.

## Implement

Use the original application workflow and only its explicitly authorized correction mode. Reverify consumers after activation or recovery. Missing, ambiguous or incompatible proof is Unverified. Restore a prior policy using a reviewed rollback event for one application. Never restore a file from another checkout or edit past approvals. Changes to a shared component still require separate proof per consumer.

## Release

Review results confer no publishing permission. For a fictional local export, use an explicit application list. Repeat --app for additional applications. Keep the preview outside the checkout. In PowerShell use the following in a private working directory with a trusted absolute script path substituted for SCRIPT.

```powershell
python -B SCRIPT STORE preview --app APP_ID --fictional-owner Owner | Set-Content -Encoding utf8 review.json
Get-Content -Raw review.json
Get-Content -Raw review.json | python -B SCRIPT STORE export --app APP_ID --fictional-owner Owner
```

The writer rechecks the selected application set and decision state. The ZIP contains summary.html, manifest.json and checksums.json. Confirm the files against the reviewed preview. Identifiers are pseudonymous and may remain linkable. No raw captures, labels, personal notes or local paths should be included. The archive is a snapshot. Never upload or email it.

## Disable and recover

Use `python -B enterprise_policy.py STORE disable`. Keep the private journal for recovery. The V9 workflow remains usable, and pre-existing exported files stay private. Re-enable only with the original mode. Restore a last known-good matching package if an upgrade fails. After an interrupted write preserve original evidence, verify registry identity and journal continuity, and retry from a fresh preview. Use refresh for a damaged derived snapshot. A damaged decision journal needs an independently trusted backup and explicit reconciliation. Never manufacture replacement consent. Local filesystem administrators can rewrite checksums and records. They are not cryptographic proof of identity.
