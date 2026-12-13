"""Create a new fictional project or serve its pinned loopback pages."""
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
import uuid

ROOT = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / ".agents/skills/web-style-system/scripts"))
    if sys.argv[1:2] == ["create"]:
        sys.path.insert(0, str(ROOT.parents[1] / "skills/web-style-system/scripts"))
import verify
import list_controls
from verify_state import atomic, context, digest, file_hash, load, local, require, storage

# Pin the generated pages, plan and synthetic approval independently of the editable declaration.
PIN = "42a5a9a3f2c5e885929a3eac776323678724477412256c2796df6e6f743f4b78"
PAGER = b".pager-action { font-size: 16px; }\n"


def encode(data):
    return json.dumps(data, indent=2).encode()


def inputs():
    source = (ROOT / "lists.html").read_text(encoding="utf-8")
    files, pages = {}, []
    rules = [dict(id=name, rule=dict(selector="#"+name.lower()), expected={"font-size": "16px"})
             for name in ("Previous", "Next")]
    for title, component in (("Orders", "table"), ("Documents", "cards"), ("Gallery", "grid")):
        shared = component != "grid"
        cards = component == "cards"
        key = title.lower()
        filename = "site/"+key+".html"
        names = ["previous", "next", "range", "current", "search", "filter", "clear", "results"]
        labels = {"previous": "‹ Previous", "next": "Next ›", "clear": "Clear"}
        accessible = dict(search="Search", filter="Filter by group")
        expected = dict(ids=["r1", "r2", "r3", "r4", "r5"], total=9, page=1, size=5,
                        labels=labels, filter="all", filterOptions=["all","Blue","Gold"],
                        filterLabels=["All groups","Blue","Gold"], search="", names=accessible)
        if shared:
            names.append("sort")
            labels["sort"] = "Name ↑"
            accessible.update(sort="Name ascending")
            expected.update(sort="ascending")
        if cards:
            names.extend(["page", "size"])
            accessible.update(page="Page", size="Per page")
            expected.update(options=[5, 15])
        spec = dict(component=component, controls={name: "#"+name for name in names},
                    records="[data-record]", expected=expected, variant="shared" if shared else "gallery")
        list_id = title+"List"
        rules.append(dict(id=list_id, rule=dict(selector="#range", listControls=spec), expected={"font-size":"15px"}))
        pages.append(dict(id=key, file=filename, route="/"+key,
                          rules=["Previous", "Next", list_id] if shared else [list_id]))
        sort = '<button id="sort">Name ↑</button>'
        records = '<div id="rows" class="'+component+'"></div>'
        if component == "table":
            records = ('<table><thead><tr><th>ID</th><th>'+sort+'</th><th>Group</th></tr></thead>'
                       '<tbody id="rows"></tbody></table>')
        html = source.replace("PAGE", title).replace("RECORDS", records).replace("SORT", sort if cards else "")
        html = html.replace("STYLESHEET", '<link rel="stylesheet" href="./pager.css">' if shared else "")
        html = html.replace("ACTION", "pager-action" if shared else "gallery-action")
        html = html.replace("SELECT", '<select aria-label="Page" id="page"></select>' if cards else "")
        size = '<label>Per page <select id="size"><option>5</option><option>15</option></select></label>'
        files[filename] = html.replace("SIZE", size if cards else "").encode()
    common = dict(viewport=dict(width=390, height=844), role="guest", theme="light", engine="chrome",
                  state="first", fixture="training", scroll=dict(x=0, y=0), scale=1, zoom=1)
    style = dict(status="approved", version="lists-1", path="style/standard.css",
                 cssSha256=sha256(PAGER).hexdigest(), rules=rules,
                 approval=dict(by="Fictional owner", at="2026-12-13T00:00:00Z", scope="Synthetic lists only"))
    files["style/standard.css"] = PAGER
    files["style/approval.json"] = encode(dict(kind="standalone", fixture=True, style=style, references={}))
    files["plan.json"] = encode(dict(schema="verify-plan/2", fictional=True, source=["site"], pages=pages,
                                     standard=dict(kind="standalone", file="style/approval.json"), context=common))
    return files


def create(target):
    target.mkdir(mode=0o700)
    for folder in ("site", "style"):
        local(target, folder).mkdir()
    for name, data in inputs().items():
        atomic(local(target, name), data)
    atomic(local(target, "site/pager.css"), PAGER)
    for name in ("demo.py", "exercise.py"):
        atomic(local(target, name), (ROOT / name).read_bytes())
    read_fixture(target, original=True)


def read_fixture(root, original=False):
    plan = verify.state.read_plan(root, "plan.json")
    names = ["plan.json", "style/standard.css", "style/approval.json"] + [p["file"] for p in plan["pages"]]
    fixed = {name: local(root, name).read_bytes() for name in names}
    require(digest({k: sha256(v).hexdigest() for k, v in fixed.items()}) == PIN, "Restore the fixed training files.")
    files = {k: v for k, v in fixed.items() if k.startswith("site/")}
    css = local(root, "site/pager.css").read_bytes()
    require(css == PAGER or (not original and css == PAGER.replace(b"16px", b"14px")),
            "Use only the approved training declaration or its test fault.")
    files["site/pager.css"] = css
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
            rules = [r for r in model["style"]["rules"] if r["id"] in page["rules"]]
            result = verify.browser.capture(dict(config, syntheticLists=True), ctx, digest(current), rules)
            require(len(result["images"]) == 1, "Expected one complete viewport.")
            image = folder / (page["id"]+".png")
            atomic(image, result["images"][0])
            for rule, facts in zip(rules, result["findings"], strict=True):
                require(facts and facts["fit"] and facts["visible"] and facts["values"] == rule["expected"],
                        "Unexpected rendered standard for "+rule["id"])
                ref = dict(context=ctx, engineVersion=result["engineVersion"],
                           image=dict(path=image.relative_to(ROOT).as_posix(), sha256=file_hash(image)))
                if "listControls" in rule["rule"]:
                    ref["listControls"] = facts["listControls"]
                    rows = list_controls.grade(rule["id"], rule["rule"]["listControls"],
                                               facts["listControls"], facts["listControls"])
                    for row in rows:
                        require(row["status"] == row["behavior"] in ("Match","Absent"),
                                f'{rule["id"]} {row["role"]}: {row["reasons"]}')
                model["references"].setdefault(rule["id"], []).append(ref)
        require(verify.snapshot(ROOT, config)[1] == current, "Changed training source.")
        approval = folder / "training-standard.json"
        atomic(approval, encode(model))
        plan["standard"].update(file=approval.relative_to(ROOT).as_posix(), sha256=file_hash(approval))
        atomic(target, encode(plan))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1:3] == ["create", "lists"]:
        create(Path(sys.argv[3]).resolve())
    elif sys.argv[1:] == ["reference"]:
        reference()
    elif sys.argv[1:2] == ["serve"]:
        with ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2]) if len(sys.argv) == 3 else 8124), Handler) as http:
            http.serve_forever()
    else:
        sys.exit("Use create lists DESTINATION, serve [PORT], or reference.")
