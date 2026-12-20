"""Exercise only the pinned, fictional required-fields specimen in isolated Chromium."""
import base64
from hashlib import sha256
from pathlib import Path
import re

from required_fields import EVENTS, row
from verify_capture import chromium_binary, endpoint, request
from verify_state import atomic, local, require

FIXTURE = "examples/required-fields/index.html"
FIXTURE_SHA256 = "40b0f643f4e3981334e70303f413a78c4a0fd38a1c08729faddeb4bb51a23979"
ENTER, TAB, DOWN = "\ue007", "\ue004", "\ue015"
MISSING = {"name": "Enter a task name.", "date": "Choose a due date."}
NAME, DATE, NOTES = "Prepare sketches", "21/12/2030", "Paper copy"
ELEMENT = "element-6066-11e4-a52e-4f735466cecf"

# Read only the bundled synthetic controls. Never run this in a project or an existing session.
OBSERVE = r"""
const el = id => document.getElementById(id);
const all = selector => [...document.querySelectorAll(selector)];
const visible = n => !!n?.getClientRects().length && getComputedStyle(n).visibility === 'visible';
const ids = n => (n.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean);
const errors = Object.fromEntries(all('[id$="-error"]').filter(visible)
  .map(n => [n.id.slice(0, -6), n.innerText.trim()]));
const focus = document.activeElement, rect = focus.getBoundingClientRect(), fs = getComputedStyle(focus);
const focusVisible = rect.top >= 0 && rect.bottom <= innerHeight &&
  document.elementFromPoint(rect.x + rect.width/2, rect.y + rect.height/2) === focus &&
  parseFloat(fs.outlineWidth) > 0 && fs.outlineStyle !== 'none';
const markers = all('.marker').filter(visible);
const descriptions = Object.fromEntries(all('input[id], textarea[id], button[id]')
  .map(n => [n.id, ids(n)]));
const counts = {...window.counts};
counts.navigation = counts.navigate;
delete counts.navigate;
return {
  errors, counts, active:focus.id, focusVisible, scroll:[scrollX,scrollY],
  failure:visible(el('failure')) ? el('failure').innerText.trim() : '',
  blocked:el('save').disabled, open:visible(el('form')),
  fields:['name','date','notes','email'].map(id => el(id).value),
  attachment:el('attachment').checked,
  markers:markers.map(n => n.parentElement.id),
  inline:markers.every(n => n.parentElement.innerText.trim().endsWith(' (required)') &&
    n.textContent.trim()==='(required)' && n.getAttribute('aria-hidden')==='true'),
  required:all('[required],[aria-required="true"]').filter(visible).map(n => n.id),
  invalid:all('[aria-invalid="true"]').map(n => n.id),
  descriptions, nameIds:descriptions.name, dateIds:descriptions.date,
  choiceIds:descriptions.choice, pickerIds:descriptions.picker, links:Object.values(descriptions).flat().every(id => visible(el(id))) &&
    new Set(all('[id]').map(n=>n.id)).size === all('[id]').length,
  labelled:['name','date','notes','email'].every(id => [...el(id).labels].some(visible)),
  invalidEvents:window.invalidEvents, submits:window.submits, enterPresses:window.enterPresses,
  hiddenAndDisabled:['detail','choice','picker'].every(id=>!visible(el(id)) && el(id).disabled),
  draftState:typeof draft==='undefined' ? null : [draft.name,draft.date,draft.notes,draft.attachment],
  result:el('result').innerText,
  ...(visible(el('choice')) ? {
    legend:el('choice').closest('fieldset')?.querySelector('legend')?.id,
    selected:el('choice').checked,
    picker:[el('picker').getAttribute('role'),el('picker').getAttribute('aria-expanded'),
      el('picker').innerText.trim()],
    pickerLabel:(el('picker').getAttribute('aria-labelledby')||'').split(' ').includes('picker-label')
  } : {})
};
"""

