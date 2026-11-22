"""Smooth, bounded D02 bank uplift with directional drainage constraints."""
import argparse
import traceback
from pathlib import Path

import clarabel
import numpy as np
from scipy import sparse

from cearoi_metric_v1 import gc_km
from world_model.evidence.cw21.fixture import bank_shape, RELIEF_M, SCALES
from world_model.evidence.sq21.axis import load_join, saved, upstream_front
from world_model.evidence.sq21.correct import write
from world_model.evidence.tv21.find import position
from world_model.evidence.tv21.fixtures import supported_profile

D = Path(__file__).resolve().parent
OFFSETS = [(y,x) for y in (-1,0,1) for x in (-1,0,1) if y or x]
ANGLE = 30.


class Limits:
    """Sparse upper bounds on linear combinations of editable height increments."""
    def __init__(self, index):
        self.index = index
        self.rows, self.cols, self.values, self.bounds = [], [], [], []
        self.tied = set()

    def add(self, points, factors, limit, protect=False):
        terms = [(self.index[p], coef) for p,coef in zip(points,factors) if self.index[p] >= 0 and coef]
        if not terms:
            return
        if protect:
            # A numerically tied baseline choice keeps its original bits locally.
            if limit < 1.e-6:
                self.tied.update(i for i,_ in terms)
            assert limit > -1.e-7, "Saved receiver disagrees with local metric"
            limit = max(0., limit-min(1.e-4, max(0.,limit)*.5))
        assert limit >= 0., "The unchanged surface must remain feasible"
        for i,coef in terms:
            self.rows.append(len(self.bounds))
            self.cols.append(i)
            self.values.append(coef)
        self.bounds.append(limit)

    def matrix(self, n):
        return sparse.csc_matrix((self.values,(self.rows,self.cols)),shape=(len(self.bounds),n))


def drainage_context(reader, terrain, proof, station):
    chart = reader.chart_indices((0,reader.h,0,reader.w))
    graph = reader.baseline.copy()
    halo = reader.base.copy()
    halo[1:-1,1:-1] = terrain
    reader.set_local(graph,halo,(0,reader.h,0,reader.w))
    labels = saved.resolve_terminals(graph).astype(np.int64)*4
    path = set()
    for bit,point in enumerate((station["station_chart_yx"],station["crossing_chart_yx"][0])):
        outlet = chart[tuple(point)]
        basin,_ = upstream_front(reader,graph,outlet)
        assert basin.size == (65,264)[bit]
        labels[basin] += 1 << bit
        path.update(saved.walk(graph,outlet))
    for group in ("current_seam","historical_seam","immutable_exceptions","witnesses"):
        for row in proof[group]:
            path.update(saved.walk(graph,reader.fine_center(reader.native_id(row["origin_yx"]))))
    return graph,labels,path


def constraints(reader, terrain, graph, labels, paths, yy, xx):
    # Use the same physical rectangle in either crop. A changed height can
    # affect receiver choices one cell beyond it. Those donors need a D8 halo.
    y0, y1 = int(yy.min())-2, int(yy.max())+3
    x0, x1 = int(xx.min())-2, int(xx.max())+3
    assert 0 <= y0 < y1 <= reader.h and 0 <= x0 < x1 <= reader.w
    bounds = y0,y1,x0,x1
    nodes = reader.chart_indices(bounds)
    ids = np.full(nodes.shape,-1,dtype=int)
    ids[yy-y0,xx-x0] = np.arange(yy.size)
    h = terrain[y0:y1,x0:x1]
    rows,cols = np.ogrid[y0:y1,x0:x1]
    lat,lon = position(reader,rows,cols)
    distance = {off:1000.*gc_km(lat,lon,*position(reader,rows+off[0],cols+off[1])) for off in OFFSETS}
    limits = Limits(ids)
    for y in range(1,nodes.shape[0]-1):
        for x in range(1,nodes.shape[1]-1):
            p = (y,x)
            node = int(nodes[p])
            target = int(graph[node])
            if target == node:
                if ids[p] >= 0:
                    limits.tied.add(ids[p])
                continue
            ty,tx = divmod(target,reader.context_w)
            r = (ty-reader.cy-y0,tx-reader.cx-x0)
            dr = distance[(r[0]-y,r[1]-x)][p]
            drop = float(h[p]-h[r])
            # At least one strict descent survives for every donor.
            limits.add([r,p],[1.,-1.],drop,protect=True)
            for dy,dx in OFFSETS:
                q = (y+dy,x+dx)
                dq = distance[(dy,dx)][p]
                if ids[p]>=0 or ids[q]>=0:
                    # Both directions occur because the donor loop includes the active rim.
                    limits.add([p,q],[1.,-1.],float(dq*np.tan(np.radians(ANGLE)) - (h[p]-h[q]) - 1.e-5))
                if q == r or (node not in paths and labels[target] == labels[nodes[q]]):
                    continue
                ratio = dr/dq
                # Keep the saved descent steeper than every competitor in a
                # different catchment, or every competitor on a required path.
                margin = float(drop-ratio*(h[p]-h[q]))
                limits.add([p,r,q],[ratio-1.,1.,-ratio],margin,protect=True)
    return limits


