"""Build one short owner message from the verified, private Phase 2 record."""

from hashlib import sha256
import json
import re

PROMPT = ("I approve Phase 3. Apply only the fixes in this summary. Use the shared stylesheet. "
          "Preserve all decisions and exceptions. Test the changes locally. Do not commit, push, merge or deploy.")
SCOPE = ("Local presentation changes only. Apply the frozen style values only to the listed checks "
         "within both Phase 1 scopes. Preserve all exceptions, behavior and data. No merge or deployment.")


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def plain(value, default="", limit=55):
    """Display names only. Never interpolate raw findings, free-form notes, paths or markup."""
    if not isinstance(value, str) or not re.fullmatch(r"[\w ,.’'&%+()→–—-]+", value):
        return default
    name = " ".join(value.split())
    if len(name) > limit or "_" in name or re.search(r"\b\w+\.\w{2,}\b", name):
        return default
    return name or default


def color_name(value):
    color = str(value).strip().lower()
    names = {"#000":"black", "#000000":"black", "#fff":"white", "#ffffff":"white",
             "#f00":"red", "#ff0000":"red", "#00f":"blue", "#0000ff":"blue", "#008000":"green"}
    if color in names.values():
        return color
    return names.get(color, "approved")


def standards(rules, exceptions):
    rows = []
    for rule in rules:
        if rule["id"] in exceptions or rule["rule"].get("exception"):
            continue
        name = plain(rule["description"], "Other approved styles")
        values = rule["expected"]
        terms = []
        size = str(values.get("font-size", ""))
        if re.fullmatch(r"\d+(?:\.\d+)?px", size):
            terms.append("Text size " + size[:-2] + " pixels")
        weight = str(values.get("font-weight", ""))
        if weight in ("bold", "700", "800", "900"):
            terms.append("bold")
        if "color" in values:
            terms.append(color_name(values["color"]) + " text")
        if "background-color" in values:
            terms.append(color_name(values["background-color"]) + " background")
        if any(k.startswith(("padding", "margin", "gap")) for k in values):
            terms.append("approved spacing")
        description = ", ".join(terms) or plain(rule["rule"].get("useWhen"), "Keep the approved appearance")
        row = [name, description]
        if row not in rows:
            rows.append(row)
    if len(rows) > 6:
        rows = rows[:5] + [["Other approved styles", "Keep all remaining agreed choices"]]
    if not rows or exceptions:
        rows.append(["Exceptions", "Keep the agreed differences"])
    return rows


def limitations(audit, counts):
    run = audit["run"]
    scope = audit["scope"]
    sources = [s["status"] for s in scope["discoverySources"]]
    if (run["kind"] != "audit-results" or run["status"] not in ("complete", "complete-with-gaps")
            or counts.get("uninspectedChecks") or counts.get("uninspectedPages") or "not-inspected" in sources
            or any(p.get("disposition") == "not-inspected" for p in audit["pages"])):
        raise ValueError("Finish available inspections and document actual barriers before owner review.")
    gaps = []
    if not counts["reviewedChecks"]:
        gaps.append("I could not fully check any screen.")
    if not scope["discoveryComplete"] or "blocked" in sources or counts.get("unmappedConditions"):
        gaps.append("I could not confirm that every page and view was covered.")
    if counts.get("blockedChecks") or counts.get("partialChecks"):
        names = [plain(p["name"]) for p in audit["pages"] if p.get("disposition") in ("blocked","partially-reviewed")
                 or any(c["disposition"] == "blocked" for c in p["checks"])]
        names = ", ".join(n for n in names[:3] if n)
        gaps.append(f"I could not check all views of {names}." if names else "Some views were unavailable or incomplete.")
    if counts.get("excludedChecks"):
        gaps.append("The audit excludes the areas you left out.")
    visual = counts.get("visualAudit")
    if visual:
        if visual["limits"]:
            gaps.append("Some views or individual details still need evidence. See the comparison for the limits.")
        if visual["findings"]:
            changes = sum(len(f["occurrences"]) for f in visual["findings"])
            gaps.append(f"Measurements outside the approved standard · {changes}.")
    objects = counts.get("objectReview") if not visual else None
    if objects and (objects["open"] or not objects["scopeKnown"]):
        if objects["total"]:
            gaps.append(f'{objects["verified"]} of {objects["total"]} recorded objects matched.')
        if objects["open"]:
            verb = "needs" if objects["open"] == 1 else "need"
            gaps.append(f'{objects["open"]} still {verb} review.')
            for row in counts.get("objectResults", []):
                size = row["differences"].get("font-size")
                if size and all(re.fullmatch(r"[0-9]{1,4}(?:[.][0-9]{1,6})?px", str(size[k]))
                                for k in ("actual", "expected")):
                    gaps.append(f'One label measures {size["actual"]}. Its target is {size["expected"]}.')
                    break
        if not objects["scopeKnown"]:
            gaps.append("Some objects lack complete evidence.")
    if run["status"] != "complete" and not gaps:
        gaps.append("I could not verify every view.")
    return gaps


