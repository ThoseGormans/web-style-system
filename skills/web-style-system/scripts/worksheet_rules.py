"""Canonical Stage 1 worksheet decisions and their offline CSS projection."""

import math
import re


REQUIRED_TOPICS = (
    "colors", "h1", "h2", "h3", "body", "form-text", "button-text", "table-text",
    "chart-text", "button-primary", "button-secondary", "button-destructive",
    "button-selected", "button-disabled", "actionable", "disabled", "read-only",
    "informational", "table-border", "table-header", "table-row", "table-numeric",
    "table-empty", "pagination", "cards", "forms", "icons", "charts", "spacing",
    "alignment", "headers", "footers", "date", "time", "currency",
)
GUIDED_TOPICS = ("links", "busy", "focus", "table-wrapping", "record-headers", "imagery")
BUTTONS = {topic for topic in REQUIRED_TOPICS if topic.startswith("button-")} - {"button-text"}
ORDINARY = {"body", "form-text", "button-text", "table-text", "chart-text"}
ANNOTATIONS = {"font-family", "font-size", "font-weight", "color", "text-align"}
FORMATS = {"date", "time", "currency"}
INTERACTIONS = {"actionable", "disabled", "read-only", "informational"}
HEADINGS = {"h1", "h2", "h3"}
TABLE_PARTS = {"table-border": "frame", "table-header": "column-header", "table-row": "row",
               "table-numeric": "numeric-cell", "table-empty": "empty-state", "pagination": "pagination"}
FORMAT_PROPERTIES = {"font-family", "font-size", "font-weight", "color"}
CONTROL_COLORS = {"background-color", "border-color"}
COMPONENT_PROPERTIES = set("""
    line-height font-style font-variant-numeric letter-spacing text-align vertical-align
    text-transform text-decoration text-overflow white-space overflow-wrap word-break
    width min-width max-width height min-height max-height display gap column-gap row-gap
    justify-content justify-items justify-self align-items align-content align-self
    flex-direction flex-wrap flex-basis grid-template-columns grid-template-rows
    border border-top border-right border-bottom border-left border-width border-style
    border-radius border-collapse border-spacing border-inline-start border-inline-end
    background-color opacity outline outline-offset outline-color outline-style outline-width
    table-layout box-sizing object-fit object-position fill stroke stroke-width box-shadow
    position top right bottom left inset inset-inline inset-block inset-block-start inset-block-end
    inset-inline-start inset-inline-end z-index aspect-ratio overflow overflow-x overflow-y
""".split()) | {base + suffix for base in ("margin", "padding") for suffix in
                ("", "-top", "-right", "-bottom", "-left", "-block", "-inline",
                 "-block-start", "-block-end", "-inline-start", "-inline-end")}
TOKEN = re.compile(r"--[a-zA-Z_][\w-]*", re.ASCII)
IDENT = re.compile(r"[a-zA-Z0-9][\w.-]*", re.ASCII)
VAR = re.compile(r"var\((--[\w-]+)\)", re.ASCII)
LENGTH = re.compile(r"(\d*\.?\d+)(px|rem|em|pt|%)")
SAFE_FUNCTIONS = {"var", "rgb", "rgba", "hsl", "hsla", "calc", "min", "max", "clamp",
                  "repeat", "minmax", "fit-content"}


def _text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} needs nonempty text.")
    return value


