"""Reconcile reviewed, offline discovery evidence with an owner's audit scope."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path, PurePosixPath
import re
import stat
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

import project_discovery as project
import style_scan
from verify_state import digest, local, require
from worksheet_evidence import _image_receipt
from worksheet_io import parse_json, scan_private


INPUTS = ("source", "navigation", "sitemap", "runtime", "templates", "components", "documentation")
CONTEXT = {"role", "state", "system", "viewport", "theme", "fixture", "scroll", "viewId",
           "pageId", "visualContext", "component", "consumer"}
ROUTE = re.compile(r"(?:/[A-Za-z0-9._~/-]*|screen:[A-Za-z0-9][A-Za-z0-9_-]{0,120})")
LINK = re.compile(r"""\b(href|to|path|route|routerLink)\s*[:=]\s*\{?\s*["']([^"'\r\n]{1,512})["']"""
                  r"""|\b(?:navigate|router\.push)\(\s*["']([^"'\r\n]{1,512})["']""", re.I)
CONDITIONAL = re.compile(r'<(?:dialog|details|template)\b|aria-(?:expanded|controls|haspopup)|'
                         r'\b(?:v-if|ngIf|data-state|popover)\b|role=["\x27](?:dialog|tab|menu)', re.I)
TEMPLATES = {"templates", "reports", "emails", "partials"}


def _file(root, name, limit):
    require(isinstance(name, str) and style_scan._public(name) and not project.PRIVATE.search(name)
            and all(re.fullmatch(r"[A-Za-z0-9_+(\[][A-Za-z0-9_.+()\] -]*", part)
                    and not project.PRIVATE.search(part) and not part.endswith((" ", ".")) and part.lower() not in project.EXCLUDE
                    and not Path(part).is_reserved() for part in name.split("/")),
            "Select sanitized local evidence files.")
    path = local(root, name, must_exist=True)
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and 0 < info.st_size <= limit
            and not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            "Discovery evidence must be a bounded, unlinked regular file.")
    return path


def _read(root, ref, source):
    name = ref["path"]
    require(isinstance(name, str) and (name.startswith("source/") if source else name.endswith(".json")
            and not name.startswith("source/")), "Separate source snapshots and discovery records.")
    file = _file(root, name, style_scan.MAX_SIZE)
    if source:
        require(file.suffix.lower() in project.WEB | project.OTHER or file.name in ("package.json", "sitemap.xml"),
                "Use reviewed application snapshots only.")
    with file.open("rb") as stream:
        data = stream.read(style_scan.MAX_SIZE + 1)
    checksum = sha256(data).hexdigest()
    require(len(data) <= style_scan.MAX_SIZE and checksum == ref["sha256"], "Discovery evidence changed.")
    text = data.decode("utf-8-sig")
    scan_private(text)
    return text if source else parse_json(data)


def _route(value):
    return (isinstance(value, str) and ROUTE.fullmatch(value) and "//" not in value
            and not {".", ".."}.intersection(value.split("/")) and not project.PRIVATE.search(value)
            and style_scan._public(value))


def _destination(value, base, origins, limits):
    """Only inspect literal names. No candidate is opened or fetched."""
    try:
        link = urlsplit(value)
        if (link.scheme or link.netloc) and f"{link.scheme}://{link.netloc}" not in origins:
            limits.add("Check external or ambiguous navigation against the authorized scope.")
            return
        if link.query or link.fragment or not link.path or not (base or link.path.startswith("/")):
            limits.add("Resolve parameterized or conditional navigation.")
            return
        path = urljoin(base or "/", link.path)
        if _route(path):
            return path
    except ValueError:
        pass
    limits.add("Resolve an unsupported or dynamic route.")


def _inspect(documents, origins, limits):
    """Extract only route and consumer hints from the explicit snapshots."""
    names = set(documents)
    frameworks = project._frameworks(documents.pop("package.json").encode(), limits) if "package.json" in names else []
    routes, navigation, sitemap, conditional, templates = set(), set(), set(), set(), set()
    if "sitemap.xml" in names:
        xml = documents.pop("sitemap.xml")
        require("<!" not in xml, "Use a plain sitemap without declarations.")
        try:
            sites = ElementTree.fromstring(xml)
        except ElementTree.ParseError:
            raise ValueError("Supply a valid local sitemap.") from None
        require(sites.tag.split("}")[-1] == "urlset", "Supply the reviewed sitemap entries.")
        for element in sites.findall("{*}url/{*}loc"):
            route = _destination((element.text or "").strip(), None, origins, limits)
            if route:
                sitemap.add(route)
        if not sitemap:
            limits.add("No usable local sitemap routes were found.")
    pages = []
    for name, text in documents.items():
        path = PurePosixPath(name)
        if TEMPLATES.intersection(path.parts) or path.suffix in project.OTHER:
            templates.add("source/" + name)
        entry = project._route(name, ".", frameworks, names, limits)
        base = None
        if entry and _route(entry["route"]):
            base = entry["route"]
            pages.append(entry)
            routes.add(base)
        if path.suffix in style_scan.SHEETS:
            continue
        if CONDITIONAL.search(text):
            conditional.add("source/" + name)
        for match in LINK.finditer(text):
            value = match[2] or match[3]
            if PurePosixPath(value).suffix in style_scan.SHEETS:
                continue
            route = _destination(value, base, origins, limits)
            if route:
                (routes if (match[1] or "").lower() in ("path", "route") else navigation).add(route)
        if re.search(r"""\b(?:path|route|href|to)\s*[:=]\s*(?:\{[^"']|[\x60$])""", text):
            limits.add("Review nonliteral routing and navigation.")
    if len({p["route"] for p in pages}) != len(pages):
        limits.add("Several source files suggest the same route.")
    by_file = {p["file"]:p["route"] for p in pages}
    _, shared = style_scan.discovery_graph(documents.items(), [""], pages, limits)
    consumers = {"source/" + s["file"]: sorted(by_file[k] for k in s["consumers"]) for s in shared}
    return dict(routes=sorted(routes), navigation=sorted(navigation), sitemap=sorted(sitemap),
                shared=consumers, conditional=sorted(conditional), templates=sorted(templates))


def inspect_sources(folder, sources, origins=()):
    root = Path(folder).absolute()
    require(root.resolve(strict=True) == root and root.is_dir(), "Select an unlinked audit folder.")
    require(isinstance(sources, list) and len(sources) <= 4096, "Supply a bounded source inventory.")
    documents, seen, limits = {}, set(), set()
    size = 0
    for ref in sources:
        require(isinstance(ref, dict) and set(ref) == {"path", "sha256"}, "Supply each source receipt.")
        text = _read(root, ref, True)
        name = ref["path"][len("source/"):]
        require(name.casefold() not in seen, "Duplicate source snapshot.")
        seen.add(name.casefold())
        size += len(text)
        require(size <= 32 * 1024 * 1024, "Split large source reviews into smaller scopes.")
        documents[name] = text
    hints = _inspect(documents, origins, limits)
    if not hints["routes"]:
        limits.add("No static application routes were established.")
    return dict(hints, limits=sorted(limits))


def _inputs(root, ledger, audit, files, limits):
    sources = set(files)
    inputs = ledger["inputs"]
    require(isinstance(inputs, dict) and inputs.keys() <= set(INPUTS), "Unknown discovery input.")
    receipts = {}
    for kind in INPUTS:
        ref = inputs.get(kind)
        if ref is None:
            limits.add("Missing discovery review: " + kind)
            continue
        require(isinstance(ref, dict), "Supply a discovery status.")
        if ref.get("status") != "checked":
            require(set(ref) == {"status", "reason"} and ref["status"] in ("unknown", "not-applicable")
                    and isinstance(ref["reason"], str) and ref["reason"].strip(), "Explain unavailable discovery.")
            if ref["status"] == "unknown" or kind in ("source", "runtime"):
                limits.add("Unverified discovery: " + kind)
            continue
        require(set(ref) == {"status", "path", "sha256"}, "Supply a reviewed local receipt.")
        record = _read(root, ref, False)
        scan_private(record)
        files.add(ref["path"])
        keys = {"schema", "kind", "project", "runId", "routes", "conditions", "unknowns"}
        if kind == "source":
            keys.add("sourceFiles")
            expected = record.get("sourceFiles")
            require(isinstance(expected, list) and len(expected) == len(set(expected)), "List source files once.")
            if sources != set(expected):
                limits.add("The reviewed source inventory and local snapshots differ.")
        require(set(record) == keys and record["schema"] == "discovery-input/1" and record["kind"] == kind
                and record["project"] == audit["project"]["name"] and record["runId"] == audit["run"]["id"]
                and isinstance(record["routes"], list) and all(_route(r) for r in record["routes"])
                and isinstance(record["conditions"], list) and isinstance(record["unknowns"], list),
                "Use a sanitized receipt for this project, input and audit run.")
        if not record["routes"] or record["unknowns"]:
            limits.add("Incomplete discovery evidence: " + kind)
        receipts[kind] = record
    return receipts


def _same(fields, target):
    return fields.items() <= target.items() and digest(fields) == digest({k:target[k] for k in fields})


def _capture(root, check, context, checksum, files, images):
    require(isinstance(checksum, str) and re.fullmatch("[a-f0-9]{64}", checksum), "Supply the rendered image hash.")
    matches = [e for e in check["evidence"] if e.get("capture", {}).get("imageSha256") == checksum]
    require(len(matches) == 1, "Match the rendered receipt to one current check image.")
    match = matches[0]
    name = match["path"]
    require(name not in files, "Use a distinct current capture for each rendered condition.")
    _file(root, name, 32_000_000)
    actual, size = _image_receipt(root, name, images)
    observed = match["capture"]["context"]
    scale = match["capture"].get("rasterScale")
    bounds = observed.get("imageCssBounds", context["viewport"])
    require(type(scale) in (int, float) and scale > 0 and
            all(abs(px - bounds[k] * scale) <= 1 for px, k in zip(size, ("width", "height"))),
            "Check the recorded size of the rendered image.")
    fields = {k:v for k,v in context.items() if k not in {"route", "pageId", "component", "consumer"}}
    require(actual == checksum and observed["page"] == context["route"] and _same(fields, observed)
            and check.get("visualCapture", {}).get("image", name) == name, "Rendered evidence or context differs.")
    files.add(name)


def reconcile(folder, audit, seed):
    """Return scope gaps without changing audit, seed, permissions or application files."""
    ledger = audit.get("visualDiscovery")
    if ledger is None:
        return dict(known=False, limits=["Independent discovery evidence is unavailable."], files=[])
    scan_private(ledger)
    require(isinstance(ledger, dict) and set(ledger) == {"schema", "sources", "inputs", "unknowns"}
            and ledger["schema"] == "visual-discovery/1" and isinstance(ledger["unknowns"], list),
            "Supply a versioned visual discovery ledger.")
    root = Path(folder).absolute()
    hints = inspect_sources(root, ledger["sources"], audit["scope"]["allowedOrigins"])
    limits = set(hints.pop("limits"))
    files = {s["path"] for s in ledger["sources"]}
    snapshots = {s["sha256"] for s in ledger["sources"]}
    records = _inputs(root, ledger, audit, files, limits)
    if ledger["unknowns"] or not audit["scope"]["discoveryComplete"] or any(
            s["status"] != "reviewed" for s in audit["scope"]["discoverySources"]):
        limits.add("The discovery review still has unresolved areas.")
    routes = {p["route"] for p in audit["pages"]}
    inherited = {r["page"] for r in seed["inventory"]}
    found = set()
    for kind, label in (("source", "routes"), ("navigation", "navigation"), ("sitemap", "sitemap")):
        found.update(hints[label])
        if not set(hints[label]) <= set(records.get(kind, {}).get("routes", [])):
            limits.add("Reconcile independent route evidence: " + kind)
    checks, by_route = {}, defaultdict(list)
    for page in audit["pages"]:
        base = {(c["role"], c["state"], c["viewport"]["width"], c["viewport"]["height"]) for c in page["checks"]}
        if len(base) != len(page["roles"]) * len(page["expectedStates"]) * len(audit["scope"]["viewports"]):
            limits.add("A page has missing role, state or viewport checks.")
        for check in page["checks"]:
            context = {k:check[k] for k in CONTEXT if k in check}
            if "pageId" not in context:
                context["pageId"] = page.get("pageId", page.get("id"))
            context["route"] = page["route"]
            checks[check["id"]] = check, context
            by_route[page["route"]].append(check["id"])
    matched = defaultdict(set)
    consumers, templates, views, images = set(), set(), defaultdict(set), {}
    missing = []
    for kind, record in records.items():
        found.update(record["routes"])
        for item in record["conditions"]:
            require(isinstance(item, dict) and {"route", "role", "state"} <= item.keys() <=
                    CONTEXT | {"route", "checkId", "imageSha256", "sourceFile"}
                    and item["route"] in record["routes"], "Identify a discovery condition and its route.")
            fields = {k:v for k,v in item.items() if k in CONTEXT}
            keys = [k for k in by_route[item["route"]] if _same(fields, checks[k][1])]
            if kind == "runtime":
                key = item.get("checkId")
                require(key in keys and key not in matched[kind] and "viewport" in item
                        and checks[key][0]["disposition"] == "reviewed", "Use one matching rendered check.")
                _capture(root, *checks[key], item.get("imageSha256"), files, images)
                binding = checks[key][0].get("visualCapture")
                if binding and not any(i["sha256"] in snapshots for i in binding["inputs"]):
                    limits.add("The rendered view has no matching source revision in this discovery review.")
                keys = [key]
            if not keys:
                missing.append(dict(fields, route=item["route"], input=kind))
                continue
            matched[kind].update(keys)
            name = item.get("sourceFile")
            if name:
                require(name in files and name.startswith("source/"), "Bind a reviewed source file.")
                views[name].update((checks[k][1].get("viewId"), item["state"]) for k in keys)
                if kind == "templates":
                    templates.add(name)
            if kind == "components":
                require(item.get("component") and item.get("consumer"), "Identify each shared consumer.")
                consumers.add((name, item["route"]))
    if missing:
        limits.add("Discovered roles, states or views lack matching audit checks.")
    if not set(hints["templates"]) <= templates:
        limits.add("Reconcile templates and generated outputs.")
    if any(len(views[name]) < 2 for name in hints["conditional"]):
        limits.add("Check conditional views and their alternate states.")
    if any((path, route) not in consumers for path, seen in hints["shared"].items() for route in seen):
        limits.add("Map shared sources to each consuming route.")
    links = {r["id"]:r["checkIds"] for r in audit["inventoryReconciliation"]}
    bound, excluded, unresolved = set(), set(), []
    for row in seed["inventory"]:
        ids = links.get(row["id"], [])
        skip = row.get("phase1", {}).get("disposition") == "excluded"
        fields = {k:row[k] for k in CONTEXT if k in row}
        fields["route"] = row["page"]
        if not ids or any(key not in checks or not _same(fields, checks[key][1])
                          or any(row.get(k) != checks[key][1].get(k) for k in ("viewId", "visualContext"))
                          or skip != (checks[key][0]["disposition"] == "excluded") for key in ids):
            unresolved.append(row["id"])
        else:
            bound.update(ids)
            if skip:
                excluded.update(ids)
    if unresolved:
        limits.add("Reconcile missing or changed approved conditions and exclusions.")
    required = checks.keys() - excluded
    if not required or not required <= matched["runtime"] or not required <= matched["source"]:
        limits.add("Check every applicable condition against source and rendered evidence.")
    if any(k not in matched["components"] for k in required if "consumer" in checks[k][1]):
        limits.add("Review every component consumer independently.")
    if found != routes or inherited - routes:
        limits.add("Reconcile additional, missing or unconfirmed routes.")
    return dict(known=not limits, limits=sorted(limits), files=sorted(files), static=hints,
                discoveredRoutes=sorted(found), addedRoutes=sorted((found | routes) - inherited),
                missingRoutes=sorted((found | inherited) - routes), notRediscoveredRoutes=sorted(inherited - found),
                missingConditions=sorted(unresolved), addedChecks=sorted(checks.keys() - bound),
                unmatched=missing)
