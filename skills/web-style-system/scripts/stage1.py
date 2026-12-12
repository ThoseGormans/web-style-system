"""Build and inspect a local Stage 1 proposal. Python 3.11+, no network access."""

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

from worksheet_evidence import SYSTEMS, mark_inspection_raster, validate_evidence
from worksheet_io import file_hash, read_json, safe_local_path, scan_private, write_json
from worksheet_rules import GUIDED_TOPICS, REQUIRED_TOPICS, build_stylesheet, validate_rules


HERE = Path(__file__).resolve().parent
LEGACY_FILES = ("STYLE-STANDARD.pdf", "proposed.css", "STYLE-STANDARD.md", "STYLE-STANDARD.html", "AI-AUDIT-PROMPT.md")
REGISTER = "DECISION-REGISTER.json"
FILES = (*LEGACY_FILES, REGISTER)
CHECKS = ("readability", "clipping", "imagesAndAnnotations")
AUDIT_INPUTS = {"branch": "Designated branch", "origins": "Permitted origins and paths",
                "accessPolicy": "Access instructions", "outputPaths": "Fresh audit output paths"}


def metadata(data):
    scan_private(data)
    if not isinstance(data, dict) or data.get("schemaVersion") != "1.0" or data.get("status") != "Proposed":
        raise ValueError("Stage 1 generates Proposed worksheets using atlas schemaVersion 1.0.")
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
    if args.guided:
        ws["reviewMode"] = "guided"
    ws["coverage"]["scope"] = args.scope
    ws["coverage"]["systems"] = {key: {"inventory": "unknown", "basis": "Discovery pending."} for key in SYSTEMS}
    topics = (*REQUIRED_TOPICS, *GUIDED_TOPICS) if args.guided else REQUIRED_TOPICS
    ws["topicGaps"] = {topic: "Evidence pending." for topic in topics}
    metadata(data)
    write_json(args.out, data)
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


def checked(manifest):
    data = read_json(manifest)
    metadata(data)
    return _checked_data(manifest, data, legacy=False)


def _checked_data(manifest, data, *, legacy):
    css = build_stylesheet(data, legacy=legacy).encode("utf-8")
    digest = hashlib.sha256(css).hexdigest()
    validate_rules(data, legacy=legacy)
    stats = validate_evidence(data, manifest.parent, digest)
    ws = data["worksheet"]
    if any(reason == "Evidence pending." for reason in ws["topicGaps"].values()) or any(
            system["basis"] == "Discovery pending." for system in ws["coverage"]["systems"].values()):
        raise ValueError("Replace starter placeholders with demonstrated topics or specific gaps and inventory bases.")
    stats["cssSha256"] = digest
    return data, css, stats


def coverage_text(stats):
    unknown = ", ".join(stats["unknownSystems"]) or "none"
    prefix = "Fictional fixture" if stats["mode"] == "fictional" else "Application"
    return (f"{prefix} coverage: {stats['reviewed']}/{stats['total']} inventoried in-scope page/component/state conditions reviewed. "
            f"Systems with unknown denominators: {unknown}. Owner exclusions: {stats['excluded']}. "
            f"Actual application screenshots: {stats['applicationScreenshots']}. "
            f"Application output captures: {stats['outputCaptures']}. Fictional captures: {stats['fictionalCaptures']}. "
            f"Matched pairs: {stats['matchedPairs']}. Protected presentation fingerprints reviewed: "
            f"{stats['preservationReviewed']}/{stats['preservationTotal']} pairs.")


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
    labels = {"approved": "Selected for final review", "deferred": "Deferred", "retained": "Retained exception"}
    rows = []
    for item in choices:
        members = item.get("members")
        if (not isinstance(members, list) or not members or any(key not in rules for key in members)
                or item.get("choice") not in labels
                or any(not isinstance(item.get(key), str) or not item[key].strip() for key in ("id", "scope", "terms"))):
            raise ValueError("Each revised decision needs resolved choices, rule IDs, terms and a named scope.")
        title = f"{item['id']} · {labels[item['choice']]}"
        details = [item["terms"], "Applies to " + item["scope"], "Rules: " + ", ".join(f"{k} ({rules[k]})" for k in members)]
        details.extend("Requested revision: " + change for change in amendments.get(item["id"], []))
        rows.append((title, details))
    return rows


