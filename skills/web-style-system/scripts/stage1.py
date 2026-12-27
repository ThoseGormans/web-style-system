"""Build and inspect a local Phase 1 proposal. Python 3.11+, no network access."""

import argparse
from contextlib import contextmanager
from datetime import date
import hashlib
import html
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import design_guide
import object_inventory
import phase1_inventory as discovery
import phase1_review
import visual_standards
from worksheet_evidence import SYSTEMS, mark_inspection_raster, validate_evidence
from worksheet_io import file_hash, read_json, safe_local_path, scan_private, write_json
from worksheet_rules import GUIDED_TOPICS, REQUIRED_TOPICS, build_stylesheet, measured_topics, validate_rules


HERE = Path(__file__).resolve().parent
LEGACY_FILES = ("STYLE-STANDARD.pdf", "proposed.css", "STYLE-STANDARD.md", "STYLE-STANDARD.html", "AI-AUDIT-PROMPT.md")
REGISTER = "DECISION-REGISTER.json"
FILES = (*LEGACY_FILES, REGISTER)
OBJECT_WORKSHEET = object_inventory.FILE
CHECKS = ("readability", "clipping", "imagesAndAnnotations")
AUDIT_INPUTS = {"branch": "Designated branch", "origins": "Permitted origins and paths",
                "accessPolicy": "Access instructions", "outputPaths": "Fresh audit output paths"}


