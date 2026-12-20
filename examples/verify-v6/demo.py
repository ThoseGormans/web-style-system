"""Create a new fictional project or serve its pinned loopback pages."""
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sys
import uuid

ROOT = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / ".agents/skills/web-style-system/scripts"))
    if sys.argv[1:2] == ["create"]:
        sys.path.insert(0, str(ROOT.parents[1] / "skills/web-style-system/scripts"))
import verify
from verify_state import atomic, context, digest, file_hash, load, local, require, storage

# Hash of fixed markup, plan, standard and synthetic approval for each example.
PIN = {
    "cards14": "75a7506caddcbba9b379495c7fcd64632d6188df08dd9cd2271180ddd1a2903f",
    "cards16": "dfef798e9b4cbe3a349a484ecd3864493661ff4e81d96162628358f2435dd3f9",
    "dialog": "893e755568693c7cf44c7ffa4cb1b970ca0ec852dddfeb0a2b974be2bba17ad1",
}


def encode(data):
    return json.dumps(data, indent=2).encode()


def card_inputs(size):
    product = {"font-family": "Arial", "font-weight": "700", "line-height": "22px",
               "letter-spacing": "0.5px", "text-align": "left", "color": "rgb(25, 36, 53)"}
    labels = " ".join(f"{name}: {value};" for name, value in product.items())
    css = {"cards": f".third-field {{ font-size: {size}; }}\n",
           "labels": f".base-field {{ font-size: {size}; }}\n.product {{ {labels} }}\n",
           "buttons": ".action { font-weight: 700; }\n"}
    pages, rules, files = [], [], {}
    for i in range(1, 4):
        for name in ("Product", "Location"):
            expected = {"font-size": size}
            if name == "Product":
                expected.update(product)
            rules.append(dict(id=name+str(i), rule=dict(selector="#"+name.lower()+str(i)), expected=expected))
    for name in ("Next", "Reopen"):
        rules.append(dict(id=name, rule=dict(selector="#"+name.lower()), expected={"font-weight": "700"}))
    template = (ROOT / "cards.html").read_text(encoding="utf-8")
    for view in ("Documents", "Recent"):
        for state in ("existing", "saved", "pending", "synced"):
            key = view.lower()+"_"+state
            filename = "site/"+key+".html"
            files[filename] = template.replace("PAGE", view).replace("STATE", state).encode()
            pages.append(dict(id=key, file=filename, route="/"+key, context=dict(state=state),
                              rules=[r["id"] for r in rules]))
    common = dict(viewport=dict(width=390, height=844), role="guest", theme="light", engine="chrome",
                  fixture="training", scroll=dict(x=0, y=0), scale=1, zoom=1)
    return files, css, pages, common, rules


def dialog_inputs():
    base = ROOT.parent / "verify-v4"
    plan = json.loads((base / "plan.json").read_bytes())
    rules = json.loads((base / "style/approval.json").read_bytes())["style"]["rules"]
    rules[0]["expected"]["flex-direction"] = "row"
    html = (base / "site/dialog.html").read_text(encoding="utf-8")
    # Preserve V4's computed layout, isolate the one mutable declaration.
    fixed = "footer { align-items: stretch; } footer button { flex: 1 1 var(--basis, max-content); }"
    files = {"site/dialog.html": html.replace("</style>", fixed+"</style>").encode()}
    return files, {"actions": "footer { flex-direction: row; }\n"}, plan["pages"], plan["context"], rules


def create(target, case):
    require(case in PIN, "Choose cards14, cards16 or dialog.")
    target.mkdir(mode=0o700)
    files, css, pages, common, rules = dialog_inputs() if case == "dialog" else card_inputs(case[-2:]+"px")
    standard = "".join(css.values()).encode()
    style = dict(status="approved", version=case+"-1", path="style/standard.css",
                 cssSha256=sha256(standard).hexdigest(), rules=rules,
                 approval=dict(by="Fictional owner", at="2026-12-13T00:00:00Z", scope="Synthetic "+case+" only"))
    files["style/standard.css"] = standard
    files["style/approval.json"] = encode(dict(kind="standalone", fixture=True, style=style, references={}))
    files["plan.json"] = encode(dict(schema="verify-plan/2", fictional=True, source=["site"], pages=pages,
                                     standard=dict(kind="standalone", file="style/approval.json"), context=common))
    files.update({"site/"+name+".css": text.encode() for name, text in css.items()})
    for folder in ("site", "style"):
        local(target, folder).mkdir()
    for name, data in files.items():
        atomic(local(target, name), data)
    for name in ("demo.py", "exercise.py"):
        atomic(local(target, name), (ROOT / name).read_bytes())
    read_fixture(target, original=True)


