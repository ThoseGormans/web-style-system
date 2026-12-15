"""Local synthetic application demonstration. Supply a dedicated loopback ChromeDriver and a fresh folder."""
import argparse
from base64 import b64decode
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re

from phase1_inventory_test import Discovery, approval, attest_for_fixture, file_hash, gp, stage1, write_json
from verify_capture import request, chromium_binary


def run(driver, out):
    if not re.fullmatch(r"http://127\.0\.0\.1:[0-9]+", driver):
        raise ValueError("Use a dedicated loopback driver.")
    out.mkdir()
    case = Discovery()
    case.setUp()
    try:
        (out/"sample.txt").write_bytes((case.root/"sample.txt").read_bytes())
        case.root = out
        case.f.root = out
        case.f.manifest = out/"worksheet.json"
        case.f.packs = out/"packs"
        case.f.images = out/"inspection"
        case.f.inspection = case.f.images/"inspection.json"
        case.f.pack = case.f.packs/case.data["version"]
        case.ws["evidenceMode"] = "application"
        case.view.update(width=390, height=480)
        case.four_changes()
        widths = [390,320,1280]
        for i, group in enumerate(case.plan["surfaces"]):
            name = f"screen-{i}.html"
            (out/name).write_text(
                '<!doctype html><meta name="viewport" content="width=device-width"><style>'
                'body{margin:0;padding:18px 12px}button{display:block;width:128px;height:36px;'
                'border:none;font:600 14px sans-serif;text-align:start;color:#fff;background:#204353}'
                f'</style><button class="{group["component"][1:]}">Exhibit {i+1}</button>',encoding="utf-8")
            group["viewport"] = [dict(width=w,height=480) for w in widths]
        case.plan["sourceFiles"]=5
        write_json(out/"source-index.json", {f"screen-{i}.html":file_hash(out/f"screen-{i}.html") for i in range(5)})
        case.proof.update(path="source-index.json",sha256=file_hash(out/"source-index.json"))
        case.plan["version"]="local-2"
        case.bind("local-2.json")
        options = {"browserName":"chrome","goog:chromeOptions":{
            "binary":chromium_binary(),"args":["--headless","--disable-background-networking"]}}
        session = request(driver,"POST","/session",{"capabilities":{"alwaysMatch":options}})
        base = "/session/"+session["sessionId"]
        def post(route, **data):
            return request(driver,"POST",base+"/"+route,data)
        def execute(script):
            return post("execute/sync",script=script,args=[])
        def capture(side, name, row):
            path = out/(name+".png")
            path.write_bytes(b64decode(request(driver,"GET",base+"/screenshot")))
            values=execute("""const el=document.querySelector('button'),s=getComputedStyle(el);
                return [innerWidth,innerHeight,devicePixelRatio,s.fontSize,s.fontWeight,
                        s.color,s.textAlign,s.fontFamily,document.documentElement.scrollHeight,el.className]""")
            width,height,scale,size,weight,color,align,font,extent,cls=values
            assert (width,height,scale)==(row["viewport"]["width"],480,1) and extent<=height
            assert "."+cls==row["component"]
            side.update(image=path.name,viewport=row["viewport"])
            side["provenance"].update(origin="application-render",engine="Chromium",
                renderer=session["capabilities"]["browserVersion"],viewport=row["viewport"],
                imageSha256=file_hash(path),rasterScale=scale,page=row["page"],components=[row["component"]])
            signatures=execute("""const b=document.querySelector('button');
                return {wording:b.textContent,actions:[b.type,b.disabled],icons:b.querySelectorAll('img,svg').length,
                        meaningfulFills:getComputedStyle(b).backgroundColor,metadata:b.title}""")
            side["provenance"]["preservation"]={k:sha256(json.dumps(v).encode()).hexdigest() for k,v in signatures.items()}
            styles={"font-size":size,"font-weight":weight,"color":color,"text-align":align,"font-family":font}
            if "callouts" in side:
                side["callouts"][0]["styles"]=styles
            return styles
        try:
            for j,row in enumerate(case.rows):
                i=j//3
                file=out/f"screen-{i}.html"
                post("goog/cdp/execute",cmd="Emulation.setDeviceMetricsOverride",
                     params=dict(**row["viewport"],deviceScaleFactor=1,mobile=False))
                post("url",url=file.as_uri())
                name=f"current-{j}"
                if i<4 and j%3==0:
                    sheet=case.data["sheets"][i]
                    current=sheet["reference"]
                    current["label"]="Current local synthetic render"
                    case.review(j,sheet["id"])
                else:
                    sheet=None
                    current=deepcopy(case.data["sheets"][0]["reference"])
                    current.pop("callouts",None)
                    current.update(id=name,page=row["page"])
                    case.cov.setdefault("captures",[]).append(current)
                    case.review(j,name)
                measurements=capture(current,name,row)
                row.update(source=file.name,sourceEvidence=dict(path=file.name,sha256=file_hash(file)),
                           measurements=measurements,assessment="proposed" if i<4 else "conflict")
                if sheet:
                    post("execute/sync",script="const s=document.createElement('style');s.textContent=arguments[0];document.head.append(s);",
                         args=[stage1.build_stylesheet(case.data)])
                    proposed=capture(sheet,f"proposal-{i}",row)
                    assert measurements["font-size"]=="14px" and proposed["font-size"]=="16px"
        finally:
            request(driver,"DELETE",base)
        sample=deepcopy(case.data)
        coverage=sample["worksheet"]["coverage"]
        coverage["rows"]=coverage["rows"][:12]
        coverage["captures"]=coverage["captures"][:8]
        try:
            from worksheet_evidence import validate_evidence
            validate_evidence(sample,out,case.css)
        except ValueError as error:
            assert "3 missing" in str(error),error
            print("Rejected sample:", error)
        else:
            raise AssertionError("Accepted a missing consumer")
        case.cov["claimSiteWide"]=True
        case.f.save()
        stage1.build(case.f.manifest,case.f.packs)
        stage1.render_pages(case.f.manifest,case.f.packs,case.f.images)
        # Test-only attestation. Never use these receipts as real human acceptance.
        attest_for_fixture(case.f.inspection)
        desc=dict(manifest="worksheet.json",folder=case.f.pack.relative_to(out).as_posix(),
                  inspection="inspection/inspection.json")
        bundle=gp.inspect_bundle(out,1,desc)
        assert bundle["coverage"]["siteWide"]
        selected=approval(bundle,list(bundle["items"]))
        selected["conditions"]={key:[row["id"] for row in case.rows if row["component"]=="."+key]
                                for key in selected["ids"]}
        seed=gp.audit_seed(out,selected)
        assert len(seed["inventory"])==15 and len(seed["style"]["rules"])==5
        write_json(out/"read-only-seed.json",seed)
        print("Synthetic only. Simulated decisions and PDF inspection. No application acceptance.")
    finally:
        case.doCleanups()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("driver")
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    run(args.driver,args.out.resolve())
