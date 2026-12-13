"""Publish the reviewed evidence for a canyon run using its frozen plan."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
if sys.argv[1:2] == ["--round"]:
    if len(sys.argv) < 3 or not re.fullmatch(r"c[0-9]{5}",sys.argv[2]):
        raise SystemExit("--round requires a canyon evidence directory name, e.g. c01411")
    D = D.parent / sys.argv[2]
    del sys.argv[1:3]
ROOT = D.parents[3]
LOOP = D.parents[1] / 'loop'
REG = LOOP / 'CANDIDATES.json'
REV = D / 'reviews'
PLAN = json.loads((D/"PLAN.json").read_bytes())
CID, PARENT = PLAN["id"], PLAN["parent"]
if D.name[:4] != CID.lower().replace("-", ""):
    raise ValueError("Round directory and candidate identity disagree")

def read(path):
    return json.loads(path.read_bytes())

def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    temp.replace(path)

def rel(path):
    return str(path.relative_to(ROOT))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def cmd(*args):
    return subprocess.run([sys.executable,"-X","utf8","-B",str(LOOP/"loop.py"),str(REG),*map(str,args)],
                          cwd=ROOT,check=True,capture_output=True,text=True,encoding="utf8").stdout

def ticket():
    return next(c for c in read(REG)["candidates"] if c["id"]==CID)

def parsed(role):
    raw=read(REV/(role+".json"))
    text=raw["answer"].strip()
    if text.startswith("```json") and text.endswith("```"):
        text=text[7:-3]
    return raw,json.loads(text)

def publish(out,build,action):
    dash=read(D/"DASHBOARD.json")
    if action not in ("close", "visual", "goal"):
        raise ValueError("Expected close, visual or goal")
    reports=sorted(D.glob("*_owner.result.json"))
    elapsed=sum(read(p)["elapsed_seconds"] for p in reports)
    if elapsed>900 or not reports:
        raise ValueError("Check owner accounting before closing")
    live=ticket()
    if action=="close":
        assert live["state"]=="open" and live["parent"]==PARENT
        summary=read(REV/"numbers.json")
        v=read(out/"VERIFY.json")
        v.update(tokens=summary["tokens"],reviewer_summary=summary["answer"])
        write(REV/"VERIFY.json",v)
        comparison=next(p for p in build.glob("*.png") if p.name==sys.argv[4])
        print(cmd("close",CID,"--seconds",elapsed,"--root",ROOT,"--claims",rel(build/"CLAIMS.json"),"--verify",rel(REV/"VERIFY.json"),"--surface",rel(build/"LATEST-COMPLETE-50m.npz"),"--plate",rel(comparison)))
        for kind,path in [("comparison",comparison)]+[("profile",p) for p in build.glob("*PROFILE*.png")]:
            dash["plates"][kind]=dict(path=path.relative_to(D).as_posix(),sha256=sha(path))
        dash["status"]="Independent checks complete"
        dash["agents"]["verify"]=dict(status="passed" if v["passed"] and v["claims_supported"] else "failed",note=summary["answer"]+" "+v["summary"],tokens=summary["tokens"])
        dash["agents"]["visual"]=dict(status="Reviewing anonymous plates" if ticket()["state"]=="plate" else "Held by numerical verification")
    if action=="visual":
        raw,answers=parsed("eye")
        packets=read(out/"PACKETS.json")["packets"]
        kinds=sorted(p["kind"] for p in packets)
        if kinds not in (["main"],["damaged","identical","main"]):
            raise ValueError("Expected one main sheet and an optional pair of blind controls")
        controls={}
        for packet in packets:
            img=out/packet["sheet"];key=out/packet["key"]
            kind=packet["kind"];roles=packet["order"];letters=dict(zip("ABC",roles))
            assert sha(img)==packet["sha256"]
            answer=answers[img.stem];ranking=answer["ranking"];obs=answer["observation"]
            if ranking is not None:
                # The reviewer bracketed panel identifiers in both ranks and prose.
                ranking = [[label[1] if label in ("[A]", "[B]", "[C]") else label
                            for label in tier] for tier in ranking]
                answer = dict(answer, ranking=ranking)
            if ranking is not None and (any(not tier for tier in ranking) or sorted(sum(ranking,[]))!=list("ABC")):
                raise ValueError("Invalid visual ranking")
            if kind=="main":
                main=(img,key,answer)
                decision="Main comparison"
            else:
                if kind=="identical":
                    ok=ranking is None or len(ranking)==1
                else:
                    ok=ranking is not None and len(ranking)==2 and len(ranking[0])==2 and [letters[s] for s in ranking[-1]]==["damaged"]
                controls[kind]=ok
                decision="Control passed" if ok else "Control failed"
            dash["plates"][kind]=dict(path=img.relative_to(D).as_posix(),sha256=packet["sha256"],mapping=", ".join(f"{a} = {b}" for a,b in letters.items()),decision=decision+" · "+json.dumps(ranking),note=obs)
        if controls and set(controls) != {"identical","damaged"}:
            raise ValueError("Both blind controls must be present when tested")
        if controls and not any(r.get("candidate")==CID for r in read(REG).get("controls",[])):
            print(cmd("control","pass" if all(controls.values()) else "fail",str(controls),"--id",CID))
        img,key,answer=main
        write(REV/"ranking.json",answer)
        if all(controls.values()) and live["state"]=="plate":
            if not live.get("visual"):
                print(cmd("visual",CID,"--blind-key",key,"--sheet",img,"--ranking",REV/"ranking.json","--tokens",raw["tokens"]))
            (REV/"goal-card.txt").write_text(cmd("goal-card",CID,"--root",ROOT),encoding="utf8")
            dash["agents"]["goal"]=dict(status="Reviewing verified evidence")
        else:
            dash["agents"]["goal"]=dict(status="Held by controller",note="See verification and blind controls.")
        dash["agents"]["visual"]=dict(status="complete",note=ticket().get("visual",{}).get("note",answer["observation"]),tokens=raw["tokens"])
        dash["status"]="Blind visual review complete"
    if action=="goal":
        raw,answer=parsed("goal");write(REV/"goal-response.json",answer)
        extra = ["--best", sys.argv[4]] if len(sys.argv) > 4 else []
        print(cmd("goal",CID,"--reply",REV/"goal-response.json","--root",ROOT,"--tokens",raw["tokens"],*extra))
        goal=ticket()["goal"];dash["agents"]["goal"]=dict(status=goal["disposition"],note=goal["note"],tokens=raw["tokens"])
        dash["status"]="Reviewed · "+goal["disposition"]
    dash["note"]=f"{PARENT} and {CID} at {PLAN['age']:,} years. {elapsed:.2f} of 900 owner seconds used."
    write(D/"DASHBOARD.json",dash)

if __name__=="__main__":
    publish(D/sys.argv[1]/"out",D/sys.argv[2]/"out",sys.argv[3])

