"""Deterministic usability hypotheses for mapped evidence, independent of V6 outcomes."""
import re

from usability_measure_dom import PASSIVE
from verify_state import require

PAIR = "first second firstText secondText fontA fontB gap available paddingStart paddingEnd lines rtl ordered clear"
FIELDS = {
    "title": "titles", "primary": "visible reachable", "prominence": "sameFill sameWeight",
    "steps": "actions required protectedMask completed errors recoveries",
    "entry": "entries repeated", "heading": "items adjacent", "repeat": "items adjacent",
    "fit": PAIR, "stack": PAIR, "spacing": "gap limit",
    "clip": "width height fullWidth fullHeight clipsX clipsY",
    "type": "smallest largest expected items", "align": "spread items",
    "required": "fields required marked optionalMarked", "recovery": "invalid errors firstFocused", "name": "named",
    "contrast": "ratio large", "focus": "ring shadow tabStop", "target": "width height",
    "obstruction": "center enabled",
}
KINDS = frozenset(FIELDS)
FLAGS = set("sameFill sameWeight completed rtl ordered clear clipsX clipsY firstFocused named large "
            "ring shadow tabStop center enabled".split())
COUNTS = set("titles visible reachable actions required protectedMask errors recoveries entries repeated items "
             "adjacent lines fields marked optionalMarked invalid".split())
POSITIVE = set("actions fields entries items lines invalid width height fullHeight fullWidth first second "
               "firstText secondText fontA fontB available limit smallest largest expected".split())


def _check(kind, m):
    require(isinstance(m, dict) and m.keys() == set(FIELDS[kind].split()), "Incomplete or extra measurements.")
    for key, value in m.items():
        if key in FLAGS:
            require(type(value) is bool, "Invalid measurement flag.")
        else:
            types = (int,) if key in COUNTS else (float, int)
            require(type(value) in types and 0 <= value <= 1_000_000 and (value or key not in POSITIVE),
                    "Invalid numeric observation.")
    for lower, upper in [("reachable", "visible"), ("repeated", "entries"), ("marked", "required"),
                         ("smallest", "largest"), ("width", "fullWidth"), ("height", "fullHeight")]:
        if upper in m and lower in m:
            require(m[lower] <= m[upper], "Inconsistent measurement.")
    if kind in ("heading", "repeat"):
        require(m["adjacent"] < m["items"], "Invalid duplicate count.")
    if kind in ("fit", "stack"):
        require(m["lines"] in (1, 2), "Invalid pair layout.")
    if kind == "contrast":
        require(1 <= m["ratio"] <= 21, "Invalid contrast.")
    if kind == "required":
        require(m["required"] + m["optionalMarked"] <= m["fields"], "Invalid field count.")
    if kind == "steps":
        require(m["completed"] and m["protectedMask"] in (5, 7) and
                m["protectedMask"].bit_count() == m["required"] and m["required"] <= m["actions"] <= 3,
                "Missing protected actions or incomplete task.")


def validate(view):
    kind = view.get("kind")
    require(isinstance(kind, str) and kind in KINDS, "Unknown usability measurement.")
    before = view.get("metrics")
    _check(kind, before)
    if kind != "steps" and not {"proposed", "proposedSha256", "proposalMetrics"}.intersection(view):
        return
    require(isinstance(view.get("proposed"), str) and re.fullmatch(r"[\w-]+\.png", view["proposed"]) and
            isinstance(view.get("proposedSha256"), str) and re.fullmatch("[a-f0-9]{64}", view["proposedSha256"]),
            "Missing proposed render.")
    after = view.get("proposalMetrics")
    _check(kind, after)
    if kind == "steps":
        require(all(before[k] == after[k] for k in before if k != "actions"),
                "Changed outcome, safeguards, errors or recoveries.")
    if kind in ("fit", "stack"):
        require(all(before[k] == after[k] for k in before if k != "lines"),
                "Unmatched text, controls or geometry.")


