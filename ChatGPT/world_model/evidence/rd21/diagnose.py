"""Attribute station 5064's width bound to separately identified constraint rows."""
import argparse
from pathlib import Path
import math
import traceback

import numpy as np
from scipy.optimize import linprog

from cearoi_metric_v1 import gc_km
from world_model.evidence.br21.fixture import retained_record, section_coordinates
from world_model.evidence.sb21.fixture import constraints, drainage_context, Limits, OFFSETS
from world_model.evidence.sq21.axis import load_join, saved
from world_model.evidence.sq21.correct import write
from world_model.evidence.tv21.find import position
from world_model.evidence.tv21.verify import section_values

D = Path(__file__).resolve().parent


def tagged(reader, terrain, graph, labels, paths, yy, xx):
    y0,y1,x0,x1 = int(yy.min())-2,int(yy.max())+3,int(xx.min())-2,int(xx.max())+3
    nodes = reader.chart_indices((y0,y1,x0,x1))
    index = np.full(nodes.shape,-1,dtype=int)
    index[yy-y0,xx-x0] = np.arange(yy.size)
    heights = terrain[y0:y1,x0:x1]
    rows,cols = np.ogrid[y0:y1,x0:x1]
    lat,lon = position(reader,rows,cols)
    distance = {off:1000.*gc_km(lat,lon,*position(reader,rows+off[0],cols+off[1])) for off in OFFSETS}
    limit = Limits(index)
    tags,locations = [],[]
    def add(kind,points,coefs,rhs,protect):
        n = len(limit.bounds)
        limit.add(points,coefs,rhs,protect)
        if len(limit.bounds)>n:
            tags.append(kind)
            locations.append([[y+y0,x+x0] for y,x in points])
    for y in range(1,nodes.shape[0]-1):
        for x in range(1,nodes.shape[1]-1):
            p=y,x
            node=int(nodes[p])
            target=int(graph[node])
            if node==target:
                if index[p]>=0:
                    limit.tied.add(index[p])
                continue
            ty,tx=divmod(target,reader.context_w)
            r=ty-reader.cy-y0,tx-reader.cx-x0
            dr=distance[(r[0]-y,r[1]-x)][p]
            drop=float(heights[p]-heights[r])
            named=node in paths
            add("named_descent" if named else "ordinary_descent",[r,p],[1.,-1.],drop,True)
            for dy,dx in OFFSETS:
                q=y+dy,x+dx
                dq=distance[(dy,dx)][p]
                if index[p]>=0 or index[q]>=0:
                    add("angle",[p,q],[1.,-1.],float(dq*np.tan(np.radians(30.))-(heights[p]-heights[q])-1.e-5),False)
                if q==r or (not named and labels[target]==labels[nodes[q]]):
                    continue
                ratio=dr/dq
                add("named_choice" if named else "divide_choice",[p,r,q],[ratio-1.,1.,-ratio],
                    float(drop-ratio*(heights[p]-heights[q])),True)
    return limit,np.asarray(tags),locations


def width_bound(caps,depth):
    half = caps[0]+depth/2
    sides = []
    for sign in (-1,1):
        prev=caps[0]
        for length in range(50,201,50):
            cur=caps[sign*length]
            if cur>=half:
                sides.append(length-50+50*(half-prev)/(cur-prev))
                break
            prev=cur
        else:
            sides.append(200.)
    return dict(min_side_m=sides,width_lower_m=sum(sides))