def read_fixture(root, original=False):
    plan = verify.state.read_plan(root, "plan.json")
    names = ["plan.json", "style/standard.css", "style/approval.json"] + sorted({p["file"] for p in plan["pages"]})
    fixed = {name: local(root, name).read_bytes() for name in names}
    stamp = digest({k: sha256(v).hexdigest() for k, v in fixed.items()})
    require(stamp in PIN.values(), "Restore the fixed training files.")
    files = {k: v for k, v in fixed.items() if k.startswith("site/")}
    names = ["actions"] if stamp == PIN["dialog"] else ["cards", "labels", "buttons"]
    standard = fixed["style/standard.css"].splitlines(keepends=True)
    originals = [standard[0]] if names == ["actions"] else [standard[0], b"".join(standard[1:3]), standard[3]]
    for name, expected in zip(names, originals, strict=True):
        path = "site/"+name+".css"
        data = local(root, path).read_bytes()
        require(len(data) < 4096 and re.fullmatch(rb"[a-zA-Z0-9\s.#:;%{}(),_+-]+", data)
                and b"url" not in data.lower(), "Use only literal training CSS.")
        files[path] = data
        if original:
            require(data == expected, "Use the untouched training site.")
    return files


def render(route):
    files = read_fixture(ROOT)
    plan, current, model, issue = verify.snapshot(ROOT, load(storage(ROOT) / "config.json"))
    require(model and not issue and current["files"] == {k: sha256(v).hexdigest() for k, v in files.items()},
            "Changed training source.")
    page = next(p for p in plan["pages"] if p["route"] == route)
    html = files[page["file"]].replace(b"REVISION", digest(current).encode())
    for name, data in files.items():
        if name.endswith(".css"):
            tag = ('<link rel="stylesheet" href="./'+Path(name).name+'">').encode()
            html = html.replace(tag, b"<style>"+data+b"</style>")
    return html


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            require(self.headers.get("Host") == "127.0.0.1:"+str(self.server.server_port), "Loopback only.")
            html = render(self.path)
        except (ValueError, OSError, KeyError, TypeError, StopIteration):
            self.send_error(404, "Unavailable training page")
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; "
                         "script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def log_message(self, *args):
        pass


def reference():
    home = storage(ROOT)
    with verify.state.lock(home):
        read_fixture(ROOT, original=True)
        config = load(home / "config.json")
        require(config["plan"] == "plan.json" and config["driver"], "Set up the dedicated browser first.")
        plan, current, model, issue = verify.snapshot(ROOT, config)
        require(model and not issue, "Restore the fictional standard.")
        target = local(home, "training-plan.json")
        require(not target.exists(), "Use a new disposable project.")
        folder = local(home, "training-"+uuid.uuid4().hex)
        folder.mkdir(mode=0o700)
        for page in plan["pages"]:
            ctx = context(plan, page)
            rules = model["style"]["rules"]
            result = verify.browser.capture(config, ctx, digest(current), rules)
            require(len(result["images"]) == 1, "Expected one complete viewport.")
            image = folder / (page["id"]+".png")
            atomic(image, result["images"][0])
            for rule, facts in zip(rules, result["findings"], strict=True):
                require(facts and facts["fit"] and facts["visible"] and facts["values"] == rule["expected"],
                        "Unexpected rendered standard for "+rule["id"])
                ref = dict(context=ctx, engineVersion=result["engineVersion"],
                           image=dict(path=image.relative_to(ROOT).as_posix(), sha256=file_hash(image)))
                if "visual" in rule["rule"]:
                    ref.update(font=facts["font"], bounds=facts["bounds"])
                model["references"].setdefault(rule["id"], []).append(ref)
        require(verify.snapshot(ROOT, config)[1] == current, "Changed training source.")
        approval = folder / "training-standard.json"
        atomic(approval, encode(model))
        plan["standard"].update(file=approval.relative_to(ROOT).as_posix(), sha256=file_hash(approval))
        atomic(target, encode(plan))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "create":
        create(Path(sys.argv[3]).resolve(), sys.argv[2])
    elif sys.argv[1:] == ["reference"]:
        reference()
    elif sys.argv[1:2] == ["serve"]:
        with ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2]) if len(sys.argv) == 3 else 8124), Handler) as http:
            http.serve_forever()
    else:
        sys.exit("Use create CASE DESTINATION, serve [PORT], or reference.")