# Failure predicate, relative risk, observation, user impact hypothesis, proposal, tradeoff.
# Thresholds apply only to the explicit named check. They never create a style rule.
CHECKS = {
    "title": (lambda m: not m["titles"], "medium", "No visible level-one heading identifies the view.",
              "Orientation may take longer.", "Add a short heading describing the task.", "A heading uses vertical space."),
    "primary": (lambda m: not m["reachable"], "blocker", "No enabled primary action has a reachable center in this view.",
                "The mapped action may be unavailable.", "Expose the authorized next action in the task area.",
                "Keep permission and validation checks in place."),
    "prominence": (lambda m: m["sameFill"] and m["sameWeight"], "medium",
                   "Primary and secondary actions share fill and text weight.", "The next step may be harder to distinguish.",
                   "Consider a distinct secondary treatment.", "Maintain contrast and discoverability."),
    "steps": (lambda m: m["actions"] > m["proposedActions"], "medium",
              "The proposed path reaches the same outcome with fewer actions.", "Another review may repeat work.",
              "Consider skipping the optional review only.", "Keep review available when it helps orientation."),
    "entry": (lambda m: m["repeated"] > 0, "medium", "The same mapped field appears more than once.",
              "Duplicate entry may invite inconsistent data.", "Check whether one entry could serve both uses.",
              "Retain independent confirmation for sensitive values."),
    "heading": (lambda m: m["adjacent"] > 0, "low", "Adjacent headings repeat within one group.",
                "The headings may suggest two groups.", "Consider one heading for this group.",
                "Separate contexts still need their headings."),
    "repeat": (lambda m: m["adjacent"] > 0, "low", "Adjacent values repeat within one group.",
               "Readers may spend time checking for a difference.", "Review whether both copies serve a purpose.",
               "Keep contextual labels and accessible names."),
    "spacing": (lambda m: m["gap"] > m["limit"], "low", "The measured gap exceeds the mapped maximum.",
                "Related values may appear separate.", "Test the mapped gap for this group.", "Keep section boundaries distinct."),
    "clip": (lambda m: (m["clipsX"] and m["fullWidth"] > m["width"]) or
             (m["clipsY"] and m["fullHeight"] > m["height"]), "high", "The value extends outside a clipping box.",
             "Essential text may be unavailable.", "Allow the full label to wrap.", "Long values can increase row height."),
    "type": (lambda m: m["smallest"] != m["expected"] or m["largest"] != m["expected"], "medium",
             "Font size differs from the mapped role.", "Equivalent content may appear less important.",
             "Try the same text size for equivalent cards.", "Long names may take another line."),
    "align": (lambda m: m["spread"] > 1, "low", "The mapped rows start at different inline positions.",
              "Scanning across rows may take longer.", "Align equivalent values at the leading edge.",
              "Keep intentional indentation for hierarchy."),
    "required": (lambda m: m["marked"] < m["required"] or m["optionalMarked"], "high",
                 "Visible inline markers differ from the mapped required controls.",
                 "The user may misread which fields are required.", "Place (required) beside each required label or legend only.",
                 "Allow longer labels to wrap."),
    "recovery": (lambda m: not m["firstFocused"] or m["errors"] < m["invalid"], "high",
                 "Feedback or first-invalid focus is incomplete.", "Correction may start in the wrong place.",
                 "Show inline errors and focus the first invalid field after Save.", "Avoid moving focus while typing."),
    "name": (lambda m: not m["named"], "blocker", "The task action has no detected name.",
             "An assistive technology user may be unable to identify it.", "Provide a visible, programmatic action name.",
             "Allow more space for the label."),
    "contrast": (lambda m: m["ratio"] < (3 if m["large"] else 4.5), "high", "Text contrast falls below the size threshold.",
                 "The label may be difficult to read.", "Test a higher contrast text and surface combination.",
                 "Keep the visual hierarchy of secondary text."),
    "focus": (lambda m: not m["tabStop"] or not (m["ring"] or m["shadow"]), "high",
              "The focused action lacks a tab stop or detectable ring or shadow.", "Keyboard position may be unclear.",
              "Test a keyboard-reachable action with a visible focus ring.", "Allow clearance around the ring."),
    "target": (lambda m: min(m["width"], m["height"]) < 44, "medium", "The action misses the mapped 44 px target.",
               "Touch selection may be less accurate.", "Increase the target area without overlapping adjacent controls.",
               "Actions may need separate rows."),
    "obstruction": (lambda m: not m["center"] or not m["enabled"], "blocker",
                    "The action is disabled or its center fails hit testing.", "The required action may be unreachable.",
                    "Check availability and reserve space clear of fixed elements.", "Less space remains for scrolling content."),
}


