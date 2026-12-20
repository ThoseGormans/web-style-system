"""In-memory fictional worksheet records for the Stage 1 rule/CSS contract."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/web-style-system/scripts"))
from worksheet_rules import GUIDED_TOPICS, REQUIRED_TOPICS, build_stylesheet, validate_rules


def fixture():
    tokens = [
        {"name": "--reading", "value": "1.125rem", "role": "Reading size", "useWhen": "Ordinary text"},
        {"name": "--ink", "value": "#123", "role": "Ink", "useWhen": "Body text on paper"},
    ]
    rule = {"id": "reading", "name": "Ordinary body", "topics": ["body", "colors"],
            "selector": ".reading", "useWhen": "Fixture narrative text",
            "styles": {"font-size": "var(--reading)", "font-family": '"Fiction Sans", sans-serif',
                       "font-weight": "normal", "color": "var(--ink)"}}
    callout = {"id": "text", "title": "Fictional card description", "ruleId": "reading",
               "selector": ".reading", "rootFontSizePx": 16,
               "styles": {"font-size": "18px", "font-family": "Fiction Sans, sans-serif",
                          "font-weight": "400", "color": "rgb(17, 34, 51)", "text-align": "start"}}
    gaps = {topic: "Outside this fictional typography fixture." for topic in REQUIRED_TOPICS
            if topic not in rule["topics"]}
    return {"version": "fixture.1", "worksheet": {"bodySizeToken": "--reading", "tokens": tokens,
            "rules": [rule], "topicGaps": gaps}, "sheets": [
                {"status": "Proposed", "state": "populated", "callouts": [callout],
                 "reference": {"state": "populated", "callouts": [deepcopy(callout)]}}]}


def replace_topics(data, topics):
    rule = data["worksheet"]["rules"][0]
    rule["topics"] = topics
    data["worksheet"]["topicGaps"] = {
        topic: "Missing in this disposable example." for topic in REQUIRED_TOPICS if topic not in topics}
    return rule, data["sheets"][0]["callouts"][0]


def same_baseline(data):
    sheet = data["sheets"][0]
    sheet["reference"] = {"state": sheet["state"], "callouts": deepcopy(sheet["callouts"])}


def control_fixture(selector, disabled, state):
    data = fixture()
    role, interaction = ("button-disabled", "disabled") if disabled else ("button-primary", "actionable")
    rule, obj = replace_topics(data, [role, interaction])
    rule.update(selector=selector, interaction=interaction,
                controlColorScope=dict(selector=selector, state=state, properties=["background-color"]))
    obj.update(selector=selector, interaction=interaction, disabled=disabled)
    rule["styles"]["background-color"] = obj["styles"]["background-color"] = "#fff"
    data["sheets"][0].update(presentation="specimens-only", state=state)
    same_baseline(data)
    return data


class WorksheetRuleTests(unittest.TestCase):
    def test_control_color_selector_must_match_the_demonstrated_interaction(self):
        for disabled, selectors in (
                (True, (":disabled", "[disabled]", '[disabled="disabled"]', '[aria-disabled="true"]',
                        "[aria-disabled=true]", ":not(:enabled)", ":not([aria-disabled='false'])")),
                (False, (":enabled", "[aria-disabled='false']", ":not(:disabled)", ":not([disabled])",
                         ':not( [aria-disabled = "true"] )', ":not([aria-disabled])"))):
            for suffix in selectors:
                selector = ".save" + suffix
                with self.subTest(selector=selector):
                    valid = control_fixture(selector, disabled, "disabled" if disabled else "enabled")
                    validate_rules(valid)
                    self.assertIn(selector, build_stylesheet(valid))
                    invalid = control_fixture(selector, not disabled, "enabled" if disabled else "disabled")
                    for check in (build_stylesheet, validate_rules):
                        with self.subTest(check=check), self.assertRaisesRegex(ValueError, "controlColorScope"):
                            check(invalid)

    def test_control_color_state_must_match_interaction_even_for_a_base_selector(self):
        for disabled in (True, False):
            with self.subTest(disabled=disabled):
                for selector in (".save", '[data-label=":disabled"] .save', ".panel:enabled > .save"):
                    validate_rules(control_fixture(selector, disabled, "disabled" if disabled else "enabled"))
                invalid = control_fixture(".save", disabled, "enabled" if disabled else "disabled")
                with self.assertRaisesRegex(ValueError, "controlColorScope"):
                    validate_rules(invalid)

    def test_ambiguous_control_state_is_invalid_only_for_new_format_scopes(self):
        for selector in (".save[aria-disabled]", ".save:enabled[disabled]", ".save:DISABLED"):
            with self.subTest(selector=selector):
                record = control_fixture(selector, False, "enabled")
                with self.assertRaisesRegex(ValueError, "controlColorScope"):
                    validate_rules(record)
                validate_rules(record, legacy=True)
                self.assertIn(selector, build_stylesheet(record, legacy=True))

    def test_rebuilt_css_projects_scoped_decisions_and_retains_original_proposals(self):
        record = fixture()
        ws = record["worksheet"]
        ws["tokens"].append(dict(name="--warn", value="red", role="Warning", useWhen="Urgent notice"))
        ws["rules"].append(dict(id="notice", name="Notice", selector=".notice", useWhen="Urgent",
                                topics=["colors"], styles={"color": "var(--warn)"}))
        complete = build_stylesheet(record)
        self.assertIn(".notice", complete)
        ws["decisionHistory"] = dict(schemaVersion="guided-decisions/2", items=[
            dict(members=["notice"], choice="deferred"), dict(members=["reading"], choice="approved")])
        subset = build_stylesheet(record)
        self.assertIn(".reading", subset)
        self.assertNotIn("--warn", subset)
        self.assertNotIn(".notice", subset)
        ws["decisionHistory"]["items"].pop()
        with self.assertRaisesRegex(ValueError, "every rule"):
            build_stylesheet(record)
        del ws["decisionHistory"]["schemaVersion"]
        self.assertEqual(build_stylesheet(record), complete)  # Original version's byte identity.

    def test_unused_tokens_never_enter_new_initial_or_revised_css(self):
        data = fixture()
        ws = data["worksheet"]
        ws["tokens"].append(dict(name="--spacing", value="150px", role="Gap", useWhen="Other views"))
        for history in (None, {"schemaVersion": "guided-decisions/2",
                                "items": [{"choice": "approved", "members": ["reading"]}]}):
            with self.subTest(history=history):
                ws["decisionHistory"] = history
                css = build_stylesheet(data)
                self.assertNotIn("--spacing", css)
                self.assertIn("--reading: 1.125rem", css)
                self.assertIn("--ink: #123", css)

    def test_format_only_rejects_panel_colors_but_alignment_allows_them(self):
        data = fixture()
        rule, obj = replace_topics(data, ["forms", "colors"])
        obj["selector"] = rule["selector"] = ".form-panel"
        rule["styles"] = {"background-color": "#fff"}
        obj["styles"]["background-color"] = "rgb(255, 255, 255)"
        same_baseline(data)
        data["sheets"][0]["reference"]["callouts"][0]["styles"]["background-color"] = "#ccc"
        for check in (validate_rules, build_stylesheet):
            with self.subTest(check=check), self.assertRaisesRegex(ValueError, "controlColorScope"):
                check(data)
        data["worksheet"]["changeScope"] = "component-alignment"
        validate_rules(data)
        self.assertIn("background-color: #fff", build_stylesheet(data))

    def test_control_color_scope_matches_selector_state_and_properties(self):
        data = fixture()
        rule, obj = replace_topics(data, ["button-primary", "actionable"])
        obj["selector"] = rule["selector"] = ".save:enabled"
        rule["interaction"] = obj["interaction"] = "actionable"
        rule["styles"]["background-color"] = "#fff"
        obj["styles"]["background-color"] = "rgb(255, 255, 255)"
        data["sheets"][0].update(presentation="specimens-only", state="enabled")
        same_baseline(data)
        with self.assertRaisesRegex(ValueError, "controlColorScope"):
            build_stylesheet(data)
        rule["controlColorScope"] = dict(selector=".save:enabled", state="enabled", properties=["background-color"])
        validate_rules(data)
        self.assertIn("background-color: #fff", build_stylesheet(data))
        for change in (dict(selector=".delete"), dict(state=""), dict(properties=["border-color"]),
                       dict(properties=["background-color", "border-color"]), dict(properties="background-color")):
            altered = deepcopy(data)
            altered["worksheet"]["rules"][0]["controlColorScope"].update(change)
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "controlColorScope"):
                build_stylesheet(altered)
        for side in ("current", "proposed"):
            altered = deepcopy(data)
            sheet = altered["sheets"][0]
            (sheet["reference"] if side == "current" else sheet)["state"] = "disabled"
            with self.subTest(side=side), self.assertRaisesRegex(ValueError, "controlColorScope"):
                validate_rules(altered)
        rule["styles"]["border-color"] = "#fff"
        with self.assertRaisesRegex(ValueError, "controlColorScope"):
            build_stylesheet(data)

    def test_only_a_specific_action_can_use_the_border_color_scope(self):
        data = fixture()
        rule, obj = replace_topics(data, ["button-disabled", "disabled"])
        obj["selector"] = rule["selector"] = ".save:disabled"
        rule["interaction"] = obj["interaction"] = "disabled"
        obj["disabled"] = True
        rule["styles"]["border-color"] = obj["styles"]["border-color"] = "#fff"
        rule["controlColorScope"] = dict(selector=rule["selector"], state="disabled", properties=["border-color"])
        data["sheets"][0].update(presentation="specimens-only", state="disabled")
        same_baseline(data)
        validate_rules(data)
        self.assertIn("border-color: #fff", build_stylesheet(data))
        for selector in ("*", ".save, .form-panel", ":root"):
            with self.subTest(selector=selector):
                other = deepcopy(data)
                target = other["worksheet"]["rules"][0]
                target["controlColorScope"]["selector"] = target["selector"] = selector
                with self.assertRaisesRegex(ValueError, "controlColorScope"):
                    build_stylesheet(other)
        rule["topics"] = ["forms", "disabled"]
        with self.assertRaisesRegex(ValueError, "controlColorScope"):
            build_stylesheet(data)

    def test_guided_topics_need_evidence_or_a_named_gap(self):
        record = fixture()
        validate_rules(record)
        worksheet = record["worksheet"]
        worksheet["reviewMode"] = "guided"
        with self.assertRaisesRegex(ValueError, "table-wrapping"):
            validate_rules(record)
        worksheet["topicGaps"].update({topic: "Outside this fixture's one paragraph." for topic in GUIDED_TOPICS})
        validate_rules(record)

    def test_source_css_and_annotations_from_same_tokens(self):
        record = fixture()
        validate_rules(record)
        css = build_stylesheet(record)
        self.assertIn("--reading: 1.125rem;", css)
        self.assertIn("font-size: var(--reading);", css)
        self.assertEqual(build_stylesheet(deepcopy(record)), css)
        record["worksheet"]["tokens"][0]["value"] = "1rem"
        self.assertNotEqual(build_stylesheet(record), css)
        with self.assertRaisesRegex(ValueError, "measurement disagrees"):
            validate_rules(record)

    def test_captions_link_known_rules_and_measured_alignment(self):
        for modification, field in [({"ruleId": "missing"}, "Unknown"), ({"selector": ".else"}, "selector"),
                                    ({"css": ".wrong {}"}, "excerpt"), ({"useWhen": "Other usage"}, "caption")]:
            with self.subTest(field=field):
                record = fixture()
                record["sheets"][0]["callouts"][0].update(modification)
                with self.assertRaisesRegex(ValueError, field):
                    validate_rules(record)
        record = fixture()
        del record["sheets"][0]["callouts"][0]["styles"]["text-align"]
        with self.assertRaisesRegex(ValueError, "alignment"):
            validate_rules(record)

    def test_ordinary_text_named_exceptions_and_heading_fields(self):
        for topic in ("form-text", "button-text", "table-text", "chart-text", "body"):
            with self.subTest(topic=topic):
                record = fixture()
                rule, _ = replace_topics(record, [topic])
                rule["styles"]["font-size"] = "18px"
                with self.assertRaisesRegex(ValueError, "body-size"):
                    validate_rules(record)
                rule["exception"] = {"name": "Print-size experiment", "reason": "Fixed output scale."}
                validate_rules(record)
        for topic in ("h1", "h2", "h3"):
            record = fixture()
            rule, _ = replace_topics(record, [topic])
            del rule["styles"]["font-weight"]
            with self.assertRaisesRegex(ValueError, "font-weight"):
                validate_rules(record)

    def test_all_button_roles_need_matched_control_crops_and_state(self):
        for role in ("primary", "secondary", "destructive", "selected", "disabled"):
            with self.subTest(role=role):
                record = fixture()
                interaction = "disabled" if role == "disabled" else "actionable"
                rule, callout = replace_topics(record, ["button-" + role, interaction])
                rule["interaction"] = callout["interaction"] = interaction
                callout["disabled"] = role == "disabled"
                callout["selected"] = role == "selected"
                same_baseline(record)
                with self.assertRaisesRegex(ValueError, "matched demonstration"):
                    validate_rules(record)
                record["sheets"][0]["presentation"] = "specimens-only"
                validate_rules(record)
                if role in ("disabled", "selected"):
                    callout[role] = False
                    with self.assertRaisesRegex(ValueError, "specimen state"):
                        validate_rules(record)

    def test_cancel_and_nonactionable_values(self):
        for interaction in ("read-only", "informational", "disabled", "actionable"):
            record = fixture()
            rule, callout = replace_topics(record, [interaction])
            rule["interaction"] = callout["interaction"] = interaction
            same_baseline(record)
            validate_rules(record)
            callout["interaction"] = "actionable" if interaction != "actionable" else "disabled"
            with self.assertRaisesRegex(ValueError, "observed control"):
                validate_rules(record)
        record = fixture()
        rule, callout = replace_topics(record, ["button-disabled", "disabled"])
        rule.update(interaction="disabled", purpose="cancel")
        callout.update(title="Cancel", disabled=True, interaction="disabled")
        with self.assertRaisesRegex(ValueError, "enabled secondary"):
            validate_rules(record)

    def test_missing_comparisons_and_gap_accounting(self):
        record = fixture()
        del record["sheets"][0]["reference"]
        with self.assertRaisesRegex(ValueError, "body, colors"):
            validate_rules(record)
        record["worksheet"]["topicGaps"].update(body="Missing reference", colors="Missing reference")
        validate_rules(record)
        record["worksheet"]["topicGaps"]["h3"] = ""
        with self.assertRaisesRegex(ValueError, "Gap reason"):
            validate_rules(record)

    def test_approval_observations_and_native_bindings(self):
        record = fixture()
        rule, _ = replace_topics(record, ["date"])
        rule.update(binding="native", selector="document.title", status="Approved", approval="Decision A1",
                    styles={"font-size": "11pt"}, example={"input": "2030-05-10", "context": "en-GB",
                                                         "display": "10 May 2030"})
        callout = record["sheets"][0]["callouts"][0]
        callout.update(selector=rule["selector"], displayText="10 May 2030")
        callout["styles"]["font-size"] = "11pt"
        same_baseline(record)
        validate_rules(record)
        self.assertNotIn("document.title", build_stylesheet(record))
        del rule["approval"]
        with self.assertRaisesRegex(ValueError, "Approval source"):
            validate_rules(record)
        rule["status"] = "Observed"
        self.assertNotIn("document.title", build_stylesheet(record))
        with self.assertRaisesRegex(ValueError, "date"):
            validate_rules(record)

    def test_display_examples_must_match_date_time_money(self):
        for topic, example in [("date", "1 January 2030"), ("time", "17:00"), ("currency", "EUR 15.00")]:
            record = fixture()
            rule, callout = replace_topics(record, [topic])
            rule["example"] = {"input": "Fictional fixture seed", "context": "UTC, en-GB", "display": example}
            callout["displayText"] = example
            validate_rules(record)
            callout["displayText"] = "Different rendered output"
            with self.assertRaisesRegex(ValueError, "Rendered display"):
                validate_rules(record)

    def test_default_property_scope_and_nonlocal_css(self):
        record = fixture()
        rule = record["worksheet"]["rules"][0]
        rule["styles"]["padding"] = "8px"
        with self.assertRaisesRegex(ValueError, "outside format-only"):
            build_stylesheet(record)
        record["worksheet"]["changeScope"] = "component-alignment"
        rule["media"] = "(min-width: 600px)"
        self.assertIn("@media (min-width: 600px)", build_stylesheet(record))
        for unsafe in ("url(https://example.invalid/x)", "red; color: blue", "var(--missing)"):
            rule["styles"]["color"] = unsafe
            with self.assertRaises(ValueError):
                build_stylesheet(record)

    def test_named_rules_no_fixed_count(self):
        record = fixture()
        for index in range(120):
            extra = deepcopy(record["worksheet"]["rules"][0])
            extra.update(id=f"reading-{index}", selector=f".reading-{index}")
            record["worksheet"]["rules"].append(extra)
        css = build_stylesheet(record)
        self.assertIn(".reading-119", css)

    def test_missing_current_measurements_leave_demonstrations_open(self):
        record = fixture()
        current = record["sheets"][0]["reference"]["callouts"][0]
        del current["styles"]["color"]
        current["unavailableStyles"] = {"color": "Measurement inaccessible."}
        with self.assertRaisesRegex(ValueError, "matched demonstration"):
            validate_rules(record)
        record["worksheet"]["topicGaps"].update(body="Missing current color", colors="Missing current color")
        validate_rules(record)

    def test_one_rule_cannot_prove_another_variant(self):
        record = fixture()
        other = deepcopy(record["worksheet"]["rules"][0])
        other.update(id="story", selector=".story")
        record["worksheet"]["rules"].append(other)
        with self.assertRaisesRegex(ValueError, "undemonstrated rule story"):
            validate_rules(record)
        other["evidenceGap"] = "No matching story fixture."
        validate_rules(record)
        other["topics"] = ["h1", "h2"]
        with self.assertRaisesRegex(ValueError, "one heading"):
            validate_rules(record)

    def test_table_facets_need_matching_rendered_objects(self):
        examples = [
            ("table-empty", "empty-state", {"renderedRowCount": 0}, "empty"),
            ("table-numeric", "numeric-cell", {"displayText": "100.00"}, "populated"),
            ("table-header", "column-header", {}, "populated"),
            ("table-row", "row", {}, "populated"),
            ("pagination", "pagination", {"pagingState": "last"}, "populated"),
            ("table-border", "frame", {}, "populated"),
        ]
        for topic, part, extras, state in examples:
            with self.subTest(topic=topic):
                record = fixture()
                rule, callout = replace_topics(record, [topic])
                callout.update(tablePart=part, **extras)
                callout["styles"]["border"] = "1px solid rgb(1, 1, 1)"
                record["sheets"][0]["state"] = state
                same_baseline(record)
                validate_rules(record)
                callout["tablePart"] = "other"
                with self.assertRaisesRegex(ValueError, "actual"):
                    validate_rules(record)
                callout["tablePart"] = part
                if topic == "table-empty":
                    record["sheets"][0]["reference"]["state"] = "populated"
                    with self.assertRaisesRegex(ValueError, "settled empty state"):
                        validate_rules(record)
                if topic == "table-numeric":
                    callout["displayText"] = "no price"
                    with self.assertRaisesRegex(ValueError, "numeric display"):
                        validate_rules(record)

    def test_current_control_state_is_independent(self):
        record = fixture()
        rule, callout = replace_topics(record, ["button-selected", "actionable"])
        rule["interaction"] = callout["interaction"] = "actionable"
        callout["selected"] = True
        record["sheets"][0]["presentation"] = "specimens-only"
        same_baseline(record)
        record["sheets"][0]["reference"]["callouts"][0]["selected"] = False
        with self.assertRaisesRegex(ValueError, "specimen state"):
            validate_rules(record)


if __name__ == "__main__":
    unittest.main()
