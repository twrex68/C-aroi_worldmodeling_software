"""Enumerate bidirectional native receiver edges on the six actual shared faces."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def extract(root):
    here=Path(__file__).resolve().parent
    source=here/"bind_r1/out/BINDING.json"
    b=json.loads(source.read_text(encoding="utf-8"))
    rf=root/"v3_new_world/modeling/intermediates/rf1"
    routing=rf/"l8_routing_20260924_v16_p2d_lp/lp_l8.npz"
    expected="6350492c902245bd2c2a49e3b1d1759dbbc209d6f1a7c082e1cd9fe2553e3db2"
    assert sha(routing)==expected
    with np.load(routing,allow_pickle=False) as f:
        rec,kinds,res=f["rcv"].ravel(),f["dest_kind"],f["reservoir"]
    h,w=kinds.shape
    assert rec.size==h*w
    with np.load(root/b["sources"]["blocks"]["path"],allow_pickle=False) as f:
        blocks=f["instance"]
    with np.load(root/b["sources"]["partition"]["path"],allow_pickle=False) as f:
        cls=f["cls"]
    def owner(p):
        y,x=divmod(p,w)
        return int(blocks[y//96,x//96])
    ports=[]
    routes={}
    for face in b["faces"]:
        y,x,v,u=face["face"]
        oy,ox=v-y,u-x
        for k in range(96):
            py=y*96+(95 if oy else k)
            px=x*96+(95 if ox else k)
            for sy,sx,ey,ex in [(py,px,v,u),(py+oy,px+ox,y,x)]:
                p=sy*w+sx
                q=int(rec[p])
                if q<0: continue
                yy,xx=divmod(q,w)
                if (yy//96,xx//96)!=(ey,ex): continue
                route=[p]
                seen={p}
                while (nxt:=int(rec[route[-1]]))>=0:
                    if nxt>=rec.size or nxt in seen:
                        raise ValueError("Invalid native receiver chain")
                    seen.add(nxt)
                    route.append(nxt)
                end=route[-1]
                ty,tx=divmod(end,w)
                code=int(kinds[sy,sx])
                kind={1:"sea",2:"endorheic",3:"aquifer"}[code]
                assert (nxt==-1)==(code==1)
                outlet=f"LP:L8:{kind}:{ty}:{tx}"
                id_=f"LP:L8:{p}>{q}"
                ports.append(dict(id=id_,face=face["face"],ridge_face=face["ridge_face"],from_instance=owner(p),
                    to_instance=owner(q),donor_yx=[sy,sx],receiver_yx=[yy,xx],terminal_yx=[ty,tx],
                    local_d8=max(abs(yy-sy),abs(xx-sx))==1,classes=[int(cls[sy,sx]),int(cls[yy,xx])],
                    terminal_kind=kind,terminal_id=outlet,terminal_reservoir=int(res[ty,tx]),steps=len(route)-1,
                    route_sha256=hashlib.sha256(np.asarray(route,dtype="<i8").tobytes()).hexdigest()))
                routes[id_]=route
    ports.sort(key=lambda p:p["id"])
    options=[p for p in ports if p["from_instance"]==8 and not p["ridge_face"] and p["local_d8"] and set(p["classes"])<={6,8,12}]
    assert options, "No numerical west-front transfer for the manufactured control"
    # Prefer distinct native terminal IDs. Select at most two well-separated
    # stations on this one face, using source pixels only.
    first=min(options,key=lambda p: (abs(p["donor_yx"][0]%96-24),p["id"]))
    others=[p for p in options if abs(first["donor_yx"][0]-p["donor_yx"][0])>=12]
    selected=[first]
    if others:
        selected.append(min(others,key=lambda p:(p["terminal_id"]==first["terminal_id"],abs(p["donor_yx"][0]%96-72),p["id"])))
    return dict(binding_sha256=sha(source),routing_path=routing.relative_to(root).as_posix(),routing_sha256=expected,
        native_shape=[h,w],scope="Numerical pass-2d receiver transfers across shared faces. Nonlocal reservoir jumps flagged separately.",
        ports=ports,selected=[dict(p,path_flat=routes[p["id"]]) for p in sorted(selected,key=lambda p:p["donor_yx"])],
        phase4_shared_authored_ports=b["phase4_ports_on_contact"],phase4_shared_courses=b["registered_contact_crossings"])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("root","work","out"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:
        report=extract(a.root)
        (a.out/"PORTS.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf-8")
        raise
