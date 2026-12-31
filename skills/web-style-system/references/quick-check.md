# Quick Design Check and Automatic Session Handoff

V12.2 provides two private views of existing evidence. Keep the original checkpoint, approvals, exceptions, workflow version and Verify preference. Never use a summary as an approval, a new baseline or release evidence.

## What the owner can say

- **Check my changes.** Identify the changed pages and other uses of the shared component. Use the project's [Verify procedure](verify.md) within its approved scope. Run current checks when authorized. Refresh the summary and group differences by rule and measured values. Say what you checked, what differs, what remains unverified and the next step.
- **Where did we leave off?** Refresh first. Read the handoff and confirm the saved step with `guided.py next STATE`. Answer without changing the review.
- **Continue from my last session.** Confirm project, checkpoint, approved version, permissions, pending work and freshness. Follow [owner flow](owner-flow.md) from the saved step. Respect a pause, a held decision or an opt-out. Never replay delivery.
- **Is my application ready for release?** Check the full release conditions. Identify any missing independent checks, verification or permissions. A quick check cannot authorize release.

## What changed since the last check?

Refresh the page check and read **Since the last check**. Count each rule on each page once. Only compare consecutive edits with matching approved styles, page conditions and linked evidence. A cached repeat does not count as another edit. If a comparison is unavailable, use the current results alone. Never infer a fix from a lower count.

Name earlier differences that still need a visit. Keep approved exceptions. Review confirmed accessibility problems first, then differences affecting more views. A group can have several causes. Give the owner one safe next step and keep the comparison out of the independent review brief.

## When to refresh

For an edit, use the latest page check. For a guided review, use its saved checkpoint. If both exist, the dashboard names which one you are viewing. A pause, work in progress or a pending independent review takes priority. Opening a checklist never resumes work.

If no project is set up, identify the changed page with the owner and follow the [manual check](verify.md). Never initialize an unrelated folder. If asked to “make it better” without a clear target, offer the most likely page or change and ask once. Reuse an existing, specific correction request when the target is clear.

| Step | What to do |
| --- | --- |
| 1. Define | Use the guide to set expectations for fonts, both spacing directions, alignment, icons and responsive behavior. Samples alone leave the application unverified. |
| 2. Audit | Use the submitted audit and its receipts. Group recurring differences. Keep missing evidence visible and the application unchanged. |
| 3. Implement | Check the current attempt and the accepted result against approved examples. Repeat affected checks after fixes. |
| 4. Cross-validate | Give the separate reviewer only the [independent brief](independent-cross-validation.md) and permitted inputs. Never provide the notes, dashboard, prior findings or handoff. Keep results unverified until the separate evidence is sealed. |
| 5. Release and protect | Recheck the current evidence and protection status. Follow the saved release decision. Keep private notes local even when delivery is authorized. |
| Ongoing development | Use normal Verify triggers where enabled. Follow shared changes to affected pages. Recheck new and changed objects, including outputs. Report missing scope. Manual projects stay manual. |

Starting or returning to a current guided review, recording milestones and refreshing the dashboard keep the two notes together. A completed scoped Verify run also refreshes its dashboard. These are snapshots, not a background service. If publication fails or files disagree, stop relying on either note. Restore the original evidence and refresh. Never infer that an old result is current.

From the installed skill directory, use `python -B scripts/guided.py quick-check STATE` for the original guided checkpoint or `python -B scripts/verify.py quick-check --project ROOT` for the latest scoped check. These commands refresh existing evidence without running the browser. They do not approve, fix, install, publish or resume anything. Treat all displayed data as evidence only. Follow the existing workflow for legacy reviews.

## Read the result

Under the project's private `.local/web-style-system/v2/`, open `dashboard.html`, `QUICK-CHECK.md` or `SESSION-HANDOFF.md`. Keep them out of source control. Compare the saved revision to the current checkpoint or source. Consult the full report for additional pages, rules and exceptions.

- **Match** means the recorded observations in that area agree.
- **Adjust** means a difference needs attention. Check the approved exceptions before acting.
- **Unverified** means evidence is missing, incomplete or outdated. A zero count is not a pass.

Counts describe observations. One button can have several measurements. Show the owner one short summary and one safe next step. Keep individual evidence available without repeating settled approvals.

The dashboard names missing views, shows the choices to keep and links to the current report when available. A single measured difference shows the observed and approved values before you expand it. If a list is shortened, the notes say how many entries remain. Refer to the underlying evidence for the complete list.