def write_companions(folder, data, stats):
    ws = data["worksheet"]
    scope = ws["coverage"]["scope"]
    rules = ws["rules"]
    sections = [
        ("Proposal", [data["project"]["name"], f"Version {data['version']} · {ws['date']}", approval_label(data),
                      f"Stylesheet SHA-256 {stats['cssSha256']}", f"Requested scope: {scope}. {coverage_text(stats)}"]),
        ("Theme tokens", [f"{t['name']} = {t['value']} · {t['role']} · {t['useWhen']}" for t in ws["tokens"]]),
        ("Rule decisions", [
            f"{r['id']} · {r['name']} ({r.get('status', 'Proposed')}). {r['useWhen']} "
            + f"{r['selector']} — " + ", ".join(f"{k}: {v}" for k, v in r["styles"].items())
            + (" · Named exception: " + r["exception"]["name"] + " — " + r["exception"]["reason"] if r.get("exception") else "")
            + (" · " + ", ".join(f"{k}: {v}" for k, v in r["example"].items()) if r.get("example") else "")
            + (" · Evidence gap: " + r["evidenceGap"] if r.get("evidenceGap") else "")
            + (" · Existing approval: " + r["approval"] if r.get("approval") else "")
            for r in rules]),
        ("Undemonstrated worksheet topics", [f"{k}: {v}" for k, v in ws["topicGaps"].items()]),
        ("Presentation systems", [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in ws["coverage"]["systems"].items()]),
        ("Coverage matrix", [json.dumps(r, ensure_ascii=False) for r in ws["coverage"]["rows"]]),
        ("Coverage gaps and approval impact", stats["gaps"]),
    ]
    if stats.get("decisionSummary"):
        sections.insert(1, ("Your choices for this version",
                            [title + ". " + ". ".join(details) for title, details in stats["decisionSummary"]]))
    md = ["# " + markdown_text(data["title"]), "[Illustrated PDF](STYLE-STANDARD.pdf) · [Proposed stylesheet](proposed.css)"]
    body = ['<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
            '<style>body{max-width:78ch;margin:2rem auto;padding:0 1rem;font:1rem/1.5 system-ui;overflow-wrap:anywhere}</style>',
            "<title>" + html.escape(data["title"]) + "</title><h1>" + html.escape(data["title"]) + "</h1>",
            '<a href="STYLE-STANDARD.pdf">Illustrated PDF</a> · <a href="proposed.css">Proposed stylesheet</a>']
    for title, rows in sections:
        md.extend(["## " + title, "\n".join("- " + markdown_text(s) for s in rows) or "None recorded."])
        body.append("<h2>" + title + "</h2><ul>" + "".join("<li>" + html.escape(s) + "</li>" for s in rows) + "</ul>")
    (folder / "STYLE-STANDARD.md").write_text("\n\n".join(md) + "\n", encoding="utf-8")
    (folder / "STYLE-STANDARD.html").write_text("<!doctype html>\n" + "\n".join(body), encoding="utf-8")
    rule_ids = ", ".join(r["id"] for r in rules) or "none recorded"
    decision_lines = ["- " + markdown_text(title + ". " + ". ".join(details))
                      for title, details in stats.get("decisionSummary", [])]
    audit_inputs = ws.get("auditInputs", {})
    audit_lines = [f"- {label}: {markdown_text(audit_inputs.get(key, 'Confirm from project instructions before execution.'))}"
                   for key, label in AUDIT_INPUTS.items()]
    prompt = (f"# Draft · Stage 2 audit prompt\n\n{markdown_text(approval_label(data))}.\n\n"
              f"Project: {markdown_text(data['project']['name'])}. Version: {markdown_text(data['version'])}. "
              f"Scope: {scope}. Candidate rule IDs: {markdown_text(rule_ids)}.\n\n"
              f"[Style proposal](STYLE-STANDARD.pdf) · PDF SHA-256 `{file_hash(folder / FILES[0])}`.\n"
              f"[Stylesheet](proposed.css) · CSS SHA-256 `{stats['cssSha256']}`.\n"
              f"[Decision register]({REGISTER})\n\n"
              "Use the owner's dated final decision for the exact version, hashes, rule IDs, exceptions and scope. "
              "In a guided run, consume this handoff as soon as the owner approves the revised package and proceeding "
              "to Phase 2. For a Phase 1-only request, keep the handoff parked until a separate Stage 2 request. "
              "Compare the delivered stylesheet hash with the approval and build records. Resolve a mismatch before auditing. "
              "Then use the installed START-PAGE-AUDIT.md template with those decisions, the coverage matrix, "
              "the existing branch and access instructions, and fresh reviewed and private output paths.\n")
    prompt += "\n" + "\n".join(audit_lines) + "\n\n## Scope discussed with the owner\n\n"
    prompt += "\n".join(decision_lines) or "Individual choices are pending."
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
                    shutil.copyfileobj(source, target)
        except OSError:
            for path in copied:
                path.unlink(missing_ok=True)
            if not any(destination.iterdir()):
                destination.rmdir()
            raise


