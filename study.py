"""Read the study checkpoint locally or from a pinned GitHub revision."""
import argparse,base64,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(path):
    return (ROOT/path).read_text(encoding="utf-8")
def get(api):
    cmd=["gh","api",api]
    return json.loads(subprocess.check_output(cmd))
def remote(repo,ref):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo):
        raise ValueError("Expected OWNER/REPO")
    from urllib.parse import quote
    if not ref:
        ref=get("repos/"+repo)["default_branch"]
    sha=get(f"repos/{repo}/commits/{quote(ref,safe='')}")["sha"]
    def fetch(path):
        data=get(f"repos/{repo}/contents/{quote(path)}?ref={sha}")
        return base64.b64decode(data["content"]).decode("utf-8")
    return sha,fetch
def load(fetch):
    data=json.loads(fetch("progress.json"))
    lesson=next(x for x in data["lessons"] if x["id"]==data["current"])
    return data,lesson
def render(s,l):
    return f"""# 继续学习 · 第 {l['id']} 课　{l['title']}

归档更新 {s['snapshot_date']}　｜　已讨论 {sum(x['status']=='discussed' for x in s['lessons'])} 个单元（含第0课）　｜　待答 {len(s['pending'])} 项

**{s['next_action']}**

[进入课堂讨论]({s['discussion']}) · [回看本课]({l['path']}) · [回到首页](README.md)

待答编号　{'、'.join(s['pending']) or '无'}

后续建议　{s['proposed_next']}

[学习者观点变化](REFLECTIONS.md) · [测评与报告](assessment/report.md) · [更新方法](GUIDE.md)
"""
def check(s,l):
    def require(ok,msg):
        if not ok:raise ValueError(msg)
    require(read("CURRENT.md")==render(s,l),"Rebuild CURRENT.md")
    require(len({x["id"] for x in s["lessons"]})==len(s["lessons"]),"Duplicate lesson")
    for x in s["lessons"]:require(x["title"] in read(x["path"]),x["path"])
    qs=[]
    for p in sorted((ROOT/"assessment").glob("round-*.md")):
        parts=re.split(r"(?m)^## Q(\d+)\s*$",read(p))[1:]
        for n,body in zip(parts[::2],parts[1::2]):
            require("> " in body and "**复盘**" in body,n)
            qs.append(int(n))
    require(qs==list(range(1,61)) and s["baseline"]["answered_ids"]==len(qs),"Question coverage")
    for i in s["pending"]:require("## "+i+"　" in read(s["discussion"]),i)
    for p in ROOT.rglob("*.md"):
        for dest in re.findall(r'\]\(([^)]+)\)',read(p)):
            if "://" in dest:continue
            name,_,anchor=dest.partition("#")
            t=p.parent/name if name else p
            require(t.is_file(),str(t))
            if anchor:require("## "+anchor in read(t).lower(),dest)
    print("OK: 60 answers, local links, lessons, pending IDs and CURRENT.md")
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("action",choices=["read","build","check"],nargs="?",default="read")
    ap.add_argument("--repo")
    ap.add_argument("--ref")
    a=ap.parse_args()
    if (a.repo and a.action!="read") or (a.ref and not a.repo):ap.error("Use read --repo OWNER/REPO [--ref BRANCH]")
    version,fetch=remote(a.repo,a.ref) if a.repo else ("local",read)
    s,l=load(fetch)
    if a.action=="build":(ROOT/"CURRENT.md").write_text(render(s,l),encoding="utf-8")
    elif a.action=="check":check(s,l)
    else:
        print(version,render(s,l),fetch(l["path"]),fetch(s["discussion"]),sep="\n\n")