# Resolve the fixture's CSS tokens in the same document. Include both raw observations and
# the derived placement checks so a failed check can be examined alongside its screenshot.
PRESENTATION = r"""
const id = arguments[0], el = key => document.getElementById(key);
const control = el(id), label = el(id+'-label'), marker = label.querySelector('.marker');
const error = el(id+'-error'), help = el(id+'-help'), body = getComputedStyle(document.body);
const visible = n => !!n?.getClientRects().length;
const swatch = document.createElement('span');
swatch.hidden = true;
document.body.append(swatch);
const tokens = {};
for (const key of ['text','label','border','focus','error-label','error-border','error-text','help']) {
  swatch.style.color = 'var(--'+key+')';
  tokens[key] = body.getPropertyValue('--'+key).trim() ? getComputedStyle(swatch).color : null;
}
swatch.remove();
const elements = {label,marker,control,error,help}, boxes = {}, styles = {};
for (const [key,node] of Object.entries(elements)) {
  if (!visible(node)) continue;
  const s = getComputedStyle(node), b = node.getBoundingClientRect();
  boxes[key] = [b.left,b.top,b.right,b.bottom];
  styles[key] = {color:s.color, family:s.fontFamily, size:s.fontSize};
}
const s = getComputedStyle(control), nodes = [label,control,error,help].filter(visible);
const inFlow = nodes.every((n,i) => !i ||
   n.getBoundingClientRect().top >= nodes[i-1].getBoundingClientRect().bottom - 1);
const fit = document.documentElement.scrollWidth <= innerWidth && nodes.every(n => {
  const r=n.getBoundingClientRect();
  return r.left >= 0 && r.right <= innerWidth && n.scrollWidth <= n.clientWidth+1 &&
    n.scrollHeight <= n.clientHeight+1;
});
const ring = parseFloat(s.outlineWidth) + parseFloat(s.outlineOffset);
const b = control.getBoundingClientRect();
return {styles,tokens,boxes,inFlow,fit,family:body.fontFamily,size:body.fontSize,
  wrapped:label.getBoundingClientRect().height > parseFloat(body.fontSize)*2,
  border:s.borderTopColor, outline:s.outlineColor,
  focusFits:b.left>=ring && b.right+ring<=innerWidth && b.top>=ring &&
    b.bottom+ring<=innerHeight && (!visible(error)||error.getBoundingClientRect().bottom<=innerHeight)};
"""


def fixture_bytes():
    path = local(Path(__file__).resolve().parent.parent, FIXTURE, must_exist=True)
    data = path.read_bytes()
    require(sha256(data.replace(b"\r\n", b"\n")).hexdigest() == FIXTURE_SHA256,
            "Use the unmodified synthetic required-fields fixture.")
    return data


def check_events(counts):
    require(isinstance(counts, dict) and set(counts) == set(EVENTS) and
            all(type(v) is int and v >= 0 for v in counts.values()), "Incomplete synthetic event observation.")


class Browser:
    def __init__(self, driver, base, data, version):
        self.version = version
        self.driver = driver
        self.base = base
        self.url = "data:text/html;charset=utf-8;base64," + base64.b64encode(data).decode("ascii")

    def send(self, path, **data):
        return request(self.driver, "POST", self.base + "/" + path, data)

    def js(self, script, *args):
        return self.send("execute/sync", script=script, args=list(args))

    def open(self, scenario, width):
        self.send("goog/cdp/execute", cmd="Emulation.setDeviceMetricsOverride",
                  params=dict(width=width, height=844, mobile=False, deviceScaleFactor=1))
        # Force a new document even for two attempts with the same fragment.
        self.send("url", url="about:blank")
        target = self.url + "#scenario=" + scenario
        self.send("url", url=target)
        require(self.js("return [location.href,innerWidth,innerHeight,devicePixelRatio,document.readyState]")
                == [target, width, 844, 1, "complete"], "Unexpected fixture or viewport.")
        self.js("""
          window.invalidEvents=window.submits=window.enterPresses=0;
          document.addEventListener('invalid',()=>window.invalidEvents++,true);
          document.addEventListener('submit',()=>window.submits++,true);
          document.addEventListener('keydown',e=>{if (e.isTrusted && e.key==='Enter') window.enterPresses++},true);
        """)

    def element(self, field, action, **args):
        node = self.send("element", using="css selector", value="#" + field)
        key = node.get(ELEMENT) if isinstance(node, dict) else None
        require(isinstance(key, str) and re.fullmatch(r"[a-zA-Z0-9.:-]+", key), "Invalid driver element.")
        self.send("element/" + key + "/" + action, **args)

    def click(self, field):
        self.element(field, "click")

    def type(self, field, value):
        self.element(field, "value", text=value)

    def press(self, *keys):
        actions = [dict(type=t, value=key) for key in keys for t in ("keyDown", "keyUp")]
        self.send("actions", actions=[dict(type="key", id="keyboard", actions=actions)])

    def observe(self):
        data = self.js(OBSERVE)
        check_events(data["counts"])
        return data

    def screenshot(self, path):
        data = base64.b64decode(request(self.driver, "GET", self.base + "/screenshot"), validate=True)
        require(data.startswith(b"\x89PNG\r\n\x1a\n"), "Missing Chromium screenshot.")
        atomic(path, data)


