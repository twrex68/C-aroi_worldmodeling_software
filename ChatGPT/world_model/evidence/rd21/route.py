"""Fit half-depth crossings in a bounded patch with alternative same-basin descents."""
import argparse
from pathlib import Path
import traceback

import numpy as np
from scipy import sparse
from scipy.optimize import Bounds, LinearConstraint, milp
import clarabel

from cearoi_metric_v1 import gc_km
from world_model.evidence.br21.fixture import retained_record, section_coordinates, bank_weight
from world_model.evidence.sb21.fixture import drainage_context, OFFSETS
from world_model.evidence.sq21.axis import load_join, saved
from world_model.evidence.sq21.correct import write
from world_model.evidence.tv21.find import position
from world_model.evidence.tv21.verify import section_values
from world_model.evidence.rd21.shoulders import at_depth

D=Path(__file__).resolve().parent


class Choices:
    """Box-bounded height changes and one-of-many admissible hydraulic witnesses."""
    def __init__(self,lo,hi):
        self.lo=list(lo)
        self.hi=list(hi)
        self.n=len(lo)
        self.rows=[]
        self.rhs=[]
        self.groups=[]

    def binary(self):
        k=len(self.lo)
        self.lo.append(0.)
        self.hi.append(1.)
        return k

    def interval(self,row):
        low=sum(v*(self.lo[k] if v>=0 else self.hi[k]) for k,v in row.items())
        high=sum(v*(self.hi[k] if v>=0 else self.lo[k]) for k,v in row.items())
        return low,high

    def add(self,row,rhs):
        self.rows.append(row)
        self.rhs.append(float(rhs))

    def either(self,name,alternatives):
        choices=[]
        for witness,inequalities in alternatives:
            reduced=[]
            for row,b in inequalities:
                low,high=self.interval(row)
                if low>b+1.e-9:
                    break
                if high>b:
                    reduced.append((row,b,high-b+1.e-7))
            else:
                if not reduced:
                    return
                choices.append((witness,reduced))
        if not choices:
            raise ValueError(f"No individually feasible option for {name}")
        if len(choices)==1:
            for row,b,_ in choices[0][1]:
                self.add(row,b)
            return
        ids=[]
        for witness,inequalities in choices:
            j=self.binary()
            ids.append(j)
            for row,b,big in inequalities:
                self.add({**row,j:big},b+big)
        self.add({j:-1. for j in ids},-1.)
        self.add({j:1. for j in ids},1.)
        self.groups.append((name,ids,[w for w,_ in choices]))

    def solve(self,slack=None):
        rows,cols,data=[],[],[]
        for i,row in enumerate(self.rows):
            for k,v in row.items():
                rows.append(i)
                cols.append(k)
                data.append(v)
        count=len(self.lo)
        A=sparse.coo_matrix((data,(rows,cols)),shape=(len(self.rows),count)).tocsc()
        b=np.array(self.rhs)
        objective=np.zeros(count)
        if slack is not None:
            objective[slack]=1.
        result=milp(objective,integrality=np.r_[np.zeros(self.n),np.ones(count-self.n)],
            bounds=Bounds(self.lo,self.hi),constraints=LinearConstraint(A,-np.inf,b),
            options=dict(time_limit=65.,node_limit=20000,mip_rel_gap=0.))
        report=dict(status=int(result.status),message=result.message,continuous=self.n,binaries=count-self.n,
                    rows=len(b),nodes=getattr(result,"mip_node_count",None))
        if result.x is None:
            return None,report
        if slack is not None:
            report["crossing_slack_m"]=float(result.x[slack])
            report["objective_lower_m"]=float(result.mip_dual_bound)
            self.hi[slack]=max(0.,result.x[slack])+5.e-7
        bits=np.rint(result.x[self.n:])
        # With the discrete route choices fixed, minimize squared movement from the
        # verified bank. The second solve uses exactly the same physical inequalities.
        B=A[:,:self.n]
        h=b-A[:,self.n:]@bits
        nonempty=np.diff(B.tocsr().indptr)>0
        assert np.all(h[~nonempty]>=-1.e-7)
        I=sparse.eye(self.n,format="csc")
        G=sparse.vstack((B[nonempty],I,-I),format="csc")
        cap=np.r_[h[nonempty],self.hi[:self.n],-np.array(self.lo[:self.n])]
        s=clarabel.DefaultSettings()
        s.verbose=False
        s.max_threads=1
        s.tol_gap_rel=s.tol_gap_abs=s.tol_feas=1.e-10
        sol=clarabel.DefaultSolver(I,np.zeros(self.n),G,cap,[clarabel.NonnegativeConeT(cap.size)],s).solve()
        assert str(sol.status) in ("Solved","AlmostSolved"),str(sol.status)
        height=np.clip(sol.x,self.lo[:self.n],self.hi[:self.n])
        report["max_residual_m"]=float(max(0.,np.max(G@height-cap)))
        assert report["max_residual_m"]<1.e-6
        report["selected"]={name:options[int(np.argmax(result.x[idx]))] for name,idx,options in self.groups}
        return height,report


