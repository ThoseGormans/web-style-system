"""Make a new manual-only fictional project beside the repository."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

HERE = Path(__file__).resolve().parent
WEB = ("index.html", "style.css", "app.js")


def mapping(source):
    tasks = []
    def task(key, feature, name, state, rule, intent, actions, outcomes, screen):
        targets = {}
        for platform, implementation in zip(("web","ios","android"), ("HTML","SwiftUI","Compose")):
            target = dict(availability="supported", owner=platform+" reviewer", screen=screen if platform!="web" else "/index.html?view="+key,
                          component=key, revision="r1", build=platform+"-1", implementation=implementation,
                          measurements={}, accessibility={})
            if platform == "web":
                target.update(files=["maintenance/"+f for f in WEB], sourceHash=source,
                              measurements={"overflow":False})
                if key == "request":
                    target["accessibility"] = {"focus":"title"}
            targets[platform] = target
        tasks.append(dict(id=key, feature=feature, task=name, state=state, rule=rule, intent=intent,
                          role="Clerk", start="Open "+screen, actions=actions, alternatives=[],
                          outcomes=outcomes, targets=targets))
    task("request","Maintenance","Save request","invalid","SAVE-01","Retain the draft and save exactly once",
         ["Save incomplete draft","Correct both fields","Save twice rapidly"],
         dict(invalid=0,saved=1,lost=0,duplicates=0),"New request")
    task("list","Records","Find documents","loaded","LIST-01","Reach all nine documents in order",
         ["Open list","Read all IDs"],dict(ids=[f"doc-{n:02}" for n in range(1,10)]),"Documents")
    task("cards","Documents","Cancel removal","detail","CARD-01","Keep the document on Cancel",
         ["Remove","Cancel"],dict(cancelPreserved=True),"Document detail")
    return dict(schema="platform-plan/1", fixture="maintenance-1", scope="Fictional", days=30, tasks=tasks)


def prepare(dest):
    if dest.exists() or dest.is_relative_to(HERE.parents[1]):
        raise ValueError("Use a fresh path outside the repository.")
    shutil.copytree(HERE.parent/"verify-v2", dest)
    (dest/"maintenance").mkdir()
    source = hashlib.sha256()
    for name in WEB:
        data = (HERE/"web"/name).read_bytes()
        source.update(hashlib.sha256(data).digest())
        (dest/"maintenance"/name).write_bytes(data)
    plan = json.loads((dest/"plan.json").read_bytes())
    plan["source"].append("maintenance")
    plan["platforms"] = mapping(source.hexdigest())
    (dest/"v8.json").write_text(json.dumps(plan,indent=2), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: prepare.py NEW_FOLDER")
    prepare(Path(sys.argv[1]).resolve())