def metadata(data):
    scan_private(data)
    if not isinstance(data, dict) or data.get("schemaVersion") != "1.0" or data.get("status") != "Proposed":
        raise ValueError("Phase 1 generates Proposed worksheets using atlas schemaVersion 1.0.")
    version = data.get("version")
    if not isinstance(version, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", version) or version.endswith(".") or Path(version).is_reserved():
        raise ValueError("Use a version safe for one directory name.")
    if not isinstance(data.get("worksheet"), dict) or not isinstance(data.get("project"), dict):
        raise ValueError("Identify the project and worksheet.")
    ws = data["worksheet"]
    for value in (data.get("title"), data["project"].get("name"), ws.get("owner")):
        if not isinstance(value, str) or not value.strip() or any(ord(char) < 32 for char in value):
            raise ValueError("Supply a title, project and named design approver.")
    date.fromisoformat(ws.get("date", ""))
    audit = ws.get("auditInputs", {})
    if not isinstance(audit, dict) or any(k not in AUDIT_INPUTS or not isinstance(v, str) or not v.strip()
                                          for k, v in audit.items()):
        raise ValueError("Supply named audit inputs as sanitized text.")
    if "stylesheet" in data:
        raise ValueError("The worksheet derives proposed.css from the canonical rules. Omit the legacy stylesheet path.")


def initialize(args):
    if any(value is not None and not value.strip() for value in (args.project_root, args.instruction_file)):
        raise ValueError("Supply nonempty paths for project setup or omit the options.")
    if args.instruction_file is not None and args.project_root is None:
        raise ValueError("--instruction-file requires --project-root.")
    instruction_file = args.instruction_file or "AGENTS.md"
    if args.project_root is not None and args.out.resolve() == (Path(args.project_root) / instruction_file).resolve():
        raise ValueError("Choose separate paths for the worksheet and the project instructions.")
    data = read_json(HERE.parent / "templates" / "STAGE1-WORKSHEET.json")
    data.update(version=args.version, project={"name": args.project})
    ws = data["worksheet"]
    ws.update(owner=args.owner, date=date.today().isoformat(), evidenceMode=args.mode)
    if args.mode == "application":
        ws["proposalReview"] = {}
    if args.guided:
        ws["reviewMode"] = "guided"
        if not args.historical:
            ws["standardVersion"] = visual_standards.VERSION
    ws["coverage"]["scope"] = args.scope
    ws["coverage"]["systems"] = {key: {"inventory": "unknown", "basis": "Discovery pending."} for key in SYSTEMS}
    topics = (*REQUIRED_TOPICS, *GUIDED_TOPICS) if args.guided else REQUIRED_TOPICS
    ws["topicGaps"] = {topic: "Evidence pending." for topic in topics}
    metadata(data)
    ledger = args.out.with_suffix(".discovery.json")
    plan = discovery.draft(args.project, args.version, ws["coverage"]["systems"], args.scope,
                           args.owner_scope, args.access)
    plan["auditOnly"] = ws["coverage"]["auditOnly"] = args.audit_only
    if args.out.exists() or ledger.exists():
        raise ValueError("Choose a fresh worksheet and discovery path. Existing records are preserved.")
    ws["coverage"]["discovery"] = {"path":ledger.name, "sha256":""}
    write_json(ledger, plan)
    write_json(args.out, data)
    if args.audit_only or args.access != "repository":
        return
    if args.project_root is None or args.mode == "fictional":
        return

    # Preserve the worksheet if the separate project preference cannot be saved.
    # The helper owns opt-out, migration, locking and the successful status message.
    try:
        subprocess.run(["node", str(HERE / "project-verify.mjs"), "activate", "--project",
                        args.project_root, "--file", instruction_file], check=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Worksheet created. Verify after edits setup is blocked for {instruction_file}: {exc}. "
              "After resolving the issue, retry project-verify.mjs activate for this project.", file=sys.stderr)


def batch_progress(manifest):
    data = read_json(manifest)
    scan_private(data)
    if not data["worksheet"]["coverage"].get("discovery"):
        raise ValueError("Bind the independent ledger before saving a batch.")
    if data.get("sheets"):
        return checked(manifest)[2]
    return validate_evidence(data, manifest.parent, hashlib.sha256(b"").hexdigest())


def checked(manifest):
    data = read_json(manifest)
    metadata(data)
    ws = data["worksheet"]
    if ws["evidenceMode"] == "application" and not ws["coverage"].get("discovery"):
        raise ValueError("New application reviews require independent discovery. Keep archived packs unchanged.")
    result = _checked_data(manifest, data, legacy=False)
    if "proposalReview" in ws:
        phase1_review.validate(data)
    return result


def _checked_data(manifest, data, *, legacy):
    css = build_stylesheet(data, legacy=legacy).encode("utf-8")
    digest = hashlib.sha256(css).hexdigest()
    validate_rules(data, legacy=legacy)
    stats = validate_evidence(data, manifest.parent, digest)
    ws = data["worksheet"]
    if visual_standards.enabled(ws):
        visual_standards.amendments(ws, stats["inventory"])
    if any(reason == "Evidence pending." for reason in ws["topicGaps"].values()) or any(
            system["basis"] == "Discovery pending." for system in ws["coverage"]["systems"].values()):
        raise ValueError("Replace starter placeholders with demonstrated topics or specific gaps and inventory bases.")
    stats["cssSha256"] = digest
    return data, css, stats


def discovery_text(stats):
    inv = stats.get("inventory")
    if not inv:
        return "Legacy or unbound inventory. Whole-application coverage unverified."
    state = "supported" if stats["siteWide"] else "unverified or outside scope"
    counts = ", ".join(f"{k} {v}" for k,v in stats["dispositions"].items())
    return (f"Inventory {inv['inventoryVersion']} ({inv['access']}). {inv['sourceFiles']} source files, "
            f"{inv['surfaces']} surface groups, {stats['sourceReceipts']} source receipts. {counts}. "
            f"Unknown totals {len(inv['unknownTotals']) + len(stats['unknownSystems'])}. Whole application {state}.")


def coverage_text(stats):
    unknown = ", ".join(stats["unknownSystems"]) or "none"
    prefix = "Fictional fixture" if stats["mode"] == "fictional" else "Application"
    return (f"{prefix} coverage: {stats['reviewed']}/{stats['total']} inventoried in-scope page/component/state conditions reviewed. "
            f"Systems with unknown denominators: {unknown}. Owner exclusions: {stats['excluded']}. "
            f"Actual application screenshots: {stats['applicationScreenshots']}. "
            f"Application output captures: {stats['outputCaptures']}. Fictional captures: {stats['fictionalCaptures']}. "
            f"Matched pairs: {stats['matchedPairs']}. Protected presentation fingerprints reviewed: "
            f"{stats['preservationReviewed']}/{stats['preservationTotal']} pairs. {discovery_text(stats)}")


def approval_label(data):
    return f"Proposed — awaiting {data['worksheet']['owner']}’s approval"


def markdown_text(value):
    # Keep captured names, selectors and labels literal in generated Markdown.
    return re.sub(r"([\\`*_{}\[\]<>()#!|~])", r"\\\1", str(value)).replace("\r", " ").replace("\n", " ")


def decision_register(data, css_digest, pdf_digest):
    """Bind owner-facing decision IDs to the exact rules and illustrated evidence."""
    ws = data["worksheet"]
    evidence = {rule["id"]: [] for rule in ws["rules"]}
    for sheet in data["sheets"]:
        for callout in sheet["callouts"]:
            evidence[callout["ruleId"]].append({"sheetId": sheet["id"], "calloutId": callout["id"]})
    return {
        "schemaVersion": "stage1-decisions/1", "version": data["version"], "owner": ws["owner"],
        **({"standardVersion": ws["standardVersion"]} if "standardVersion" in ws else {}),
        "cssSha256": css_digest, "pdfSha256": pdf_digest, "coverage": ws["coverage"],
        "tokens": ws["tokens"], "decisionHistory": ws.get("decisionHistory", []),
        "decisions": [{"id": rule["id"], "name": rule["name"], "rule": rule, "evidence": evidence[rule["id"]]}
                      for rule in ws["rules"]],
    }


def decision_summary(worksheet):
    history = worksheet.get("decisionHistory")
    if history is None or history == []:
        return []
    if not isinstance(history, dict) or history.get("phase") != 1 or not isinstance(history.get("history"), list):
        raise ValueError("Use the Phase 1 guided decisions export for worksheet.decisionHistory.")
    rules = {rule["id"]: rule["name"] for rule in worksheet["rules"]}
    choices = history.get("items")
    if not isinstance(choices, list):
        raise ValueError("The guided decisions export needs an items list.")
    amendments = {}
    for record in history["history"]:
        event = record.get("event", {})
        selections = event.get("choices", []) if event.get("type") == "choose-batch" else [event]
        for selection in selections:
            if selection.get("choice") == "adjust" and selection.get("amendment"):
                amendments.setdefault(selection["id"], []).append(selection["amendment"])
    labels = {"approved": "Selected for final review", "deferred": "Deferred", "rejected": "Rejected",
              "retained": "Retained exception", "keep-current": "Keep current"}
    rows = []
    for item in choices:
        members = item.get("members")
        if (not isinstance(members, list) or not members or any(key not in rules for key in members)
                or item.get("choice") not in labels or item.get("choice") == "keep-current"
                or any(not isinstance(item.get(key), str) or not item[key].strip() for key in ("id", "scope", "terms"))):
            raise ValueError("Each revised decision needs resolved choices, rule IDs, terms and a named scope.")
        title = f"{item['id']} · {labels[object_inventory.saved_choice(item)]}"
        details = [item["terms"], "Applies to " + item["scope"], "Rules: " + ", ".join(f"{k} ({rules[k]})" for k in members)]
        details.extend("Requested revision: " + change for change in amendments.get(item["id"], []))
        rows.append((title, details))
    return rows


def review_examples(data):
    """Prefer changed examples, using the same pair requirements as worksheet validation."""
    rules = {r["id"]: r for r in data["worksheet"]["rules"]}
    changed, unchanged = {}, {}
    for sheet in data["sheets"]:
        if not sheet.get("reference"):
            continue
        baseline = {c["id"]: c for c in sheet["reference"]["callouts"]}
        for proposed in sheet["callouts"]:
            rule = rules[proposed["ruleId"]]
            current = baseline[proposed["id"]]
            if rule.get("evidenceGap") or measured_topics(rule, sheet, proposed, current) != set(rule["topics"]):
                continue
            differs = any(current["styles"][k] != proposed["styles"][k] for k in rule["styles"])
            if rule.get("example"):
                if not isinstance(current.get("displayText"), str) or not current["displayText"].strip():
                    continue
                differs = differs or current["displayText"] != proposed.get("displayText")
            (changed if differs else unchanged).setdefault(rule["id"], (rule, sheet, current, proposed))
    for key, example in unchanged.items():
        changed.setdefault(key, example)
    return changed


def missing_example(ws, rule):
    reason = rule.get("evidenceGap") or next((ws["topicGaps"][t] for t in rule["topics"] if t in ws["topicGaps"]),
                                              "No complete pair of measurements.")
    return "Evidence needed", [
        ("Rule", rule["id"] + " · " + rule["name"]),
        ("Evidence", reason),
        ("Next step", "Restore missing evidence before a decision, or defer the affected rule.")], None


def next_choice(data, stats):
    """Return the owner heading, labeled details and optional matched image pair."""
    ws = data["worksheet"]
    examples = review_examples(data)
    if stats.get("decisionSummary"):
        selected = [item for item in ws["decisionHistory"]["items"] if item["choice"] in ("approved", "retained")]
        if not selected:
            return "No rules selected", [
                ("Not selected", ", ".join(item["id"] for item in ws["decisionHistory"]["items"])),
                ("Next step", "Review the gaps or revisit a deferred choice. Phase 2 stays on hold.")], None
        members = {key for item in selected for key in item["members"]}
        missing = [rule for rule in ws["rules"] if rule["id"] in members and rule["id"] not in examples]
        if missing:
            return missing_example(ws, missing[0])
        rows = [("Selected", ", ".join(item["id"] for item in selected))]
        if len(selected) == 1:
            rows.extend([("Agreed terms", selected[0]["terms"]), ("Decision scope", selected[0]["scope"])])
        rows.append(("Your choice", "Approve this version for the listed scope or request changes. "
                     "Confirm whether to proceed to Phase 2."))
        return "Final review", rows, None

    eligible = {r["id"]: r for r in ws["rules"] if r.get("status", "Proposed") == "Proposed"
                or (r.get("status") == "Approved" and r.get("exception"))}
    if not eligible:
        return "No new choice", [
            ("Next step", "Review the recorded rules and coverage gaps. Existing approvals stay in effect.")], None
    example = next((v for k, v in examples.items() if k in eligible), None)
    if not example:
        return missing_example(ws, next(iter(eligible.values())))
    rule, sheet, current, proposed = example

    def measured(callout):
        values = [f"{name.replace('-', ' ').capitalize()} {callout['styles'][name]}" for name in rule["styles"]]
        if rule.get("example") and "displayText" in callout:
            values.insert(0, str(callout["displayText"]))
        return " · ".join(values)

    keep = rule.get("status") == "Approved"
    rows = [
        ("Applies to", f"{sheet['page']} · {sheet['state']} · {sheet['provenance']['role']}"),
        ("Today", measured(current)),
        ("Existing exception" if keep else "Proposed", measured(proposed)),
        ("Recommended use", rule["useWhen"])]
    if keep:
        rows.append((rule["exception"]["name"], f"{rule['exception']['reason']} · {rule['approval']}"))
    rows.append(("Your choice", "Keep this existing exception, request an adjustment, or defer it?"
                 if keep else "Approve this choice, adjust it, or defer it?"))
    return f"{rule['id']} · {rule['name']}", rows, (sheet, current, proposed)


def coverage_row(row):
    details = [row["disposition"], row["system"], row["page"], f"Component {row['component']}",
               f"State {row['state']}", f"Role {row['role']}", f"Fixture {row['fixture']}"]
    view = row.get("viewport")
    if view:
        details.append(f"Viewport {view['width']} × {view['height']}")
    fields = (("source", "Source"), ("sourceGap", "Source gap"), ("sheet", "Evidence"),
              ("reason", "Reason"), ("approvalImpact", "Impact"), ("ownerDecision", "Owner decision"), ("consumer", "Consumer"), ("resume", "Resume"))
    details.extend(f"{label} — {row[key]}" for key, label in fields if row.get(key))
    return row["id"], " · ".join(details)


def review_summary(ws, stats):
    scope = ws["coverage"]["scope"]
    rows = [
        ("Requested scope", f"{scope.capitalize()} review · {ws.get('changeScope', 'format-only')}"),
        ("Coverage", f"{stats['reviewed']} of {stats['total']} known conditions reviewed · {stats['excluded']} excluded")]
    rows.append(("Discovery", discovery_text(stats)))
    if stats["unknownSystems"]:
        rows.append(("Inventory", "Count unknown for " + ", ".join(stats["unknownSystems"])))
    open_rows = [r for r in ws["coverage"]["rows"] if r["disposition"] not in ("reviewed", "excluded")]
    if open_rows:
        first = next((r for r in open_rows if r["disposition"] == "blocked"), open_rows[0])
        rows.append(("Approval limit", f"{first['page']} · {first['state']} · {first['approvalImpact']}"))
    excluded = [name for name, record in stats["systems"].items() if record["inventory"] == "excluded"]
    if excluded:
        rows.append(("Excluded systems", ", ".join(excluded)))
    if stats["comparisonGapDetails"]:
        rows.append(("Missing comparison", stats["comparisonGapDetails"][0]))
    gaps = [("Topics", len(ws["topicGaps"])), ("Source links", stats["sourceGaps"]),
            ("Blocked", sum(r["disposition"] == "blocked" for r in open_rows)),
            ("Unverified pairs", stats["preservationTotal"] - stats["preservationReviewed"])]
    if any(count for _, count in gaps):
        rows.append(("Open gaps", " · ".join(f"{label} {count}" for label, count in gaps if count)))
    return rows


REVIEW_STYLE = """
body{margin:0 auto;padding:2rem 1rem 4rem;max-width:52rem;color:#172d3f;
     font:1rem/1.5 system-ui,sans-serif;overflow-wrap:anywhere}
header{border-top:.35rem solid #166458;padding-top:1rem}
h1,h2,p,dl,dd{margin:0}
h1{font-size:clamp(1.8rem,5vw,2.5rem);line-height:1.2;margin:.4rem 0}
h2{font-size:1.3rem;line-height:1.3;margin:1.5rem 0 .5rem}
header p:first-child,dt{font-weight:650;color:#29515a}
a{color:#095d80;text-underline-offset:.18em}
a:focus-visible{outline:.2rem solid #8b4300;outline-offset:.2rem}
nav{display:flex;gap:.6rem 1.5rem;flex-wrap:wrap;margin:1rem 0}
dl div{display:grid;grid-template-columns:minmax(10rem,25%) 1fr;gap:.25rem 1rem;
       border-top:1px solid #ccd9de;padding:.55rem 0;break-inside:avoid}
section:first-child{background:#eff7f5;border-left:.3rem solid #166458;padding:1rem 1.15rem}
section:first-child h2{margin-top:0}
section:first-child div:last-child{font-weight:650}
@media(max-width:35rem){dl div{grid-template-columns:1fr}}
@media print{body{padding:0}h2{break-after:avoid}section:first-child{break-inside:avoid}}
"""


def write_companions(folder, data, stats):
    ws = data["worksheet"]
    scope = ws["coverage"]["scope"]
    rules = ws["rules"]
    heading = f"Phase 1 · {data['project']['name']} · Version {data['version']} · {ws['date']}"
    if stats["mode"] == "fictional":
        heading += " · Fictional example"
    md = ["# " + markdown_text(data["title"]), markdown_text(heading), markdown_text(approval_label(data)),
          "[Illustrated PDF](STYLE-STANDARD.pdf) · [Proposed stylesheet](proposed.css)"]
    body = ['<!doctype html><html lang="en"><head><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width,initial-scale=1">',
            f'<title>{html.escape(data["title"])}</title><style>{REVIEW_STYLE}</style></head><body>',
            f'<header><p>{html.escape(heading)}</p><h1>{html.escape(data["title"])}</h1>',
            f'<p>{html.escape(approval_label(data))}</p>',
            '<nav><a href="STYLE-STANDARD.pdf">Illustrated PDF</a><a href="proposed.css">Proposed stylesheet</a></nav>',
            '</header><main>']
    choice, details, _ = stats.get("ownerChoice") or next_choice(data, stats)
    sections = [(choice, details), ("Scope and gaps", stats.get("reviewSummary") or review_summary(ws, stats))]
    if "standardVersion" in ws:
        sections.append(("Visual details", [("Compare both versions",
            "Open the Visual Design Standards Guide for measured examples, allowed variation and missing checks.")]))
    if stats.get("decisionSummary"):
        sections.append(("Your choices for this version",
                         [(title, " · ".join(details)) for title, details in stats["decisionSummary"]]))
    sections.extend([
        ("Theme tokens", [(t["name"], f"{t['value']} · {t['role']} · {t['useWhen']}") for t in ws["tokens"]]),
        ("Rule decisions", [
            (f"{r['id']} · {r['name']}", f"{r.get('status', 'Proposed')} · {r['useWhen']} · "
             + f"{r['selector']} — " + ", ".join(f"{k}: {v}" for k, v in r["styles"].items())
             + (" · Named exception: " + r["exception"]["name"] + " — " + r["exception"]["reason"] if r.get("exception") else "")
             + (" · " + ", ".join(f"{k}: {v}" for k, v in r["example"].items()) if r.get("example") else "")
             + (" · Evidence gap: " + r["evidenceGap"] if r.get("evidenceGap") else "")
             + (" · Existing approval: " + r["approval"] if r.get("approval") else ""))
            for r in rules]),
        ("Undemonstrated worksheet topics", ws["topicGaps"].items()),
        ("Presentation systems", [
            (key, f"{s['inventory']} · {s['basis']}"
             + (" · Owner decision — " + s["ownerDecision"] if s["inventory"] == "excluded" else ""))
            for key, s in ws["coverage"]["systems"].items()]),
        ("Coverage matrix", [coverage_row(r) for r in ws["coverage"]["rows"]]),
        ("Coverage gaps and approval impact", [("Gap", gap) for gap in stats["gaps"] + stats["comparisonGapDetails"]]),
        ("Technical evidence", [("Coverage", coverage_text(stats)), ("Stylesheet SHA-256", stats["cssSha256"])])
    ])
    for title, rows in sections:
        md.extend(["## " + markdown_text(title),
                   "\n".join(f"- **{markdown_text(k)}** — {markdown_text(v)}" for k, v in rows) or "None recorded."])
        body.append(f"<section><h2>{html.escape(title)}</h2>")
        if rows:
            body.append("<dl>" + "".join(f"<div><dt>{html.escape(k)}</dt><dd>{html.escape(v)}</dd></div>"
                                         for k, v in rows) + "</dl>")
        else:
            body.append("<p>None recorded.</p>")
        body.append("</section>")
    md.append(f"[Decision register]({REGISTER})")
    body.append(f'<p><a href="{REGISTER}">Decision register</a></p></main></body></html>')
    (folder / "STYLE-STANDARD.md").write_text("\n\n".join(md) + "\n", encoding="utf-8")
    (folder / "STYLE-STANDARD.html").write_text("\n".join(body), encoding="utf-8")
    rule_ids = ", ".join(r["id"] for r in rules) or "none recorded"
    decision_lines = ["- " + markdown_text(title + ". " + ". ".join(details))
                      for title, details in stats.get("decisionSummary", [])]
    audit_inputs = ws.get("auditInputs", {})
    audit_lines = [f"- {label}: {markdown_text(audit_inputs.get(key, 'Confirm from project instructions before execution.'))}"
                   for key, label in AUDIT_INPUTS.items()]
    prompt = (f"# Draft · Phase 2 audit prompt\n\n{markdown_text(approval_label(data))}.\n\n"
              f"Project: {markdown_text(data['project']['name'])}. Version: {markdown_text(data['version'])}. "
              f"Scope: {scope}. Candidate rule IDs: {markdown_text(rule_ids)}.\n\n"
              f"[Style proposal](STYLE-STANDARD.pdf) · PDF SHA-256 `{file_hash(folder / FILES[0])}`.\n"
              f"[Stylesheet](proposed.css) · CSS SHA-256 `{stats['cssSha256']}`.\n"
              f"[Decision register]({REGISTER})\n\n"
              "Use the owner's dated final decision for the exact version, hashes, rule IDs, exceptions and scope. "
              "In a guided run, consume this handoff as soon as the owner approves the revised package and proceeding "
              "to Phase 2. For Phase 1 only, offer the short read-only audit reply and link a separate current handoff with the dated decision record. Await separate permission. A separate Stage 2 request also works. "
              "Compare the delivered stylesheet hash with the approval and build records. Resolve a mismatch before auditing. "
              "Then use the installed START-PAGE-AUDIT.md template with those decisions, the coverage matrix, "
              "the existing branch and access instructions, and fresh reviewed and private output paths.\n")
    prompt += "\n" + "\n".join(audit_lines) + "\n\n## Scope discussed with the owner\n\n"
    prompt += "\n".join(decision_lines) or "Individual choices are pending."
    prompt += "\n" + markdown_text(discovery_text(stats)) + "\n"
    if stats.get("inventory"):
        prompt += ("Keep every consumer and gap from " + markdown_text(stats["inventory"]["discovery"]["path"])
                   + ". Recheck earlier approvals, individual condition IDs and exceptions. No application edits.\n")
    prompt += "\n\nAudit only rules and scope covered by the final approval. Preserve deferrals in the coverage and decision records.\n"
    (folder / "AI-AUDIT-PROMPT.md").write_text(prompt, encoding="utf-8")


def render_pdf(data, root, path, stats):
    spec = importlib.util.spec_from_file_location("stage1_visual_atlas", HERE / "render-visual-atlas.py")
    atlas = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = atlas
    try:
        spec.loader.exec_module(atlas)
    except (ImportError, SystemExit) as exc:
        raise ValueError("PDF build unavailable. Use check and css for a partial packet. PDF readiness is unverified.") from exc
    return atlas.render_worksheet_pdf(data, root, path, stats)


@contextmanager
def fresh_output(destination, receipt_name):
    if destination.exists():
        raise ValueError("Output folder already exists. Choose a fresh version or inspection folder.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp)
        yield stage
        destination.mkdir()  # Reserve exclusively after rendering succeeds.
        copied = []
        try:
            for file in sorted(stage.iterdir(), key=lambda p: p.name == receipt_name):
                path = destination / file.name
                with file.open("rb") as source, path.open("xb") as target:
                    copied.append(path)
                    if file.name == OBJECT_WORKSHEET:
                        path.chmod(0o600)
                    shutil.copyfileobj(source, target)
        except OSError:
            for path in copied:
                path.unlink(missing_ok=True)
            if not any(destination.iterdir()):
                destination.rmdir()
            raise


def capture_guide(manifest, plan, channel):
    """Create a new private worksheet with the exact proposed stylesheet and preview receipts."""
    from verify_state import local
    data, css, _ = checked(manifest)
    root = manifest.parent.resolve()
    source = local(root, plan, must_exist=True)
    if "designPreviews" in data["worksheet"] or source.suffix != ".json":
        raise ValueError("Use a fresh private worksheet and a synthetic JSON preview plan.")
    stylesheet = local(source.parent, "proposed.css")
    if not stylesheet.exists():
        with stylesheet.open("xb") as stream:
            stream.write(css)
    if stylesheet.read_bytes() != css:
        raise ValueError("Use a fresh snapshot folder for the revised stylesheet.")
    name = "previews-" + data["version"]
    cmd = ["node", str(HERE / "design-capture.mjs"), str(source), "--out", name]
    if channel:
        cmd.extend(["--channel", channel])
    subprocess.run(cmd, check=True, timeout=600)
    index = local(source.parent, name + "/preview.json", must_exist=True)
    data["worksheet"]["designPreviews"] = dict(path=index.relative_to(root).as_posix(), sha256=file_hash(index))
    bound = root / (name + ".json")
    write_json(bound, data)
    print(f"Use this measured worksheet for inspection and approval: {bound}")
    return bound


def build(manifest, parent):
    data, css, stats = checked(manifest)
    import verify_buttons
    verify_buttons.proposals(data)
    objects = object_inventory.build(data, root=manifest.parent)
    stats["decisionSummary"] = decision_summary(data["worksheet"])
    stats["ownerChoice"] = next_choice(data, stats)
    stats["reviewSummary"] = review_summary(data["worksheet"], stats)
    destination = parent / data["version"]
    with fresh_output(destination, "build.json") as stage:
        (stage / "proposed.css").write_bytes(css)
        count = render_pdf(data, manifest.parent, stage / "STYLE-STANDARD.pdf", stats)
        write_json(stage / REGISTER, decision_register(data, stats["cssSha256"], file_hash(stage / FILES[0])))
        write_json(stage / OBJECT_WORKSHEET, objects)
        write_companions(stage, data, stats)
        design = design_guide.build(stage, manifest.parent, data, stats["cssSha256"], objects)
        write_json(stage / "build.json", {
            "designGuide": design,
            "schemaVersion": "stage1-build/4", "version": data["version"], "manifestSha256": file_hash(manifest),
            "baselineVersion": objects["baselineVersion"],
            "objectWorksheetSha256": file_hash(stage / OBJECT_WORKSHEET),
            "pageCount": count, "artifacts": {name: file_hash(stage / name) for name in FILES},
        })
    print(f"Built {destination}. Document inspection: 0/{count} pages. {coverage_text(stats)}")


def verify_pack(manifest, parent):
    data = read_json(manifest)
    metadata(data)
    folder = parent / data["version"]
    receipt = read_json(safe_local_path(folder, "build.json"))
    if receipt["version"] != data["version"] or receipt["manifestSha256"] != file_hash(manifest):
        raise ValueError("Manifest changed after build. Revalidate the examples and build a fresh version.")
    legacy = "schemaVersion" not in receipt and set(receipt["artifacts"]) == set(LEGACY_FILES) and not (folder / REGISTER).exists()
    if not legacy and (receipt.get("schemaVersion") not in ("stage1-build/2", "stage1-build/3", "stage1-build/4")
                       or set(receipt["artifacts"]) != set(FILES)):
        raise ValueError("Build receipt has an unsupported format or incomplete artifact inventory.")
    for name in LEGACY_FILES if legacy else FILES:
        if receipt["artifacts"][name] != file_hash(safe_local_path(folder, name)):
            raise ValueError("Artifact changed after build: " + name)
    # Only recheck older CSS after binding the archived manifest and all artifact hashes.
    data, css, stats = _checked_data(manifest, data, legacy=legacy or receipt["schemaVersion"] == "stage1-build/2")
    if (folder / "proposed.css").read_bytes() != css:
        raise ValueError("Delivered CSS differs from the canonical worksheet rules.")
    # Keep older packages untouched. The private inventory is separate from the owner-facing file list.
    worksheet = folder / OBJECT_WORKSHEET
    expected = None
    if (receipt.get("schemaVersion") == "stage1-build/4" or "objectWorksheetSha256" in receipt or "baselineVersion" in receipt
            or worksheet.exists() or worksheet.is_symlink()):
        if (worksheet.is_symlink() or not worksheet.is_file() or worksheet.stat().st_nlink != 1
                or file_hash(worksheet) != receipt.get("objectWorksheetSha256")):
            raise ValueError("Missing, linked or changed object worksheet.")
        if "baselineVersion" in receipt and (type(receipt["baselineVersion"]) is not int
                                             or receipt["baselineVersion"] != object_inventory.BASELINE_VERSION):
            raise ValueError("Unsupported Phase 1 baseline version.")
        expected = object_inventory.build(data, root=manifest.parent, legacy="baselineVersion" not in receipt)
        if json.dumps(read_json(worksheet), sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise ValueError("Object worksheet differs from the original condition inventory.")
    if "standardVersion" in data["worksheet"] and not receipt.get("objectWorksheetSha256"):
        raise ValueError("A visual standard needs the complete object worksheet.")
    design_guide.verify(folder, manifest.parent, data, stats["cssSha256"], receipt, expected)
    return folder, receipt, data, stats


def rasterize(pdf, out, expected, engine=None):
    if engine not in (None, "pdfium", "poppler"):
        raise ValueError("Unknown PDF inspection renderer.")
    if engine != "poppler":
        try:
            import pypdfium2 as pdfium
            from PIL import Image  # PDFium's PNG adapter needs Pillow
        except ImportError:
            if engine == "pdfium":
                raise ValueError("Original PDFium renderer unavailable. Render and inspect again with Poppler.")
        else:
            with pdfium.PdfDocument(pdf) as doc:
                if len(doc) != expected:
                    raise ValueError("PDF page count differs from the build receipt.")
                for i, page in enumerate(doc, 1):
                    bitmap = page.render(scale=1.5)
                    try:
                        path = out / f"page-{i}.png"
                        bitmap.to_pil().save(path)
                        mark_inspection_raster(path)
                    finally:
                        bitmap.close()
                        page.close()
            return "pdfium"
    if not shutil.which("pdftoppm") or not shutil.which("pdfinfo"):
        raise ValueError("Page inspection unavailable. Use PDFium/Pillow or local Poppler. Document readiness is pending.")
    info = subprocess.run(["pdfinfo", str(pdf.resolve())], check=True, capture_output=True).stdout
    pages = re.search(rb"(?m)^Pages:\s+(\d+)", info)
    if not pages or int(pages[1]) != expected:
        raise ValueError("Could not confirm final PDF page count with Poppler.")
    subprocess.run(["pdftoppm", "-r", "108", "-png", str(pdf.resolve()), str(out / "render")], check=True, capture_output=True)
    for page in range(1, expected + 1):
        path = out / f"page-{page}.png"
        (out / f"render-{page:0{len(str(expected))}d}.png").rename(path)
        mark_inspection_raster(path)
    return "poppler"


def prepare_pdf_inspection(pdf, count, out, previous_pdf=None, previous_inspection=None, *, guide=None):
    if (previous_pdf is None) != (previous_inspection is None):
        raise ValueError("Supply both the previous PDF and its inspection receipt to carry page reviews.")
    prior = eligible = None
    if previous_pdf is not None:
        prior = read_json(previous_inspection)
        eligible = _inspected_pages(previous_pdf, previous_inspection, len(prior["pages"]), prior)
    carried = 0
    with fresh_output(out, "inspection.json") as stage:
        pdf_hash = file_hash(pdf)
        engine = rasterize(pdf, stage, count)
        if file_hash(pdf) != pdf_hash:
            raise ValueError("PDF changed while rendering. Rerender and inspect the final bytes.")
        record = {
            "pdfSha256": pdf_hash, "renderer": engine, "reviewer": "",
            "pages": [{"page": i, "imageSha256": file_hash(stage / f"page-{i}.png"),
                       "checks": {key: "pending" for key in CHECKS}} for i in range(1, count + 1)],
        }
        if prior and engine == prior["renderer"]:
            for page, previous in zip(record["pages"], prior["pages"]):
                n = page["page"]
                if n in eligible and page["imageSha256"] == previous["imageSha256"]:
                    page.update(checks=previous["checks"], carriedFromPage=n, inspectedBy=eligible[n])
                    carried += 1
            if carried:
                write_json(stage / "previous-inspection.json", prior)
                record["previousInspectionSha256"] = file_hash(stage / "previous-inspection.json")
        if guide:
            record.update(guide)
        write_json(stage / "inspection.json", record)
    return carried


def render_pages(manifest, parent, out, previous_pdf=None, previous_inspection=None):
    folder, receipt, _, _ = verify_pack(manifest, parent)
    count = receipt["pageCount"]
    carried = prepare_pdf_inspection(folder / FILES[0], count, out, previous_pdf, previous_inspection)
    print(f"Rendered {count}/{count} PDF pages. Visually inspected: {carried}/{count}. "
          "Inspect every pending image and record its results in inspection.json.")


def _inspected_pages(pdf, inspection, count, review=None):
    if review is None:
        review = read_json(inspection)
    scan_private(review)
    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        raise ValueError("Inspection requires a positive final PDF page count.")
    if review["pdfSha256"] != file_hash(pdf):
        raise ValueError("Inspection belongs to a different PDF.")
    pages = review["pages"]
    if not isinstance(pages, list) or [p["page"] for p in pages] != list(range(1, count + 1)):
        raise ValueError("Inspection must include exactly one entry for each final PDF page, in order.")
    prior = None
    if "previousInspectionSha256" in review:
        source = safe_local_path(inspection.parent, "previous-inspection.json")
        if file_hash(source) != review["previousInspectionSha256"]:
            raise ValueError("The archived prior inspection differs from its recorded digest.")
        prior = read_json(source)
        if prior["renderer"] != review["renderer"]:
            raise ValueError("Carry a page only after rendering both versions with the same engine.")
    passed = {}
    with tempfile.TemporaryDirectory() as temp:
        rasterize(pdf, Path(temp), count, review["renderer"])
        for page in pages:
            name = f"page-{page['page']}.png"
            if page["imageSha256"] != file_hash(Path(temp) / name) or file_hash(safe_local_path(inspection.parent, name)) != page["imageSha256"]:
                raise ValueError("Inspection image differs from the final PDF render: " + name)
            n = page["page"]
            reviewer = review.get("reviewer")
            if "carriedFromPage" in page:
                if not prior or type(page["carriedFromPage"]) is not int or page["carriedFromPage"] != n or n > len(prior["pages"]):
                    raise ValueError("Missing source for a carried page inspection.")
                previous = prior["pages"][n - 1]
                reviewer = previous.get("inspectedBy") if "carriedFromPage" in previous else prior.get("reviewer")
                if (previous["page"] != n or previous["imageSha256"] != page["imageSha256"]
                        or page.get("inspectedBy") != reviewer or previous["checks"] != page["checks"]
                        or any(previous["checks"].get(key) != "pass" for key in CHECKS)):
                    raise ValueError("Carried page must match the exact previously inspected raster and its checks.")
            if isinstance(reviewer, str) and reviewer.strip() and all(page.get("checks", {}).get(key) == "pass" for key in CHECKS):
                passed[n] = reviewer
    return passed


def verify_pdf_pages(pdf, inspection, count):
    """Verify a named per-page inspection against a fresh render of this exact PDF."""
    passed = len(_inspected_pages(pdf, inspection, count))
    if passed != count:
        raise ValueError(f"Document inspection: {passed}/{count} pages passed. A named reviewer must inspect every final page.")
    return passed


def render_guide(manifest, parent, out):
    folder, receipt, _, _ = verify_pack(manifest, parent)
    register = read_json(folder / design_guide.FILES["guideRegister"])
    count = register["renderedPdfPages"]
    if not count:
        raise ValueError("Build the guide with PDFium or Poppler before presentation.")
    review = dict(guide=receipt["designGuide"], cssSha256=register["cssSha256"],
                  pageIds=[page["id"] for page in register["pages"]])
    review.update({k: False for k in design_guide.VISUAL_CHECKS})
    prepare_pdf_inspection(folder / design_guide.FILES["guidePdf"], count, out, guide=review)
    print(f"Inspect {count} pages and the offline HTML. Record only observed results in {out / 'inspection.json'}.")


def verify_inspection(manifest, parent, inspection, guide_inspection=None):
    folder, receipt, data, stats = verify_pack(manifest, parent)
    count = receipt["pageCount"]
    passed = verify_pdf_pages(folder / FILES[0], inspection, count)
    if "designGuide" in receipt:
        if guide_inspection:
            design_guide.check_inspection(folder, receipt, guide_inspection)
            for name in ("guideHtml", "guidePdf"):
                print(f"[Visual Design Standards Guide]({(folder / design_guide.FILES[name]).resolve().as_uri()})")
        elif data["worksheet"]["evidenceMode"] == "application" or "designPreviews" in data["worksheet"]:
            raise ValueError("Inspect the visual guide first. Provide --guide-inspection.")
    print(f"Document ready for owner review: {passed}/{count} pages have a named visual inspection.")
    print(coverage_text(stats))
    print("Site-wide source and rendered coverage:", "supported" if stats["siteWide"] else "incomplete or outside scope")
    print("Open worksheet topics:", ", ".join(data["worksheet"]["topicGaps"]) or "none recorded")
    for rule in data["worksheet"]["rules"]:
        if rule.get("evidenceGap"):
            print(f"- {rule['id']}: {rule['evidenceGap']}")
    for gap in [*stats["gaps"], *stats["comparisonGapDetails"]]:
        print("-", gap)
    for label, name in (("Illustrated PDF", FILES[0]), ("Proposed stylesheet", FILES[1])):
        print(f"[{label}](<{(folder / name).resolve().as_posix()}>)")
    print(f"Version {data['version']} is ready to present to {data['worksheet']['owner']}. "
          "In a guided review, use the current decision or final package gate in the checkpoint. "
          "In a Phase 1-only review, ask for approval or revisions within its stated scope.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("init", help="Create an empty, unverified worksheet in the private run folder")
    for name in ("version", "owner", "project"):
        start.add_argument("--" + name, required=True)
    start.add_argument("--mode", choices=("application", "fictional"), default="application")
    start.add_argument("--project-root",
                       help="Target application checkout for Verify setup. Omit for a worksheet-only run.")
    start.add_argument("--instruction-file", help="Project-relative assistant instructions (default: AGENTS.md)")
    start.add_argument("--owner-scope", help="Owner instruction required for a scoped review")
    start.add_argument("--access", choices=("repository","url-only","source-unavailable"), default="repository")
    start.add_argument("--audit-only", action="store_true", help="Keep application and project instructions read-only")
    start.add_argument("--guided", action="store_true", help="Include the complete guided review's additional topics")
    start.add_argument("--historical", action="store_true", help="Prepare a blank worksheet for an existing older review")
    start.add_argument("--scope", choices=("full", "scoped"), default="full")
    start.add_argument("--out", type=Path, required=True)
    inventory = commands.add_parser("inventory", help="Bind discovery and resume into a fresh worksheet")
    inventory.add_argument("manifest", type=Path)
    inventory.add_argument("--ledger", required=True)
    inventory.add_argument("--out", type=Path, required=True)
    progress = commands.add_parser("progress", help="Verify a private inventory batch before making proposals")
    progress.add_argument("manifest", type=Path)
    for name in ("css", "check", "build", "render-pages", "render-guide", "verify"):
        sub = commands.add_parser(name)
        sub.add_argument("manifest", type=Path)
        if name in ("build", "render-pages", "render-guide", "verify"):
            sub.add_argument("--packs", type=Path, required=True, help="Parent of the versioned review folder")
        if name in ("css", "render-pages", "render-guide"):
            sub.add_argument("--out", type=Path, required=True)
        if name == "verify":
            sub.add_argument("--inspection", type=Path, required=True)
            sub.add_argument("--guide-inspection", type=Path)
        if name == "build":
            sub.add_argument("--guide-plan", help="Relative path to the isolated synthetic preview plan")
            sub.add_argument("--channel", choices=("chrome","msedge","chromium"))
        if name == "render-pages":
            sub.add_argument("--previous-pdf", type=Path)
            sub.add_argument("--previous-inspection", type=Path)
    args = parser.parse_args()
    if args.command == "init":
        initialize(args)
    elif args.command == "progress":
        print(json.dumps(batch_progress(args.manifest), indent=2))
    elif args.command == "inventory":
        root = args.manifest.parent.resolve()
        if args.out.parent.resolve() != root:
            raise ValueError("Keep the new worksheet beside its source evidence.")
        data = read_json(args.manifest)
        cov = data["worksheet"]["coverage"]
        ref = dict(path=args.ledger, sha256=file_hash(safe_local_path(root, args.ledger)))
        if cov.get("discovery", {}).get("sha256"):
            discovery.reconcile(data, root, cov)
        bound = discovery.scaffold(root, ref, cov["rows"])
        ledger = read_json(root / args.ledger)
        if ledger["project"] != data["project"]["name"] or cov["scope"] != bound["scope"]:
            raise ValueError("Preserve the project and requested scope.")
        if cov.get("auditOnly") and not bound.get("auditOnly"):
            raise ValueError("Preserve the audit-only request.")
        cov.update(bound)
        write_json(args.out, data)
        print(json.dumps(dict(conditions=len(cov["rows"]), discovery=ref)))
    elif args.command == "css":
        data = read_json(args.manifest)
        metadata(data)
        css = build_stylesheet(data).encode("utf-8")
        with args.out.open("xb") as target:
            target.write(css)
        print("Proposed CSS SHA-256:", hashlib.sha256(css).hexdigest())
    elif args.command == "check":
        _, _, stats = checked(args.manifest)
        print(json.dumps(stats, indent=2, ensure_ascii=False))
    elif args.command == "build":
        manifest = capture_guide(args.manifest, args.guide_plan, args.channel) if args.guide_plan else args.manifest
        build(manifest, args.packs)
    elif args.command == "render-pages":
        render_pages(args.manifest, args.packs, args.out, args.previous_pdf, args.previous_inspection)
    elif args.command == "render-guide":
        render_guide(args.manifest, args.packs, args.out)
    else:
        verify_inspection(args.manifest, args.packs, args.inspection, args.guide_inspection)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"Phase 1: {exc}")
