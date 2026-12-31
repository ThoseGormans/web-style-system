# Verify a page after editing

**Check my changes** runs the permitted page checks. The [Quick Design Check](../examples/quick-check/README.md) groups repeated differences and lists gaps. **Where did we leave off?** refreshes the handoff from saved evidence. Manual checks remain manual.

Ask **“Check this page against my approved design. Show me any differences on a phone and a computer.”**

Use this after you approve the design in Phase 1. The assistant checks the page without changing it. You can [check one edit](#the-short-request) or [set up checks after future edits](#manage-verify-after-page-edits). Missing views stay unverified.

## Phase 4 dashboard

In earlier four-phase reviews, Phase 4 creates the private dashboard at the handoff, even before you configure page checks. In V12, protection moves to Phase 5. Existing page checks continue under your saved settings. [Earlier release guide](process/04-release.md) · [V12 review phases](README.md#the-five-v12-review-phases)
Open **[Final results](FINAL-RESULTS.md)** for the one-page summary, detailed report and remaining findings. To check later edits, see the [protection status](TROUBLESHOOTING.md) and the suggested action.
The overview counts complete page comparisons separately from attempted checks.
Open **How we counted** to see timing and rollback evidence.
Expand **Edit history and technical details** to inspect earlier checks.
A recorded check can still find a problem. Open the comparison to see what needs attention.
[Report and email comparisons](../skills/web-style-system/references/visual-mismatch.md) use approved local renders and have separate counts.
Automatic checks require a working project trigger. The dashboard preserves any existing opt-out.

## Open the V3 dashboard

See [V4 verification](V4-VERIFICATION.md) for optional action pairs, scroll comparisons, accessibility evidence, migration and rollback.

After [project setup](../skills/web-style-system/references/verify-runtime.md), open
`.local/web-style-system/v2/dashboard.html`. The latest automatic check writes the dashboard
and `dashboard-summary.v3.json` together. The folder name and command remain compatible with V2.
Reload an open tab to see the next snapshot. To reconcile observations or rebuild the files, run this in the project root.

```sh
python -B .agents/skills/web-style-system/scripts/verify.py dashboard
```

1. Start with the revision, time and trigger. An automatic report can say Incomplete.
   The last verified edit may have a different source. Open the edit to inspect its evidence.
2. Check **Pages** for the known plan. A shared change follows each mapped import path.
   Excluded pages have no pass from that edit. **Issues** separates properties and lists confirmed returns.
   An import path establishes a dependency. Confirm causation separately.
3. Select **Trends** for totals, denominators and individual edits. Dates use inclusive UTC days.
   Use both dates for the preceding equal period. With no dates, the last ten compare with the previous ten when available.
   Use **Filters** to select a report producer or **Filter findings** for page, component or rule, status and run.
   Choose **All history** with no other time or producer filters to include baseline reviews and repeats.
4. Check **Performance** for comparable samples. Keep the edit, receipt, verifier and dashboard clocks separate.
   [Metric definitions and limits](../skills/web-style-system/references/verify-runtime.md#v3-counting-rules) explain missing values.

If an edit has no result, check the saved preference, `doctor`, the correct client, current installation
and matching native events. Restore the intended local build and dedicated driver if a capture failed.
Check disk space and permissions if publication failed. Keep the journal, receipts and frozen approvals.
Rebuild using the command above. A rebuild never captures a browser page. Review the current revision
after recovery and retain the earlier miss. Opening a saved file alone cannot detect later changes.

If a journal warning appears, treat the counts as a partial history. Keep the original files.
Check that the project, branch and local evidence folder belong together. Restore missing
records only from the same working copy and matching backup, then rebuild. A new full review
can document the current source. It cannot replace an earlier lost observation or prove its result.
If a folder is linked, use its real, authorized project path. Keep external directories out of scope.

[Fictional dashboard walkthrough](../examples/verify-v3/README.md)

## Check what actually runs

[Set up the project adapter and run diagnostics](../skills/web-style-system/references/verify-runtime.md).
[Try the shared table example](../examples/verify-v2/README.md) before changing any real application.

| Evidence | Meaning |
| --- | --- |
| Saved instruction | The assistant has a preference to follow. |
| Registered hooks | The project has an adapter. Trust and event delivery still need confirmation. |
| Active watcher | A local process is monitoring the selected source folders. |
| Current receipt | The run has a recorded outcome for that revision. Check each gap. |

If the host cannot run a hook, start the foreground watcher before editing.
If neither is available, use the exact manual command printed by the diagnostic.
Check the dashboard for missing receipts before reporting success.

## Check a result without another model turn

For the latest recorded result against the files on disk, run this from
the configured project root with the same Python and browser environment
as the verifier.

```sh
python -B .agents/skills/web-style-system/scripts/local-result.py
```

The command reads local evidence and checks the current source. It prints
JSON with the recorded outcome, Match, Adjust and Unverified counts,
affected and excluded pages, revision, run ID, observer and producer.
It leaves the journal and dashboard unchanged. It starts no model session,
opens no browser and creates no repeat, edit or receipt.

| Exit | Meaning | What to do |
| --- | --- | --- |
| 0 | Verified for the recorded scope | Check the named pages and comparison images. Owner acceptance remains separate. |
| 1 | Needs adjustment | Inspect the differences before authorizing fixes. |
| 2 | Incomplete | Resolve the missing evidence or scope before relying on the result. |
| 3 | Unavailable | No trustworthy current result was found. Wait for any active writer, check setup and the journal, then recheck if needed. |

Use this for a quick status question. It cannot verify an external build,
detect a changed live browser state or certify the whole project. A lookup
after reuse shows the original producer. Review the dashboard for repeat
history, gaps and prior problems. Keep the normal review for new edits.

Lookup checks the entire edit journal for ordering and missing observations.
For earlier V3-format edits with explicit branch and working copy ownership
and a result entry, it can skip reopening historical report files. An
unmatched result requires a full ownership check. The current receipt and
its evidence are validated again before returning. Use the dashboard
command to revalidate historical artifacts. A current scoped result
cannot establish the integrity of an earlier report.

The script ships with the skill. For an existing project, follow the
[upgrade procedure](../skills/web-style-system/references/verify-runtime.md#upgrade-or-remove)
and keep the journal, plan and approval files. Run the script from the
reviewed installation, adjusting the example path for a versioned directory.
To stop using it, return to the dashboard and diagnostic commands below.
The lookup itself needs no schema migration, new dependency or change of
preference.

Choose the local action that answers your question. Keep the normal automatic
checks on for edits. None of these actions changes owner acceptance.

| Question | Local action |
| --- | --- |
| What did the last edit report? | Open the dashboard and check the revision, trigger, affected pages and evidence. A saved snapshot only describes the recorded files. |
| Is a recheck pending? | Run `python -B .agents/skills/web-style-system/scripts/verify.py doctor` in the project root. Follow the recovery advice if setup, approval or evidence is missing. A diagnostic does not verify a page. |
| Can I recheck an already configured manual project? | Run `python -B .agents/skills/web-style-system/scripts/verify.py run`. Read the outcome, counts, affected pages and next action. Open the report for the visual comparisons. |

An unchanged passing review can return the same run ID with `reused` true.
Read `freshChecks` and `reusedChecks` before describing the result. Keep
unresolved checks visible and follow the prescribed recovery or full review
when required. Never use a manual result to count a missed automatic check.

## Manage Verify after page edits

Open your project in Codex and say “Use $web-style-system to start Phase 1.” Both guided and standalone Phase 1 can save a preference when the project and your request allow it. Read-only requests and opt-outs take priority. You can also activate the skill before Phase 1. When Verify is on, the project instructions include this line.

> Use $web-style-system to turn on Verify after every page edit for this project.

The assistant adds the rule once, preserves your other instructions and confirms the setting in chat.

> The Verify preference is on. Check the active trigger before relying on automatic checks.

Check the active trigger before the next edit. At the end of Phase 3, the assistant checks the setting again and adds a missing rule if the project allows it. If you’ve turned it off, it stays off.

The assistant tells you if it can’t save the setting because it has only a URL, the instructions are read-only or you’ve asked it to leave them alone. Installing the skill, asking for help or status, and running a one-time check all preserve your preference.

| Say this in your project | What happens |
| --- | --- |
| “Is Verify after page edits on?” | The assistant checks the saved preference. You can ask this before activating the skill. |
| “Turn off Verify after page edits.” | Automatic checks stop. You can still ask for a one-time check. Your choice carries over to later sessions and Phase 1 restarts. |
| “Turn on Verify after page edits.” | The saved preference returns. Check that the trigger is active. |

Codex usually reads `AGENTS.md` and Claude Code reads `CLAUDE.md`. If both assistants already read a shared file, save the rule there. Otherwise, each file has its own setting.

Automatic checks cover edits the assistant makes during a session. For edits made elsewhere, request a one-time check. If you installed `v0.3.1`, update from `main` to get this setting. [Update an older installation](BEGINNERS-GUIDE.md#update-an-existing-installation)

**What happens on your next edit**

1. Ask for the change as usual. The assistant checks the result in the local application each time it finishes an edit. If you say “try that again with the approved compact table,” it checks the revision too.
2. Look for **Approved reference** beside **Updated page**. The data, screen size, page state and scroll position should be comparable. When available, **Before this edit** shows what changed. If your chat can’t display the images, open them and the report from the links in the reply.
3. Check the scope. If you approved only the Save button, the comparison covers that button. The report flags missing approvals or references, a stylesheet whose digital fingerprint differs from the approved one, and any state the assistant couldn’t reach. Verify is read-only. You decide which fixes to authorize.

Changing a shared table, header or stylesheet brings every affected page into the review. Suppose Orders and Returns share a header and the test account can only open Orders. You’ll see the Orders result, labeled by page and state, and the report will list Returns as blocked.

## The short request

In Codex chat, enter the following request.

```text
$web-style-system verify
```

The assistant uses the page you’re working on and the approval saved in your project. If either is unclear, it asks you to identify it before judging whether the page matches.

In Claude Code, use `/web-style-system verify …`. The `verify` request runs in chat as part of the skill you installed. If your copy predates Verify, back it up and install the updated skill. With another assistant, load the complete skill before asking it to check a page. [Manual loading instructions](AI-COMPATIBILITY.md#assistants-without-a-skill-loader)

## A request with explicit inputs

Use the longer request to specify the page, approved version and checks. Replace the bracketed values with details from your project.

```text
$web-style-system verify [local URL/route] after my latest changes.

Use the approved Step 1 style pack at [path], version [version],
with approval decisions [path or IDs] and reference [path].
Read the project's current instructions and actual shared components.
Inspect [desktop/mobile viewports] and [relevant safe states], including
the page's full scroll range and any relevant dialogs or late-loaded text.

Keep this review read-only. Compare approved reference and actual output
at matching viewport, theme, state and scroll positions. Check typography,
colors, button roles, recognizable links, tables, forms and all applicable
approved components. Preserve copy, icons, meaningful fills, data and workflows.

Create PAGE-VERIFICATION.md, PAGE-VERIFICATION.pdf, page-verification.json
and comparison evidence in a fresh run folder following project privacy rules.
If fixes are needed, include AI-FIX-PROMPT.md with exact rule/object mappings.
Report matches, required adjustments, inaccessible states and missing rules.
Do not edit application source, commit, push or deploy.
```

Use your project’s approved sign-in process or ask for a browser handoff. Keep passwords and session details out of prompts and reports. Save raw evidence in a working folder excluded from version control. Review the documents and remove sensitive data before adding them to the project’s documentation.

## What the check means

The assistant inspects the running page using the browser tools and access you’ve authorized. It checks the styles the browser applies to the text itself. A button, for instance, can specify the right font size while its label uses a smaller one. Source code can help explain the difference. Confirming the match requires evidence from the rendered page.

| The report records | What to look for |
| --- | --- |
| Approved standard | Version, accepted rules and named exceptions, with the stylesheet and components they apply to. |
| Role of each item | Whether text serves as a heading (H1, H2 or H3) or body copy. Whether actions, links and tables use the appropriate style for their purpose. |
| Measured and approved values | Font, size, weight, color and other relevant properties side by side, with the design token or CSS class. |
| Result | Match, Adjust or Unverified, with evidence and a reason for any blocked check. |
| Visual comparison | The approved reference and actual page under comparable conditions, with callouts for specific items. |
| Tables and pagination | Borders, headers, rows and page controls for each table style. Page size options and navigation should work with the same filters and sort order. |
| Dates and money | Expected and displayed values for the user’s locale, time zone and the record’s currency. Look for evidence that timestamps are stored in UTC. A date-only value, such as an invoice due date, keeps its calendar day. |
| Interactions | Keyboard focus, validation messages and recovery. Confirming that a second click won’t save twice requires current local test results. Without that evidence, the check is Unverified. |
| Coverage | Screen sizes, page states, how far the assistant scrolled, other pages using the changed component and any checks it skipped. |

On a form where Save is the primary action, Cancel is an enabled secondary action. Each should match its approved button style. Even at the approved size, a label can get cut off. The report treats style, readability, accessibility and your acceptance of the change as separate questions.

The amount on an invoice can look right and use the wrong currency. Compare both the list and the detail view with the currency on the test record. During a read-only check, the assistant uses existing, authorized evidence for saved values. New submissions require separate permission to test locally with disposable data. [Component and formatting guide](../skills/web-style-system/references/component-standard.md)

Open the PDF for the illustrated review. The Markdown and JSON files keep the detailed results for later work. If the reference or actual view is missing, the comparison stays unverified. If a style rule is missing, the decision comes back to you. `AI-FIX-PROMPT.md` lists proposed corrections for your approval.

## Review, correct and check again

1. Review the comparisons, suggested changes and gaps in the PDF, even if the build passed.
2. Tell the assistant exactly which fixes you approve. You might say, “Use `$web-style-system verify and fix` for the reported heading/body font and button-color mismatches on this page, using approved rules [actual IDs]. Preserve layout, copy, icons and workflows. Keep other recommendations pending. Test locally and rerun verification.”
3. Check the new screenshots and test results from the local page. If the fix changes a shared style, look for results from each affected page or an explanation of what the assistant couldn’t check.

Each report should identify the exact source version checked, including local edits. You decide whether the page looks and works as intended. Creating branches, committing, pushing, running Actions and deploying all require separate authorization under your project’s rules.

For a broader review, request the [Phase 2 audit](process/02-audit.md). For a single page, see the [verification procedure](../skills/web-style-system/references/verify.md) and [prompt template](../skills/web-style-system/templates/VERIFY-PAGE.md).