def _object(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object.")
    return value


def _records(value, label):
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise ValueError(f"{label} must be an array of records.")
    return value


def _css_value(value):
    _text(value, "CSS value")
    if (not re.fullmatch(r"""[\w\- #.,%/()+'*"\t]+""", value, re.ASCII)
            or "/*" in value or "*/" in value
            or set(re.findall(r"([\w-]+)\s*\(", value)).difference(SAFE_FUNCTIONS)
            or value.count("(") != value.count(")")):
        raise ValueError("Unsupported worksheet CSS value. Document a renderer-specific rule or gap.")
    return value


def _resolve(value, tokens):
    # Restrict variables to named tokens with literal values so there is one unambiguous
    # value to print, preview and compare. The original var() binding remains in the CSS.
    def substitute(match):
        if match[1] not in tokens:
            raise ValueError(f"Unknown token: {match[1]}")
        return tokens[match[1]]
    resolved = VAR.sub(substitute, value)
    if re.search(r"\bvar\s*\(", resolved):
        raise ValueError("Use a direct var(--token) binding to a worksheet token.")
    return resolved


def _declarations(selector, styles):
    return "\n".join([selector + " {", *(f"  {p}: {v};" for p, v in styles.items()), "}"])


def rule_css(rule):
    """The same CSS excerpt can be printed beside a proposed capture."""
    if rule.get("binding", "css") != "css":
        return ""
    block = _declarations(rule["selector"], rule["styles"])
    if rule.get("media"):
        block = "@media " + rule["media"] + " {\n" + "\n".join("  " + line for line in block.splitlines()) + "\n}"
    return block


def _check_control_selector(selector, disabled):
    """Check simple state predicates on the action itself, excluding ancestors and siblings."""
    parts = re.findall(r"\[[^]]*\]|:[\w-]+(?:\([^()]*\))?|[ +>~]+", selector.casefold())
    for part in reversed(parts):
        if part[0] in " +>~":
            break
        negated = part.startswith(":not(")
        predicate = part[5:-1].strip() if negated else part
        if predicate == ":enabled":
            selects_disabled = False
        elif predicate == ":disabled" or re.fullmatch(r"\[\s*disabled\s*(?:=[^]]+)?\]", predicate):
            selects_disabled = True
        elif re.fullmatch(r"\[\s*aria-disabled\s*\]", predicate):
            if not negated:
                raise ValueError("Use an explicit aria-disabled value for controlColorScope.")
            selects_disabled = True
        else:
            aria = re.fullmatch(r"""\[\s*aria-disabled\s*=\s*(['"]?)(true|false)\1(?:\s+[is])?\s*\]""", predicate)
            if not aria:
                continue
            selects_disabled = aria[2] == "true"
        if negated:
            selects_disabled = not selects_disabled
        if selects_disabled != disabled:
            raise ValueError("controlColorScope selector conflicts with the control interaction.")


def _control_colors(rule, topics, selector, properties):
    """Scope the two non-text colors to one action and its captured state."""
    scope = _object(rule.get("controlColorScope"), "rule.controlColorScope")
    state = _text(scope.get("state"), "controlColorScope.state").strip().casefold()
    if (rule.get("interaction") not in ("actionable", "disabled")
            or not topics & (BUTTONS | {"actionable"})
            or scope.get("selector") != selector or "," in selector or selector.strip() in ("*", ":root")):
        raise ValueError("controlColorScope requires one matching action selector and interaction.")
    disabled = rule["interaction"] == "disabled"
    if state in ("enabled", "actionable", "disabled") and (state == "disabled") != disabled:
        raise ValueError("controlColorScope state conflicts with the control interaction.")
    _check_control_selector(selector, disabled)
    allowed = scope.get("properties")
    if (not isinstance(allowed, list) or len(allowed) != len(properties)
            or not all(isinstance(name, str) for name in allowed) or set(allowed) != properties):
        raise ValueError("controlColorScope.properties must name exactly the requested control colors.")


def _validate_rule(rule, body_token, tokens, scope, *, legacy):
    for key in ("id", "name", "selector", "useWhen"):
        _text(rule.get(key), "rule." + key)
    raw_topics = rule.get("topics")
    if not isinstance(raw_topics, list) or not raw_topics or any(
            not isinstance(t, str) or not IDENT.fullmatch(t) for t in raw_topics):
        raise ValueError("Each rule needs topic IDs.")
    topics = set(raw_topics)
    if topics & HEADINGS and len(topics & (HEADINGS | ORDINARY | BUTTONS)) != 1:
        raise ValueError("A heading rule describes one heading level and cannot stand in for ordinary text roles.")
    if len(topics & TABLE_PARTS.keys()) > 1:
        raise ValueError("Bind distinct table parts to their own observed objects and rules.")
    if "evidenceGap" in rule:
        _text(rule["evidenceGap"], "reason this rule lacks matched evidence")
    status = rule.get("status", "Proposed")
    if status not in ("Proposed", "Observed", "Approved"):
        raise ValueError("Unknown rule status.")
    if status == "Approved":
        _text(rule.get("approval"), "Approval source for the existing rule")
    if "exception" in rule:
        exception = _object(rule["exception"], "exception")
        for key in ("name", "reason"):
            _text(exception.get(key), "exception." + key)
    styles = _object(rule.get("styles"), "rule.styles")
    if not styles:
        raise ValueError("A rule needs exact property values. Use a topic gap for unknowns.")
    binding = rule.get("binding", "css")
    if binding not in ("css", "native"):
        raise ValueError("A rule binding must be css or native.")
    if binding == "css":
        selector = rule["selector"]
        if not re.fullmatch(r"""[\w*.#\-:\[\]=~|^$() +>,'"/]+""", selector, re.ASCII) or "/*" in selector:
            raise ValueError("Unsupported worksheet CSS selector.")
        if "media" in rule and not re.fullmatch(
                r"(?:print|screen|\((?:min-width|max-width):\s*\d+(?:\.\d+)?(?:px|em|rem)\)|"
                r"\((?:orientation:\s*(?:portrait|landscape)|prefers-color-scheme:\s*(?:dark|light))\))",
                _text(rule["media"], "media")):
            raise ValueError("Unsupported worksheet media condition.")
        allowed = FORMAT_PROPERTIES.copy()
        if scope == "component-alignment":
            allowed.update(COMPONENT_PROPERTIES | CONTROL_COLORS)
        elif legacy or status == "Observed":
            if topics & (BUTTONS | {"forms", "actionable", "disabled"}):
                allowed.update(CONTROL_COLORS)
        elif CONTROL_COLORS & styles.keys():
            _control_colors(rule, topics, selector, CONTROL_COLORS & styles.keys())
            allowed.update(CONTROL_COLORS)
        for prop, value in styles.items():
            if prop not in allowed:
                raise ValueError(f"CSS property {prop} is outside {scope} worksheet generation.")
            _resolve(_css_value(value), tokens)
        if topics & {"h1", "h2", "h3", "body"} and not {"font-family", "font-weight", "font-size"} <= styles.keys():
            raise ValueError("Heading and body rules need font-family, font-weight and font-size.")
        if topics & (ORDINARY | BUTTONS) and styles.get("font-size") != f"var({body_token})" and not rule.get("exception"):
            raise ValueError("Ordinary labels must bind the body-size token or name a justified exception.")
    else:
        for property_name, value in styles.items():
            _text(property_name, "native property")
            _text(value, "native value")
        if "media" in rule:
            raise ValueError("Browser media conditions do not apply to native bindings.")
    if "colors" in topics and not ({"color", "background-color", "border-color", "fill", "stroke"} & styles.keys()):
        raise ValueError("A color example needs a color declaration.")
    if topics & FORMATS:
        example = _object(rule.get("example"), "date, time or currency example")
        for key in ("input", "context", "display"):
            _text(example.get(key), "example." + key)
    interaction = rule.get("interaction")
    expected = topics & INTERACTIONS
    button_roles = topics & BUTTONS
    if len(button_roles) > 1:
        raise ValueError("Record each button variant with its own rule and actual specimen.")
    if button_roles:
        expected.add("disabled" if "button-disabled" in button_roles else "actionable")
    if (interaction is not None and interaction not in INTERACTIONS) or (expected and expected != {interaction}):
        raise ValueError("The interaction classification conflicts with the rule's role or state.")
    if rule.get("purpose") == "cancel" and (interaction != "actionable" or "button-secondary" not in topics):
        raise ValueError("Cancel is an enabled secondary action.")


def _model(data, *, legacy):
    worksheet = _object(data.get("worksheet"), "worksheet")
    scope = worksheet.get("changeScope", "format-only")
    if scope not in ("format-only", "component-alignment"):
        raise ValueError("Unknown worksheet changeScope.")
    version = _text(data.get("version"), "version")
    if not IDENT.fullmatch(version):
        raise ValueError("Version must be a filename-safe identifier.")
    tokens = {}
    for token in _records(worksheet.get("tokens"), "tokens"):
        name = _text(token.get("name"), "token.name")
        if not TOKEN.fullmatch(name) or name in tokens:
            raise ValueError(f"Invalid or duplicate CSS token {name}")
        for key in ("role", "useWhen"):
            _text(token.get(key), "token." + key)
        value = _css_value(token.get("value"))
        if re.search(r"\bvar\s*\(", value):
            raise ValueError("Worksheet tokens require literal values.")
        tokens[name] = value
    body = _text(worksheet.get("bodySizeToken"), "bodySizeToken")
    body_length = LENGTH.fullmatch(tokens.get(body, ""))
    if not body_length or float(body_length[1]) <= 0:
        raise ValueError("The body-size token must reference a positive site-chosen length.")
    rules, declarations = {}, {}
    for rule in _records(worksheet.get("rules"), "rules"):
        _validate_rule(rule, body, tokens, scope, legacy=legacy)
        key = rule["id"]
        if not IDENT.fullmatch(key) or key in rules:
            raise ValueError("Invalid or duplicate rule ID.")
        rules[key] = rule
        if rule.get("binding", "css") == "css" and rule.get("status") != "Observed":
            for prop, value in rule["styles"].items():
                target = (rule.get("media"), rule["selector"], prop)
                if declarations.setdefault(target, value) != value:
                    raise ValueError(f"Conflicting worksheet declarations for {target}.")
    return tokens, rules


def build_stylesheet(data, *, legacy=False):
    """Generate the versioned candidate before evidence exists, without touching a file."""
    tokens, rules = _model(data, legacy=legacy)
    history = data["worksheet"].get("decisionHistory")
    selected = rules.keys()
    revised = isinstance(history, dict) and history.get("schemaVersion") == "guided-decisions/2"
    if revised:
        selected = set()
        assigned = set()
        for decision in _records(history.get("items"), "decisionHistory.items"):
            choice = decision.get("choice")
            members = decision.get("members")
            if (choice not in ("approved", "retained", "deferred", "rejected") or not isinstance(members, list)
                    or not members or any(not isinstance(key, str) or key not in rules for key in members)
                    or len(set(members)) != len(members) or assigned.intersection(members)):
                raise ValueError("Assign each known rule once to a resolved decision before rebuilding the stylesheet.")
            assigned.update(members)
            if choice in ("approved", "retained"):
                selected.update(members)
        required = rules.keys()
        if "proposalReview" in data["worksheet"]:
            required = {k for k,r in rules.items() if r.get("status", "Proposed") == "Proposed"}
        if assigned != required:
            raise ValueError("A revised stylesheet needs a resolved decision for every rule.")
    emitted = [rule for key, rule in rules.items() if key in selected
               and rule.get("binding", "css") == "css" and rule.get("status") != "Observed"]
    if not legacy or revised:
        used = {name for rule in emitted for value in rule["styles"].values() for name in VAR.findall(value)}
        tokens = {name: value for name, value in tokens.items() if name in used}
    blocks = [f"/* Stage 1 proposed stylesheet | version {data['version']} */"]
    if tokens:
        blocks.append(_declarations(":root", tokens))
    blocks.extend(rule_css(rule) for rule in emitted)
    return "\n\n".join(blocks) + "\n"


def _normalized(prop, value, callout):
    value = value.strip()
    if prop == "font-weight":
        return {"normal": "400", "bold": "700"}.get(value, value)
    if prop == "font-family":
        return tuple(part.strip().strip("\"'").lower() for part in value.split(","))
    if prop == "font-size":
        length = LENGTH.fullmatch(value)
        if length:
            number, unit = float(length[1]), length[2]
            if unit == "rem" and "rootFontSizePx" in callout:
                basis = callout["rootFontSizePx"]
                if type(basis) not in (int, float) or not math.isfinite(basis) or basis <= 0:
                    raise ValueError("Invalid rootFontSizePx measurement.")
                return round(number * basis, 5), "px"
            return round(number, 5), unit
    if prop == "color" or prop.endswith("-color") or prop in ("fill", "stroke"):
        hex_match = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", value.lower())
        if hex_match:
            digits = hex_match[1]
            if len(digits) == 3:
                digits = "".join(c * 2 for c in digits)
            return tuple(bytes.fromhex(digits))
        rgb = re.fullmatch(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", value.lower())
        if rgb:
            return tuple(map(int, rgb.groups()))
    return value


def _check_callout(callout, rules, tokens, proposed, state, *, format_only):
    key = _text(callout.get("ruleId"), "callout.ruleId")
    if key not in rules:
        raise ValueError(f"Unknown callout rule {key!r}.")
    rule = rules[key]
    if callout.get("selector") != rule["selector"]:
        raise ValueError("Callout selector differs from its rule.")
    if (format_only and rule.get("binding", "css") == "css" and rule.get("status") != "Observed"
            and CONTROL_COLORS & rule["styles"].keys() and state != rule["controlColorScope"]["state"]):
        raise ValueError("Captured state differs from controlColorScope.state.")
    if "css" in callout and callout["css"] != rule_css(rule):
        raise ValueError("Callout CSS excerpt differs from canonical rule.")
    if "useWhen" in callout and callout["useWhen"] != rule["useWhen"]:
        raise ValueError("Callout usage caption differs from canonical rule.")
    _text(callout.get("title"), "callout object title")
    measured = _object(callout.get("styles"), "callout.styles")
    unavailable = _object(callout.get("unavailableStyles", {}), "callout.unavailableStyles")
    for prop, reason in unavailable.items():
        _text(reason, f"Reason for unavailable {prop}")
    if measured.keys() & unavailable.keys() or ANNOTATIONS - measured.keys() - unavailable.keys():
        raise ValueError("Account for family, size, weight, color and alignment in each annotation.")
    for key, value in measured.items():
        if not isinstance(value, str) and (type(value) not in (int, float) or not math.isfinite(value)):
            raise ValueError(f"Invalid measured value for {key}.")
        _text(str(value), f"Measured {key}")
    if proposed and rule.get("status") != "Observed":
        for prop, declaration in rule["styles"].items():
            if prop not in measured:
                raise ValueError(f"Missing proposed measurement for {prop}. Record the example as a gap.")
            expected = _resolve(declaration, tokens) if rule.get("binding", "css") == "css" else declaration
            if _normalized(prop, str(measured[prop]), callout) != _normalized(prop, expected, callout):
                raise ValueError(f"Proposed measurement disagrees with rule {rule['id']}: {prop}.")
    topics = set(rule["topics"])
    if topics & FORMATS and proposed and callout.get("displayText") != rule["example"]["display"]:
        raise ValueError("Rendered display text differs from the date, time or currency example.")
    label = callout.get("displayText", callout["title"])
    if callout.get("purpose") == "cancel" or (isinstance(label, str) and label.strip().casefold() == "cancel"):
        if rule.get("purpose") != "cancel":
            raise ValueError("Bind the observed Cancel specimen to its enabled secondary rule.")
    if rule.get("interaction") and callout.get("interaction") != rule["interaction"]:
        raise ValueError("Record the observed control interaction for the matching role on both sides.")
    if (("button-disabled" in topics and callout.get("disabled") is not True)
            or ("button-selected" in topics and callout.get("selected") is not True)
            or (rule.get("interaction") == "actionable" and callout.get("disabled") is True)):
        raise ValueError("Button specimen state disagrees with its classification.")
    for topic in topics.intersection(TABLE_PARTS):
        if callout.get("tablePart") != TABLE_PARTS[topic]:
            raise ValueError(f"Capture the actual {TABLE_PARTS[topic]} for {topic}.")
    if "table-border" in topics and not ({"border", "border-top", "border-right", "border-bottom", "border-left"} & measured.keys()
            or {"border-style", "border-width", "border-color"} <= measured.keys()):
        raise ValueError("Table border examples need a measured border shorthand or its width, style and color.")
    if "table-numeric" in topics and ("text-align" not in measured or not re.search(r"\d", str(callout.get("displayText", "")))):
        raise ValueError("Numeric table examples need a numeric display value and measured alignment.")
    if "table-empty" in topics:
        count = callout.get("renderedRowCount")
        if (type(count) is not int or count != 0 or not isinstance(state, str)
                or not re.search(r"\b(empty|no[ -](?:data|records|results))\b", state, re.I)
                or re.search(r"\b(populated|loading)\b", state, re.I)):
            raise ValueError("An empty table requires the settled empty state and zero rendered data rows.")
    if "pagination" in topics and callout.get("pagingState") not in ("first", "middle", "last", "single", "empty"):
        raise ValueError("A paginator example needs its observed paging state.")
    return rule


def measured_topics(rule, sheet, callout, current):
    """Return only topics demonstrated by both sides of the same example."""
    if sheet.get("status") != "Proposed" or current is None or rule.get("status") == "Observed":
        return set()
    if current["ruleId"] != rule["id"] or current["selector"] != callout["selector"]:
        raise ValueError("A matched object needs the same rule and selector on both sides.")
    topics = set(rule["topics"])
    # A reason for an absent measurement cannot supply a value for either side.
    measured_both = callout["styles"].keys() & current["styles"].keys()
    needs = set(rule["styles"])
    if topics & (HEADINGS | ORDINARY | BUTTONS | FORMATS | {"table-header", "table-row", "table-numeric"}):
        needs.update(ANNOTATIONS)
    if not needs <= measured_both:
        return set()
    if topics & BUTTONS and sheet.get("presentation") != "specimens-only":
        topics -= BUTTONS
    return topics


def validate_rules(data, *, legacy=False):
    """Validate canonical rules and topic demonstrations; validate_evidence checks capture provenance."""
    tokens, rules = _model(data, legacy=legacy)
    format_only = not legacy and data["worksheet"].get("changeScope", "format-only") == "format-only"
    gaps = _object(data["worksheet"].get("topicGaps"), "topicGaps")
    for topic, reason in gaps.items():
        _text(reason, f"Gap reason for {topic}")
    demonstrated, illustrated = set(), set()
    for sheet in _records(data.get("sheets"), "sheets"):
        proposed = sheet.get("status") == "Proposed"
        reference = sheet.get("reference")
        current_calls = {}
        if reference:
            for item in _records(reference.get("callouts"), "current callouts"):
                _check_callout(item, rules, tokens, False, reference.get("state"), format_only=format_only)
                current_calls[item["id"]] = item
        for callout in _records(sheet.get("callouts"), "sheet.callouts"):
            rule = _check_callout(callout, rules, tokens, proposed, sheet.get("state"), format_only=format_only)
            topics = measured_topics(rule, sheet, callout, current_calls.get(callout["id"]))
            if topics == set(rule["topics"]):
                illustrated.add(rule["id"])
            demonstrated.update(topics)
    required = set(REQUIRED_TOPICS)
    if data["worksheet"].get("reviewMode") == "guided":
        required.update(GUIDED_TOPICS)
    missing = (required | {t for rule in rules.values() for t in rule["topics"]}) - demonstrated - gaps.keys()
    if missing:
        raise ValueError("Record a matched demonstration or a worksheet gap for: " + ", ".join(sorted(missing)))
    for key, rule in rules.items():
        if (key not in illustrated and rule.get("status") != "Observed"
                and not rule.get("evidenceGap") and not set(rule["topics"]) <= gaps.keys()):
            raise ValueError(f"Record an evidenceGap for the undemonstrated rule {key}.")