def patch(reader,graph,labels,paths,station,case,baseline,inp,measure,extent,soft=False):
    y0,y1,x0,x1=case["bounds"]
    sy,sx=station["station_chart_yx"]
    yy,xx=np.indices(baseline.shape)
    across,reach=section_coordinates(reader,station,case["bounds"])
    room=bank_weight(across,reach,50.)*np.maximum(0.,inp["parent"]+110.-inp["baseline"])
    mutable=(abs(yy+y0-sy)<=extent) & (abs(xx+x0-sx)<=extent) & (room>1.e-7) & ~inp["fixed"]
    mutable[sy-y0,sx-x0]=False
    py,px=np.nonzero(mutable)
    index=np.full(baseline.shape,-1,dtype=int)
    index[py,px]=np.arange(py.size)
    lo=(inp["baseline"]-baseline)[py,px]
    hi=np.maximum(0.,lo+room[py,px])
    slack=len(lo) if soft else None
    model=Choices(np.r_[lo,0.],np.r_[hi,80.]) if soft else Choices(lo,hi)
    nodes=reader.chart_indices(case["bounds"])
    lat,lon=position(reader,yy+y0,xx+x0)
    length={off:1000.*gc_km(lat,lon,*position(reader,yy+y0+off[0],xx+x0+off[1])) for off in OFFSETS}
    def inequality(terms,bound):
        row={}
        constant=0.
        for coord,factor in terms:
            k=int(index[coord])
            constant+=factor*baseline[coord]
            if k>=0:
                row[k]=row.get(k,0.)+factor
        return {k:v for k,v in row.items() if v},float(bound-constant)
    for y in range(int(py.min())-1,int(py.max())+2):
        for x in range(int(px.min())-1,int(px.max())+2):
            p=(y,x)
            node=int(nodes[p])
            target=int(graph[node])
            assert target!=node
            neighbors=[(y+u,x+v) for u,v in OFFSETS]
            dist={q:length[off][p] for off,q in zip(OFFSETS,neighbors)}
            original=next(q for q in neighbors if nodes[q]==target)
            for q in neighbors:
                if mutable[p] or mutable[q]:
                    model.add(*inequality([(p,1.),(q,-1.)],dist[q]*np.tan(np.radians(30.))-1.e-5))
            named=node in paths
            rivals=[q for q in neighbors if labels[nodes[q]]!=labels[target]]
            options=([original] if named or not rivals else
                     [q for q in neighbors if labels[nodes[q]]==labels[target]])
            alts=[]
            for r in options:
                old=r==original
                def guard(m):
                    return min(1.e-4,max(m/2.,0.)) if old else 2.e-4
                drop=baseline[p]-baseline[r]
                rows=[inequality([(r,1.),(p,-1.)],-guard(drop))]
                for q in (neighbors if named else rivals):
                    if q==r:
                        continue
                    ratio=dist[r]/dist[q]
                    margin=drop-ratio*(baseline[p]-baseline[q])
                    rows.append(inequality([(p,ratio-1.),(r,1.),(q,-ratio)],-guard(margin)))
                alts.append(([r[0]+y0,r[1]+x0],rows))
            model.either(f"{y+y0},{x+x0}",alts)

    positions=station["profile_chart_yx"]
    z,stencils=section_values(baseline,reader,positions,case["bounds"])
    def section_at(offset):
        location=40+offset/50.
        i=int(np.floor(location))
        fraction=location-i
        terms=[]
        for j,f in ((i,1.-fraction),(i+1,fraction)):
            if f:
                row,col=positions[j]
                for y,x in stencils[j]:
                    terms.append(((y-y0,x-x0),f*(1-abs(y-row))*(1-abs(x-col))))
        return terms
    # The shoulders are outside the patch. Constrain half-depth crossings in
    # one solve, allowing their position to be asymmetric about the fixed floor.
    t2=z[40]+measure["2000"]["incision_m"]/2
    t4=z[40]+measure["4000"]["incision_m"]/2
    for i in range(32,49):
        if i!=40:
            model.add(*inequality([(p,-v) for p,v in section_at(50*(i-40))],-z[40]-1.e-5))
    alternatives=[]
    for left in np.arange(62.,121.,.5):
        conditions=[]
        for sign,inner in ((-1,left),(1,181.04-left)):
            for d in range(50,int(inner)+1,50):
                conditions.append(inequality(section_at(sign*d),t2-1.e-5))
            conditions.append(inequality(section_at(sign*inner),t2-1.e-5))
            outer=inner+.96
            conditions.append(inequality([(p,-v) for p,v in section_at(sign*outer)],-t4-1.e-5))
        if soft:
            for row,_ in conditions:
                row[slack]=-1.
        alternatives.append((float(left),conditions))
    model.either("left_2km_inner_offset_m",alternatives)
    changes,report=model.solve(slack)
    if changes is None:
        return None,report
    field=baseline.copy()
    field[py,px]+=changes[:py.size]
    return field,report


