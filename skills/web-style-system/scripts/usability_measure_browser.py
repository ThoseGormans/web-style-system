"""Disposable, isolated Chromium adapter for the checksum-pinned fictional tasks only."""
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

from required_cases import Browser, ENTER, TAB
from usability_measure import KINDS, PASSIVE, validate
from verify_capture import chromium_binary, endpoint, request
from verify_metrics import public_label
from verify_state import HERE, atomic, local, require

PINS = {"index.html": "fae581cada67dd024a2e6d1f215e43a575a571a1a0db2134f6446c64bbfc4346",
        "holdout.html": "940f9aea544667882e0e2f0eb9eea660de86900881829f3be14acbaa6b16d8fa"}
FIELDS = set("id page task role state viewport component kind".split())


def source(name):
    path = local(HERE.parent, "examples/verify-v7/" + name, must_exist=True)
    data = path.read_bytes().replace(b"\r\n", b"\n")
    require(sha256(data).hexdigest() == PINS[name], "Changed fictional usability exercise.")
    return data


def check_manifest(manifest):
    require(isinstance(manifest, list) and 0 < len(manifest) <= 100, "Invalid task inventory.")
    ids = set()
    for item in manifest:
        require(isinstance(item, dict) and item.keys() == FIELDS and
                all(public_label(v) and len(v) <= 180 and not re.search("[<>]", v) for v in item.values()) and
                re.fullmatch("[DBH][0-9]{2}", item["id"]) and item["id"] not in ids and
                item["viewport"] in ("320x710", "390x844", "1280x900") and item["kind"] in KINDS,
                "Unrecognized or duplicate fictional task.")
        ids.add(item["id"])
    holdout = {i.startswith("H") for i in ids}
    require(len(holdout) == 1, "Separate the unseen sample.")
    return "holdout.html" if True in holdout else "index.html"


def workflow(browser):
    # Only run on the isolated, pinned data URL. Count Enter activations. Tab moves focus.
    state = """
    const steps = [...document.querySelectorAll('[data-role=step]')];
    return {
      order:steps.map(n=>['start','review','finish'].indexOf(n.dataset.step)),
      protected:steps.map(n=>n.dataset.protected==='true'),
      active:steps.map(n=>document.activeElement===n),
      enabled:steps.map(n=>!n.disabled),
      errors:document.querySelectorAll('[role=alert],[aria-invalid=true],[data-role=error]').length,
      recoveries:document.querySelectorAll('[data-role=recovery]').length,
      done:document.querySelector('[data-review]').dataset.outcome==='done',
      desk:document.querySelector('[data-role=status]').innerText.trim()==='Desk'
    };"""
    start = browser.js(state)
    order, protected = start["order"], start["protected"]
    require(order in ([0, 1, 2], [0, 2]) and len(protected) == len(order), "Unexpected task sequence.")
    for i in range(len(order)):
        browser.press(TAB)
        current = browser.js(state)
        expected = [j == i for j in range(len(order))]
        require(current["order"] == order and current["protected"] == protected and
                current["enabled"] == current["active"] == expected and not
                (current["errors"] or current["recoveries"] or current["done"]), "Task path changed.")
        browser.press(ENTER)
    end = browser.js(state)
    require(not any(end["enabled"]) and not (end["errors"] or end["recoveries"]), "Task did not settle.")
    return dict(actions=len(order), required=sum(protected), errors=end["errors"], recoveries=end["recoveries"],
                protectedMask=sum(1 << i for i, keep in zip(order, protected) if keep),
                completed=end["done"] and end["desk"])