def style_checks(metrics, enlarged, invalid, focused):
    """Compare the synthetic token roles separately, including simultaneous focus and error."""
    styles, tokens = metrics["styles"], metrics["tokens"]
    expected = {"label": "error-label" if invalid else "label",
                "marker": "error-label" if invalid else "label", "control": "text", "help": "help"}
    if invalid:
        expected["error"] = "error-text"
    return {
        "flow": metrics["inFlow"] and metrics["fit"],
        "type": metrics["size"] == ("36px" if enlarged else "18px") and
                all(style["size"] == metrics["size"] and style["family"] == metrics["family"]
                    for style in styles.values()),
        "colors": set(styles) == set(expected) and
                  all(styles[k]["color"] == tokens[token] for k, token in expected.items()),
        "border": metrics["border"] == tokens["error-border" if invalid else "border"],
        "focus": not focused or (metrics["focusFits"] and metrics["outline"] == tokens["focus"]
                                  and metrics["outline"] != metrics["border"]),
        "wrap": not enlarged or metrics["wrapped"],
    }


class Trial:
    """An independent initial load, state transitions and exactly one final event record."""
    def __init__(self, browser, output, rows, case, scenario):
        self.browser, self.output, self.rows = browser, output, rows
        self.case, self.scenario = case, scenario
        self.width = 320 if scenario == "long" else 390
        self.viewport = f"{self.width}x844"
        self.browser.open(scenario, self.width)

    def check(self, condition, rules, *, image=False, style=None, final=False,
              effects=(0, 0, 0), attempt="default", **expected):
        data = self.browser.observe()
        counts = data["counts"]
        data["browserVersion"] = self.browser.version
        expected.update(links=True, invalidEvents=0, open=True,
                        finalEffects=[*effects, 0, 0, 0])
        data["finalEffects"] = [counts[k] for k in EVENTS if k != "draft"]
        if style:
            metrics = self.browser.js(PRESENTATION, style)
            data["measurements"] = metrics
            data["tokensAndLayout"] = style_checks(metrics, self.width == 320,
                                                   style in expected["errors"], expected.get("active") == style)
            expected["tokensAndLayout"] = dict.fromkeys(data["tokensAndLayout"], True)
        artifact = None
        if image:
            artifact = f"ac{self.case:02}-{len(self.rows)+1}.png"
            self.browser.screenshot(self.output / artifact)
        passed = all(data[key] == value for key, value in expected.items())
        self.rows.append(row(self.case, rules, self.scenario+" / "+condition, self.viewport,
                             "presentation" if image else "behavior", expected, data, passed,
                             artifact=artifact, events=counts if final else None, attempt=attempt))