def analyze(view):
    """Return only supported candidates. Unknown evidence raises instead of implying a pass."""
    validate(view)
    kind = view["kind"]
    m = dict(view["metrics"])
    extra = view.get("proposalMetrics")
    if kind == "steps":
        m["proposedActions"] = extra["actions"]
    if kind in ("fit", "stack"):
        need = m["first"] + m["second"] + m["gap"]
        if not (m["ordered"] and m["clear"] and m["lines"] == 2 and need <= m["available"] and
                m["firstText"] <= m["first"] and m["secondText"] <= m["second"]):
            return []
        if extra:
            if extra["lines"] != 1:
                return []
            m["proposedLines"] = 1
        m["needed"] = need
        priority = "low"
        observation = f"Two rows need {need:g} px side by side. The usable width is {m['available']:g} px."
        impact = "The second row may increase scrolling."
        recommendation = "Try one row only where both items fit with full labels and approved clearance."
        tradeoff = "Allow wrapping at smaller widths and for longer or enlarged text."
    else:
        fails, priority, observation, impact, recommendation, tradeoff = CHECKS[kind]
        if not fails(m):
            return []
    protected = ["Full content and reading order", "Accessible names, focus, text size and touch targets",
                 "Role restrictions, confirmations, recovery and saved state"]
    verify = "Repeat the mapped task with keyboard and touch at 320, 390 and 1280 px. Include enlarged and long labels."
    if kind == "steps":
        verify = "Replay both paths. Compare required actions, errors, recovery, permissions and the final outcome."
    return [dict(code=kind, component=view["component"], measurement=m, observation=observation,
                 priority=priority, impact=impact, recommendation=recommendation, tradeoff=tradeoff,
                 confidence="Measured in this mapped state only. User impact remains a hypothesis.",
                 protect=protected, verify=verify)]


def capture(driver, output, manifest):
    from usability_measure_browser import capture as run
    return run(driver, output, manifest)


def mappings(plan, page):
    """Only expose fixed check names to the DOM. No imported queries or scripts."""
    opt = plan.get("usability")
    if not isinstance(opt, dict) or opt.get("schema") != "usability-plan/1" or not isinstance(opt.get("tasks"), list):
        return {}
    result, seen = {}, set()
    for task in opt["tasks"]:
        if not isinstance(task, dict) or task.get("page") != page["id"]:
            continue
        key, rule, kind = (task.get(k) for k in ("id", "rule", "kind"))
        if not isinstance(key, str) or not re.fullmatch("[a-zA-Z0-9_-]{1,64}", key) or key in seen:
            return {}
        seen.add(key)
        if (isinstance(rule, str) and rule in page["rules"] and isinstance(kind, str)
                and kind in KINDS and kind != "steps"):
            result.setdefault(rule, {})[key] = kind
    return result


def readings(args, findings, mapping, rules):
    """Keep untrusted, invalid or absent observations out of the style receipt."""
    results = {}
    for arg, row, rule in zip(args, findings, rules):
        if not isinstance(row, dict):
            continue
        metrics = row.pop("usability", None)
        if not isinstance(metrics, list) or not row.get("visible") or len(metrics) != len(arg.get("kinds", [])):
            continue
        for (key, kind), sample in zip(mapping.get(rule["id"], {}).items(), metrics):
            try:
                _check(kind, sample)
            except ValueError:
                continue
            results[key] = sample
    return results
