"""Local source inventory, immutable standard lookup and recoverable private state."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
import subprocess
import time

from worksheet_io import file_hash, parse_json, read_json, scan_private

HERE = Path(__file__).resolve().parent
VERSION = "verify/2"
PRIVATE = ".local/web-style-system/v2"
SKIP = {".git", ".local", ".agents", ".codex", ".claude", "node_modules", "__pycache__"}
CODE = {".html", ".htm", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".vue", ".svelte",
        ".css", ".scss", ".sass", ".less", ".astro", ".hbs", ".jinja", ".mdx"}
ASSETS={".woff",".woff2",".ttf",".otf",".eot",".ico",".png",".jpg",".jpeg",".webp",".gif",".avif"}
EXT = sorted(CODE | {".json", ".svg"} | ASSETS)
LINK = re.compile(r"""(?:\b(?:src|href)\s*=\s*|@(?:use|forward|import)\s*|\b(?:import|export|from|require|include)\s*\(?\s*)["']([^"']+)["']|url\(\s*['"]?([^'")\s]+)""",re.I)
DYNAMIC = re.compile(r"""\b(?:import|require)\s*\((?!\s*(?:"[^"\r\n]*"|'[^'\r\n]*')\s*[,)])""")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def local(root, value, *, must_exist=False):
    require(isinstance(value,str) and value and not re.search(r"[:\\?#\x00-\x1f]",value)
            and all(part not in {"", ".", "..", ".git"} and not part.startswith(".env")
                    for part in value.split("/")), "Use safe relative project paths.")
    path = root / value
    require(path.resolve(strict=must_exist) == path and path.is_relative_to(root) and not path.is_symlink(),
            "Linked or external project path.")
    return path


def storage(root):
    home = local(root, PRIVATE)
    home.mkdir(mode=0o700,parents=True,exist_ok=True)
    ignore = local(home, ".gitignore")
    if not ignore.exists():
        try:
            with ignore.open("x") as out:
                out.write("*\n")
        except FileExistsError:
            pass
    require(ignore.read_text().strip() == "*", "Protect the local evidence directory from Git.")
    return home


def new_id():
    import uuid
    return uuid.uuid4().hex


def atomic(path, data):
    require(not path.is_symlink() and path.resolve() == path, "Unsafe output path.")
    tmp = path.with_name(".write-"+new_id())
    try:
        with os.fdopen(os.open(tmp, os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def save(path, data):
    atomic(path, json.dumps(dict(data=data,sha256=digest(data)),indent=2).encode())


def read_batch(read, items, parallel):
    if not parallel or len(items)<4:
        yield from map(read,items)
        return
    from threading import Thread
    # Each worker owns disjoint slots. Never publish a partially read batch.
    for start in range(0,len(items),32):
        batch=items[start:start+32]
        # Large Windows file sets benefit from overlapping file validation.
        workers=6 if os.name=="nt" and len(batch)>=12 else min(4,len(batch))
        results=[None]*len(batch)
        def worker(offset):
            for i in range(offset,len(batch),workers):
                try:
                    results[i]=read(batch[i])
                except BaseException as exc:
                    results[i]=exc
                    return
        threads=[]
        try:
            for i in range(workers):
                thread=Thread(target=worker,args=(i,))
                thread.start()
                threads.append(thread)
        finally:
            for thread in threads:
                thread.join()
        for result in results:
            if isinstance(result,BaseException):
                raise result
        yield from results


def state_bytes(path):
    require(path.resolve(strict=True)==path and path.is_file(), "Missing or unsafe state. Run setup again.")
    return path.read_bytes()


def load_snapshot(path, *, expected_digest=None):
    raw = state_bytes(path)
    record = parse_json(raw)
    require(isinstance(record,dict) and record.get("sha256")==digest(record.get("data")),
            "State integrity failure. Recover from the journal or rerun setup.")
    if expected_digest is not None:
        require(record["sha256"]==expected_digest, "State does not match the journal.")
    return record["data"], raw


def load(path, *, expected_digest=None):
    return load_snapshot(path, expected_digest=expected_digest)[0]


@contextmanager
def lock(home,name="writer.lock",*,wait=0):
    # OS locks release automatically after an interrupted process. Never steal a live writer's lock.
    path = local(home,name)
    with path.open("a+b") as handle:
        deadline=time.monotonic()+wait
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
                else:
                    import fcntl
                    fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
                break
            except OSError as exc:
                if time.monotonic()>=deadline:
                    raise ValueError("Another verification writer is active. Retry after it finishes.") from exc
                time.sleep(.025)
        yield


def read_plan(root, name):
    plan = read_json(local(root,name))
    scan_private(plan)
    require(isinstance(plan,dict) and plan.get("schema")=="verify-plan/2", "Expected verify-plan/2.")
    sources = plan.get("source")
    require(isinstance(sources,list) and sources and all(local(root,x).is_dir() and
            x.split("/")[0] not in SKIP for x in sources), "Choose existing application source folders.")
    if "styleAuthority" in plan:
        options=plan["styleAuthority"]
        require(isinstance(options,dict) and set(options)<={"entry","sanitizedStatic"}
                and type(options.get("sanitizedStatic",False)) is bool,
                "Select one style entry point and an optional static review mode.")
        if "entry" in options:
            entry=options["entry"]
            require(isinstance(entry,str) and entry.endswith(".css") and
                    any(entry.startswith(source+"/") for source in sources),
                    "Choose a CSS entry in the source inventory.")
            local(root,entry)
    std = plan.get("standard",{})
    require(std.get("kind") in ("standalone","checkpoint","approval"),"Identify the standard type.")
    local(root,std.get("file"))
    require(isinstance(plan.get("pages"),list) and plan["pages"],"Specify page conditions.")
    ids = set()
    for p in plan["pages"]:
        key = p.get("id")
        require(isinstance(key,str) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}",key)
                and key not in ids,"Use distinct safe page condition IDs.")
        ids.add(key)
        require(isinstance(p.get("route"),str) and re.fullmatch(r"/[A-Za-z0-9/_\-.]*",p["route"])
                and ".." not in p["route"] and "//" not in p["route"],"Expected plain local route.")
        for file in [p["file"],*p.get("dependencies",[])]:
            local(root,file)
            require(any(file.startswith(s+"/") for s in sources),"Page dependency outside source scope.")
        require(isinstance(p["rules"],list) and all(isinstance(k,str) and k for k in p["rules"])
                and len(p["rules"])==len(set(p["rules"])),"Invalid rule selection.")
        ctx = context(plan,p)
        require(all(isinstance(ctx.get(k),str) and ctx[k] for k in
                    ("role","state","theme","fixture","engine")),"Missing capture condition.")
        require(all(type(ctx["viewport"].get(k)) is int and 1 <= ctx["viewport"][k] <= 8192
                    for k in ("width","height")) and all(type(ctx["scroll"].get(k)) is int
                    and ctx["scroll"][k]>=0 for k in ("x","y")) and all(isinstance(ctx.get(k),(float,int))
                    and 0 < ctx[k] <= 8 for k in ("zoom","scale")),"Invalid viewport, scale or scroll.")
    if "platforms" in plan:
        from platform_mapping import validate
        mapping = validate(plan["platforms"])
        require((mapping["scope"] == "Fictional") == bool(plan.get("fictional")), "Wrong platform scope.")
        for task in mapping["tasks"]:
            web = task["targets"].get("web", {})
            if web.get("availability") == "supported":
                require(web.get("files") and web.get("sourceHash"), "Pin the affected web inputs.")
                for name in web["files"]:
                    local(root, name)
                    require(any(name.startswith(s+"/") for s in sources), "Web input outside source scope.")
    return plan


def context(plan,page):
    return {**plan.get("context",{}),**page.get("context",{}),"page":page["route"]}


def correction_tokens(rule, measured):
    """Keep the original decision intact. Reuse only direct, approved variable bindings."""
    tokens = dict(rule.get("correctionTokens", {}))
    if measured:
        from worksheet_rules import VAR
        for prop, value in rule.get("styles", {}).items():
            if match := VAR.fullmatch(value):
                tokens.setdefault(prop, match[1])
    return tokens


def standard(root,plan):
    """Resolve existing guided records through their validator. Never upgrade or edit them."""
    ref=plan["standard"]
    path=local(root,ref["file"])
    if ref["kind"]=="standalone":
        model=read_json(path)
        require(model.get("kind")=="standalone" and bool(model.get("fixture"))==bool(plan.get("fictional")),
                "Incompatible standalone approval.")
        if not plan.get("fictional") or ref.get("sha256"):
            require(ref.get("sha256")==file_hash(path),"Check the immutable approval digest.")
    else:
        from guided_packages import approved_style
        approval=read_json(path)
        if ref["kind"]=="checkpoint":
            from guided import load as checkpoint, project
            state=checkpoint(path)
            require(not state["stopped"] and project(state,path)==root,"Wrong or paused checkpoint.")
            approval=state["approvals"].get("1")
        require(approval,"No applicable Phase 1 approval.")
        style,images=approved_style(root,approval)
        model=dict(style=style,references=images)
        if "standardsSha256" in approval:
            # A detached design approval remains useful for verification only.
            model["measuredStandard"] = dict(sha256=approval["standardsSha256"],
                                            checkpoint=ref["file"] if ref["kind"] == "checkpoint" else None)
        if "objectWorksheet" in approval["bundle"]["artifacts"]:
            from guided_packages import object_sheet
            from object_review import plan as object_plan
            sheet = object_sheet(root, approval["bundle"])
            if any(c["enumerated"] for c in sheet["conditions"]) or "discovery" in approval["bundle"]["artifacts"]:
                model["objectWorksheet"] = object_plan(sheet, approval, style)
    scan_private(model)
    style=model["style"]
    require(style["status"]=="approved" and style["version"] and
            all(style["approval"].get(k) for k in ("by","at","scope")), "Missing owner approval.")
    require(file_hash(local(root,style["path"]))==style["cssSha256"],"Approved CSS digest changed.")
    require(len({r["id"] for r in style["rules"]})==len(style["rules"]), "Duplicate approved rule ID.")
    extended={r['id'] for r in style['rules'] if
              {'visual','accessibility','actionGroup','listControls'}.intersection(r.get('rule',{}))}
    # Reuse hashes only within this validation. Compare every recorded digest separately.
    hashes={}
    def reference_hash(name):
        image=local(root,name)
        if name not in hashes:
            hashes[name]=file_hash(image)
        return hashes[name]
    for rule_id,items in model["references"].items():
        for item in items:
            img=item["image"]
            for offset,extra in item.get("scrollImages",{}).items():
                require(re.fullmatch(r"[0-9]+",offset),"Invalid scroll offset.")
                try:
                    actual=reference_hash(extra["path"])
                except (OSError,ValueError):
                    actual=None
                if actual!=extra["sha256"]:
                    # Invalidate reuse while retaining other, intact comparisons.
                    extra["unavailable"]=True
            if rule_id in extended:
                # A missing picture invalidates reuse. Independent measurements still apply.
                try:
                    actual=reference_hash(img["path"])
                except (ValueError,OSError):
                    actual=None
                if actual!=img["sha256"]:
                    item["unavailable"]=True
            else:
                require(reference_hash(img["path"])==img["sha256"],"Reference digest changed.")
    return model


def branch(root):
    if not (root/".git").exists():
        return "folder"
    def git(*args):
        return subprocess.run(["git","-C",str(root),*args],capture_output=True,text=True,
                              timeout=5,check=False).stdout.strip()
    return git("symbolic-ref","--short","-q","HEAD") or git("rev-parse","--verify","HEAD") or "unknown"


def dependency(name,raw,files,sources,*,gaps=None,stylesheet=False):
    raw=re.split("[?#]",raw)[0]
    if not raw or raw.startswith(("data:","http:","https:","//")):
        return None
    candidates = [posixpath.normpath(posixpath.join(posixpath.dirname(name),raw))]
    if raw.startswith("/"):
        candidates=[posixpath.join(s,posixpath.normpath(raw).lstrip("/")) for s in sources]
    if stylesheet and name.endswith((".scss",".sass")):
        for item in tuple(candidates):
            folder,base=posixpath.split(item)
            if not base.startswith("_"):
                candidates.append(posixpath.join(folder,"_"+base))
    matches={}
    for item in candidates:
        if item in files:
            matches[item]=None
            continue
        for ext in EXT:
            for suffix in (ext,"/index"+ext):
                if item+suffix in files:
                    matches[item+suffix]=None
    if gaps is not None and len(matches)>1:
        gaps.add(name)
        return None
    return next(iter(matches),None)


def source_links(raw):
    """Keep first occurrence order and retain unresolved dynamic calls as coverage gaps."""
    src=raw.decode("utf-8",errors="replace").replace("\r\n","\n").replace("\r","\n")
    links={}
    for match in LINK.finditer(src):
        path=match[1] or match[2]
        if not path.startswith(("http:","https:","data:")):
            links[re.split("[?#]",path,1)[0],match[0].startswith("@")]=None
    return tuple(links),bool(DYNAMIC.search(src))


def snapshot(root,plan):
    """Hash actual working bytes including untracked inputs. Do not read credentials or generated evidence."""
    files,edges,gaps={}, {},set()
    references,parsed={},{}
    def inspect_file(path):
        name=path.relative_to(root).as_posix()
        if name in files:  # Overlapping source folders describe the same input.
            return
        if path.suffix.lower() not in CODE:
            files[name]=file_hash(path)
            return
        # Bind dependencies to exactly the bytes hashed, even during an edit.
        raw=path.read_bytes()
        fingerprint=files[name]=hashlib.sha256(raw).hexdigest()
        # Identical bytes have the same literal links. Resolve them relative to each source.
        if fingerprint not in parsed:
            parsed[fingerprint]=source_links(raw)
        references[name],dynamic=parsed[fingerprint]
        if dynamic:
            gaps.add(name)

    def scan(directory):
        for path in sorted(directory.iterdir()):
            if path.name in SKIP or path.name.startswith(".env") or path.suffix.lower() in {".pem",".key",".log"}:
                continue
            info=path.lstat()
            mode=info.st_mode
            require(not stat.S_ISLNK(mode),"Linked source. Declare the real folder explicitly.")
            if getattr(info,"st_file_attributes",0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                require(path.resolve(strict=True)==path,"Linked source. Declare the real folder explicitly.")
                mode=path.stat().st_mode
            if stat.S_ISDIR(mode):
                # A Windows junction can redirect the scan without being a symlink.
                require(path.resolve(strict=True)==path,"Linked source. Declare the real folder explicitly.")
                scan(path)
            elif stat.S_ISREG(mode):
                inspect_file(path)
    for source in plan["source"]:
        scan(local(root,source))
    parsed.clear()
    for name in files:
        edges[name]=[]
        for raw,sheet in references.pop(name,()):
            target=dependency(name,raw,files,plan["source"],gaps=gaps,stylesheet=sheet)
            if target and (not sheet or target.lower().endswith((".css",".scss",".sass",".less"))):
                edges[name].append(target)
            elif sheet or raw.startswith(("./","../")) or (PurePosixPath(raw).suffix.lower() in EXT and not raw.endswith(".html")):
                gaps.add(name)
    pages,trees={},{}
    for p in plan["pages"]:
        roots=(p["file"],*p.get("dependencies",[]))
        if roots in trees:
            pages[p["id"]]={name:chain.copy() for name,chain in trees[roots].items()}
            continue
        # Discover each input once, keeping the first shortest chain even with cycles.
        paths={name:[name] for name in roots}
        queue=list(paths)
        for name in queue:
            if name not in files:
                gaps.add(name)
            for child in edges.get(name,()):
                if child not in paths:
                    paths[child]=paths[name]+[child]
                    queue.append(child)
        pages[p["id"]]=trees[roots]=paths
    registered={p["file"] for p in plan["pages"]}
    for name in files:
        if name.endswith((".html",".htm")) and name not in registered:
            gaps.add(name)
    index={}
    if (root/".git").exists():
        entries=subprocess.run(["git","-C",str(root),"ls-files","-s","-z","--",*plan["source"]],
                               capture_output=True,timeout=10,check=True).stdout
        for entry in entries.split(b"\0"):
            if entry:
                meta, item=entry.decode().split("\t",1)
                if item in files:
                    index[item]=meta
    different=[]
    staged=set()
    if (root/".git").exists():
        modified=subprocess.run(["git","-C",str(root),"diff","--cached","--no-ext-diff","--no-textconv",
                                 "--no-renames","--name-only","-z","--",*plan["source"]],
                                capture_output=True,timeout=10,check=True).stdout
        staged=set(modified.decode().split("\0"))-{""}
        different.extend(sorted((staged-set(index))&files.keys()))
    for name,meta in index.items():
        if name not in staged:
            continue
        _,expected,stage=meta.split()
        path=local(root,name)
        value=hashlib.new("sha1" if len(expected)==40 else "sha256")
        value.update(("blob "+str(path.stat().st_size)+"\0").encode())
        with path.open("rb") as fp:
            for block in iter(lambda:fp.read(65536), b""):
                value.update(block)
        if value.hexdigest()!=expected or stage!="0":
            different.append(name)
    return dict(files=files,index=index,differentIndex=different,pages=pages,gaps=sorted(gaps),branch=branch(root),root=digest(str(root)),
                plan=digest(plan),version=VERSION)


def impact(old,new):
    delta={p:("added" if p not in old["files"] else "deleted" if p not in new["files"] else "edited")
           for p in sorted(set(old["files"])|set(new["files"])) if old["files"].get(p)!=new["files"].get(p)}
    staged=sorted(p for p in set(old["index"])|set(new["index"]) if old["index"].get(p)!=new["index"].get(p))
    for file in staged:
        delta.setdefault(file,"index changed")
    invalidate=any(old.get(k)!=new.get(k) for k in ("branch","root","plan","version","standard","engine","governance","preferences","preferenceHead","authority"))
    gaps=set(new["gaps"])
    affected={}
    mapped=set()
    for key,paths in new["pages"].items():
        prior=old["pages"].get(key,{})
        chains=[paths[file] if file in paths else prior[file] for file in delta if file in paths or file in prior]
        mapped.update(c[-1] for c in chains)
        if chains or invalidate:
            affected[key]=chains
    gaps.update(set(delta)-mapped)
    if gaps:
        for key in new["pages"]:
            affected.setdefault(key,[])
    return dict(changes=delta,indexChanges=staged,affected=affected,excluded=sorted(set(new["pages"])-set(affected)),
                gaps=sorted(gaps),invalidate=invalidate)


def endpoint(value):
    from urllib.parse import urlsplit
    require(isinstance(value,str) and re.fullmatch(r"http://(?:127\.0\.0\.1|localhost):[1-9]\d{0,4}",value)
            and urlsplit(value).port, "Specify a dedicated loopback HTTP port.")
    return value


def chromium_binary():
    # Only the operator's environment may select an executable. Never use the page plan.
    return os.environ.get("WSS_CHROMIUM_BINARY")


def overlapping_ids(pages):
    prefixes=sorted(p['id'].lower()+'-' for p in pages)
    return any(b.startswith(a) for a,b in zip(prefixes,prefixes[1:]))


def session_limit(plan,settings):
    limit=os.environ.get('WSS_CHROMIUM_SESSIONS')
    if limit not in ('2','3') or not chromium_binary() or not settings.get('driver'):
        return 1
    if any(context(plan,p)['engine']!='chrome' for p in plan['pages']):
        return 1
    # A page owns files starting with its ID and a dash. Never overlap writes
    # to potentially shared filenames, including on case-insensitive volumes.
    if overlapping_ids(plan['pages']):
        return 1
    return int(limit)


def comparable(ref,ctx):
    actual=ref.get("context",{})
    bounds=actual.get("imageCssBounds")
    if bounds and bounds!={"x":0,"y":0,**ctx["viewport"]}:
        return False
    return all(actual.get(k)==ctx[k] for k in ("page","role","state","theme","fixture","viewport","scroll","engine")
               ) and all(actual.get(k,1)==ctx[k] for k in ("scale","zoom"))


def corrections_configured(home):
    return any((home/name).exists() for name in ('policy.v6.json','corrections.v6.json','corrections-head.v6.json'))