def exercise(browser, output):
    rows = []
    click, press, fill = browser.click, browser.press, browser.type

    def start(case, scenario="basic"):
        return Trial(browser, output, rows, case, scenario).check

    def complete():
        fill("name", NAME)
        fill("date", DATE)

    marks = ["name-label", "date-label"]
    fields = ["name", "date"]
    check = start(1)
    check("Initial labels", [1, 2, 3, 4, 9, 10], image=True, style="name", markers=marks,
          inline=True, errors={}, fields=[""]*4, blocked=False)
    press(TAB)
    check("Focus before Save", [9, 10, 14], image=True, style="name", active="name",
          focusVisible=True, errors={})
    check("Required semantics", [1, 3, 14, 23], required=fields, labelled=True,
          blocked=False, errors={}, final=True)

    check = start(2)
    click("save")
    for field in fields:
        check("Missing "+field, [9, 10, 11, 12, 13, 16], image=True, style=field, errors=MISSING,
              active="name", markers=marks, inline=True, focusVisible=True)
    check("Pointer Save", [14, 15, 16, 17, 18, 19, 23, 24], errors=MISSING, active="name",
          invalid=fields, blocked=False, hiddenAndDisabled=True, submits=1)
    press(ENTER)
    check("Keyboard Save", [14, 15, 18, 19], errors=MISSING, active="name",
          focusVisible=True, invalid=fields, final=True, submits=2, enterPresses=1)

    check = start(3)
    fill("notes", NOTES)
    click("attachment")
    click("save")
    check("Staged attachment", [18, 19], errors=MISSING, active="name", attachment=True)
    fill("name", NAME)
    check("Partial correction", [18, 19, 20], image=True, style="name", errors={"date": MISSING["date"]},
          active="name", markers=marks, invalid=["date"], focusVisible=True)
    check("Draft retained", [18, 20], fields=[NAME, "", NOTES, ""], attachment=True,
          draftState=[NAME, "", NOTES, True], errors={"date": MISSING["date"]})
    fill("date", "31/02/2030")
    click("save")
    bad_date = {"date": "Enter a date as DD/MM/YYYY."}
    check("Invalid calendar date", [17, 19], image=True, style="date", errors=bad_date,
          active="date", focusVisible=True)
    check("Reject malformed date", [17, 18], errors=bad_date, fields=[NAME, "31/02/2030", NOTES, ""],
          attachment=True, draftState=[NAME, "31/02/2030", NOTES, True], final=True)

    for scenario in ("basic", "queue"):
        check = start(4, scenario)
        fill("name", NAME)
        click("save")
        check("One remaining field", [20, 21], errors={"date": MISSING["date"]}, active="date")
        fill("date", DATE)
        check("Last correction", [20], image=True, style="date", active="date", focusVisible=True,
              errors={}, invalid=[], blocked=False)
        press(ENTER, ENTER)
        queued = scenario == "queue"
        check("Rapid double Save", [20, 21], errors={}, blocked=True,
              result="Task queued." if queued else "Task saved.", submits=2, enterPresses=2,
              effects=(int(not queued), int(queued), 1), final=True, attempt='queue' if queued else 'request')

    check = start(5, "condition")
    click("condition")
    check("New requirement", [3, 4], errors={}, required=fields+["detail"])
    click("save")
    detail = dict(MISSING, detail="Enter a location.")
    check("Conditional error", [3, 4], image=True, errors=detail, markers=marks+["detail-label"], inline=True)
    click("condition")
    check("Disable condition", [3, 4], errors=MISSING, required=fields, invalid=fields, markers=marks)
    click("condition")
    check("Restore condition", [3, 4], errors=MISSING, required=fields+["detail"], markers=marks+["detail-label"])
    click("save")
    check("Revalidate condition", [4], errors=detail, invalid=fields+["detail"], final=True)

    check = start(6)
    complete()
    click("save")
    check("Blank optional email", [3], image=True, effects=(1, 0, 1), errors={}, markers=marks)
    check("Optional blank accepted", [3], effects=(1, 0, 1), errors={}, result="Task saved.", final=True, attempt="blank")
    check = start(6)
    complete()
    fill("email", "incomplete")
    click("save")
    malformed = {"email": "Enter a valid email address."}
    check("Malformed optional email", [3, 17], image=True, errors=malformed, active="email", focusVisible=True)
    check("Bad email retained", [3, 17], fields=[NAME, DATE, "", "incomplete"], invalid=["email"],
          errors=malformed, final=True, attempt="malformed")

    check = start(7, "group")
    complete()
    click("save")
    group = {"choice": "Choose a priority.", "picker": "Choose a team."}
    check("Group and picker", [5, 25], image=True, errors=group, active="choice", focusVisible=True,
          markers=marks+["choice-label", "picker-label"], inline=True, legend="choice-label")
    check("Logical minimum", [5, 25], required=fields+["choice", "picker"], invalid=["choice", "picker"],
          pickerLabel=True, choiceIds=["choice-error"], pickerIds=["picker-error"], errors=group, picker=["combobox", "false", "Choose a team"])
    press(" ", TAB)
    check("Radio by keyboard", [5, 25], errors={"picker": group["picker"]}, selected=True,
          invalid=["picker"], active="picker", focusVisible=True)
    press(DOWN)
    check("Picker open", [25], image=True, picker=["combobox", "true", "Choose a team"], active="picker")
    press(ENTER)
    check("Picker selection", [5, 25], picker=["combobox", "false", "Studio"],
          selected=True, invalid=[], active="picker", errors={}, final=True)

    for case, scenario in [(8, "server"), (9, "service")]:
        check = start(case, scenario)
        complete()
        fill("notes", NOTES)
        click("attachment")
        click("save")
        failure = "" if case == 8 else "Save could not be confirmed. Check the task list before trying again."
        errors = {"name": "Choose a different task name."} if case == 8 else {}
        check("Rejection", [22], image=True, style="name" if case == 8 else None,
              effects=(1, 0, 0), errors=errors, failure=failure, invalid=list(errors), submits=1,
              active="name" if case == 8 else "failure", blocked=case == 9, focusVisible=True)
        click("name")
        press(ENTER)
        check("Prevent duplicate", [21, 22] if case == 8 else [22], effects=(1, 0, 0),
              fields=[NAME, DATE, NOTES, ""], attachment=True, draftState=[NAME, DATE, NOTES, True],
              errors=errors, failure=failure, result="", final=case == 9, enterPresses=1)
        if case == 8:
            fill("name", " revised")
            check("Amended name", [21, 22], effects=(1, 0, 0), errors={}, invalid=[], blocked=False)
            click("save")
            check("Resubmit amended task", [21, 22], effects=(2, 0, 1), errors={}, result="Task saved.",
                  final=True)

    for scenario in ("denied", "locked"):
        check = start(10, scenario)
        complete()
        click("save")
        check("Pointer blocked", [6, 14], image=True, blocked=True, errors={}, hiddenAndDisabled=True)
        click("name")
        press(ENTER)
        check("Keyboard blocked", [6, 14, 15], blocked=True, errors={}, result="", final=True, attempt=scenario,
              submits=0, enterPresses=1)

    check = start(11, "long")
    click("save")
    check("Enlarged narrow layout", [7, 9, 10, 11, 12, 13], image=True, style="name", markers=marks,
          inline=True, errors=MISSING, active="name", focusVisible=True)
    check("Reading order", [7, 11, 12], errors=MISSING, active="name", focusVisible=True, final=True)

    check = start(12)
    click("save")
    check("Help with inline error", [23, 24], image=True, style="name", errors=MISSING, active="name",
          invalid=fields, labelled=True, nameIds=["name-help","name-error"], dateIds=["date-help","date-error"])
    fill("name", NAME)
    check("Remove resolved error only", [23, 24], invalid=["date"], active="name", errors={"date": MISSING["date"]},
          nameIds=["name-help"], dateIds=["date-help","date-error"], final=True)
    rows.append(row(12, [26], "Failure announcement", "390x844", "speech", "Hear each instruction once.",
                    None, None, reason="DOM observations do not establish spoken feedback.",
                    action="Observe separately with a real screen reader if authorized."))
    return rows