def run(root,out):
    spec=retained_record(root,"tv21","fixtures_r1/out/FIXTURES.json")
    historical=retained_record(root,"br21","check_r2/out/BOUND.json")
    reader,terrain,proof=load_join(root)
    station=spec["selected"]
    graph,labels,paths=drainage_context(reader,terrain,proof,station)
    categories=["angle","named_descent","named_choice","ordinary_descent","divide_choice"]
    configs=dict(all=categories,mandatory_path_and_cap=categories[:3],cap_only=["angle"],
                 omit_ordinary_descent=[s for s in categories if s!="ordinary_descent"],
                 omit_divide_choice=categories[:-1])
    reports=[]
    for case in spec["cases"]:
        y0,y1,x0,x1=bounds=case["bounds"]
        a=section_coordinates(reader,station,bounds)
        with np.load(saved.pinned(D.parent/"tv21/fixtures_r1/out"/case["input_file"],case["input_sha256"])) as inp:
            z=inp["baseline"]
            room=np.maximum(0.,inp["parent"]+110.-z)
            active=(a[0]<2300.) & (a[1]<500.) & ~inp["fixed"] & (room>0.)
            sy,sx=station["station_chart_yx"]
            active[sy-y0,sx-x0]=False
            y,x=np.nonzero(active)
            upper=room[y,x]
            limit,tags,where=tagged(reader,terrain,graph,labels,paths,y+y0,x+x0)
            actual=constraints(reader,terrain,graph,labels,paths,y+y0,x+x0)
            A=limit.matrix(y.size)
            rhs=np.array(limit.bounds)
            assert (A!=actual.matrix(y.size)).nnz==0 and np.array_equal(rhs,actual.bounds)
            assert not limit.tied
            vmap=np.full(z.shape,-1,dtype=int)
            vmap[y,x]=np.arange(y.size)
            points=np.array(station["profile_chart_yx"])
            original,stencils=section_values(z,reader,points,bounds)
            outputs={}
            for key,kinds in configs.items():
                mask=np.isin(tags,kinds)
                matrix=A[mask]
                b=rhs[mask]
                caps={0:original[40]}
                duals={}
                for off in (-200,-150,-100,-50,50,100,150,200):
                    i=40+off//50
                    row,col=points[i]
                    c=np.zeros(y.size)
                    for py,px in stencils[i]:
                        j=vmap[py-y0,px-x0]
                        if j>=0:
                            c[j]=(1-abs(py-row))*(1-abs(px-col))
                    opt=linprog(-c,A_ub=matrix,b_ub=b,bounds=np.column_stack((np.zeros(y.size),upper)),method="highs-ds")
                    assert opt.success,opt.message
                    d=np.maximum(-opt.ineqlin.marginals,0.)
                    residual=np.maximum(c-matrix.T@d,0.)
                    caps[off]=original[i]+math.fsum(d*b)+math.fsum(residual*upper)+1.e-5
                    assert 0<=caps[off]-(original[i]-opt.fun)<2.e-5
                    if off in (-50,50,100) and key in ("all","mandatory_path_and_cap"):
                        duals[str(off)]=[dict(kind=tags[k],weight=float(v),points=where[k])
                            for k,v in zip(np.flatnonzero(mask),d) if v>1.e-8]
                outputs[key]=dict(width_at_minimum=width_bound(caps,65.2),sample_upper_m=caps,
                                  key_dual_rows=duals,row_count=int(mask.sum()))
            assert abs(historical["width_bounds"][0]["width_lower_m"]-outputs["all"]["width_at_minimum"]["width_lower_m"])<1.e-7
            detail=[]
            for py in range(sy-5,sy+6):
                line=[]
                for px in range(sx-2,sx+3):
                    node=(py+reader.cy)*reader.context_w+px+reader.cx
                    ty,tx=divmod(int(graph[node]),reader.context_w)
                    line.append(dict(yx=[py,px],receiver=[ty-reader.cy,tx-reader.cx],flags=int(labels[node]%4),
                              on_required_path=node in paths,z=float(terrain[py,px]),editable=bool(active[py-y0,px-x0])))
                detail.append(line)
            reports.append(dict(name=case["name"],cases=outputs,station_neighborhood=detail))
    for mode in configs:
        assert reports[0]["cases"][mode]==reports[1]["cases"][mode]
    write(out/"DIAGNOSIS.json",dict(reports=reports,both_fixtures_identical=True,terrain_generated=False))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        run(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