def prepare(audit, counts, style, *, previous=(), questions=None, audit_only=False):
    gaps = limitations(audit, counts)
    rules = {r["id"]:r for r in audit["style"]["rules"]}
    retained = set(style.get("retainedExceptionIds", []))
    prior = {}
    for decision in previous:
        for key in decision["members"]:
            old = prior.get(key, {})
            if old.get("choice") not in ("retained","rejected","deferred") and (
                    not old or decision["choice"] != "pending"):
                prior[key] = decision
    checked = {c["id"] for p in audit["pages"] for c in p["checks"] if c["disposition"] == "reviewed"
               and all(item["status"] in ("complete","not-applicable") for item in c.get("coverage",{}).values())}
    fixes, open_ids, held, affected, priority = {}, set(), [], {}, {}
    protected = set(counts.get("objectHolds", ()))
    for finding in audit["findings"]:
        key, rid = finding["id"], finding["ruleId"]
        decision = prior.get(key, {})
        choice = decision.get("choice","pending")
        status = finding.get("recommendationStatus","pending")
        rule = rules.get(rid, {})
        if (status in ("deferred","rejected","retained") or choice in ("deferred","rejected","retained")
                or rid in retained or rule.get("rule",{}).get("exception") or finding["classification"] == "exception"):
            continue
        affected[key] = plain(rule.get("description"), "other styles")
        pair = finding.get("comparison", {})
        if (key in protected or rid not in style["ids"] or rid not in rules or rule.get("priorApproval") or rule.get("exceptions")
                or rule["rule"].get("binding","css") != "css" or not finding["expected"].get("styles")
                or choice not in ("pending","approved") or finding["classification"] != "confirmed"
                or not pair.get("reference") or not pair.get("current") or pair.get("gap")
                or not finding["checkIds"] or not checked.issuperset(finding["checkIds"])):
            held.append(key)
            continue
        scopes = [style["scope"], style.get("decisionScopes",{}).get(rid), decision.get("scope"),
                  finding.get("recommendationDecision",{}).get("scope")]
        scope = " AND ".join(dict.fromkeys(s for s in scopes if s))
        fixes[key] = dict(id=key, scope=scope, correction=finding["recommendation"],
                          verification="Compare all listed views with the approved reference. Test affected flows.",
                          checkIds=finding["checkIds"])
        if finding.get("priority") == "high":
            properties = finding["expected"]["styles"]
            priority[key] = ("text size" if "font-size" in properties else
                             "colors" if "color" in properties or "background-color" in properties else "appearance")
        if status == "pending" and choice == "pending":
            open_ids.add(key)
    if questions is None:
        questions = []
    if not isinstance(questions, list):
        raise ValueError("Supply one list of outstanding clarifications.")
    asked = set()
    for q in questions:
        ids, question = q["members"], q["question"]
        if (not isinstance(question,str) or not isinstance(ids,list) or not ids or len(set(ids)) != len(ids) or not open_ids.issuperset(ids)
                or question.casefold() in asked or not question.endswith("?") or not plain(question[:-1], limit=110)
                or re.search(r"\b(?:approv\w*|authorize|implement\w*|proceed|continue|phase)\b", question, re.I)
                or set(q) - {"members","question","example"} or ("example" in q and not plain(q["example"],limit=90))):
            raise ValueError("Ask only distinct, unresolved scope questions in plain language.")
        asked.add(question.casefold())
        open_ids.difference_update(ids)
    review = dict(plainLanguage=True, standards=standards(rules.values(),retained), limitations=gaps, fixes=fixes, affected=affected,
                  held=held, priority=priority, questions=questions, auditOnly=audit_only, answered=False)
    if "objectReview" in counts:
        review["styleGroups"] = {f["id"]: f["ruleId"] for f in audit["findings"] if f["id"] in fixes}
    if "visualAudit" in counts:
        from visual_audit import progress
        review["visualProgress"] = progress(counts["visualAudit"]["coverage"]["measurements"])
        names = {p["id"]:plain(p["name"],"Reviewed page") for p in audit["pages"]}
        locations = review["locations"] = {}
        visual = counts["visualAudit"]
        for finding in audit["findings"]:
            if finding["id"] not in fixes:
                continue
            cid = finding["checkIds"][0]
            ctx = visual["checks"][cid]["context"]
            size = ctx["viewport"]
            fields = [names[finding["pageIds"][0]], plain(finding["object"],"reviewed item"),
                      f'{size["width"]} × {size["height"]}']
            fields.extend(plain(ctx.get(k)) for k in ("system","viewId","state","role","theme","fixture"))
            for key,value in ctx.get("visualContext",{}).items():
                label = {"zoom":"Zoom","textScale":"Text size"}.get(key,key.capitalize())
                suffix = "%" if key in ("zoom","textScale") else ""
                fields.append(plain(f"{label} {value}{suffix}"))
            scroll = ctx["scroll"]
            if scroll["x"] or scroll["y"]:
                fields.append(f'Scroll position {scroll["x"]} × {scroll["y"]}')
            fields.extend(plain(key.replace("-"," ")) for key in finding["expected"]["styles"])
            locations[finding["id"]] = " · ".join(filter(None,fields))
    return review