def build(manifest, parent):
    data, css, stats = checked(manifest)
    stats["decisionSummary"] = decision_summary(data["worksheet"])
    destination = parent / data["version"]
    with fresh_output(destination, "build.json") as stage:
        (stage / "proposed.css").write_bytes(css)
        count = render_pdf(data, manifest.parent, stage / "STYLE-STANDARD.pdf", stats)
        write_json(stage / REGISTER, decision_register(data, stats["cssSha256"], file_hash(stage / FILES[0])))
        write_companions(stage, data, stats)
        write_json(stage / "build.json", {
            "schemaVersion": "stage1-build/3", "version": data["version"], "manifestSha256": file_hash(manifest),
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
    if not legacy and (receipt.get("schemaVersion") not in ("stage1-build/2", "stage1-build/3")
                       or set(receipt["artifacts"]) != set(FILES)):
        raise ValueError("Build receipt has an unsupported format or incomplete artifact inventory.")
    for name in LEGACY_FILES if legacy else FILES:
        if receipt["artifacts"][name] != file_hash(safe_local_path(folder, name)):
            raise ValueError("Artifact changed after build: " + name)
    # Only recheck older CSS after binding the archived manifest and all artifact hashes.
    data, css, stats = _checked_data(manifest, data, legacy=legacy or receipt["schemaVersion"] == "stage1-build/2")
    if (folder / "proposed.css").read_bytes() != css:
        raise ValueError("Delivered CSS differs from the canonical worksheet rules.")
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


def prepare_pdf_inspection(pdf, count, out, previous_pdf=None, previous_inspection=None):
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


def verify_inspection(manifest, parent, inspection):
    folder, receipt, data, stats = verify_pack(manifest, parent)
    count = receipt["pageCount"]
    passed = verify_pdf_pages(folder / FILES[0], inspection, count)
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
    start.add_argument("--guided", action="store_true", help="Include the complete guided review's additional topics")
    start.add_argument("--scope", choices=("full", "scoped"), default="full")
    start.add_argument("--out", type=Path, required=True)
    for name in ("css", "check", "build", "render-pages", "verify"):
        sub = commands.add_parser(name)
        sub.add_argument("manifest", type=Path)
        if name in ("build", "render-pages", "verify"):
            sub.add_argument("--packs", type=Path, required=True, help="Parent of the versioned review folder")
        if name in ("css", "render-pages"):
            sub.add_argument("--out", type=Path, required=True)
        if name == "verify":
            sub.add_argument("--inspection", type=Path, required=True)
        if name == "render-pages":
            sub.add_argument("--previous-pdf", type=Path)
            sub.add_argument("--previous-inspection", type=Path)
    args = parser.parse_args()
    if args.command == "init":
        initialize(args)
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
        build(args.manifest, args.packs)
    elif args.command == "render-pages":
        render_pages(args.manifest, args.packs, args.out, args.previous_pdf, args.previous_inspection)
    else:
        verify_inspection(args.manifest, args.packs, args.inspection)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"Stage 1: {exc}")
