# One shared defect, three tables

Use the [fictional V2 fixture and Chromium procedure](../verify-v2/README.md) in a fresh disposable copy. Follow its native preflight and training reference setup, including the dedicated loopback driver and inactive watcher. After setting up the training plan and before the ordinary edits, run

```sh
python -B .agents/skills/web-style-system/scripts/governance_decisions.py enable
python -B .agents/skills/web-style-system/scripts/governance_decisions.py guide --page orders
python -B .agents/skills/web-style-system/scripts/verify.py run --full
```

This manual baseline stays Incomplete because About lacks approval. The three tables should Match. Keep the setup and manual runs separate from native proof. In separate ordinary turns request 14 px, restoration to 16 px, then 15 px with the driver stopped. Independently record edit hashes and times. Expect one automatic receipt per turn with three Adjust under one shared cause, three fresh Match, then three Unverified. Inspect each receipt and the Stop and PostToolUse records. Restore service, check interruption separately and verify a fresh recovery.

For manual experimentation in another disposable project, change the shared header to 14 px. Run the installed verifier twice. Expect new evidence twice and no new owner request. Create a private proposal.json outside the site directory, choosing a future UTC expiry.

```json
{"kind":"exception","rule":"TABLE-01","pages":["orders"],"reason":"Fictional exercise","expires":"2032-05-02T00:00:00Z"}
```

```sh
python -B .agents/skills/web-style-system/scripts/governance_decisions.py preview --proposal proposal.json
python -B .agents/skills/web-style-system/scripts/governance_decisions.py record --proposal proposal.json --reviewed HASH --owner "Fictional owner" --fictional-consent
python -B .agents/skills/web-style-system/scripts/local-result.py
```

Replace HASH with the exact reviewed digest. Confirm three Adjust and two active views. To revoke, change kind to revoke and replace expires with target set to the recorded exception ID. Preview and record again. Expect three active views. Restore the CSS and verify twice for fresh evidence then passing reuse. Reintroduce the problem to see recurrence. Follow [decision and cleanup instructions](../../skills/web-style-system/references/verify-runtime.md#continuous-design-governance). These fictional exercises cannot record David's approval.