def run(driver, output):
    data = fixture_bytes()
    binary = chromium_binary()
    require(binary and Path(binary).is_absolute() and Path(binary).is_file(), "Select a local Chromium binary.")
    caps = {"browserName": "chrome", "timeouts": {"pageLoad": 26000},
            "goog:chromeOptions": dict(binary=binary, args=["--headless", "--disable-background-networking"])}
    session = request(endpoint(driver), "POST", "/session", {"capabilities": {"alwaysMatch": caps}})
    sid = session.get("sessionId") if isinstance(session, dict) else None
    require(isinstance(sid, str) and re.fullmatch("[a-zA-Z0-9-]+", sid), "Invalid driver session.")
    base = "/session/" + sid
    try:
        caps = session.get("capabilities")
        require(isinstance(caps, dict) and caps.get("browserName") == "chrome" and
                isinstance(caps.get("browserVersion"), str) and re.fullmatch(r"[0-9.]{1,64}", caps["browserVersion"]),
                "Use the dedicated ChromeDriver.")
        browser = Browser(driver, base, data, caps["browserVersion"])
        browser.send("goog/cdp/execute", cmd="Network.enable", params={})
        browser.send("goog/cdp/execute", cmd="Network.setBlockedURLs",
                     params={"urls": ["http://*", "https://*", "file://*", "ws://*", "wss://*"]})
        return exercise(browser, output)
    finally:
        request(driver, "DELETE", base)