def construct(reader,terrain,orig,labels,paths,station,case,baseline,inp,measures,extent,soft,enabled=False):
    if not enabled:
        return baseline.copy(),dict(enabled=False),measures
    if soft:
        baseline,measures=at_depth(reader,terrain,orig,labels,paths,station,case,baseline,inp)
    y0,y1,x0,x1=case["bounds"]
    halo=reader.base.copy()
    halo[1:-1,1:-1]=terrain
    halo[1+y0:1+y1,1+x0:1+x1]=baseline
    graph=orig.copy()
    reader.set_local(graph,halo,(y0-1,y1+1,x0-1,x1+1))
    field,report=patch(reader,graph,labels,paths,station,case,baseline,inp,measures,extent,soft)
    return field,report,measures


def run(root,out):
    spec=retained_record(root,"tv21","fixtures_r1/out/FIXTURES.json")
    source=retained_record(root,"br21","fixture_r1/out/FIXTURES.json")
    measures=retained_record(root,"br21","check_r1/out/CHECK.json")["cases"]
    reader,terrain,proof=load_join(root)
    station=spec["selected"]
    orig,labels,paths=drainage_context(reader,terrain,proof,station)
    control=saved.read(D/"CONTROL.json")
    extent=control["trial_extents"][out.parent.name]
    cases=[]
    for case,src in zip(spec["cases"],source["cases"],strict=True):
        y0,y1,x0,x1=bounds=case["bounds"]
        entry=src["settings"]["50"]
        baseline=np.load(saved.pinned(D.parent/"br21/fixture_r1/out"/entry["file"],entry["sha256"]))
        m=next(v["sections"] for v in measures if v["size"]==case["name"] and v["ramp_m"]==50)
        file=D.parent/"tv21/fixtures_r1/out"/case["input_file"]
        with np.load(saved.pinned(file,case["input_sha256"])) as inp:
            soft=out.parent.name in control["reduced_depth_jobs"]
            args=reader,terrain,orig,labels,paths,station,case,baseline,inp,m,extent,soft
            null,_,_=construct(*args)
            null_path=out/f"null_{case['name']}.npy"
            np.save(null_path,null,allow_pickle=False)
            assert saved.digest(null_path)==entry["sha256"]
            field,report,m=construct(*args,enabled=True)
        result=dict(name=case["name"],bounds=bounds,prior_sha256=entry["sha256"],solver=report)
        result["null_file"]=null_path.name
        result["section_before_local_reroute"]=m
        if field is not None:
            path=out/f"{case['name']}.npy"
            np.save(path,field,allow_pickle=False)
            result.update(file=path.name,sha256=saved.digest(path),changed_cells=int(np.count_nonzero(field!=baseline)))
        cases.append(result)
    write(out/"TRIAL.json",dict(extent=extent,cases=cases,attempt_27_held=True))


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
