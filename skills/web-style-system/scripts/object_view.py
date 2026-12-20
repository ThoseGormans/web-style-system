"""Print a self-contained, read-only projection of private guided worksheet evidence."""
from html import escape


def text(value):
    return escape(str(value if value is not None else "—"))


def lines(values):
    return "<br>".join(text(v) for v in values if v is not None) or "—"


def source(row, prop):
    site = row.get("propertySources", {}).get(prop)
    path = (row.get("sourceEvidence") or {}).get("path")
    if not site or not path:
        return lines([row.get("source") or path, "Property location unknown"])
    span = str(site["startLine"])
    if site["endLine"] != site["startLine"]:
        span += "–" + str(site["endLine"])
    label = {True:"Local override", False:"Shared rule", None:"Override unknown"}
    return lines([f"{path} · {span}", label[site["localOverride"]]])


COLUMNS = ("Page ID", "Object ID", "Style ID", "Decision", "Property", "Original", "Target",
           "Measured", "Source", "Result")
DECISIONS = {"approved":"Approved", "keep-current":"Keep current", "exception":"Exception",
             "retained":"Exception", "unmapped":"Unmapped", "draft":"Draft", "rejected":"Rejected",
             "unapproved":"Pending", "deferred":"Deferred", "pending":"Pending"}


def table_rows(sheet):
    by_id = {row["id"]:row for row in sheet["rows"]}
    checks = {r["id"]:r for r in sheet.get("results", [])}
    conditions = {c["id"]:c for c in sheet.get("conditions", [])}
    for key, result in checks.items():
        if key not in by_id:
            by_id[key] = {**conditions.get(result["conditionId"], {}), **result, "decision":"unmapped"}
    def order(row):
        return tuple(str(row.get(k) or "") for k in ("styleId","pageId","state","objectId","conditionId"))
    for row in sorted(by_id.values(), key=order):
        result = checks.get(row["id"], {})
        status = result.get("status", "No recheck yet" if "review" not in sheet else "Missing evidence")
        if row.get("disposition") == "excluded":
            status = "Excluded"
        css = "closed" if status in ("verified","Excluded") else "open"
        view = row.get("viewport", {})
        width = f'{view["width"]}px' if "width" in view else None
        page = lines([row.get("pageId"), row.get("state"), row.get("role"), width, row.get("theme")])
        decision = DECISIONS.get(row.get("decision"), "Pending")
        baseline, target = row.get("baseline", {}), row.get("target", {})
        diff = result.get("differences", {})
        properties = set(target) | set(diff) | set(row.get("propertySources", {}))
        for prop in sorted(properties or baseline or {"—"}):
            values = diff.get(prop, {})
            # A normalized match does not establish an exact serialized browser value.
            actual = values.get("actual", "Matches" if status == "verified" else None)
            cells = (page, text(row.get("objectId")), text(row.get("styleId")), text(decision), text(prop),
                     text(baseline.get(prop)), text(target.get(prop, values.get("expected"))), text(actual),
                     source(row, prop), text(status.capitalize()))
            yield f'<tr class="{css}">' + ''.join(
                f'<td data-label="{label}">{value}</td>' for label,value in zip(COLUMNS,cells)) + '</tr>'


def render(sheet):
    report = sheet.get("review")
    heading = "Approved inventory" if sheet.get("finalApproval") else "Draft inventory"
    note = "No recheck yet"
    if report is not None:
        heading = f'Phase {sheet["reviewPhase"]} results'
        note = f'{report["verified"]} of {report["total"]} objects matched · {report["open"]} open'
        if report["scopeKnown"] is not True:
            note += " · Partial coverage"
    gaps = sheet.get("gaps", [])
    details = ""
    if gaps:
        details = (f'<details><summary>Phase 1 inventory notes ({len(gaps)})</summary><ul>' +
                   ''.join(f'<li>{text(gap)}</li>' for gap in gaps) + '</ul></details>')
    labels = ''.join(f'<th scope="col">{label}</th>' for label in COLUMNS)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'">
<title>Web Style System | Object worksheet</title><style>{STYLES}</style></head><body><main>
<header><small>WEB STYLE SYSTEM &nbsp; / &nbsp; PRIVATE WORKSHEET &nbsp; / &nbsp; {text(sheet["version"])}</small>
<h1>{text(heading)}</h1><strong>{text(note)}</strong></header>
<p>Rows share a style ID when the same rule applies. Each row shows 1 property.
This snapshot cannot approve edits. Check the dashboard for later changes.</p>
{details}<input type="checkbox" id="open"><label for="open">Show only open rows</label>
<table aria-label="Page and object styles by style ID"><thead><tr>{labels}</tr></thead>
<tbody>{''.join(table_rows(sheet))}</tbody></table></main></body></html>'''


STYLES = """
*{box-sizing:border-box}body{margin:0;color:#153449;background:#eff4f7;font:16px/1.5 system-ui,sans-serif}
main{margin:auto;max-width:1480px;padding:clamp(12px,2vw,28px);overflow-wrap:anywhere}
header{color:white;background:#132f46;padding:24px;border-radius:14px;border-top:6px solid #14b8a6}
h1{font-size:clamp(24px,4vw,34px);line-height:1.15;margin:12px 0}small{color:#98f0de;font-weight:700}
p{max-width:820px}label,summary{cursor:pointer;font-weight:650;color:#064e48}
label{display:inline-block;padding:13px 6px}input{vertical-align:middle;width:18px;height:18px;accent-color:#00665d}
table{width:100%;border-collapse:collapse;background:white;table-layout:fixed;font-size:14px}
th,td{padding:11px 8px;text-align:left;vertical-align:top}th{background:#163c53;color:white;position:sticky;top:0}
td{border-bottom:1px solid #dce6eb}td:nth-child(2),td:last-child{font-weight:700}
.open td:last-child,.open td:nth-child(8){background:#fff0e3;color:#87340d}
.closed td:last-child{color:#006451}#open:checked~table .closed{display:none}
@media(max-width:1040px){table,tbody{display:block}thead{position:absolute;left:-10000px}
table{background:none}tr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));background:white;
border:1px solid #dce6eb;border-radius:10px;overflow:hidden;margin-bottom:14px;break-inside:avoid}
td{padding:8px 12px}td:before{display:block;content:attr(data-label);color:#38546a;font-size:12px;font-weight:600}}
@media print{input,label{display:none}header,th{print-color-adjust:exact}main{padding:0}th{position:static}}
"""