def answer(review, reply):
    """A factual answer can only narrow the proposed scope. Unclear answers stay out."""
    questions = review["questions"]
    if not questions or review["answered"]:
        raise ValueError("No open clarification review.")
    words = reply.strip().lower().rstrip(".!")
    if len(questions) == 1 and words in ("yes","no"):
        words = "1 " + words
    answers = {}
    for part in re.split(r"[,;\n]+", words):
        m = re.fullmatch(r"\s*(\d+)[.) :\-]+\s*(yes|no)\s*[.!]?\s*", part)
        if m:
            n = int(m[1])
            answers[n] = m[2] if n not in answers else "unclear"
    for n, question in enumerate(questions,1):
        if answers.get(n) != "yes":
            for key in question["members"]:
                review["fixes"].pop(key)
                if answers.get(n) != "no":
                    review["held"].append(key)
    review["answered"] = True


def areas(review, ids):
    names = list(dict.fromkeys(review["affected"][k] for k in ids))
    return ", ".join(names[:3]) + (" and other styles" if len(names)>3 else "")


def approval_prompt(review):
    # Existing approval records bind the exact message the owner saw.
    if review.get("shortReply"):
        return "Approve Phase 3."
    if not review.get("plainLanguage"):
        return PROMPT
    return ("I approve Phase 3. Make and test only the changes listed here in a private working copy. "
            "Keep my choices and exceptions. Keep all styles in one place. Do not share or publish changes.")


