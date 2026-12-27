# Get your review moving again

[Owner guide](BEGINNERS-GUIDE.md) · [Install or update](INSTALLATION.md) · [Developer guide](PROJECT.md)

## Find your results

Ask “Show me my latest review and what still needs attention.” If your [V12 review](README.md) is waiting for an independent check, your approval is saved. You do not need to start again. After the release phase, open **Final results** in your [private dashboard](FINAL-RESULTS.md) for the summary and both PDFs. You can receive results even if the changes stayed on your computer. If a report is missing, ask which check or tool blocked it.

## Read the first line of the dashboard

| Automatic checks | What it means | Next action |
| --- | --- | --- |
| **Active** | The latest edit has a complete automatic comparison at refresh. | Check the results for differences. |
| **Configured** | The assistant found the setup. It still needs evidence for this session. | Make 1 authorized test edit and check the result. |
| **Manual** | Checks run on request. | Ask the assistant to check this page. |
| **Attention required** | A check, instruction or evidence file needs review. | Follow the action beside the status. |
| **Disabled** | The project has an opt-out. | Request a manual check or explicitly turn checks back on. |

Reload the dashboard after a check. **Active** describes a recorded comparison.
A difference still needs review. A saved file cannot monitor a stopped assistant.

## Resolve a setup problem

| Symptom | What to do |
| --- | --- |
| The assistant cannot find the package | Check the selected project and assistant. Reopen the project after installation. |
| 2 copies appear | Identify the copy your assistant loads. Keep your backups outside its active folders. |
| The installer finds local changes | Compare the copy with its original checkout. Keep all local edits. |
| An upgrade stopped | Confirm the old process stopped. Run the installer with `--recover`. Keep all saved copies. |
| The new version needs to be removed | Use `--rollback` from the reviewed checkout. Check the restored version. |
| A tool is missing | Review the [requirements](INSTALLATION.md#before-you-start). Ask before installing any dependency. |
| The same question returns | Check the project and the saved review. Resume that review. A changed proposal needs a new decision. |
| A page is missing | Ask the assistant to check routes, roles, page states and shared components. |
| A comparison says **Unverified** | Supply the approved reference and a matching current view. |
| A report or email has no preview | Provide both authorized local renders. Keep test messages unsent. |

## Check the project safely

1. Ask the assistant to check the current project and saved approvals.
2. Review any changed instruction beside the proposed rule.
3. Request a new check of the affected view.
4. Open the dashboard again.

[Developer checks](../skills/web-style-system/references/verify-runtime.md#confirm-execution) · [Restore an installation](../skills/web-style-system/references/installation.md#update-or-restore)
