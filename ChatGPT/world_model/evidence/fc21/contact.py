"""Check the mandatory crossing against the existing stage and uplift headroom."""
import argparse
from pathlib import Path
import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom
from diagnose import D, JP, RC, read, sha, write


def check(out):
    rec=read(D/"verify_r1/out/VERIFY.json")["cases"]["all_seam"]["prescribed_donor"]["obligation"]
    scope=read(RC/"APPROVAL_SCOPE.json")["required_candidate"]["specific_seam_to_restore"]
    b=read(RC/"bind_r1/out/C2.json")
    ch=RC/"chart_r2/out/CHART.npz"
    assert sha(ch)==read(RC/"chart_r2/out/CHART.json")["chart_sha256"]
    with np.load(ch) as f:
        base=f["parent_halo_m"][1:-1,1:-1]
        fixed=f["fixed"]
    extfile=RC/"verify_r3/out/OUTSIDE.npz"
    assert sha(extfile)==read(RC/"verify_r3/out/EXTERIOR.json")["sha256"]
    with np.load(extfile) as ep:
        fates=ep["sink_for_crop"]
        ey,ex=ep["native_origin"]
        eh,ew=ep["full_shape"]
    oldfile=JP/"candidate_r1/out/FRONT.npy"
    assert sha(oldfile)==read(JP/"candidate_r1/out/FRONT.json")["sha256"]
    nominal=np.load(oldfile,mmap_mode="r")
    y0,_,x0,_=b["window"]
    sy,sx=b["subdivisions"]
    g=sheet_geom("lp",*b["shape"])
    def terminal(y,x):
        ay,ax=divmod(int(fates[y,x]),int(ew))
        return [int(ey+ay//sy),int(ex+ax//sx)]
    def ll(y,x):
        return g.latlon(y0+(y-sy//2)/sy,x0+(x-sx//2)/sx)
    original=rec["native_c2_first_contact_arc_on_digital_spine"]
    yy,xx=original[0]["chart_yx"]
    ay,ax=scope["donor_yx"]
    cy=(ay-y0)*sy+sy//2
    cx=(ax-x0)*sx+sx//2
    assert yy==cy and xx==389 and nominal.shape[1]==390
    rows=[]
    for x in range(cx,xx+1):
        center=base[cy,x]
        la,lo=ll(cy,x)
        dd=1000.*gc_km(la,lo,*ll(cy,x+1))
        target_drop=(center-base[cy,x+1])/dd
        competing=[]
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if (dy,dx) in ((0,0),(0,1)):continue
                y1,x1=cy+dy,x+dx
                dist=1000.*gc_km(la,lo,*ll(y1,x1))
                # The designated path uses its frozen input elevations.
                required=center-target_drop*dist
                ceiling=nominal[y1,x1] if x1<390 else base[y1,x1]
                if required>base[y1,x1]:
                    competing.append(dict(yx=[y1,x1],raise_needed_m=float(required-base[y1,x1]),
                        available_m=float(ceiling-base[y1,x1]),front=x1<390,fixed=bool(fixed[y1,x1])))
        rows.append(dict(station=[cy,x],east_drop_m=float(center-base[cy,x+1]),competing=competing))
    endpoints=[dict(row=y,terminal=terminal(y,390),frozen_toe_m=float(base[y,389])) for y in range(cy-60,cy+61)]
    required_yx=scope["native_target_yx"]
    # Optimistic D02 reachability on this bounded fixture. A step can be a
    # winner only if some source height in its allowed interval makes the
    # lowest allowed destination beat even the highest allowed competitors.
    # Competing cells need not agree between successive steps, so reaching
    # a node is necessary evidence only. Blockage in this relaxation is final.
    bounds=[0,base.shape[0],312,390]
    lo=base[:,312:391].copy()
    hi=np.column_stack((nominal[:,312:390],base[:,390]))
    hi[:,[0,77]]=lo[:,[0,77]]
    h,w=lo.shape
    first=(cy,cx-312)
    pending=[first]
    visited={first}
    ports=[]
    escapes=[]
    while pending:
        y,x=pending.pop()
        if x==78:
            ports.append((y,x+312))
            continue
        if x==0 or y==0 or y==h-1:
            escapes.append((y,x+312))
            continue
        moves=[(y+i,x+j) for i in (-1,0,1) for j in (-1,0,1) if i or j]
        ry,rx=np.array(moves).T
        lengths=1000.*gc_km(*ll(y,x+312),*ll(ry,rx+312))
        zs0,zs1=lo[y,x],hi[y,x]
        for j,(v,u) in enumerate(moves):
            if (v,u) in visited or zs1<=lo[v,u]: continue
            # (z-Lq)/dq >= (z-Ur)/dr for every r at once.
            lower=max(zs0,lo[v,u])
            upper=zs1
            for k,(vy,ux) in enumerate(moves):
                if k==j:continue
                coeff=lengths[k]-lengths[j]
                rhs=lengths[k]*lo[v,u]-lengths[j]*hi[vy,ux]
                if coeff>0: lower=max(lower,rhs/coeff)
                elif coeff<0: upper=min(upper,rhs/coeff)
                elif rhs>0: upper=-np.inf
                if lower>upper+1e-8:break
            if lower<=upper+1e-8:
                pending.append((v,u))
                visited.add((v,u))
    write(out/"CONTACT.json",dict(donor=scope,raw_cross=rec["fine_input_first_contact_arc"],
        native_entry_on_fine_input=terminal(cy,390),digital_stations=rows,other_entries=endpoints,
        relaxed_domain=bounds,reachable_states=len(visited),reachable_plain_entries=sorted(ports),
        reachable_required_entries=[p for p in sorted(ports) if terminal(*p)==required_yx],
        other_boundary_exits=sorted(escapes),fixed_heights_preserved=True,heights_generated=False))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True)
    check(a.out)