def render(browser, output, item, proposed):
    from PIL import Image
    case, kind = item["id"], item["kind"]
    width, height = map(int, item["viewport"].split("x"))
    target = browser.url + "#case=" + case + ("&proposed=1" if proposed else "")
    browser.send("goog/cdp/execute", cmd="Emulation.setDeviceMetricsOverride",
                 params=dict(width=width, height=height, mobile=False, deviceScaleFactor=1))
    browser.send("url", url="about:blank")
    browser.send("url", url=target)
    inspect = """
      const node = document.querySelector('[data-review]');
      if (location.href!==arguments[0] || innerWidth!==arguments[1] || innerHeight!==arguments[2] ||
          !node || node.dataset.review!==arguments[3] || scrollX || scrollY ||
          devicePixelRatio!==1 || visualViewport.scale!==1 || document.fonts.status!=='loaded' ||
          document.readyState!=='complete' || document.getAnimations().length) return null;
      return arguments[4]==='steps' ? true : (""" + PASSIVE + """)(node,arguments[4]);"""
    args = (target, width, height, case, kind)
    metrics = browser.js(inspect, *args)
    require(metrics, "Missing mapped Chromium observation at " + case)
    raw = base64.b64decode(request(browser.driver, "GET", browser.base + "/screenshot"), validate=True)
    require(browser.js(inspect, *args) == metrics, "Unstable fictional state.")
    with Image.open(BytesIO(raw), formats=["PNG"]) as image:
        require(image.size == (width, height), "Incorrect capture dimensions.")
        image.verify()
    if kind == "steps":
        metrics = workflow(browser)
    name = case + ("-proposed" if proposed else "") + ".png"
    atomic(local(output, name), raw)
    return metrics, name, sha256(raw).hexdigest()


def capture(driver, output, manifest):
    """Write a fresh private trial. Never publish a complete inventory after a partial run."""
    name = check_manifest(manifest)
    data = source(name)
    require(output.resolve(strict=True) == output and output.is_dir() and not any(output.iterdir()),
            "Use a fresh empty output directory.")
    binary = chromium_binary()
    require(binary and Path(binary).is_absolute() and Path(binary).is_file(), "Select a local Chromium binary.")
    caps = {"browserName": "chrome", "timeouts": {"pageLoad": 26000},
            "goog:chromeOptions": dict(binary=binary, args=["--headless", "--disable-background-networking"])}
    session = request(endpoint(driver), "POST", "/session", {"capabilities": {"alwaysMatch": caps}})
    sid = session.get("sessionId") if isinstance(session, dict) else None
    require(isinstance(sid, str) and re.fullmatch("[a-zA-Z0-9-]+", sid), "Invalid driver session.")
    base = "/session/" + sid
    views = []
    try:
        caps = session.get("capabilities")
        require(isinstance(caps, dict) and caps.get("browserName") == "chrome" and
                isinstance(caps.get("browserVersion"), str) and re.fullmatch(r"[0-9.]{1,64}", caps["browserVersion"]),
                "Use the dedicated ChromeDriver.")
        browser = Browser(driver, base, data, caps["browserVersion"])
        browser.send("goog/cdp/execute", cmd="Network.enable", params={})
        browser.send("goog/cdp/execute", cmd="Network.setBlockedURLs",
                     params={"urls": ["http://*", "https://*", "file://*", "ws://*", "wss://*"]})
        for item in manifest:
            view = dict(item, engineVersion=browser.version, fixtureSha256=PINS[name])
            view["metrics"], view["evidence"], view["sha256"] = render(browser, output, item, False)
            view["proposalMetrics"], view["proposed"], view["proposedSha256"] = render(browser, output, item, True)
            validate(view)
            views.append(view)
    finally:
        request(driver, "DELETE", base)
    require(source(name) == data, "Exercise changed during trial.")
    for view in views:
        for key, checksum in (("evidence", "sha256"), ("proposed", "proposedSha256")):
            require(sha256(local(output, view[key], must_exist=True).read_bytes()).hexdigest() == view[checksum],
                    "Changed trial evidence.")
    atomic(local(output, "views.json"), json.dumps(views, indent=2, allow_nan=False).encode())
    return views