def smooth(base, y, x, requested, limits, strength=0.):
    if strength == 0.:
        return base.copy(), dict(status="null")
    free = np.array([i for i in range(y.size) if i not in limits.tied])
    ceiling = requested[free]*strength
    identity = sparse.eye(free.size,format="csc")
    inequalities = sparse.vstack([limits.matrix(y.size)[:,free], identity, -identity],format="csc")
    rhs = np.r_[limits.bounds,ceiling,np.zeros(free.size)]
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.max_threads = 1
    settings.tol_gap_abs = settings.tol_gap_rel = settings.tol_feas = 1.e-10
    solver = clarabel.DefaultSolver(identity, -ceiling, inequalities, rhs,
             [clarabel.NonnegativeConeT(len(rhs))],settings)
    solution = solver.solve()
    assert str(solution.status) in ("Solved","AlmostSolved"), str(solution.status)
    uplift = np.clip(np.asarray(solution.x), 0., ceiling)
    excess = float(np.max(inequalities@uplift-rhs))
    assert excess < 1.e-7
    field = base.copy()
    field[y[free],x[free]] += uplift
    return field, dict(status=str(solution.status), iterations=solution.iterations,
                       max_constraint_residual_m=excess, editable_variables=free.size,
                       tie_protected_variables=len(limits.tied), rows=len(rhs))


def run(root, out):
    fixtures = D.parent/"tv21/fixtures_r1/out"
    inv = saved.read(D.parent/"tv21/checkpoint/RETENTION.json")
    pins = {r["path"]:r["sha256"] for r in inv["files"]}
    p = fixtures/"FIXTURES.json"
    source = saved.read(saved.pinned(p,pins[p.relative_to(root).as_posix()]))
    station = source["selected"]
    reader,terrain,proof = load_join(root)
    graph,labels,paths = drainage_context(reader,terrain,proof,station)
    cases = []
    for case in source["cases"]:
        y0,y1,x0,x1 = bounds = case["bounds"]
        with np.load(saved.pinned(fixtures/case["input_file"],case["input_sha256"])) as inp:
            base, parent = inp["baseline"], inp["parent"]
            assert base.tobytes() == terrain[y0:y1,x0:x1].tobytes()
            weight = bank_shape(reader,station,bounds)
            assert np.all(weight[inp["crop_ring"]] == 0.)
            cap = weight*np.maximum(0.,parent+RELIEF_M-base)
            cap[inp["fixed"]] = 0.
            sy,sx = station["station_chart_yx"]
            cap[sy-y0,sx-x0] = 0.
            y,x = np.nonzero(cap>1.e-7)
            limits = constraints(reader,terrain,graph,labels,paths,y+y0,x+x0)
            record = dict(name=case["name"],bounds=bounds,cells=base.size,settings={})
            for label,strength in {"null":0.,**SCALES}.items():
                field,solver = smooth(base,y,x,cap[y,x],limits,strength)
                never_edit = inp["fixed"]
                assert field[never_edit].tobytes()==base[never_edit].tobytes()
                assert np.all(field>=base) and np.all(field<=np.maximum(base,parent+RELIEF_M))
                result = out/f"{label}_{case['name']}.npy"
                np.save(result,field,allow_pickle=False)
                profile = supported_profile(field,inp["primary_fixed"],inp["profile_chart_yx"],bounds)
                record["settings"][label] = dict(file=result.name,sha256=saved.digest(result),solver=solver,
                    dimensions=profile["measure"],changed=int(np.count_nonzero(field!=base)),
                    above_previous_toe_envelope=int(np.count_nonzero(field>inp["structural_ceiling_m"])))
            cases.append(record)
    write(out/"FIXTURES.json",dict(cases=cases,angle_ceiling_deg=ANGLE,settings=SCALES,
          terrain_sha256=proof["terrain"]["file_sha256"],attempt_27_held=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root","work","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        run(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
