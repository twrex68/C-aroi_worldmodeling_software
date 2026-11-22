"""Bound attainable section width under the inherited constraints, without a new ramp."""
import argparse
import math
from pathlib import Path
import traceback

import numpy as np
from scipy.optimize import linprog

from world_model.evidence.br21.fixture import section_coordinates, retained_record
from world_model.evidence.sb21.fixture import RELIEF_M, constraints, drainage_context
from world_model.evidence.sq21.axis import load_join, saved
from world_model.evidence.sq21.correct import write
from world_model.evidence.tv21.verify import section_values

D = Path(__file__).resolve().parent


def bound(root, out):
    definition = retained_record(root,"tv21","fixtures_r1/out/FIXTURES.json")
    station = definition["selected"]
    case = definition["cases"][0]
    reader,terrain,proof = load_join(root)
    graph,labels,paths = drainage_context(reader,terrain,proof,station)
    y0,y1,x0,x1 = bounds = case["bounds"]
    file = D.parent/"tv21/fixtures_r1/out"/case["input_file"]
    check = saved.read(D/"check_r1/out/CHECK.json")
    assert check["passed_invariants"] and check["overlap_bit_exact"]
    with np.load(saved.pinned(file,case["input_sha256"])) as inp:
        base = inp["baseline"]
        cap = np.maximum(0.,inp["parent"]+RELIEF_M-base)
        across,reach = section_coordinates(reader,station,bounds)
        active = (across<2300.) & (reach<500.) & ~inp["fixed"] & (cap>0.)
        sy,sx = station["station_chart_yx"]
        active[sy-y0,sx-x0]=False
        y,x = np.nonzero(active)
        limits = constraints(reader,terrain,graph,labels,paths,y+y0,x+x0)
        matrix = limits.matrix(y.size)
        rhs = np.array(limits.bounds)
        upper = cap[y,x]
        box = np.column_stack([np.zeros(y.size),upper])
        index = np.full(base.shape,-1,dtype=int)
        index[y,x] = np.arange(y.size)
        points = np.array(station["profile_chart_yx"])
        base_z,stencils = section_values(base,reader,points,bounds)
        floor = base_z[40]
        by_offset = {0:floor}
        cert = []
        for sign in (-1,1):
            for step in range(1,5):
                i = 40+sign*step
                coefficients = np.zeros(y.size)
                row,col = points[i]
                for yy,xx in stencils[i]:
                    variable = index[yy-y0,xx-x0]
                    if variable>=0:
                        coefficients[variable]=(1.-abs(row-yy))*(1.-abs(col-xx))
                opt = linprog(-coefficients,A_ub=matrix,b_ub=rhs,bounds=box,method="highs-ds")
                assert opt.success, opt.message
                # For any feasible u in [0,upper] and any nonnegative dual d:
                # c.u <= d.rhs + max(c - A.T.d, 0).upper. One-sided rounding
                # cushion is much larger than summation error on these small sums.
                dual = np.maximum(-opt.ineqlin.marginals,0.)
                residual = np.maximum(coefficients-matrix.T@dual,0.)
                ceiling = base_z[i]+math.fsum(dual*rhs)+math.fsum(residual*upper)+1.e-5
                assert ceiling>=base_z[i]-opt.fun-1.e-7
                offset = 50*sign*step
                by_offset[offset] = ceiling
                witnesses = [r["near_axis_m"][str(offset)] for r in check["cases"] if r["size"]==case["name"]]
                assert max(witnesses)<=ceiling
                cert.append(dict(offset_m=offset,maximum_elevation_upper_m=ceiling,
                    maximum_rise_upper_m=ceiling-base_z[i],observed_max_m=max(witnesses),
                    upper_minus_primal_m=ceiling-(base_z[i]-opt.fun)))
    def earliest(half_height,sign):
        prev = floor
        for length in range(50,201,50):
            cur=by_offset[sign*length]
            if cur>=half_height:
                return (length-50)+50.*(half_height-prev)/(cur-prev)
            prev=cur
        return 200. # The first crossing must be farther than the last checked sample.
    depths = [65.2]
    depths.extend(check["cases"][len(check["active_ramps_m"])]["sections"][str(span)]["incision_m"] for span in (2000,4000))
    widths=[]
    for depth in depths:
        a,b = [earliest(floor+depth/2,s) for s in (-1,1)]
        widths.append(dict(assumed_minimum_incision_m=depth,minimum_side_distances_m=[a,b],width_lower_m=a+b))
    write(out/"BOUND.json",dict(support_cells=int(active.sum()),floor_m=floor,point_caps=cert,width_bounds=widths,
        comparison_scope="Centered floor, 50 m section referee, original bank footprint, fixed heights, solver drainage inequalities and 30 degree edge cap. Full C2+110 m rise is allowed at each editable point regardless of ramp.",
        new_ramp_settings=0))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for k in ("root","work","out"):
        parser.add_argument("--"+k,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True)
    try:
        bound(a.root,a.out)
    except Exception:
        (a.out/"FAILURE.txt").write_text(traceback.format_exc(),encoding="utf8")
        raise
