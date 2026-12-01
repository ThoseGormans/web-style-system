# Cedar Studio - Stage 1 to Stage 2 handoff

[Example home](README.md) · [Human style standard](01-STYLE-STANDARD.pdf) · [Stage 2 guide](../../process/02-audit.md)

This is a project-filled **fictional demonstration prompt**. It can be used to audit the local Cedar Studio pages. The selected design and its approval are an illustrative scenario, not real approval for another project.

```text
Use $web-style-system for Stage 2: the Cedar Studio demonstration page audit.

Read this repository's current AGENTS.md, README and docs/process/02-audit.md.
Stay on the existing designated branch. This invocation authorizes a read-only
audit of the local fictional demo, not application edits or publication.

REFERENCE
Selected example standard: examples/cedar-studio/style-standard.json,
version 1.0.0, with the human guide at
docs/examples/cedar-studio/01-STYLE-STANDARD.pdf. The exact shared stylesheet is
examples/cedar-studio/styles.css. Compute its SHA-256 and compare it with the
binding recorded in the manifest before freezing the run. If a version, hash,
source or rule is missing/ambiguous, retain that gap; do not manufacture approval.
Label the reference and its approval as illustrative throughout this demo.
Both page variants use styles.css; the baseline also uses before.css to introduce
intentional defects. The expected design comes from the manifest/shared CSS,
not from treating baseline overrides as approved exceptions.

SCOPE
Audit the five baseline templates under examples/cedar-studio/before/:
overview.html, projects.html, project.html, invoices.html and settings.html.
Run npm run demo:site from the repository root. The loopback preview starts at
http://127.0.0.1:4369/examples/cedar-studio/before/overview.html. Do not navigate
to a guessed external Cedar Studio domain or use private application material.

Inspect each full scroll range at 1280 x 900 and 390 x 844 CSS pixels. Record the
actual browser engine, zoom and emulation limits. Resizing is not Safari testing.
Reconcile source/navigation discovery with the coverage ledger. Keep additional
discovered routes, roles and states as reviewed, blocked or uninspected with
reasons. Record finite dynamic-record coverage rather than claiming all records.

CHECKS
Compare H1/H2/H3/body roles; exact text-leaf font values; brand-color usage;
primary/secondary/destructive/selected/disabled controls; recognizable links;
data and financial/report table variants; form labels/help/errors; cards;
charts; icons/images; global header/footer and selected navigation.
Check the named symmetry groups, shared edges, gutters and responsive behavior
against the example's approved component-alignment scope. Inspect readable fit:
clipping, wrapping, overflow and footer clearance remain separate findings.
Keep legitimate named variants distinct. Never shrink body text to hide a fit
failure or infer a heading from its current font size alone.

PRESERVATION AND ACCESS
Use synthetic demo data only. Preserve text, values, icons, object/action order,
routes, validation and behavior. Navigate conservatively and do not submit a
business action. Open only safe untouched forms/dialogs, then cancel. Record
missing loading/error/empty/focus/dialog states rather than inventing passes.
Do not save credentials, sessions, identifiers or private captures.

OUTPUT
Create a fresh run folder under .local/cedar-studio-audit/; preserve older runs.
Produce PAGE-AUDIT.pdf, AFFECTED-PAGES.md and .html, page-audit.json and
CODEX-HANDOFF.md. Use stable finding IDs, real component/selector bindings,
observed/expected values, screenshot bounds, coverage dispositions, approval
state and verification conditions. Link every finding to the frozen reference.
Show annotated pages and explain each recommended change in plain language.
Keep the PDF readable with embedded images; render and inspect every page.
The seeded example ledger is examples/cedar-studio/page-audit.json. Read its
illustrative status and evidence scope; use your own newly executed ledger for
this run and preserve the sample rather than overwriting it.

Finish with the human PDF, actual coverage, pending decisions and a filled
Codex implementation prompt. Findings authorize no repairs, branch creation,
commit, push, Actions, deployment or claim of real owner acceptance.
```

For a real application, generate a new handoff containing its actual selected style version, approved property scope, project paths, access rules and fresh output location. Do not carry the fictional approval forward.