def message(review):
    if review["questions"] and not review["answered"]:
        instruction = ("Please answer yes or no." if len(review["questions"]) == 1 else
                       "Please answer together, for example “1 yes, 2 no”.")
        lines = ["**One review before I summarize the audit**", "",
                 instruction + " I will leave unclear items unchanged.", ""]
        for i, q in enumerate(review["questions"],1):
            example = "  \n   " + q["example"] if q.get("example") else ""
            lines.append(f"{i}. {q['question']}{example}")
        return "\n".join(lines)
    gaps = review["limitations"]
    simple = review.get("plainLanguage")
    status = "I finished the available checks with some limits." if gaps else "I finished all checks in scope."
    if simple:
        status = ("I checked every screen I could reach." if gaps else "I checked all the agreed screens.")
    intro = f"**What I checked** — {status} Your application is unchanged." if simple else (
        f"**Audit status** — {status} No application files changed.")
    if review.get("objectCounts"):
        counts = review["objectCounts"]
        intro += (f' Of {counts["inspected"]} objects checked, {counts["compliant"]} matched and '
                  f'{counts["requiresCorrection"]} need attention. {counts["unverified"]} are unverified.')
    lines = ["## Phase 2 summary", "", intro,
             "", "| Design area | Approved standard |", "| --- | --- |"]
    lines.extend(f"| {label} | {value} |" for label,value in review["standards"])
    if review.get("visualProgress"):
        lines.extend(["","**Approved measurements checked**",review["visualProgress"]])
        if review.get("visualExamples"):
            lines.append(f"[Compare the current and approved views]({review['visualExamples']})")
        if review["fixes"] and not review["auditOnly"]:
            lines.extend(["","**Proposed changes**"])
            for number, key in enumerate(review["fixes"],1):
                lines.append(f"{number}. {review['affected'][key]} · {review['locations'][key]}")
            lines.extend(["To narrow the list, replace the number with your choices. This approves nothing.",
                          "~~~","Leave out 1.","~~~"])
    concerns = list(gaps)
    priority = [key for key in review["priority"] if key in review["fixes"]]
    if priority:
        topics = {review["priority"][k] for k in priority}
        topic = next(iter(topics)) if len(topics) == 1 else "appearance"
        concerns.append(f"Priority — restore the approved {topic} for " + areas(review,priority) + ".")
    if review["held"]:
        concerns.append("I will leave unconfirmed changes to " + areas(review,review["held"]) + " on hold.")
    sheet = ("One shared stylesheet keeps your design choices in one place. "
             "The differences you approved stay as they are." if simple else
             "One shared stylesheet will control the approved styles. All agreed exceptions stay in place.")
    lines.extend(["", "**Concerns** — " + (" ".join(concerns) or "None found in the views I checked."), "", sheet, ""])
    fixes = review["fixes"]
    if simple and (not fixes or review["auditOnly"]):
        if not fixes:
            lines.append("No confirmed changes are ready for Phase 3.")
        else:
            lines.append("You asked me to check the application only. Changes would need separate permission.")
        lines.append("You don’t need to do anything now.")
    elif not fixes:
        lines.extend(["No confirmed changes are ready for Phase 3. The application will stay unchanged.", "",
                      "**Next** — Check for any remaining gaps.", "", "~~~",
                      "Review any open checks against the approved styles. Keep the application unchanged.", "~~~"])
    elif review["auditOnly"]:
        lines.extend(["This review covers the audit only. Phase 3 needs separate permission for local changes and tests.",
                      "", "**Next** — Review the proposed changes without editing.", "", "~~~",
                      "Explain the proposed changes and limits. Keep this review read-only.", "~~~"])
    else:
        labels = areas(review,fixes)
        count = "1 fix" if len(fixes)==1 else f"{len(fixes)} fixes"
        if review.get("styleGroups"):
            group_count = len({review["styleGroups"][key] for key in fixes})
            count += f" across {group_count} shared " + ("style" if group_count == 1 else "styles")
        groups = [g for g in review.get("objectGroups", []) if set(g["ids"]) <= fixes.keys()]
        if groups and sum(len(g["ids"]) for g in groups) == len(fixes) and all(g["objects"] for g in groups):
            total = len({oid for g in groups for oid in g["objects"]})
            count += f' affecting {total} ' + ("object" if total == 1 else "objects")
        details = "" if set(priority) == set(fixes) else f" Affected areas include {labels}."
        next_step = (f"**Phase 3** — I can make and test {count} in a private working copy." if simple else
                     f"**Phase 3** would apply and test {count} locally.")
        question = "Do you approve Phase 3 for these fixes?"
        if review.get("shortReply"):
            lines.extend([next_step + details + " I will keep the changes private.", "", question,
                          "", "~~~", approval_prompt(review), "~~~"])
        else:
            lines.extend([next_step + details,
                          "", "To approve, reply “Yes” or copy this prompt.", "", "~~~", approval_prompt(review), "~~~",
                          "", question])
    return "\n".join(lines)
